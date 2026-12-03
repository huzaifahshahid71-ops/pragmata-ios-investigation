# Start here

## Current: V36 candidate, 2026-12-03

Read `VERSIONS.md`'s V35 follow-up and V36 entry first. Continue the existing uncommitted V35 source tree plus V36's prebuild corrections; reconstruct with `v25/V36.patch` over `6e3855c` when needed. Preserve the archive cache and `DM_ALIAS_SIZE=0xC00000000`. The next build after V36 is V37.

- V35 phone log retrieved before changes: launcher had Metal 4 OFF. First GPU page fault at frame 937/fence 6170 near movie startup; subsequent audio reports total 4,633 underruns. Root cause remains open.
- Completed V35 comparison: Handheld/30, Metal 4 ON, frame generation OFF, pool-mark skip OFF. User still sees black areas. Preparation completed 10,931 pairs / 1,763.6 s, zero reported failures, 303 pairs left to live draws. The same five-shader GPU page fault reproduced at frame 982/fence 6640; 37 audio underruns in 38,000 reported callbacks. See the latest VERSIONS entry; next work is targeted encoder/buffer lifetime diagnosis, not another generic prebuild test.
- V36 fixes device stamp coverage for pool-mark variants and interrupted preparation, with an explicit skipped-prebuild log. Targeted pipeline/memory/lifetime tests pass. Unsigned `Pragmata-V36.ipa` is built, all ZIP CRCs passed (4,202,708,482 bytes), and it was copied to Strata’s top-level Documents folder. Its import/phone test is pending. The active V35 prebuild passed 10,000/10,931 pairs at the latest snapshot.
- Only copy files to/from the phone. User imports and launches builds. No signing/installing/launching remotely. Keep raw phone logs local; sanitize shared summaries. Publish nothing beyond the user-authorized source/documentation push.
- The remote baseline preset `v25/env-frame-pacing.txt` preserves the alias, targets handheld/native 30 FPS and disables frame generation. The active comparison already logs those settings; do not change it mid-run.
- Goal: sustained handheld 30 FPS, first fault attribution, then stutter/audio investigation. Do not increase audio buffers blindly: the current evidence does not establish that as the cause.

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
