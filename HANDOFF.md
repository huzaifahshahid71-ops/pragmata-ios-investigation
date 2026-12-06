# Start here

## Current: V37 candidate, 2026-12-03

Read the latest VERSIONS.md entries. V37 patch reconstructs the current uncommitted worktree over `6e3855c`; next build V38. Keep archive caches and DM_ALIAS_SIZE=0xC00000000. Only copy files to/from the phone; user imports and launches.

- Full compute ordering tested on V35: slightly better pacing, zero audio underruns in the snapshot, but same GPU page fault/black areas (frame 818/fence 5462; same five shaders). It is not a rendering fix.
- V37 adapts DMC5's background descriptor loading and separate prefetch queues, with no skipped draws. It adds bounded per-shader command-buffer isolation to distinguish the three compute kernels from the render pair. The isolated capture is not an FPS benchmark.
- Targeted tests pass: 192 pipeline/GPU checks and 17 launcher tests. Shader chain unchanged. IPA built and ZIP-verified, copied to Files → Strata → Pragmata-V37.ipa. User has been asked to import over the existing app while preserving data/cache and test the same movie route. Await the result and copy the log.
- `v25/env-v37-diagnostic.txt` is copied to the existing game's env.txt for the next launch: full ordering, native handheld 30, three exact compute keys in frames 600–1800, residency check on. Existing V35 ignores isolation switches; test with V37 after importing over the existing app and preserving data/cache.
- Once the user retries the same movie route, copy fresh log.txt before changing anything. Identify the first failed isolated segment and its shader/bindings; do not infer guilt from later error victims. V37 does not yet claim to fix the fault.

### Latest V37 result

Fully black at 30 FPS after preparation. Cache validation finished in 352.3 s with zero compiles; new marked-only completion stamp saved. Log reaches frame 2,700, no GPU address fault. Diagnostics removed from phone env.txt (only a file copy); user asked to reopen existing V37 normally. Await result, then copy log. Do not claim the original rendering fault fixed or another IPA needed yet.

### Latest normal-settings gameplay / next capture

V37 reached gameplay after reopening; preparation only 0.28 s, no bulk prebuild. User sees a void spreading through the scene; log through frame 4,585 has no GPU command-buffer fault. Current phone env for next launch is scan-only MAGSCAN every 60 frames and PASSDUMP every120 (matches no game shader; phase normal). User asked to retry same area and close after blackness. Pull log first, inspect earliest non-finite render target and associated pass/shader before changing texture quality. Next build V38; nothing newly installed/launched by agent.

### Latest scan result / automatic images pending

Completed MAGSCAN: zero GPU errors, zero reported non-finite pixels in supported sampled attachments (21 magenta-pattern notices, all finite). Do not treat NaN propagation as established. Current phone env now captures only presented PNGs at frames900/1200/1500/1800 to v37_scene_%d.png plus PASSDUMP frame1500. User asked to reopen/enter area and play70s; no new run observed yet. Retrieve those four named files and log after done, inspect visually before choosing a correction. Next build V38.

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


### V37 automatic images — completed 2026-12-03

Retrieved the four presented screenshots (frames 900/1200/1500/1800) and matching log. Frame900 shows title,1200 loading,1500/1800 textured tram-corridor gameplay. Characters show visible surface distortion; the expanding black void is not captured. Do not infer it is fixed. Raw files stay local in logs-v37-20261203/automatic-images (not Git).

The matching run again faults at frame857/fence5731, immediately following startup H.264 activity, in the same five-shader batch: 36c47686eec9b9a3_b, 9d5de89b049f5915_b, 83e508085c503370_b, 12913f6bd859ed62_b, 9049969788825c42_b. Twelve command-buffer execution errors; zero zero-address reports; no reported audio underruns through34000 callbacks. This distinguishes this run from the previous fault-free finite scan. Neither causation of the later void nor a guilty individual shader is established. No source/build/cache change made for this retrieval. Next build remains V38.


### Video-confirmed spreading black regions — 2026-12-03

User supplied ScreenRecording_12-03-2026 21-13-00_1.mp4 (37.79 s). Earlier timed images missed the failure and must not stand in for the affected frames. Extracted timeline shows textured gameplay at20s, then large dark tile/block-edged regions occluding the scene at22.6s, widespread blackness at25–30s, recovery with camera movement at32.6s and blackness again at35.1s. HUD remains intact. This identifies the visual symptom, not a guilty rendering pass.

