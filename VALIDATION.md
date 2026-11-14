# Handoff validation — 2026-11-14

- Reconstructed upstream commit `6fd13a373bfc4682a557e2d8b0506c83c628105f` into a fresh local checkout using `tools/bootstrap.py --source <existing-upstream-checkout>`.
- Patch apply check and `git diff --check` passed.
- All 25 modified/new source files match the original development checkout byte-for-byte after applying the patch.
- Recorder mark tests passed 5/5.
- Publication allowlist excludes ignored work/inputs/local/artifacts, binaries, raw captures and signing material. Historical notes were sanitized for local user paths, known device/team IDs and sandbox UUIDs.
- A complete fresh game build on another Mac was not tested. It requires developer-supplied game inputs, compatible tools and regeneration of extracted modules, shader maps and shader libraries. This repo does not reproduce the old partial shader cache by itself.
