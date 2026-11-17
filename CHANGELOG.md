# Checkpoints

## 2026-11-17 — first iOS build on the new base

Same source as 2026-11-16 (patch unchanged). A full iOS build from a v196608 NUP (no base game, no DLC) finished: all 36,649 shaders, a 6.0 GB IPA with the RomFS separate, about 1 h 55 min on an M5. No pipeline archive (no A20 Pro architecture name yet). Not installed or run on a phone.

## 2026-11-16 — rebased onto upstream main

New base: upstream `main` `23790f8d` (has upstream's PRAGMATA port and its fixes), chain `658e48cd6bf7`. Added open PRs #2254/#2709 (loop guard), #2405 (indirect dispatch clamp), #2477 (sparse stand-ins), #2432 (compressed shader library), and the old patch's iOS address-space probe, reservation error and AVFAudio link. #1614/#1615 not applicable to main. `export_changes.py` now accepts local commits on top of the base. Mac host builds; the new GPU and Python tests pass. Not run: the game, the iOS build, a shader build. The old handoff moved to `docs/HANDOFF-2026-11-12-old-base.md`; the checkpoint ZIP in ARTIFACTS.md does not match this base.

## 2026-11-14 — initial private team handoff

Pinned upstream revision plus complete current tracked/untracked source delta, portable build/bootstrap/export helpers, corrected flight decoder and five tests. Sanitized investigation history and current state added. Game files, generated shaders, captures, device identifiers and signing material excluded. No new runtime/rendering fix is claimed.
