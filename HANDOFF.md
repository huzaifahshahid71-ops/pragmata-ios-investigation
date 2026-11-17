# Start here — checkpoint 2026-11-16 (new base: upstream main)

The goal is PRAGMATA playable **natively on an iPhone 18 Pro**: a stable 30 fps handheld, no graphical glitches or frame drops, low RAM use. None of that is reached or measured yet. This checkpoint is source-only: nothing has been run on a phone or with game files since the base changed.

## What changed on 2026-11-16

The old base (`6fd13a37`, uncraftablexd's pre-merge PRAGMATA r9 branch) was 454 commits behind upstream `main` and had diverged from it. Upstream merged its own PRAGMATA port on 2026-11-11 (`ccd834e0`), which plays on the Mac from the title into the station's first rooms with **all 36,779 shaders built**, including the 64-bit image atomics parked in `docs/A64-PLAN.md`. Upstream fixes did not apply to the old base: 7 of 9 conflicted in `nvn_mtl.m`, a full merge conflicted in 75 files.

So the source is now **upstream `main` `23790f8d` + `patches/current.patch`** (`UPSTREAM.json`, chain `658e48cd6bf7`). The patch is a series of commits; reconstruct it with `tools/bootstrap.py`, then see the commit list with `git log` only if you rebuild the branch yourself (the bootstrap leaves the delta uncommitted).

### In the patch

| Change | Source | Why for this port |
|---|---|---|
| Loop guard: every shader loop ends after 2^18 iterations; the first capped thread raises an abort word so the submission's other capped loops leave | open PR #2254 + #2709 (issue #2664) | Names kernel `12a52b683eec95c1`, the persistent queue kernel the old phone captures kept landing on. It can spin for ever when its counters disagree; the hypothesis to test first for the iPhone GPU hangs |
| GPU-written indirect dispatches above 2^22 threadgroups dispatch nothing | open PR #2405 | Garbage group counts never finish; old captures showed invalid indirect dispatch evidence |
| Sparse-pool textures get stand-ins read through the page table | open PR #2477 | Dark frame at the tower → tablet cut |
| Shader library image stored compressed (opt-in, `shader_lib.py compress`) | open PR #2432 | 20.7 GB → 7.5 GB on disk; matters on a phone |
| `DM_VA_PROBE=1` (iOS): logs the process's virtual-addressing / memory entitlements and which reservations from 4 to 74 GiB succeed; the reservation failure names its size and errno; AVFAudio linked | old handoff patch | The game asks for ~38.4 GB of address space in its first 15 s (one 32 GB request); upstream's iPhone layout is 4.38 GB |
| `DMSH_CHAIN` regenerated | — | The loop guard changes the translation chain |

Conflict resolutions were by hand in three places: the chain header (regenerated), `nvn_mtl.m` (PR #2405's clamp kept beside main's barrier-aware `dispatch_enc_cs`), test Makefile rules and one README line (both sides kept).

### Not taken, and why

- **PR #1614 / #1615** (residency for an 8 GB Mac): written against the old branch's large-pool code (`pool_run`, `BIG_UNKNOWN`, `t_sparse_safe.m`) and an unmerged GPU memory guard (#1391/#1392). Main has neither. Needs a rewrite against main's residency code, and it is the closest existing work to the RAM goal.
- **The rest of the old patch** (+405 lines in `nvn_mtl.m`: `GMEM_RES`, `CUT`, flight recorder / race diagnostics, the partial-library packer switch, `front_gpu_memory_stop`): tied to the old base. A full shader build replaces the partial library, which was the likely cause of the missing artwork. Recorder tools in `tools/` still decode the old captures.

## Verified on this checkpoint (Mac, Apple M5, Xcode 27.2, Metal 32023.922)

- Mac host for `0400C76024710000` builds (`make -C dm/host GAME=0400C76024710000 gen/0400C76024710000/dmhost`).
- `t_dispatch_clamp` 30/30, `t_pool_standin_sparse` 23/23 (Metal validation on).
- `test_dmsh_loop_guard.py` 4/4, `test_dmsh_loop_abort.py` 6 (1 skipped), `test_imgz.py`, `test_pack_ipa.py`, `test_shader_toolchain_cache.py` 29, `test_nsp_chain.py` 25, `test_ci_toolchain.py` 4: all pass. Use Python 3.12 (`/usr/bin/python3` is 3.9 and fails on `X | None`).
- `tools/bootstrap.py` from GitHub reproduces the working tree byte for byte; `tools/export_changes.py` reproduces the patch.
- `tools/test_flight_marks.py` 5/5.

### First iOS build from a dump (2026-11-17)

`scripts/build_ipa_from_nsp.py <dump.nup> --platform ios --romfs separate` on this source (Apple M5, 10 cores, Python 3.12 first on `PATH`), from a NUP holding update v196608 and no base game or DLC:

| Stage | Time | Result |
|---|---|---|
| unpack | 0:50 | 12.9 GB |
| rewrite | 1:47 | `main`, `sdk` (registered v196608 build, its fixes kept) |
| shader split | 0:10 | 36,649 shaders (the no-DLC count; derived shader tables, as issue #2439 expects) |
| iOS shaders | 1:47:17 | **36,649 of 36,649**, none from a cache |
| app build + IPA pack | 4:42 | `Pragmata.ipa`, 6.0 GB, RomFS left out |

No `[RED]` line in the build log. **Pipeline archive: none.** The tools name `g18p` (A19) but no A20 Pro architecture, so an iPhone 18 Pro builds its pipeline bases on first start (upstream's list is 48,957 pairs; how long that takes on a phone is unmeasured). Its log names its GPU; pass that to `--gpu` on the next build. The RomFS goes to the phone once with `scripts/push_romfs.sh <device UDID> org.nxnative.0400c76024710000 <build>/extract/v196608/RomFS.img`. Peak disk use was about 43 GB beyond the dump.

**Not run:** the full gfx / host / translator suites, `regress.py`, a Mac shader build or Mac run, installing or running the IPA on a phone. No frame rate, RAM or glitch claim.

## Known risks

- **Issue #2786:** an iOS GPU hang in another game bisected to `ccd834e0` itself (the PRAGMATA port); the suspect is the threadgroup fences (`membar_fence` / `tg_fence` in `dmsh_build.py` / `dmsh_rewrite.py`). This base contains them. If the phone hangs, test with them off before blaming anything else.
- **Address space:** see the table above. Strata/LiveContainer presumably grants extended virtual addressing; `DM_VA_PROBE=1` says what this build actually gets. Do not assume a 40 GiB alias works on the iPhone 18 Pro until the probe says so.
- The old phone warnings still hold: no blind `GMEM_RES=1`-style full-residency test (it froze the whole phone), and no `CUT=1 CUT_BUSY=0`. Details in `docs/HANDOFF-2026-11-12-old-base.md`.
- The prepared-input ZIP in `ARTIFACTS.md` (chain `02c66797f210`) does **not** match this base. Rebuild modules and shaders from your own dump.

## Next work

1. Install the 2026-11-17 IPA on the iPhone 18 Pro (JIT disabled, as before), push the RomFS, set `DM_VA_PROBE=1` in the guest's env file. First run, one clear question: does the opening still hang, and if a loop hits the guard, which kernel? Keep the probe's lines and the GPU name the log gives.
2. Rebuild with `--gpu <that name>` so the app ships a pipeline archive. A Mac build and run to the station (`--platform mac`) is a cheaper place to check the loop guard if the phone is unclear.
3. RAM: port the idea of #1614/#1615 to main's residency code; measure the footprint with `DM_MEMSTAT`.
4. Frame rate: only after hangs and missing art are gone. No render-scale hook exists yet.

Earlier history: `docs/HANDOFF-2026-11-12-old-base.md`, `docs/INVESTIGATION-HISTORY.md`. Where they disagree with this file, this file wins.
