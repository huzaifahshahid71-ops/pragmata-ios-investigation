# The V25 track: V26 to V37

This track continues cheemu21's V25 (`cheemu21/guy-with-a-kid-on-his-back` at `6e3855c`). Builds are numbered on from V25; [VERSIONS.md](../VERSIONS.md) has each version's changes and test results. The root `UPSTREAM.json` / `patches/current.patch` checkpoint (over nxnative) is unchanged.

| File | What it is |
|---|---|
| `V37.patch` | **Current candidate:** every change from V25 to V37 |
| `app-env.txt` | Settings V35 bakes into the app (`--env-file`): the address-space setting |
| `env-hsr-on.txt`, `env-hsr-off.txt` | Test files for the phone's `Documents/env.txt`: V32's hidden-surface change on or off, with timing logs |
| `V31.patch` | V31 (the last version tested on the phone), kept for reference |
| `queuefix.patch` | V29, kept for reference |
| `UPSTREAM.json` | The base commit, the patch's SHA-256, the shader chain |
| `QUEUE-STALL.md` | The investigation behind the queue fix |

## Build V37 (shareable: no archive in the IPA)

```sh
git clone https://github.com/cheemu21/guy-with-a-kid-on-his-back.git work/guy-v25
cd work/guy-v25
git checkout 6e3855c1dd3ff198f7a24cdd581641c23b3da5e7
git apply ../../v25/V37.patch
python3 scripts/build_ipa_from_nsp.py "/path/to/your dump.nup" --platform ios --romfs separate --env-file ../../v25/app-env.txt --gpu none
```

Check the patch with `shasum -a 256 v25/V37.patch` against `UPSTREAM.json`. Use Python 3.14 (first on `PATH`: `build_ipa.sh` runs the archive tool with `python3`) and Xcode 27.2 with Metal 32023.922.4.

- **Build time:** the first build compiles 36,649 shaders, about 40 minutes on an M5 MacBook Pro.
- **Without `--gpu none`:** the IPA instead carries a 3.1 GB A19 Pro archive (as V32).
- **On the phone:** the game files go there once with `scripts/push_romfs.sh`. No `env.txt` is needed. The first launch builds the pipeline bases behind its progress screen.

## What V35 changes over V25

- **`dm/gfx/nvn/nvn_mtl.m`**
  - The four culling-queue kernels launch 16 thread groups instead of 128 (`DM_LOOP_GROUPS`, `0` off). This fixes the 330–675 ms stalls.
  - The loop-cap diagnostics (`DM_LOOP_DIAG=1`, off by default).
- **`dm/host/hle_oe.c`:** the `DM_DISPLAY_ASPECT` test switch (no effect on PRAGMATA: the game never asks).
- **`dm/gfx/tools/pso_offline.py`:** a profile's `pso_archive_pairs.tsv` limits the archive to those pairs and the recorded compute pipelines.
- **`dm/games/0400C76024710000/`:** `game.tsv` gets `draw_barriers game` and `pso_mtl4 on`; `pso_manifest.tsv` holds 1,672 recorded pipelines; the new `pso_archive_pairs.tsv` has 10,931 pairs (an archive of 1.65 GB). The build uses a derived profile copied at the shader split (`<build>/profile/0400C76024710000/`): edit both, or let the split copy it again.
- **V32–V35:**
  - **Pool read marks compiled out on steady frames** (nxnative `c0fdbda57d`, adapted). The pieces: `dmsh_reflect.py` POOL_MARK; `dmsh_abi.h` `DMSH_POOL_MARK_FC`; `nvn_pso_skey.h` `pool_mark_off`; in `nvn_mtl.m`, the `FnOff` bitmask, `pso_key_off`, `pool_mark_off()` and the prepare-step twins; and `pso_offline.py`, whose archive holds both variants. This is a new shader chain, `d276e3d59713`.
  - **The phone's prebuild** reads `pso_archive_pairs.tsv` (bundled by `build_ipa.sh`) and builds both variants.
- **`app-env.txt`:** `DM_ALIAS_SIZE=0xC00000000` (the boot crash). The prebuild is on.

## V36 validation and limits

See `../VERSIONS.md` for the phone baseline and test results. V36 corrects device prebuild stamps; it does not yet fix or establish the cause of the GPU address fault. Preserve archive caches. Raw device logs and game-derived binaries are kept out of this source repository.

V37 adapts background pipeline/library-loading work from Bad-Man-Will-Cry-5 (fde6b158, MIT) and adds bounded compute isolation. See VERSIONS.md for tests and the unresolved GPU fault; use env-v37-diagnostic.txt only for attribution, not performance measurements.
