# Passing work between teammates and assistants

Use the private GitHub repository as the shared checkpoint. Give the next assistant the repository checkout and tell it to read `HANDOFF.md`, then the reconstructed checkout's `AGENTS.md`.

1. Pull the latest handoff commit before starting. Use a branch such as `investigation/renderer-residency` for one person's session. Avoid simultaneous changes to the same patch.
2. Run `python3 tools/bootstrap.py` into a fresh ignored checkout. Preserve an older dirty checkout until its work is exported. Work inside `work/nxnative`; keep game inputs and captures in ignored `inputs/` and `local/` or an external work drive.
3. Before stopping, run relevant tests and `git diff --check` in the reconstructed checkout. Record what actually passed and what was not tested.
4. Run `python3 tools/export_changes.py`. Inspect `patches/current.patch` for accidental files or sensitive content. Do not commit generated game code/assets, shaders, IPAs, signing files or raw user/device telemetry.
5. Rewrite `HANDOFF.md` around the new state: base/chain, exact changes, test results, failures, current environment, rollback and the next concrete step. Add an entry to `CHANGELOG.md`.
6. Commit these handoff-repository files and push the branch. Give the other person the branch name and commit SHA. They pull that exact commit and reconstruct a fresh source checkout. Merge reviewed branches deliberately rather than overwriting each other's checkpoints.

If the teammate makes actual commits in `work/nxnative`, the export helper refuses a changed HEAD. Either export the complete delta against the pinned original base deliberately, or update `UPSTREAM.json` and the patch together after reviewing the new base; do not silently omit committed changes.

Private access is not automatic: the repository owner must invite the teammate under GitHub Settings → Collaborators. No collaborator invitation is sent by this initial publication.