Fresh phone env.txt/log.txt retrieved before changes; this latest run has no command-buffer execution errors and reaches frame3023/background. Thus the spreading blackness can occur without the separate repeated startup GPU address fault. Previous finite scan only ruled out reported nonfinite pixels in supported sampled attachments, not finite black output or attachment preservation problems.

One-variable comparison copied to existing V37: DM_NVN_UNWRITTEN_DC=0 (optional unwritten-attachment store elision disabled). Existing native30/full compute ordering and48GiB alias preserved; cache untouched. Removed stale PASSDUMP, capture presented frames1500/1800/2100/2400/2700 as storecheck_%d.png. Await user replay of same room, then retrieve results; do not call this a fix or ship it as V38 without evidence. Baseline and comparison settings and current log preserved locally in logs-v37-20261203/video-confirmed. No source edits, installation, launch or phone input performed. Next build V38.


### Attachment-store comparison failed; full draw ordering pending — 2026-12-03

User reproduces the same room/blackness with DM_NVN_UNWRITTEN_DC=0. Readback log verifies optional store savings0.0MB: the comparison was active and did not fix it. This run also records11 GPU execution errors, starting frame1276/fence8218 in the original five-shader movie batch. storecheck_2400.png is a loading screen, not evidence of the void.

Source review: big_grow_ns defaults0 since V20; its earlier surrounding comment still says30000. The growth truncation concern is inactive here and is not the diagnosed cause. A local GPU check also found isnan/isinf detection works for runtime NaN/Inf data with both fast and precise compilation; do not invalidate the earlier finite scan on an unproven compiler assumption.

V35 uncommitted profile changed draw_barriers from default full to game. Earlier ordering comparisons changed DM_NVN_DISPATCH_BARRIER only, leaving draw ordering relaxed. Now copied/readback-verified DM_NVN_BARRIER=full to restore pre-V35 draw ordering; existing full compute ordering unchanged. Removed failed UNWRITTEN_DC override and stale timed screenshots. User asked to fully close/reopen and repeat same room. This is a regression-baseline comparison, not yet a confirmed fix. No source modifications/new IPA; next build V38, caches/alias unchanged. If confirmed, carry safe draw ordering into V38 profile and measure pacing before further optimization; if unchanged, acquire in-frame lighting/scene target data rather than another unrelated toggle.


## V38 — user-triggered faulty-frame capture (2026-12-03)

Full draw ordering also failed: user reports the same blackness. Retrieved logs before code changes; keep this separate from the intermittent startup address fault. Failed store-elision and draw-order overrides removed; full compute ordering retained for the previously reported slight pacing benefit. No more ordering toggles are pending.

V38 adds an opt-in in-game menu item, Capture faulty frame (DM_RENDER_DIAGNOSTICS=1). The UI atomically posts one request; the replay thread captures the next frame, with pass/binding logs, immutable per-pass color copies, raw signed/HDR/NaN/Inf and integer visibility bytes, plus float previews. Selected mip/layer is copied into a single-level2D texture. Limit128MiB copied /96 attachments; skipped/capped captures are reported. While active another request is rejected. A brief capture pause is expected; no game draw is skipped. Integer targets are saved raw, not bound to an incompatible float preview shader. This is a diagnostic change, not a confirmed rendering correction.

Local Metal-validation fixture t_frame_capture:19 checks passed and19 repeated with DM_NVN_ENC_THREAD=1. Covers request serialization, byte/count caps including counter-underflow rejection, selected mip/layer, signed/HDR/nonfinite raw preservation, integer visibility raw readback and release of capture state. Existing launcher storage test passes. iOS host/Swift compile and IPA CRC checks passed; chain unchanged d276e3d59713, alias0xC00000000, no RomFS/offline archive/provisioning profile bundled. No five-game regression claim (no available local inputs).

Source checkpoint v25/V38.patch (cumulative from6e3855c); v25/UPSTREAM.json points to it; build hash/size in v25/V38-build.json; phone diagnostic env in v25/env-v38-diagnostic.txt. Working source remains uncommitted. Current IPA Pragmata-V38.ipa,4202716639bytes, SHA256 a955e9dfc0d04889bad3158e3df50f874cf7244672cad3d1ce6d5b628db48fbb.

