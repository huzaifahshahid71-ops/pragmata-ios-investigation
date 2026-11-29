# PRAGMATA iOS investigation

Investigation notes, source deltas and diagnostic tools for running PRAGMATA (Nintendo Switch 2) natively on an iPhone, on [seedds/nxnative](https://github.com/seedds/nxnative). The playable line is [Guy with a Kid on His Back](https://github.com/cheemu21/guy-with-a-kid-on-his-back) (cheemu21 and huzaifahshahid71-ops). This repository is where problems in that line are investigated and their fixes recorded before they go back into it.

**This is not a release and contains nothing from the game.** No game packages, extracted code or assets, shader sources, IPAs, saves, raw logs or captures, device identifiers or signing material. Each developer supplies their own copy of the game. This project is unaffiliated with the game's creators and with Nintendo.

Start with [HANDOFF.md](HANDOFF.md).

## Where it stands (2026-11-29)

On an **iPhone 17 Pro** (A19 Pro, 12 GB, iOS 27.2, Strata/LiveContainer with JIT off), V25 with this repository's `v25/` patch:

- Boots, plays the title, the opening and at least 12 minutes of play in handheld mode at 30 fps with frame generation.
- **Fixed:** the 330–675 ms GPU stalls in play (2–3 fps looking forward). PRAGMATA's culling-queue kernels wait for work from each other, and with 128 threadgroups the waiting groups kept the others from running. 16 groups end it: the worst GPU frame went to 99 ms. See [v25/QUEUE-STALL.md](v25/QUEUE-STALL.md).
- **Shipped:** 1,672 recorded pipelines, built before the first frame instead of at first use.
- **Still rough:** first-use pipeline hitches in new areas (0.4–5 s), GPU time of 27–43 ms against a 33 ms budget, and a GPU address fault around a movie. Not playable start to finish, not tested in docked mode with the fix, not tested on other devices.

| | Before | With `v25/` |
|---|---|---|
| Worst GPU frame in play | 330–675 ms | 99 ms |
| Looking forward in play | 2–3 fps | about 30, with dips |
| Pipelines ready before the first frame | 0 | 1,672 (0.12–1 s) |

## Layout

| Path | What it is |
|---|---|
| [`v25/`](v25/README.md) | **Current track.** `queuefix.patch` over cheemu21/guy-with-a-kid-on-his-back `6e3855c`, its base record (`UPSTREAM.json`) and the investigation write-up |
| `UPSTREAM.json`, `patches/current.patch` | The older checkpoint: a delta over seedds/nxnative `6fd13a3`, reconstructed by `tools/bootstrap.py` |
| `tools/` | Flight-recorder decoder and tests, bootstrap and export helpers |
| `docs/` | Investigation history of the older checkpoint (newer findings take precedence) |
| `profile/` | The older checkpoint's game profile |
| `HANDOFF.md`, `CHANGELOG.md` | Current state, next steps, and the checkpoints so far |

## Build the current track

Needs a Mac with Apple silicon, Xcode 27.2 with Metal toolchain 32023.922.4, Python 3.14 and your own `.nup` of PRAGMATA holding update v196608.

```sh
git clone https://github.com/cheemu21/guy-with-a-kid-on-his-back.git
cd guy-with-a-kid-on-his-back
git checkout 6e3855c1dd3ff198f7a24cdd581641c23b3da5e7
git apply /path/to/pragmata-ios-investigation/v25/queuefix.patch
python3 scripts/build_ipa_from_nsp.py "/path/to/your dump.nup" --platform ios --romfs separate
```

The first build compiles all 36,649 shaders: about 50 minutes on an M5 MacBook Pro. Later builds take under a minute. Then copy the game files to the phone once with `scripts/push_romfs.sh` (the build prints the command), install the IPA (tested with Strata: Apps → **+** → Install IPA File) and put this line in the game's `Documents/env.txt`:

```
DM_ALIAS_SIZE=0xC00000000
```

Without it the game crashes about a second after starting (`SIGSEGV` at `0x10`, `main+0x788f0`): it reserves 32 GB of address space at boot.

## Credits

- [seedds/nxnative](https://github.com/seedds/nxnative) and its contributors: the native runtime and Metal 4 graphics this is built on.
- [cheemu21](https://github.com/cheemu21): Guy with a Kid on His Back, V1–V25.
- [huzaifahshahid71-ops](https://github.com/huzaifahshahid71-ops): this investigation.

Upstream source and copied modifications keep the upstream MIT notice in [LICENSE](LICENSE). Having this repository does not give you the game or any right to distribute it.
