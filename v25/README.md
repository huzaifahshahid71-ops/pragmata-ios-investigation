# The V25 track: V26 to V31

This track continues cheemu21's V25 (`cheemu21/guy-with-a-kid-on-his-back` at `6e3855c`). Builds are numbered on from V25; [VERSIONS.md](../VERSIONS.md) has each version's changes and test results. The root `UPSTREAM.json` / `patches/current.patch` checkpoint (over nxnative) is unchanged.

| File | What it is |
|---|---|
| `V31.patch` | **Current:** every change from V25 to V31 |
| `app-env.txt` | Settings V31 bakes into the app (`--env-file`) |
| `queuefix.patch` | V29, kept for reference |
| `UPSTREAM.json` | The base commit, the patch's SHA-256, the shader chain |
| `QUEUE-STALL.md` | The investigation behind the queue fix |

## Build V31

```sh
git clone https://github.com/cheemu21/guy-with-a-kid-on-his-back.git work/guy-v25
cd work/guy-v25
git checkout 6e3855c1dd3ff198f7a24cdd581641c23b3da5e7
git apply ../../v25/V31.patch
python3 scripts/build_ipa_from_nsp.py "/path/to/your dump.nup" --platform ios --romfs separate --env-file ../../v25/app-env.txt
```

Check the patch first with `shasum -a 256 v25/V31.patch` against `UPSTREAM.json`. Use Python 3.14 and Xcode 27.2 with Metal 32023.922.4. Put the Python 3.14 environment first on `PATH`: `build_ipa.sh` runs the archive tool with `python3`, and the system's 3.9 cannot run it.

The first build compiles 36,649 shaders and the A19 Pro pipeline archive (about 1 hour on an M5 MacBook Pro); rebuilds take under a minute. The IPA is about 5 GB. The game files go to the phone once with `scripts/push_romfs.sh`. With V31 no `env.txt` is needed.

## What V31 changes over V25

- **`dm/gfx/nvn/nvn_mtl.m`**
  - The four culling-queue kernels launch 16 thread groups instead of 128 (`DM_LOOP_GROUPS`, `0` off). This fixes the 330–675 ms stalls.
  - The loop-cap diagnostics (`DM_LOOP_DIAG=1`, off by default).
- **`dm/host/hle_oe.c`:** the `DM_DISPLAY_ASPECT` test switch (no effect on PRAGMATA: the game never asks).
- **`dm/gfx/tools/pso_offline.py`:** a profile's `pso_archive_pairs.tsv` limits the archive to those pairs and the recorded compute pipelines.
- **`dm/games/0400C76024710000/`:** `game.tsv` gets `draw_barriers game` and `pso_mtl4 on`; `pso_manifest.tsv` holds 1,672 recorded pipelines; the new `pso_archive_pairs.tsv` has 10,931 pairs (an archive of 1.65 GB). The build uses a derived profile copied at the shader split (`<build>/profile/0400C76024710000/`): edit both, or let the split copy it again.
- **`app-env.txt`:** `DM_ALIAS_SIZE=0xC00000000` (the boot crash) and `DM_PSO_PREBUILD=0`.
