# PRAGMATA iOS investigation

Investigation notes, source deltas and diagnostic tools for running PRAGMATA (Nintendo Switch 2) natively on an iPhone, on [seedds/nxnative](https://github.com/seedds/nxnative). The playable line is [Guy with a Kid on His Back](https://github.com/cheemu21/guy-with-a-kid-on-his-back) (cheemu21 and huzaifahshahid71-ops). This repository is where problems in that line are investigated and their fixes recorded before they go back into it.

**This is not a release and contains nothing from the game.** No game packages, extracted code or assets, shader sources, IPAs, saves, raw logs or captures, device identifiers or signing material. Each developer supplies their own copy of the game. This project is unaffiliated with the game's creators and with Nintendo.

Start with [HANDOFF.md](HANDOFF.md).

## Where it stands: V35 (2026-11-30)

On an **iPhone 17 Pro** (A19 Pro, 12 GB, iOS 27.2, Strata/LiveContainer with JIT off):

- **V31, the last version tested:**
  - Handheld holds a fairly stable 30 fps in play with small dips: about 7 minutes with no crash and no pipeline hitches.
  - The 330–675 ms GPU stalls are fixed.
  - Pipelines come from a 1.65 GB A19 Pro archive and are never compiled mid-play.
  - Passes follow the game's own barriers.
  - Docked runs at about 24 fps and cutscenes at about 20.
- **V32–V35, not tested yet:**
  - Upstream's hidden-surface fix is ported, aimed at docked play and cutscenes.
  - V35 is the **shareable** build: 4.2 GB with no archive inside. The first launch builds the base pipelines on the phone, so it works on any 12 GB iPhone.
- **No `env.txt` needed since V31.**
- **Still open:** no true full screen yet, and a random GPU fault at one movie start that the game recovers from.

Each version's changes and results are in **[VERSIONS.md](VERSIONS.md)**.

| | V25 | V31 (tested) |
|---|---|---|
| Worst GPU frame in play | 330–675 ms | 99 ms |
| Handheld play | 2–5 fps | about 30, small dips |
| Pipelines ready before the first frame | 0 | 1,672 + a 1.65 GB archive |
| Pipeline waits in play | up to 5 s each | 0 ms (7-minute run) |
| Needs `env.txt` | yes | no |

## Layout

| Path | What it is |
|---|---|
| [`VERSIONS.md`](VERSIONS.md) | V26–V35, each version's changes and test results |
| [`v25/`](v25/README.md) | **Current track:** `V35.patch` over cheemu21/guy-with-a-kid-on-his-back `6e3855c`, its baked settings, the on/off test files, the base record and the queue-stall write-up |
| `UPSTREAM.json`, `patches/current.patch` | The older checkpoint: a delta over seedds/nxnative `6fd13a3`, reconstructed by `tools/bootstrap.py` |
| `tools/` | Flight-recorder decoder and tests, bootstrap and export helpers |
| `docs/` | Investigation history of the older checkpoint (newer findings take precedence) |
| `profile/` | The older checkpoint's game profile |
| `HANDOFF.md`, `CHANGELOG.md` | Current state, next steps, and the checkpoints so far |

## Build V35

Needs a Mac with Apple silicon, Xcode 27.2 with Metal toolchain 32023.922.4, Python 3.14 (first on `PATH`) and your own `.nup` of PRAGMATA holding update v196608.

```sh
git clone https://github.com/cheemu21/guy-with-a-kid-on-his-back.git
cd guy-with-a-kid-on-his-back
git checkout 6e3855c1dd3ff198f7a24cdd581641c23b3da5e7
git apply /path/to/pragmata-ios-investigation/v25/V35.patch
python3 scripts/build_ipa_from_nsp.py "/path/to/your dump.nup" --platform ios --romfs separate --env-file /path/to/pragmata-ios-investigation/v25/app-env.txt --gpu none
```

The first build compiles all 36,649 shaders, about 40 minutes on an M5 MacBook Pro; later builds take under a minute. Copy the game files to the phone once with `scripts/push_romfs.sh` (the build prints the command), then install the IPA (tested with Strata: Apps → **+** → Install IPA File). The first launch builds pipelines behind a progress screen for some minutes.

## Credits

- [seedds/nxnative](https://github.com/seedds/nxnative) and its contributors: the native runtime and Metal 4 graphics this is built on.
- [cheemu21](https://github.com/cheemu21): Guy with a Kid on His Back, V1–V25.
- [huzaifahshahid71-ops](https://github.com/huzaifahshahid71-ops): this investigation.

Upstream source and copied modifications keep the upstream MIT notice in [LICENSE](LICENSE). Having this repository does not give you the game or any right to distribute it.