Next: user imports over V37 preserving its data/cache, launches JIT-disabled, enters the affected room and taps Capture faulty frame while the void is visible. Retrieve log.txt and render-capture-<frame>-* from guest Documents. Compare geometry/visibility, lighting and postprocessing outputs to identify the first corrupted stage; do not claim this instrumentation fixes the void. Next numbered build V39. Agent only copies phone files; user imports/runs.


## V38 captured black frame and fog inputs — 2026-12-03

User-triggered capture works on phone; two recorded frames2743/2861. Retrieved all131 files of2861 (146772221bytes listed total) and log. Presented frame2861 is black behind intact objective HUD. Per-pass images show intact albedo/normal/material buffers. Direct-light buffer326 remains lit at stages24/25/27; packed R11G11B10F buffer325 has only18 nonzero RGB components at stages26/28/30, all finite, versus683381 nonzero RGB components in lit326. Decode Metal format92 as unsigned R11/G11/B10 float, not RGBA16F; format115 is RGBA16Float. Earlier finite scan did not cover 3D fog volumes.

The relevant interval includes cfd91ad2a43c81ae_b dispatch (80x45x1), which samples326 and fog volume401 and writes325; then indirect material passes including4d43bfa1fa2ef9d4_b. The indirect draw-entry count0 is a placeholder: completion logs show7656 indices, so do not call those draws empty or claim the compute kernel uniquely guilty solely from the render-pass snapshots. Composition plus fog input data is the stronger evidence below.

Targeted capture frame2517: raw399/400/401 (96x54x64 RGBA16Float) and composition UBOs retrieved. Exposure cb2 is eight1.0 floats. Volume399 alpha has230969 +Inf values;400 alpha234359 +Inf values. All5184 alpha voxels in each of the first three z slices of both399/400 are +Inf. Finite alpha values in later slices are typically~0.001–0.005. RGB remains finite. Integrated fog volume401 is exactly zero in all four channels at every voxel (331776voxels). This supplies zero transmission to cfd and forward fog consumers, suppressing scene lighting; it is not proof of the original source of Inf. No NaN in these raw textures.

Producer chain: fragment908971141b66a8f0_b renders volume400, sampling temporal/history399; compute e86d958f51eedc7f_b reads/writes400 (alpha multiplied by exposure); compute bae61d28d1a943e8_b samples400 and integrates into401. bae uses only two UBOs (720-byte environment,208-byte fog settings) and the3D input. Its exponential extinction will extinguish all later slices after an infinite near density. 908971 ends with per-channel precise::min(value,FLT_MAX), which can turn an internal NaN into FLT_MAX then overflow on RGBA16F storage; upstream Inf/temporal poisoning needs investigation. Do not blindly clamp density, clear the fog or disable it as a claimed root fix. Border-correction NaN hypothesis is not established: the fog sampler is native opaque-black with wrap7 and nvn_border returns0, so corrections should be specialized off.

Current phone env: diagnostic capture still enabled; TEXRAW399,400,401; PASSDUMP_ALL1; CBDUMP.; CBDUMP_KEY now908971141b66a8f0_b (changed from cfd). User asked for one capture of producer constants in same black area, then close; pending. No new IPA/import required. Pull log and matching F<frame> UBO files; producer constants should include the720-byte environment and208-byte fog settings also used by bae, enabling local exact integration replay. The cfd-only dump has640/5184/32/80/896-byte blocks and does not include bae's environment/fog blocks.

Local raw artifacts under logs-v38-20261203/capture-2861 and fog-2517, not Git. Extracted original MSL used for analysis remains local /tmp/v38-shaders (908971,cfd91ad,e86d958f,bae61d28 plus earlier suspects); regenerate from read-only CAS if needed. No source edits after verified V38. Next buildV39. GPU fault/stutters and sustained30 FPS remain open.


## V38 producer constants recovered; local fog-history replay — 2026-12-06

Recovered all six F3096_p127066_st1 producer UBOs from the phone (640/720/896/480/208/48 bytes). Permanent local artifacts are in `PRAGMATA/analysis-v39/producer-3096/`. Fresh env.txt, log.txt and log.prev.txt were copied before any change; current/previous logs now contain launcher startup rather than the old capture run. No phone settings, libraries, caches or application files were changed. Alias remains0xC00000000; next numbered buildV39.

