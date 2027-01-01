# custom_components/hmemorial/config_flow.py

"""Flux de configuration pour hmemorial."""

from __future__ import annotations

import logging
import zoneinfo
from datetime import date
from typing import Any, get_args

import voluptuous as vol
from hdate.translator import Language
from homeassistant import config_entries
from homeassistant.const import (
    CONF_ELEVATION,
    CONF_LANGUAGE,
    CONF_LATITUDE,
    CONF_LOCATION,
    CONF_LONGITUDE,
    CONF_TIME_ZONE,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    LanguageSelector,
    LanguageSelectorConfig,
    LocationSelector,
    SelectSelector,
    SelectSelectorConfig,
    TextSelector,
)

from .const import (
    CONF_CANDLE_LIGHT_MINUTES,
    CONF_DIASPORA,
    CONF_ENABLE_BIRTHDAY,
    CONF_ENABLE_MEMORIAL,
    CONF_ENABLE_PRAYERS,
    CONF_ENABLE_TEKUFOT,
    CONF_HAVDALAH_OFFSET_MINUTES,
    CONF_TRADITION,
    DEFAULT_CANDLE_LIGHT,
    DEFAULT_DIASPORA,
    DEFAULT_ENABLE_BIRTHDAY,
    DEFAULT_ENABLE_MEMORIAL,
    DEFAULT_ENABLE_PRAYERS,
    DEFAULT_ENABLE_TEKUFOT,
    DEFAULT_HAVDALAH_OFFSET_MINUTES,
    DEFAULT_LANGUAGE,
    DEFAULT_NAME,
    DEFAULT_TRADITION,
    DOMAIN,
)
from .storage import (
    EntryConflictError,
    EntryValidationError,
    async_get_event_store,
    validate_entry,
)

_LOGGER = logging.getLogger(__name__)

NUSACHIM = ["ashkenazi", "sephardi"]
# LANGUAGES = ["he", "fr", "en"]


def _tradition_selector() -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                {"value": value, "label": value.capitalize()} for value in NUSACHIM
            ]
        )
    )


def _apply_location_to_input(user_input: dict[str, Any]) -> dict[str, Any]:
    location = user_input.pop(CONF_LOCATION, None)
    if isinstance(location, dict):
        lat = location.get("latitude")
        lon = location.get("longitude")
        if lat is not None:
            user_input[CONF_LATITUDE] = float(lat)
        if lon is not None:
            user_input[CONF_LONGITUDE] = float(lon)
    return user_input


def _get_options_schema(
    hass: HomeAssistant, entry: config_entries.ConfigEntry
) -> vol.Schema:
    """Créer le schéma des options."""
    merged = {**entry.data, **entry.options}
    default_lat = merged.get(CONF_LATITUDE, hass.config.latitude)
    default_lon = merged.get(CONF_LONGITUDE, hass.config.longitude)
    default_elev = merged.get(CONF_ELEVATION, hass.config.elevation)
    default_tz = merged.get(CONF_TIME_ZONE, hass.config.time_zone)
    location_default = {"latitude": default_lat, "longitude": default_lon}
    return vol.Schema(
        {
            vol.Optional(
                CONF_TRADITION, default=merged.get(CONF_TRADITION, DEFAULT_TRADITION)
            ): _tradition_selector(),
            vol.Optional(
                CONF_LANGUAGE, default=merged.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
            ): LanguageSelector(
                LanguageSelectorConfig(languages=list(get_args(Language)))
            ),
            vol.Optional(
                CONF_DIASPORA, default=merged.get(CONF_DIASPORA, DEFAULT_DIASPORA)
            ): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_MEMORIAL,
                default=merged.get(CONF_ENABLE_MEMORIAL, DEFAULT_ENABLE_MEMORIAL),
            ): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_BIRTHDAY,
                default=merged.get(CONF_ENABLE_BIRTHDAY, DEFAULT_ENABLE_BIRTHDAY),
            ): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_PRAYERS,
                default=merged.get(CONF_ENABLE_PRAYERS, DEFAULT_ENABLE_PRAYERS),
            ): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_TEKUFOT,
                default=merged.get(CONF_ENABLE_TEKUFOT, DEFAULT_ENABLE_TEKUFOT),
            ): BooleanSelector(),
            vol.Optional(CONF_LOCATION, default=location_default): LocationSelector(),
            vol.Optional(CONF_ELEVATION, default=default_elev): vol.Coerce(int),
            vol.Optional(CONF_TIME_ZONE, default=default_tz): vol.In(
                sorted(zoneinfo.available_timezones())
            ),
            vol.Optional(
                CONF_CANDLE_LIGHT_MINUTES,
                default=merged.get(CONF_CANDLE_LIGHT_MINUTES, DEFAULT_CANDLE_LIGHT),
            ): int,
            vol.Optional(
                CONF_HAVDALAH_OFFSET_MINUTES,
                default=merged.get(
                    CONF_HAVDALAH_OFFSET_MINUTES, DEFAULT_HAVDALAH_OFFSET_MINUTES
                ),
            ): int,
        }
    )


