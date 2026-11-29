# Start here

## Current: V25 track, 2026-11-29

Work moved to cheemu21's V25 line (`cheemu21/guy-with-a-kid-on-his-back` at `6e3855c`). Its delta and findings are in [`v25/`](v25/README.md): reconstruct there, not with `tools/bootstrap.py`.

- **Fixed (mitigated):** the 330–675 ms GPU stalls in play. PRAGMATA's four persistent queue kernels launch 16 threadgroups instead of 128 (`DM_LOOP_GROUPS`, default 16). On an iPhone 17 Pro the worst GPU frame over about 12 minutes of play fell to 99 ms. Evidence and limits: [v25/QUEUE-STALL.md](v25/QUEUE-STALL.md).
- **Shipped:** 1,672 recorded prewarm pipelines in the profile's `pso_manifest.tsv` (prepared in 0.12–1 s before the first frame).
- **Tested:** builds on Xcode 27.2 / Metal 32023.922.4 (Apple M5); `git diff --check` clean; the patch applies to a fresh `6e3855c`. On the phone: boot, title, opening, about 12 minutes of handheld play at 30 fps with frame generation. **Not tested:** docked mode with the fix, a cool phone (late runs started at thermal state 2), other values than 16, other devices, other kernels relying on co-resident groups.
- **Next:** (1) try the launcher's *Metal 4 pipelines* (`DM_PSO_MTL4=1`) against the 0.4–5 s first-use pipeline hitches, then a `--gpu g18p` pipeline archive; (2) GPU time in play is 27–43 ms against 33 ms (G-buffer about 10 ms and depth pre-pass about 6 ms at 640×360); (3) the movie-time GPU address fault; (4) the corrupted loop-cap hit records (see QUEUE-STALL.md, *Still open*).
- **Rollback:** `DM_LOOP_GROUPS=0` in `Documents/env.txt` restores the game's group counts; the unpatched V25 IPA is the baseline.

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