Reconstructed the original shader MSL locally from preserved CAS. Local GPU replay of 908971141b66a8f0_b with captured constants, zero storage data, zero initial history and dummy zero auxiliary textures produces finite FP32 densities but1,302 voxels above65504. Near slices0/1/2 are~0.00164–0.00171; far slice63 reaches6.01812e8. The isolated global-density prefix and the full producer agree for this fixture. This is a controlled fixture, not an exact replay of the captured frame: noise/auxiliary textures and storage inputs are not captured originals.

Standalone Metal half-store probe confirms65520,6.01812e8 andFLT_MAX store as+Inf, while a finite-range bound preserves tested in-range values. Feeding the full producer's output back through half storage for512 static-camera iterations grows the overflowing set from1,302 to22,788 voxels, then plateaus; final far slice63 isFLT_MAX before half storage. Critically, near slices remain finite, unlike the phone's captured all-Inf near slices. The mechanism is reproduced but does not yet fully explain the phone fault. A128-iteration local-only bounded-history control ends with1,298 overrange producer values rather than22,788, supporting temporal amplification from half overflow. No clamp was shipped or applied to game source.

Artifacts/scripts/logs stay local in analysis-v39: fog-half-check.swift, fog-global-prefix.metal, fog-full-replay.metal, replay-prefix.swift, replay-full.swift, replay-history.swift, replay-history-long.swift, replay-history-bounded.swift, and their logs. Game-derived MSL/raw constants are intentionally not committed. No V39 IPA exists yet. Loose library loading was checked: lib_from_file prioritizes an actual file and fingerprints content, then falls back to packed image; no override has been installed.

Next: determine why real near-camera history becomes infinite. Reproduce with the actual history volume and its matching reprojection constants/auxiliary inputs, or capture the producer's before-store values and bound history by shader binding rather than launch-unstable texture serials. The old TEXRAW399/400/401 serial filter was stale in run3096 (fog was394/395/396). FloatBlendClamp=1 is a possible platform-semantics connection, but its documented blend behavior is not proof for this unblended producer. Do not label a shader clamp a root fix. Separate startup GPU fault, audio/pacing and sustained30FPS remain open.


## V38 private finite-store comparison (V39 investigation) — 2026-12-06

Prepared a reversible diagnostic override for the fog raster producer908971141b66a8f0_b. Immediately after the original final output assignments and before dm_blend0, it applies precise::clamp(out.m_103,float4(-65504),float4(65504)). The captured pass has blending disabled and RGBA16Float output. This is an experimental platform-overflow comparison, NOT a claimed generic FloatBlendClamp implementation or a verified root fix. NVN clamp-mode applicability to unblended conversion and the actual near-slice contamination remain open. Do not ship it as a finalized V39 fix without the phone result and semantic review.

Validation: local full-producer fixture confirms330,474 in-range density values bit-identical; all331,776 density values equal finite-range conversion.64 complete history iterations remain finite, with0 overrange output voxels on every iteration. The unmodified fixture produced1,302 overrange values on its first iteration and22,788 after temporal feedback. This fixture uses captured UBOs but zero auxiliary textures/storage data; it does not prove complete scene correctness or performance. iOS Metal compilation with current packaging flags passed (only original generated-code unused-variable warnings). Library81KiB, SHA256 b81aeba4228cef6adfe9549d25e3988cb874c04c3c13befd90fded78a404a40e.

Copied only this loose library to Strata Applications/org.nxnative.0400c76024710000.app/msl/b-d276e3d59713/908971141b66a8f0_b.metallib, which the verified loader prioritizes over its packed image. Original6.47GB image untouched; content-digest pipeline keys distinguish the replacement. No pipeline/archive files were deleted, no host rebuilt, no new IPA created. V38 remains the installed build; next numbered IPA isV39. Local original.metallib is compiled for file-copy rollback at the same destination if needed; existing packed image is preserved as the authoritative original input.

Diagnostic env removes stale TEXRAW serials and bulk CBDUMP/PASSDUMP_ALL settings, retains user-triggered Capture faulty frame, handheld30, full compute ordering, alias0xC00000000 and all archive/prebuild settings. Only copies performed on the phone. User must fully close/reopen the app to clear old fog history and load the new library, enter the same affected room and check spreading blackness. Await result before claiming improvement. Exact local inputs/scripts/replay logs/rollback library and copied-library readback live in PRAGMATA/analysis-v39; generated game MSL/libraries are not committed.
