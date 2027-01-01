# 1.3.0

## Changes

- Separate deaths and birthdays in the Configure menu and management card, with
  category counters, independent searches, and keyboard-accessible tabs.
- Enter Gregorian dates with separate day, month, and year fields, including
  historical years and translated month names. Reject invalid calendar dates.
- Control memorials, birthdays, prayers, and Tekufot independently in integration
  settings. Add four annual Tekufa sensors with localized names and approximate
  dates calculated by `hdate`.
- Define the current Yahrzeit week from Friday candle lighting to the following
  Friday candle lighting, using each instance's location, time zone, and offset.
  Expose `week_start` and `week_end` on the weekly memorial sensor.
- Expand regression coverage for feature combinations, configuration migration,
  calendar boundaries, date input, and category management.

## Upgrading

Existing configurations are migrated automatically to schema version 4, preserving
enabled memorial and birthday sensors, prayer settings, and Tekufot attributes.
The former prayer-only setting is replaced by independent feature switches.
Tekufot is disabled by default for new configurations and remains enabled when
migrating existing configurations. Tekufa values are approximate clock readings
from `hdate`, without an asserted time zone.

Back up the Home Assistant configuration, including `.storage/hmemorial.entries`,
before upgrading. Reload the dashboard resource to load the updated card.

## Validation

- 96 Python tests and 17 browser regression tests passed.
- Home Assistant hassfest validation passed.

# 1.2.1

## Changes

- Update the integration version to 1.2.1. No functional changes from 1.2.0.

# 1.2.0

## Changes

- Add native management of memorials and birthdays from the integration's
  Configure menu: add, edit, and confirm deletion.
- Add the `custom:hmemorial-manager-card` dashboard card with search, complete
  entry lists, and date conversion previews, in English, French, and Hebrew.
- Accept Gregorian dates of death with an **After nightfall** checkbox, or direct
  Hebrew dates. Retain the source civil date and derive the correct Hebrew date
  using `hdate`; anniversaries continue to use the Hebrew calendar.
- Import existing text files once into Home Assistant's versioned storage,
  without modifying originals. Report rejected line numbers for manual review.
- Update all configured instances immediately after a saved edit. Protect
  concurrent edits with record revisions and require administrator access.
- Skip and report undecodable UTF-8 records without blocking the integration.
- Keep converted fields consistent when switching calendars, including delayed
  responses; preserve drafts when changing the card language or title.
- Accept direct Hebrew input for the day that has already begun after nightfall,
  consistently with the Gregorian after-nightfall option.

## Upgrading

Back up the existing `userfiles/` directory before upgrading. Data is imported
on the first start. After that, manage entries through Home Assistant instead
of editing the text files. Include `.storage/hmemorial.entries` in configuration
backups. Reload the dashboard resource if the new card is not yet listed.

# 1.1.5

## Before updating

Back up `custom_components/hmemorial/data_memorial.txt` and
`custom_components/hmemorial/data_birthday.txt` outside the integration folder
before installing this update. The updater replaces that folder before migration
can run. After installing, restore the backups into
`custom_components/hmemorial/userfiles/` before restarting Home Assistant.
Do not rely on the automatic migration to recover files replaced by the updater.

## Changes

- Require `hdate[astral]>=1.2.2`, allowing Home Assistant to select a compatible
  version of its shared dependency.
- Prepare installation through the built-in Home Assistant Marketplace.
- Store memorial and birthday files in `userfiles/`, preserved across subsequent
  Marketplace and HACS updates. Copy surviving legacy files only when the
  destination is missing.
- Await HTTP static path registration and declare the frontend and HTTP
  dependencies. The dashboard resource URL is `/hmemorial/hmemorial-card.js`.
- Update the options flow for recent Home Assistant versions.
- Require Home Assistant 2024.12 or later.
