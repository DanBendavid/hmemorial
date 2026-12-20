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
