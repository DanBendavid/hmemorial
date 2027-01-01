"""Check data preservation and frontend setup with Home Assistant's APIs."""

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from custom_components.hmemorial import _async_register_frontend, async_setup
from custom_components.hmemorial.config_flow import HmemorialConfigFlow
from custom_components.hmemorial.const import FILE_PATH_BIRTHDAY, FILE_PATH_MEMORIAL
from custom_components.hmemorial.utils import migrate_data_files


def config_hass(tmp_path):
    """Use a real config directory without starting unrelated integrations."""
    return SimpleNamespace(config=SimpleNamespace(path=lambda path: str(tmp_path / path)))


@pytest.mark.parametrize("relative_path", [FILE_PATH_MEMORIAL, FILE_PATH_BIRTHDAY])
def test_migration_preserves_legacy_bytes_and_never_overwrites(tmp_path, relative_path):
    hass = config_hass(tmp_path)
    destination = tmp_path / relative_path
    legacy = destination.parent.parent / destination.name
    legacy.parent.mkdir(parents=True)
    original = "Example, 6, 5, 5756\r\nÉlie, 1, 1, 5785\r\n".encode()
    legacy.write_bytes(original)

    migrate_data_files(hass)
    assert destination.read_bytes() == original
    assert legacy.read_bytes() == original

    destination.write_bytes(b"restored personal backup\n")
    migrate_data_files(hass)
    assert destination.read_bytes() == b"restored personal backup\n"
    assert legacy.read_bytes() == original


def test_new_install_creates_empty_files(tmp_path):
    migrate_data_files(config_hass(tmp_path))
    for path in (FILE_PATH_MEMORIAL, FILE_PATH_BIRTHDAY):
        assert (tmp_path / path).read_bytes() == b""


def test_unreadable_source_does_not_create_destination(tmp_path, monkeypatch):
    destination = tmp_path / FILE_PATH_MEMORIAL
    legacy = destination.parent.parent / destination.name
    legacy.parent.mkdir(parents=True)
    legacy.write_bytes(b"personal data")
    read_bytes = Path.read_bytes

    def deny_legacy(path):
        if path == legacy:
            raise PermissionError("Cannot read legacy file")
        return read_bytes(path)

    monkeypatch.setattr(Path, "read_bytes", deny_legacy)
    with pytest.raises(PermissionError):
        migrate_data_files(config_hass(tmp_path))
    assert not destination.exists()


async def test_frontend_registration_is_awaited_once():
    register = AsyncMock()
    hass = SimpleNamespace(data={}, http=SimpleNamespace(async_register_static_paths=register))
    await _async_register_frontend(hass)
    await _async_register_frontend(hass)
    register.assert_awaited_once()
    static_path = register.call_args.args[0][0]
    assert static_path.url_path == "/hmemorial/hmemorial-card.js"
    assert Path(static_path.path).is_file()
    assert static_path.cache_headers is False


async def test_frontend_registration_failure_can_be_retried():
    register = AsyncMock(side_effect=[RuntimeError("HTTP not ready"), None])
    hass = SimpleNamespace(data={}, http=SimpleNamespace(async_register_static_paths=register))
    with pytest.raises(RuntimeError):
        await _async_register_frontend(hass)
    await _async_register_frontend(hass)
    assert register.await_count == 2


async def test_setup_migrates_before_reading_data(tmp_path, monkeypatch):
    hass = config_hass(tmp_path)
    hass.data = {}
    hass.http = SimpleNamespace(async_register_static_paths=AsyncMock())
    monkeypatch.setattr("custom_components.hmemorial.async_get_event_store", AsyncMock())
    monkeypatch.setattr("custom_components.hmemorial.async_register_commands", Mock())
    jobs = []

    async def executor(function, *args):
        jobs.append(function.__name__)
        return function(*args)

    hass.async_add_executor_job = executor
    assert await async_setup(hass, {})
    assert jobs == ["migrate_data_files", "_ensure_community_card"]
    assert (tmp_path / FILE_PATH_MEMORIAL).exists()
    assert (tmp_path / "www/community/hmemorial-card/hmemorial-card.js").is_file()


def test_options_flow_uses_framework_config_entry():
    # Home Assistant supplies the read-only config_entry after construction.
    flow = HmemorialConfigFlow.async_get_options_flow(Mock())
    assert "config_entry" not in flow.__dict__


def test_persistent_directory_matches_runtime_paths():
    root = Path(__file__).resolve().parents[1]
    hacs = json.loads((root / "hacs.json").read_text())
    for path in (FILE_PATH_MEMORIAL, FILE_PATH_BIRTHDAY):
        assert Path(path).parent.name == hacs["persistent_directory"]
