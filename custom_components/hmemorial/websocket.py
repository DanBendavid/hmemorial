"""Authenticated administration API for the HMemorial management card."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .storage import (
    SIGNAL_ENTRIES_UPDATED,
    EntryConflictError,
    EntryValidationError,
    async_get_event_store,
    validate_entry,
)

_LOGGER = logging.getLogger(__name__)


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    for handler in (ws_list, ws_save, ws_delete, ws_preview, ws_subscribe):
        websocket_api.async_register_command(hass, handler)


@websocket_api.websocket_command({vol.Required("type"): "hmemorial/entries/list"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    store = await async_get_event_store(hass)
    connection.send_result(msg["id"], store.snapshot())


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hmemorial/entries/save",
        vol.Required("entry"): dict,
        vol.Optional("entry_id"): str,
        vol.Optional("revision"): vol.All(int, vol.Range(min=1)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    try:
        store = await async_get_event_store(hass)
        result = await store.async_save(
            msg["entry"], msg.get("entry_id"), msg.get("revision")
        )
    except EntryValidationError as err:
        connection.send_error(msg["id"], err.code, err.field)
    except EntryConflictError:
        connection.send_error(
            msg["id"], "conflict", "Entry changed. Reload before editing."
        )
    except KeyError:
        connection.send_error(msg["id"], "not_found", "Entry no longer exists.")
    except OSError:
        _LOGGER.exception("Unable to save HMemorial entry")
        connection.send_error(msg["id"], "save_failed", "Unable to save entry.")
    else:
        connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hmemorial/entries/delete",
        vol.Required("entry_id"): str,
        vol.Required("revision"): vol.All(int, vol.Range(min=1)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    try:
        store = await async_get_event_store(hass)
        await store.async_delete(msg["entry_id"], msg["revision"])
    except EntryConflictError:
        connection.send_error(
            msg["id"], "conflict", "Entry changed. Reload before deleting."
        )
    except KeyError:
        connection.send_error(msg["id"], "not_found", "Entry no longer exists.")
    except OSError:
        _LOGGER.exception("Unable to delete HMemorial entry")
        connection.send_error(msg["id"], "save_failed", "Unable to save changes.")
    else:
        connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {vol.Required("type"): "hmemorial/entries/preview", vol.Required("entry"): dict}
)
@websocket_api.require_admin
@callback
def ws_preview(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    try:
        record = validate_entry({**msg["entry"], "name": "preview"})
    except EntryValidationError as err:
        connection.send_error(msg["id"], err.code, err.field)
    else:
        connection.send_result(msg["id"], record)


@websocket_api.websocket_command({vol.Required("type"): "hmemorial/entries/subscribe"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    store = await async_get_event_store(hass)

    @callback
    def updated() -> None:
        connection.send_event(msg["id"], store.snapshot())

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(
        hass, SIGNAL_ENTRIES_UPDATED, updated
    )
    connection.send_result(msg["id"])
    updated()
