# Handoff repository instructions

Read HANDOFF.md first. The source investigation is unfinished; do not describe this as playable or fixed.

- Treat patches/current.patch and UPSTREAM.json as one reproducible source checkpoint.
- Reconstruct work/nxnative with tools/bootstrap.py; read its AGENTS.md too.
- Keep game files, extracted binaries/assets, generated shaders, IPAs, saves, raw captures and signing material out of Git, even though this repo is private.
- Preserve dirty work; do not reset, clean or reapply patches on an existing source checkout.
- Export changes and update HANDOFF.md/CHANGELOG.md before handing off; include tested and untested paths.
- No unsafe phone-wide-freeze retry or blind GMEM_RES=1 test. Prior experiments and their limits are in HANDOFF.md.
- Source-only work can continue offline; request only narrowly justified phone tests.
