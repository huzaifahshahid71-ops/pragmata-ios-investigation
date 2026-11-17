# Private prepared-input companion

Download the [2026-11-12 checkpoint assets](https://github.com/huzaifahshahid71-ops/pragmata-ios-investigation/releases/tag/checkpoint-2026-11-12) after accepting repository access.

> **Does not match the 2026-11-16 base.** This ZIP was made for the old base (chain `02c66797f210`). Rebuild modules and shaders from your own dump for the current source.

`PRAGMATA-Checkpoint-2026-11-12.zip` contains the prepared patched main/sdk modules, matching partial iOS shader library (chain `02c66797f210`), generated profile/shader tables, and sanitized latest GPU diagnostics. This is an unfinished investigation, not a playable release. The ZIP is 235,651,361 bytes.

SHA-256: `762630b8fca115034cbec7122bf7c5fe9fc7fdf08af9997ae455cfa9f3566e44`

Extract it and read its README.md. Verify its internal SHA256SUMS.txt; the companion `.zip.sha256` verifies the download. Supply your own matching v196608 NUP/RomFS and compatible build tools. Local extraction of game control/font inputs may still be needed by upstream build steps. This bundle avoids repeating the prepared-module and shader-library generation for the current diagnostic.

Targeted scans found no account credentials, private keys, signing identity, personal team/device ID, GitHub/AWS tokens or Apple ID in the selected output. Readable paths and sandbox IDs were sanitized. Generic boolean diagnostic entitlements are included; there is no certificate, provisioning profile or signing credential. The binary GPU snapshots are rendering buffers, not a phone filesystem dump. A targeted scan is not a universal guarantee against every possible secret format.

The bundle includes game-derived code/shader content. Keep it private and separate from source-only/public distributions. Do not commit these assets into Git. The source patch and latest handoff remain the starting point for team changes; use TEAM-WORKFLOW.md for returning work.
