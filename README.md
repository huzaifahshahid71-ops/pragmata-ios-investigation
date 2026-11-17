# PRAGMATA iOS investigation — private team handoff

This repository transfers the **unfinished PRAGMATA iOS investigation**, not a playable release. Start with [HANDOFF.md](HANDOFF.md).

It contains an exact source delta over a pinned revision of [seedds/nxnative](https://github.com/seedds/nxnative), portable diagnostic helpers, a profile and investigation notes. It excludes game packages, extracted code/assets, generated shaders, IPAs, saves, raw GPU captures and signing material. Each developer supplies their own authorized game inputs.

## Start on another Mac

```sh
git clone https://github.com/huzaifahshahid71-ops/pragmata-ios-investigation.git
cd pragmata-ios-investigation
python3 tools/bootstrap.py
python3 tools/test_flight_marks.py
```

The bootstrap reconstructs `work/nxnative` at the commit recorded in `UPSTREAM.json`, then applies `patches/current.patch`. It refuses an existing destination. Read that checkout's `AGENTS.md` and `docs/development.md` before changing it. `work/` is ignored.

Install the dependencies required by the pinned upstream checkout. The original machine used Apple Silicon, Xcode 27.2.1/iPhoneOS 27.2 SDK, Python 3.12, .NET, xcodegen and Metal toolchain `com.apple.dt.toolchain.Metal.32023.922.4`. Tool fingerprints are checked in `dmsh_chain.lock`; a different toolchain can require a deliberate matching shader rebuild. No dependency environments or compiled tool binaries are copied here.

See [BUILD.md](BUILD.md) for local-input requirements and [TEAM-WORKFLOW.md](TEAM-WORKFLOW.md) for passing work back and forth.

Current state (2026-11-16): the source is now upstream `main` plus open PRAGMATA fixes; see HANDOFF.md. It has not run on a phone yet. On the old base, the title and some of the opening rendered on an iPhone 16 Pro (JIT disabled), but artwork was missing and repeated GPU hangs made it unplayable. Performance/readiness claims must remain limited to the tested paths.

Upstream source and copied modifications retain the upstream MIT notice in [LICENSE](LICENSE). This project is unaffiliated with the game's creators. Possession of this repository does not supply the game or grant rights to distribute it.