def _get_data_schema(hass: HomeAssistant, events_enabled: bool = True) -> vol.Schema:
    """Créer le schéma Voluptuous pour la configuration initiale."""
    # Valeurs par défaut récupérées de la config HA
    default_lat = hass.config.latitude
    default_lon = hass.config.longitude
    default_elev = hass.config.elevation
    default_tz = hass.config.time_zone
    location_default = {"latitude": default_lat, "longitude": default_lon}

    # On peut regrouper 'latitude' et 'longitude' dans un dict "location",
    # ou bien les exposer séparément.
    # Ici, on les expose séparément pour la lisibilité.
    return vol.Schema(
        {
            vol.Required(
                CONF_TRADITION, default=DEFAULT_TRADITION
            ): _tradition_selector(),
            vol.Required(CONF_LANGUAGE, default=DEFAULT_LANGUAGE): LanguageSelector(
                LanguageSelectorConfig(languages=list(get_args(Language)))
            ),
            vol.Required(CONF_DIASPORA, default=DEFAULT_DIASPORA): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_MEMORIAL, default=DEFAULT_ENABLE_MEMORIAL and events_enabled
            ): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_BIRTHDAY, default=DEFAULT_ENABLE_BIRTHDAY and events_enabled
            ): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_PRAYERS, default=DEFAULT_ENABLE_PRAYERS
            ): BooleanSelector(),
            vol.Optional(
                CONF_ENABLE_TEKUFOT, default=DEFAULT_ENABLE_TEKUFOT
            ): BooleanSelector(),
            vol.Optional(CONF_LOCATION, default=location_default): LocationSelector(),
            vol.Optional(CONF_ELEVATION, default=default_elev): vol.Coerce(int),
            vol.Optional(CONF_TIME_ZONE, default=default_tz): vol.In(
                sorted(zoneinfo.available_timezones())
            ),
        }
    )


class HmemorialConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Gérer le flux de configuration pour Hmemorial."""

    VERSION = 4  # Independent event, prayer and Tekufot controls.

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> HmemorialOptionsFlowHandler:
        """Renvoyer la classe de gestion des options."""
        return HmemorialOptionsFlowHandler()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.FlowResult:
        """
        Étape principale de configuration, appelée quand l'utilisateur
        ajoute l'intégration via l'UI.
        """
        errors = {}

        if user_input is not None:
            user_input = _apply_location_to_input(user_input)
            return self.async_create_entry(
                title=DEFAULT_NAME,
                data=user_input,
            )

        return self.async_show_form(
            step_id="user",
            data_schema=_get_data_schema(self.hass, not self._async_current_entries()),
            errors=errors,
        )


class HmemorialOptionsFlowHandler(config_entries.OptionsFlow):
    """Gérer les options pour une instance existante de Hmemorial."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.FlowResult:
        """Keep general settings and event management accessible together."""
        return self.async_show_menu(
            step_id="init",
            menu_options=["settings", "memorials", "birthdays"],
        )

    async def async_step_memorials(self, user_input=None):
        self._entry_kind = "memorial"
        return self.async_show_menu(
            step_id="memorials",
            menu_options=["add_entry", "edit_entry", "delete_entry"],
        )

    async def async_step_birthdays(self, user_input=None):
        self._entry_kind = "birthday"
        return self.async_show_menu(
            step_id="birthdays",
            menu_options=["add_entry", "edit_entry", "delete_entry"],
        )

    async def async_step_settings(self, user_input=None):
        """Edit integration settings without mixing in the personal records."""
        if user_input is not None:
            # On enregistre les options
            user_input = _apply_location_to_input(user_input)
            return self.async_create_entry(
                data={**self.config_entry.options, **user_input}
            )

        return self.async_show_form(
            step_id="settings",
            data_schema=_get_options_schema(self.hass, self.config_entry),
        )

    async def async_step_add_entry(self, user_input=None):
        kind = getattr(self, "_entry_kind", None)
        if user_input is not None or kind == "birthday":
            user_input = user_input or {}
            self._entry_kind = kind or user_input.get("kind", "memorial")
            self._record_id = None
            self._revision = None
            self._draft = {
                "kind": self._entry_kind,
                "calendar": "gregorian"
                if self._entry_kind == "birthday"
                else user_input.get("calendar", "gregorian"),
            }
            return await self.async_step_entry()
        return self.async_show_form(
            step_id="add_entry",
            data_schema=vol.Schema(
                {
                    vol.Required("calendar", default="gregorian"): SelectSelector(
                        SelectSelectorConfig(
                            options=["gregorian", "hebrew"],
                            translation_key="event_calendar",
                        )
                    ),
                }
            ),
        )

    async def _select_entry(self, step_id, user_input):
        store = await async_get_event_store(self.hass)
        kind = getattr(self, "_entry_kind", "memorial")
        records = [
            record for record in store.snapshot()["records"] if record["kind"] == kind
        ]
        if not records:
            return self.async_abort(reason="no_entries")
        if user_input is not None:
            record = next(
                (r for r in records if r["id"] == user_input["entry_id"]), None
            )
            if record is None:
                return self.async_abort(reason="entry_not_found")
            self._record_id = record["id"]
            self._revision = record["revision"]
            self._draft = record
            return await (
                self.async_step_delete_confirm()
                if step_id == "delete_entry"
                else self.async_step_entry()
            )
        options = [
            {
                "value": r["id"],
                "label": f"{r['name']} — {r.get('date') or str(r['hebrew_day']) + '/' + str(r['hebrew_month']) + '/' + str(r.get('hebrew_year') or '?')}",
            }
            for r in records
        ]
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema(
                {
                    vol.Required("entry_id"): SelectSelector(
                        SelectSelectorConfig(options=options)
                    )
                }
            ),
        )

    async def async_step_edit_entry(self, user_input=None):
        return await self._select_entry("edit_entry", user_input)

    async def async_step_delete_entry(self, user_input=None):
        return await self._select_entry("delete_entry", user_input)

    async def async_step_entry(self, user_input=None):
        errors = {}
        if user_input is not None:
            draft = {**self._draft, **user_input}
            civil = draft["kind"] == "birthday" or draft.get("calendar") == "gregorian"
            if civil and any(
                key in user_input
                for key in ("gregorian_day", "gregorian_month", "gregorian_year")
            ):
                draft.pop("date", None)
                try:
                    draft["date"] = date(
                        int(user_input["gregorian_year"]),
                        int(user_input["gregorian_month"]),
                        int(user_input["gregorian_day"]),
                    ).isoformat()
                except (KeyError, ValueError, TypeError):
                    errors["base"] = "invalid_date"
            # Leaving the optional year blank must clear a previously known year.
            if draft["kind"] == "memorial" and draft.get("calendar") == "hebrew":
                draft["hebrew_year"] = user_input.get("hebrew_year")
                draft["hebrew_month"] = int(user_input["hebrew_month"])
            if not errors:
                try:
                    self._validated = validate_entry(draft)
                except EntryValidationError as err:
                    errors["base" if err.field == "date" else err.field] = err.code
                else:
                    self._draft = draft
                    return await self.async_step_entry_confirm()
            self._draft = draft
        draft = self._draft
        schema = {vol.Required("name", default=draft.get("name", "")): TextSelector()}
        if draft["kind"] == "birthday" or draft.get("calendar") == "gregorian":
            parts = {}
            if draft.get("date"):
                try:
                    existing = date.fromisoformat(draft["date"])
                    parts = {
                        "gregorian_day": existing.day,
                        "gregorian_month": existing.month,
                        "gregorian_year": existing.year,
                    }
                except ValueError:
                    pass
            for key, maximum in (
                ("gregorian_day", 31),
                ("gregorian_month", 12),
                ("gregorian_year", 9999),
            ):
                value = draft.get(key, parts.get(key))
                marker = (
                    vol.Required(
                        key, default=str(value) if key == "gregorian_month" else value
                    )
                    if value is not None
                    else vol.Required(key)
                )
                schema[marker] = (
                    SelectSelector(
                        SelectSelectorConfig(
                            options=[str(month) for month in range(1, 13)],
                            translation_key="gregorian_month",
                        )
                    )
                    if key == "gregorian_month"
                    else vol.All(vol.Coerce(int), vol.Range(min=1, max=maximum))
                )
            if draft["kind"] == "memorial":
                schema[
                    vol.Required("after_night", default=draft.get("after_night", False))
                ] = BooleanSelector()
        else:
            schema[vol.Required("hebrew_day", default=draft.get("hebrew_day", 1))] = (
                vol.All(vol.Coerce(int), vol.Range(min=1, max=30))
            )
            schema[
                vol.Required("hebrew_month", default=str(draft.get("hebrew_month", 1)))
            ] = SelectSelector(
                SelectSelectorConfig(
                    options=[str(m) for m in range(1, 15)],
                    translation_key="hebrew_month",
                )
            )
            year_marker = (
                vol.Optional(
                    "hebrew_year", description={"suggested_value": draft["hebrew_year"]}
                )
                if draft.get("hebrew_year")
                else vol.Optional("hebrew_year")
            )
            schema[year_marker] = vol.All(vol.Coerce(int), vol.Range(min=1, max=9999))
        return self.async_show_form(
            step_id="entry", data_schema=vol.Schema(schema), errors=errors
        )

    async def async_step_entry_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                store = await async_get_event_store(self.hass)
                await store.async_save(self._validated, self._record_id, self._revision)
            except EntryConflictError:
                return self.async_abort(reason="entry_conflict")
            except KeyError:
                return self.async_abort(reason="entry_not_found")
            except OSError:
                errors["base"] = "save_failed"
            else:
                return self.async_abort(reason="entry_saved")
        record = self._validated
        display_date = (
            record["date"]
            if record["kind"] == "birthday"
            else f"{record['hebrew_day']}/{record['hebrew_month']}/{record['hebrew_year'] or '?'}"
        )
        return self.async_show_form(
            step_id="entry_confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"name": record["name"], "date": display_date},
            errors=errors,
        )

    async def async_step_delete_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                store = await async_get_event_store(self.hass)
                await store.async_delete(self._record_id, self._revision)
            except EntryConflictError:
                return self.async_abort(reason="entry_conflict")
            except KeyError:
                return self.async_abort(reason="entry_not_found")
            except OSError:
                errors["base"] = "save_failed"
            else:
                return self.async_abort(reason="entry_deleted")
        return self.async_show_form(
            step_id="delete_confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"name": self._draft["name"]},
            errors=errors,
        )
