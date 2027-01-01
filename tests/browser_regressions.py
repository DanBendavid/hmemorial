"""Run explicitly: python tests/browser_regressions.py (requires Playwright)."""

import os
import shutil
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class ManagerRegressions(unittest.TestCase):
    """Exercise the shipped element; isolate only the transport and HA shell."""

    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        executable = os.environ.get("CHROME_BIN") or shutil.which("google-chrome")
        windows_chrome = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
        if not executable and windows_chrome.exists():
            executable = str(windows_chrome)
        cls.browser = cls.playwright.chromium.launch(
            headless=True, executable_path=executable
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.route(
            "http://hmemorial.test/hmemorial-manager.js",
            lambda route: route.fulfill(
                path=ROOT / "custom_components/hmemorial/frontend/hmemorial-manager.js",
                content_type="text/javascript",
            ),
        )
        self.page.set_content(
            (ROOT / "tests/manager_fixture.html").read_text(encoding="utf-8")
        )
        self.page.wait_for_function("window.ready === true")
        self.card = self.page.locator("hmemorial-manager-card")

    def tearDown(self):
        self.page.close()
        self.assertEqual(self.errors, [])

    def open_existing(self):
        self.card.locator("#entries button").first.click()
        expect(self.card.locator("#summary")).to_have_text("7 Chevat 5756")

    def test_calendar_switch_uses_the_edited_date(self):
        self.open_existing()
        self.card.locator("#after-night").uncheck()
        expect(self.card.locator("#summary")).to_have_text("6 Chevat 5756")
        self.card.locator("#calendar-hebrew").check()
        expect(self.card.locator("#summary")).to_have_text("6 Chevat 5756")
        expect(self.card.locator("#day")).to_have_value("6")
        self.card.locator("#save").click()
        saved = self.page.evaluate(
            "window.calls.filter(m=>m.type.endsWith('/save')).at(-1)"
        )
        self.assertEqual(saved["entry"]["hebrew_day"], 6)
        self.assertEqual(saved["entry_id"], "existing")

    def test_pending_conversion_cannot_restore_an_old_date(self):
        self.open_existing()
        self.page.evaluate("window.delayPreview=true")
        self.card.locator("#after-night").uncheck()
        self.card.locator("#calendar-hebrew").check()
        expect(self.card.locator("#day")).to_have_value("")
        self.assertFalse(self.card.locator("#form").evaluate("f=>f.checkValidity()"))
        self.page.evaluate("window.resolvePreview()")
        expect(self.card.locator("#day")).to_have_value("6")

    def test_return_to_gregorian_keeps_source_only_when_still_matching(self):
        self.open_existing()
        self.card.locator("#calendar-hebrew").check()
        expect(self.card.locator("#day")).to_have_value("7")
        self.card.locator("#calendar-gregorian").check()
        expect(self.card.locator("#death-date")).to_have_value("1996-01-27")
        expect(self.card.locator("#after-night")).to_be_checked()
        self.card.locator("#calendar-hebrew").check()
        expect(self.card.locator("#day")).to_have_value("7")
        self.card.locator("#day").select_option("10")
        self.card.locator("#calendar-gregorian").check()
        expect(self.card.locator("#death-date")).to_have_value("")
        self.assertFalse(self.card.locator("#form").evaluate("f=>f.checkValidity()"))

    def test_set_config_updates_title_language_and_preserves_draft(self):
        self.open_existing()
        self.card.locator("#name").fill("Unsaved name")
        self.card.locator("#name").blur()
        self.page.evaluate(
            "window.card.setConfig({language:'he',title:'Changed title'})"
        )
        expect(self.card.locator("h2")).to_have_text("Changed title")
        expect(self.card.locator("ha-card")).to_have_attribute("dir", "rtl")
        expect(self.card.locator("#name")).to_have_value("Unsaved name")
        expect(self.card.locator("#death-date")).to_have_value("1996-01-27")
        expect(self.card.locator("#after-night")).to_be_checked()
        self.assertEqual(self.page.evaluate("window.listeners.size"), 1)
        self.card.locator("#save").click()
        saved = self.page.evaluate(
            "window.calls.filter(m=>m.type.endsWith('/save')).at(-1)"
        )
        self.assertEqual(saved["entry_id"], "existing")
        self.assertEqual(saved["revision"], 1)
        self.assertEqual(saved["entry"]["name"], "Unsaved name")

    def test_language_updates_in_list_and_from_homeassistant(self):
        self.page.evaluate(
            "window.card.setConfig({title:'Changed title'});window.card.hass={...window.fakeHass,language:'he'}"
        )
        expect(self.card.locator("h2")).to_have_text("Changed title")
        expect(self.card.locator("ha-card")).to_have_attribute("dir", "rtl")
        expect(self.card.locator("#entries strong")).to_have_text("Example")
        expect(self.card.locator("#import-warning")).to_contain_text(
            "data_memorial.txt:2"
        )
        self.assertEqual(self.page.evaluate("window.listeners.size"), 1)
        self.page.evaluate("window.card.hass={...window.fakeHass,language:'fr'}")
        expect(self.card.locator("ha-card")).to_have_attribute("dir", "ltr")
        expect(self.card.locator("#add")).to_have_text("Ajouter une entrée")

    def test_config_change_during_calendar_conversion_keeps_source(self):
        self.open_existing()
        self.page.evaluate("window.delayPreview=true")
        self.card.locator("#calendar-hebrew").check()
        self.page.evaluate("window.card.setConfig({language:'he'})")
        self.page.evaluate("window.resolvePreview()")
        expect(self.card.locator("#day")).to_have_value("7")

    def test_manual_hebrew_input_is_not_overwritten_by_late_conversion(self):
        self.open_existing()
        self.page.evaluate("window.delayPreview=true")
        self.card.locator("#calendar-hebrew").check()
        self.card.locator("#day").select_option("10")
        self.page.evaluate("window.resolvePreview()")
        expect(self.card.locator("#day")).to_have_value("10")


if __name__ == "__main__":
    unittest.main(verbosity=2)
