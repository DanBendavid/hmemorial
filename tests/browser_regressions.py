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

    def fill_civil_date(self, prefix, value):
        year, month, day = value.split("-")
        self.card.locator(f"#{prefix}-day").select_option(str(int(day)))
        self.card.locator(f"#{prefix}-month").select_option(str(int(month)))
        self.card.locator(f"#{prefix}-year").fill(str(int(year)))
        self.card.locator(f"#{prefix}-year").blur()

    def expect_civil_date(self, prefix, value):
        values = value.split("-") if value else ["", "", ""]
        for field, part in zip(["year", "month", "day"], values, strict=True):
            expect(self.card.locator(f"#{prefix}-{field}")).to_have_value(
                str(int(part)) if part else ""
            )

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
        self.expect_civil_date("death", "1996-01-27")
        expect(self.card.locator("#after-night")).to_be_checked()
        self.card.locator("#calendar-hebrew").check()
        expect(self.card.locator("#day")).to_have_value("7")
        self.card.locator("#day").select_option("10")
        self.card.locator("#calendar-gregorian").check()
        self.expect_civil_date("death", "")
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
        self.expect_civil_date("death", "1996-01-27")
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
        expect(self.card.locator("#add")).to_have_text("Ajouter un décès")

    def test_categories_show_separate_lists_and_counts(self):
        expect(self.card.locator("#list-memorial")).to_have_text("Décès (1)")
        expect(self.card.locator("#list-birthday")).to_have_text("Anniversaires (1)")
        expect(self.card.locator("#entries strong")).to_have_text("Example")
        self.card.locator("#list-birthday").click()
        expect(self.card.locator("#entries strong")).to_have_text("Birthday Person")
        expect(self.card.locator("#list-birthday")).to_have_attribute(
            "aria-selected", "true"
        )
        expect(self.card.locator("#add")).to_have_text("Ajouter un anniversaire")

    def test_search_is_scoped_and_remembered_per_category(self):
        self.card.locator("#search").fill("Example")
        self.card.locator("#list-birthday").click()
        expect(self.card.locator("#search")).to_have_value("")
        self.card.locator("#search").fill("Birthday")
        expect(self.card.locator("#entries strong")).to_have_text("Birthday Person")
        self.card.locator("#list-memorial").click()
        expect(self.card.locator("#search")).to_have_value("Example")
        expect(self.card.locator("#entries strong")).to_have_text("Example")
        self.card.locator("#search").fill("Birthday")
        expect(self.card.locator("#entries")).to_have_text(
            "Aucune fiche correspondante."
        )

    def test_add_and_delete_stay_in_the_selected_category(self):
        self.card.locator("#list-birthday").click()
        self.card.locator("#add").click()
        expect(self.card.locator("#kind-birthday")).to_be_checked()
        expect(self.card.locator("#birth")).to_be_visible()
        self.card.locator("#name").fill("New birthday")
        self.fill_civil_date("birth", "1980-01-20")
        self.card.locator("#save").click()
        expect(self.card.locator("#list-birthday")).to_have_text("Anniversaires (2)")
        self.assertEqual(
            self.page.evaluate(
                "window.calls.filter(m=>m.type.endsWith('/save')).at(-1).entry.kind"
            ),
            "birthday",
        )
        self.card.locator("#search").fill("New birthday")
        self.card.locator("#entries button").nth(1).click()
        self.card.locator("#delete-confirm").click()
        expect(self.card.locator("#list-birthday")).to_have_text("Anniversaires (1)")
        self.card.locator("#list-memorial").click()
        expect(self.card.locator("#entries strong")).to_have_text("Example")

    def test_category_survives_language_and_configuration_changes(self):
        self.card.locator("#list-birthday").click()
        self.card.locator("#search").fill("Birthday")
        self.page.evaluate(
            "window.card.setConfig({language:'he',title:'Changed title'})"
        )
        expect(self.card.locator("#list-birthday")).to_have_attribute(
            "aria-selected", "true"
        )
        expect(self.card.locator("#entries strong")).to_have_text("Birthday Person")
        expect(self.card.locator("#search")).to_have_value("Birthday")
        self.assertEqual(self.page.evaluate("window.listeners.size"), 1)

    def test_category_tabs_support_keyboard_navigation(self):
        self.card.locator("#list-memorial").focus()
        self.page.keyboard.press("ArrowRight")
        expect(self.card.locator("#list-birthday")).to_be_focused()
        expect(self.card.locator("#entries strong")).to_have_text("Birthday Person")
        self.page.keyboard.press("Home")
        expect(self.card.locator("#list-memorial")).to_be_focused()
        expect(self.card.locator("#entries strong")).to_have_text("Example")

    def test_explicit_kind_change_opens_the_destination_category(self):
        self.open_existing()
        self.card.locator("#kind-birthday").check()
        self.fill_civil_date("birth", "1980-01-20")
        self.card.locator("#save").click()
        expect(self.card.locator("#list-birthday")).to_have_attribute(
            "aria-selected", "true"
        )
        expect(self.card.locator("#list-birthday")).to_have_text("Anniversaires (2)")
        expect(self.card.locator("#list-memorial")).to_have_text("Décès (0)")
        saved = self.page.evaluate(
            "window.calls.filter(m=>m.type.endsWith('/save')).at(-1)"
        )
        self.assertEqual(saved["entry_id"], "existing")
        self.assertEqual(saved["entry"]["kind"], "birthday")

    def test_empty_birthday_list_does_not_display_deaths(self):
        self.card.locator("#list-birthday").click()
        self.card.locator("#entries button").nth(1).click()
        self.card.locator("#delete-confirm").click()
        expect(self.card.locator("#entries")).to_have_text(
            "Aucun anniversaire enregistré."
        )
        expect(self.card.locator("#list-memorial")).to_have_text("Décès (1)")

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

    def test_old_gregorian_year_is_entered_directly(self):
        self.open_existing()
        self.assertEqual(self.card.locator("input[type=date]").count(), 0)
        self.fill_civil_date("death", "1948-01-27")
        self.card.locator("#save").click()
        saved = self.page.evaluate(
            "window.calls.filter(m=>m.type.endsWith('/save')).at(-1).entry"
        )
        self.assertEqual(saved["date"], "1948-01-27")
        self.assertTrue(saved["after_night"])

    def test_invalid_leap_day_is_blocked_then_corrected_without_blur(self):
        self.card.locator("#list-birthday").click()
        self.card.locator("#add").click()
        self.card.locator("#name").fill("Leap birthday")
        self.fill_civil_date("birth", "1900-02-29")
        self.assertFalse(self.card.locator("#form").evaluate("f=>f.checkValidity()"))
        self.assertEqual(
            self.page.evaluate(
                "window.calls.filter(m=>m.type.endsWith('/save')).length"
            ),
            0,
        )
        self.card.locator("#birth-year").fill("2000")
        self.assertTrue(self.card.locator("#form").evaluate("f=>f.checkValidity()"))
        self.page.keyboard.press("Enter")
        expect(self.card.locator("#notice")).to_have_text("Fiche enregistrée.")
        self.assertEqual(
            self.page.evaluate(
                "window.calls.filter(m=>m.type.endsWith('/save')).at(-1).entry.date"
            ),
            "2000-02-29",
        )

    def test_split_date_survives_language_change_with_translated_months(self):
        self.open_existing()
        self.fill_civil_date("death", "1948-01-27")
        expect(self.card.locator("#death-month option:checked")).to_have_text("janvier")
        self.page.evaluate("window.card.setConfig({language:'he'})")
        self.expect_civil_date("death", "1948-01-27")
        expect(self.card.locator("#death-month option:checked")).to_have_text("ינואר")


if __name__ == "__main__":
    unittest.main(verbosity=2)
