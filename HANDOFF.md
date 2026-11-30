# Start here

## Current: V35, 2026-11-30

Work continues on cheemu21's V25 line (`6e3855c`); builds are numbered on from it, and [VERSIONS.md](VERSIONS.md) has V26–V35. Reconstruct with [`v25/V35.patch`](v25/README.md), `--env-file v25/app-env.txt --gpu none`.

- **Last tested state, V31:** handheld at a fairly stable 30 fps on an iPhone 17 Pro, with no crash, queue stalls or pipeline waits in about 7 minutes. Docked about 24 fps, cutscenes about 20.
- **V32–V35, untested on the phone:**
  - **The hidden-surface port (nxnative `c0fdbda57d`, adapted).** Pool read marks are compiled out on steady frames and kept on for warm-up, streaming, one frame in 30, and one frame before each texture-usage pass. There is a new shader chain, `d276e3d59713`.
  - **V35, shareable:** no archive in the IPA. The phone's prebuild takes `pso_archive_pairs.tsv` (10,931 pairs) and builds both mark variants before the first frame.
  - **V34 showed why the bases matter:** without an archive or a prebuild, play stalled up to 5.8 s on missing stand-ins.
- **Next:**
  1. Test V35: the first-launch time, smoothness in new areas, and textures.
  2. Compare `v25/env-hsr-on.txt` against `env-hsr-off.txt` for GPU time in docked play and cutscenes.
  3. Then a true full screen (game-code patches), the movie-start GPU fault, and the corrupted loop-cap hit records.
- **Rollback:** each change can be turned off in `Documents/env.txt`: `DM_NVN_POOL_MARK_SKIP=0`, `DM_PSO_PREBUILD=0`, `DM_LOOP_GROUPS=0`, `DM_NVN_BARRIER=full` or `DM_PSO_MTL4=0`. V31's IPA is the last tested build.

The older nxnative checkpoint below is kept as it was.

## Older checkpoint — 2026-11-12, packaged 2026-11-14

The project is paused for team handoff. No background build needs resuming. The goal is **native iOS execution**, with JIT disabled if possible; Mac runs are diagnostic, not the release target.

## Verified state

Diagnostic 0.7 starts under Strata/LiveContainer on an iPhone 16 Pro. Some title artwork appears; lunar terrain and other rendering remain missing. The opening falls to roughly 0–2 displayed FPS after brief faster rendering. GPU hangs occur, then recovery and sometimes GPU-access revocation terminate the app. No playable iPhone gameplay is verified.

The current source is the exact upstream commit in `UPSTREAM.json` plus `patches/current.patch`, including the three new regression sources. Reconstruct it with `tools/bootstrap.py`; do not apply the patch twice. The older experimental translator checkout is not the current base and is not bundled.

The tested game is title `0400C76024710000`, update `v196608`; main build ID `b83eeb94da35ff07d0cfa955875e8258`, SDK build ID `820cd7d096aac448693f504400cc2375`. Never carry binary-specific changes to another build without verification.

## Findings to preserve

- Missing shader additions restored some artwork, but the iOS library remains partial (latest local image: 1858 file entries, chain `02c66797f210`). These are not 1858 unique shaders. No full-build stamp exists. Recreate generated libraries from original inputs; they are not in Git.
- Long upload delays (0.5–2.1 seconds) are in `up_begin`, the upload-slot step. CPU deswizzle generally takes milliseconds. GPU errors often precede these waits, so they can be aftermath, not an independent conversion bottleneck.
- A source-memory diagnostic, `DM_NVN_GMEM_RES=0`, intentionally leaves raw-table buffers nonresident unless another binding makes them resident. This is a known correctness risk. Mesh terrain and culling both use raw memory. A safe residency/mapping solution remains open.
- **Do not blindly retry `GMEM_RES=1`:** a previous 0.4 test froze the whole phone at frame 0. The exact cause was not established.
- Forced `CUT=1` plus `CUT_BUSY=0` caused an early Metal assertion (`Failed to allocate IOGPUDeviceShmem`) and was removed. Do not use that result to identify the original GPU hang.
- Reducing alias reservation from 48 to 40 GiB left the observed 38.41 GiB startup high-water mark inside the reservation. Subsequent captured phone logs had no virtual-reservation failure, but hangs persisted. It frees address space, not RAM; late-game capacity remains unverified.
- Bypassing MetalFX with bilinear upscaling did not remove the GPU hang. Normal MetalFX was restored. Its appearance in a terminal crash stack did not establish the initial cause.
- Corrected recorder analysis: MARKS=1 stores the **previous dispatch serial**, not previous record serial; draw records create gaps. MARKS=2 stores completion in the dispatch's own slot. `tools/flight_marks.py` and its five tests encode this. Uptime cannot order captures across phone reboots; choose an explicit `FLIGHT_JSON` or select by newest process/file.
- Latest SNAP2 crash: all recorded culling dispatches had completion evidence; culling is not proven as the universal culprit. Failed fence 44025 spans 63 render passes and 552 compute records; starts/completion-reference counts were both 537 but membership differed. Do not infer success from equal totals or guilt from the last incomplete mark alone.
- No working game-native render-scale hook exists. One logged 640×360→1280×720 scaler does not establish every pass's size; the user also saw 1600×900 in the HUD. Do not expose a no-op slider or describe the whole game as 360p.

## Last device settings (translate paths for your own device)

Existing Diagnostic 0.7, JIT disabled; normal MetalFX, default CUT behavior; alias 40 GiB, mip skip 0; XQ_EVENTS=1; GMEM_RES=0; CPUPROF=1; WAITS=1; CAPTURE_RECOVERY=1; FLIGHTREC=8192; SNAPN=8192; SNAP=2. Recorder and pool-dump paths pointed to that guest's own Documents folder. Device identifiers and sandbox UUIDs are intentionally omitted. Do not copy somebody else's sandbox paths.

## Next work

1. Reconstruct/inspect source and rerun the small recorder tests before reasoning from GPU marks.
2. Investigate sparse virtual-to-physical mapping, raw table residency and the render-pass path. Latest evidence does not uniquely name a guilty shader. Fix the mechanism; do not skip work or add arbitrary caps to hide it.
3. Use a bounded, targeted capture only after identifying a specific missing input or falsifiable hypothesis. Avoid more repetitive phone tests without a concrete reason.
4. Before phone testing, preserve saves, record input version/toolchain/chain and environment, and keep the last build. Avoid full-residency experiments that could repeat the phone-wide freeze.

Raw captures and game-derived shader sources are intentionally not uploaded. On the originating Mac, they remain in the original investigation's `session2-artifacts/iphone-0.7-culling`, `iphone-0.7-bilinear`, `iphone-0.7-crash` and related folders. Request a narrowly selected, reviewed diagnostic privately if needed. Sanitized history is under `docs/`; old entries can contradict newer findings, so this handoff takes precedence.

Validation of the original work: unsigned iOS 0.7 compiled and packaged; recorder unit tests passed 5/5; documentation link test passed. The full upstream documentation suite had two existing failures (gallery mismatch and an overlength debugging guide). Other-game runtime regression inputs were unavailable. This handoff package itself is validated separately in `VALIDATION.md`.
