# Versions after V25

Builds made in this repository's investigation on top of cheemu21's [Guy with a Kid on His Back](https://github.com/cheemu21/guy-with-a-kid-on-his-back) V25 (`6e3855c`), numbered on from it. Builds were made on an Apple M5 MacBook Pro (Xcode 27.2, Metal 32023.922.4, shader chain `63853cc4c4e3`) with phone tests on an **iPhone 17 Pro** (A19 Pro, 12 GB, iOS 27.2, Strata with JIT off) in handheld mode unless stated. Each entry identifies whether its phone test is complete. The IPAs themselves are not published; the source changes are in [`v25/`](v25/README.md).

## Before V26: getting V25 to start (2026-11-29)

- **Symptom:** V25 crashed about a second after starting (`SIGSEGV` at `0x10`, `main+0x788f0`).
- **Cause:** the game reserves a 32 GB address region at boot and the profile's 4.38 GB alias region could not hold it. Already documented in the V25 game notes; the phone was missing the setting.
- **Fix:** `DM_ALIAS_SIZE=0xC00000000` in the game's `Documents/env.txt` (under LiveContainer: the nested container that holds `RomFS.img`).
- **Result:** boots, the title and the opening at 60 fps; gameplay at 2–5 fps with GPU frames of 330–440 ms, and 0–5 fps in the first cutscene from pipelines compiled at first use (about 20 s of waits in one run).

## V26 — loop-cap diagnostic (2026-11-29)

- `DM_LOOP_DIAG=1`: on a compute-loop cap hit, the log lists each bounded storage binding of the kernel (address, holding buffer, words before and after it) and its counter words.
- `pso_manifest.tsv`: the first 1,230 pipelines recorded on the phone, so a fresh install builds them before the first frame.
- **Found:** the prewarm worked (1,230 pipelines in 0.12 s). Four culling-queue kernels were running to the 2^18 loop cap. Their buffers sit near the ends of 4 MiB pools, but their accesses fit, so a cut-off binding was ruled out.

## V27 — dispatch diagnostic (2026-11-29)

- Adds each capped kernel's dispatch sizes and its queue counters at encode time to the `[loopdiag]` lines.
- **Found:** every stalled dispatch was 128 thread groups of 32 threads, three in a row, with an empty queue at the start. That points at groups spinning while the groups that would add work never get to run (Apple GPUs make no forward-progress promise between groups).

## V28 — queue group cap test (2026-11-29)

- `DM_LOOP_GROUPS=<n>`: the four queue kernels launch at most n groups. They read neither their group ID nor the grid size, so fewer groups do the same work.
- **Result with 16:** the 330–675 ms GPU frames were gone (worst GPU frame 99 ms in about 12 minutes of play) and nothing was missing on screen. The user: "game ran great".

## V29 — queue fix (2026-11-29)

- The group cap on by default (16; `DM_LOOP_GROUPS=0` turns it off).
- `pso_manifest.tsv` grown to the 1,672 pipelines recorded by then. The diagnostics stay in the code, off unless asked for.
- Published as [`v25/queuefix.patch`](v25/README.md) ([PR #1](https://github.com/huzaifahshahid71-ops/pragmata-ios-investigation/pull/1)).

## V30 — full pipeline archive (2026-11-30)

- The pipeline archive for the A19 Pro (`--gpu g18p`, `applegpu_g18p`): 54,456 of the game's 54,483 pipelines compiled on the Mac (11.7 GB; about 1 hour of build in two sittings). The IPA grows to 10 GB.
- **Tested with `DM_NVN_BARRIER=game`** (passes ordered by the game's own barriers, an env switch): about two thirds of the full barriers saved, gameplay GPU 25–28 ms, steady 30 fps in play with small dips in the shelter, no flicker seen.
- **Cutscenes at about 20 fps:** GPU 45–50 ms per frame (G-buffer 19.5 ms, a full-screen lighting draw 15 ms against 4.5 in play, depth pre-pass 12.4 ms).
- **Metal 4 pipelines crashed:** the 11.7 GB archive is mapped whole and left too little address space beside the 48 GB alias region (a 1 GB reservation failed, `errno 12`, then a null pointer in `nvnBufferGetAddress`).

## V31 — small archive, barrier default (2026-11-30)

- **Archive limited to the shader pairs the game has used:** `pso_archive_pairs.tsv` (10,931 pairs whose vertex or pixel shader is in the recorded list) plus the 233 recorded compute pipelines, 1.65 GB. `pso_offline.py` reads the list from the profile.
- **Profile defaults:** `draw_barriers game` (the barrier switch) and `pso_mtl4 on` (Metal 4 pipelines with the archive and hybrid pipelines).
- **Baked into the app** (`--env-file`, `dm/env.txt`): `DM_ALIAS_SIZE=0xC00000000`, so no `env.txt` is needed any more, and `DM_PSO_PREBUILD=0` (no background build of the 47,000 bases the archive leaves out).
- **Test switch `DM_DISPLAY_ASPECT`:** widens the default display resolution the system reports.
- **Results:**
  - About 7 minutes of play with no crash, no queue stalls and **0 ms of pipeline waits**; a fairly stable 30 fps with subtle drops.
  - **Widescreen test negative:** the game never asks for the display resolution and makes 1920x1080 output buffers in both modes, so a true full screen needs patches to the game's own code (like Kid with Sword's Wide view).
  - **Docked:** about 41 ms of GPU per frame (24 fps). The G-buffer pass (960x540, 273 draws) takes 13.5 ms, the shadow map 3.6 ms, and about ten 1080p post passes load and store the whole screen each.
  - **Correction:** the GPU address fault at a movie start is **not** frame generation, as first thought. It hit with frame generation off too, at the same frame and in the same five shaders, in 3 of the 6 runs that reached it, and the game recovers.

## V32 — hidden surface removal (2026-11-30)

- **Port of upstream nxnative `c0fdbda57d` (2026-11-28), adapted to V25.** Every pixel shader that reads the game's texture pools writes a read mark to memory (`dm_pool_mark`, 95,953 calls in PRAGMATA's library), and that write turns off the GPU's hidden surface removal.
- **The change:**
  - A function constant (`DMSH_POOL_MARK_FC` 218) compiles the mark out.
  - The host turns it off on steady frames. It keeps the marks on for the first frames, while textures are streaming in, one frame in 30, and one full frame before each texture-usage pass (`DM_NVN_POOL_MARK_SKIP`, default on).
  - V25's border-only specialization (`FnOff`) became a bitmask.
  - The pipeline key carries the flag in its former spare word, and the base key holds the whole mask.
  - The archive tool writes both variants of each base and compute pipeline (`.host` / `.host.pmoff`).
- **Not ported:** upstream's second, unrelated change (render-target alias deferral).
- **Build:** a new shader chain, `d276e3d59713`, so every shader is rebuilt; the archive is 3.1 GB with both variants, and the IPA is 6.0 GB.
- **Not tested on the phone.**

## V33 — archives for two chips (2026-11-30, not finished)

- An attempt to make the IPA shareable: archives for the A19 Pro (`g18p`) and the A20 Pro (`g19p`, iPhone 18 Pro).
- **Stopped:** each chip's archive adds about 3 GB, so the IPA would have grown to about 9 GB.

## V34 — shareable, no archive (2026-11-30)

- No archive in the IPA (`--gpu none`, 4.2 GB); the first launch's prepare step builds the recorded pipelines and, for pool-reading shaders, their marks-off twins.
- **Result: major frame drops.** 40 draws waited for a pipeline, with frames up to 5.8 s. 29 of them were "pulling base not made yet": without an archive, the stand-in a missing pipeline uses did not exist either, and the marks-off variant doubles what a new area needs. The prepare step itself took 66 s on first launch.

## V35 — shareable, bases built on first launch (2026-11-30)

- **The phone's prebuild reads `pso_archive_pairs.tsv`** (10,931 pairs, now carried in the app) instead of all 48,723, and builds each pair's base twice: with the marks and without.
- **It is on by default again** (`DM_PSO_PREBUILD=0` is no longer baked in), and with the progress screen it runs before the first frame.
- **Size:** the IPA is 4.2 GB, smaller than V25, and works on any 12 GB iPhone whatever its chip.
- **First launch:** expected to take some minutes; every launch after that starts at once (the phone keeps its own archive).
- **Needs no `env.txt`:** the address-space setting is built in.
- `v25/env-hsr-on.txt` and `v25/env-hsr-off.txt` switch the V32 change on or off, with timing logs, for comparison.
- **V35 phone run, 2026-12-03, hidden-surface fix OFF:** unstable FPS, black textures and audio crackle. The launcher set `DM_PSO_MTL4=0`, overriding the profile. The MTLDevice path prepared 1,182 shaders, 890 render pipelines and 243 compute pipelines in 36.09 s. Its zero Metal 4 base counters are expected: the recorded-pair base prebuild requires the hybrid Metal 4 path and archive support.
- **First GPU fault:** log line 723, frame 937, fence 6170, immediately after the movie starts. The failed command buffer contains SDF compute shaders `36c47686eec9b9a3_b`, `9049969788825c42_b`, and `9d5de89b049f5915_b`, plus the SDF render pair `83e508085c503370_b` / `12913f6bd859ed62_b`. The log identifies the command buffer but cannot distinguish which encoder or shader faulted. The preceding 532 MiB pool transition from partial views to a whole buffer gives a concrete residency and retirement path to trace.
- **Audio:** the guest's direct AudioOut stream used 240-frame callbacks at 48 kHz (5 ms). Its first 20,000 callbacks reported zero underruns. The run recorded 4,633 underruns across 72 reports as queue depth fell later. Keep the 5 ms request during diagnosis and measure producer/release timing before changing callback size.

## V35 frame-pacing baseline

- [Handheld baseline settings](v25/env-frame-pacing.txt) target native 30 fps, disable frame generation and enable Metal 4 pipeline prebuild. Merge the keys into `Documents/env.txt` to override saved launcher choices. The existing V35 IPA can use this preset.
- V35 reported 555 long-frame samples at or after frame 937 with GPU time above 33.33 ms, zero new pipelines and zero texture uploads. Frame generation's own measured GPU interpolation cost reached 5.04 ms at p95 in one 600-frame window. Turning it off frees that work; prebuilding pipelines addresses a separate source of stalls.
- This is an untested configuration. Recheck the same movie and gameplay route for the first address fault, GPU frame times above 33.33 ms and AudioOut underruns.

## Still open after V35

- V35's Metal 4 base prebuild and play smoothness with the launcher Metal 4 pipelines toggle enabled, untested.
- Whether hidden surface removal lowers GPU time in docked play and cutscenes (now about 41 and 45–50 ms), untested. The one V34 run was dominated by compile stalls.
- A true full screen (game-code patches).
- Identify the faulting encoder within fence 6170 and verify residency across the whole-pool transition.
- Resolve direct AudioOut starvation and verify the underrun count at the same gameplay point.
- Corrupted loop-cap hit records in one burst (see [v25/QUEUE-STALL.md](v25/QUEUE-STALL.md)).

## V35 follow-up — phone log retrieved 2026-12-03

The current `env.txt` and `log.txt` were copied from the phone before any code edit. Raw logs remain local because they contain device/container paths.

- **Actual configuration:** Handheld, target 30 FPS, frame generation on, pool-mark skipping off. The saved launcher choice set `DM_PSO_MTL4=0`, overriding the profile's on default. Preparation ran with zero pipeline bases; hybrid pipelines were off. Enabling the prebuild toggle alone cannot override this dependency.
- **First GPU failure:** frame 937, fence 6170, a GPU address/page fault around the movie start. The command buffer named compute shaders `36c47686eec9b9a3`, `9049969788825c42`, `9d5de89b049f5915` and vertex/pixel shaders `83e508085c503370` / `12913f6bd859ed62`. This is a candidate set, not attribution to one shader. The raw-memory compute shader is in that set; no evidence yet proves a residency or translation error.
- **Stutters/audio:** the audio reports appearing before the first fault show zero underruns; reports after it total 4,633 underruns. Of 1,096 slow-frame records, 37 precede the fault and 1,059 follow it. Their GPU medians are 16.9 and 36.0 ms respectively. These are *slow-frame samples*, not whole-run percentiles; scene changes and thermal state also prevent treating this as a controlled performance comparison.
- **Comparison underway:** user was asked to enable Metal 4 pipelines and replay the same handheld/30 FPS route. A subsequent copied log confirms Handheld/30 FPS, `DM_FRAMEGEN=0` and `DM_PSO_MTL4=1`, 17 warm-up bases compiled and 703 archive hits, then the 10,931-pair preparation running (10,000 pairs after 1,052 s, zero reported compilation failures at the latest snapshot). No gameplay result yet. Both Metal 4 and frame generation changed versus the original run, so their individual effects cannot be separated by this comparison. The existing cache was preserved.

## V36 — prebuild coverage correctness (2026-12-03, candidate)

- Device preparation stamps now distinguish marked-only coverage from both pool-mark variants. Previously, preparation with `DM_NVN_POOL_MARK_SKIP=0` could leave a stamp that incorrectly skipped the marks-off bases after enabling it. An old stamp triggers a coverage recheck; existing archive binaries remain reusable and are not deleted by this change. The offline archive's stamp format is unchanged.
- An interrupted preparation is stamped complete only when every scheduled pair finished and shutdown was not requested. Merely handing out all pair indices is not completion.
- Preparation explicitly logs when hybrid/Metal 4 pipelines are disabled, explaining why no bases were built. It does not silently override the player's choice.
- **Validation:** `t_pso_stall` 120 checks, `t_gmem_words` 29 checks, `t_pool_retire` 18 checks, all passed with Metal validation on. The prebuild fixture explicitly disables marks-off twins because its synthetic shaders have no pool-mark constant; five added checks cover variant stamp compatibility. Launcher settings tests also passed. No shader translation/chain changes. Full five-game regressions were not run: only PRAGMATA inputs are available in this investigation; these targeted tests cover the changed prebuild and nearby GPU lifetime mechanisms.
- **Build:** unsigned `Pragmata-V36.ipa`, `--gpu none`, shader chain `d276e3d59713`. Packaging and ZIP integrity checks completed: 4,202,708,482 bytes; SHA-256 `638081c5c1c7ea312b51a893bba76016a58354dc8a6a5f2e5010f8be02b812e1`. `DM_ALIAS_SIZE=0xC00000000` remains baked in. No cache cleanup, phone installation, app launch, signing or save changes were performed.
- **Delivery:** copied `Pragmata-V36.ipa` into Strata’s top-level `Documents` folder (Files → On My iPhone → Strata). The transfer completed at the expected 3.91 GiB size. It was not imported or launched; preserve the existing game data/cache when the user later imports it.
- **Still open:** the GPU page fault, black textures, post-fault stalls and audio underruns are not fixed or retested by V36. Handheld sustained 30 FPS remains the validation target. Do not describe this candidate as a stability fix until the phone test passes.

## Completed V35 native-30 comparison — 2026-12-03

- User confirms preparation completed and the game still shows black areas; closed afterward for log collection. Copied the current log and environment without modifying the installed app/cache.
- Confirmed Handheld, target 30 FPS, frame generation OFF, Metal 4 ON, pool-mark skipping OFF.
- Preparation completed 10,931 pairs in 1,763.6 s (29 min 24 s): 10,543 bases built, 85 already archived, 303 left to live draws, zero reported compilation failures. “Zero failed” does not mean every possible pipeline is ready: those 303 remain outside prebuilt coverage.
- **Fault reproduced:** frame 982/fence 6640, GPU address/page fault. The same five shaders appear as in the earlier Metal-4-off/frame-generation-on run: `36c47686eec9b9a3`, `9049969788825c42`, `9d5de89b049f5915`, `83e508085c503370`, `12913f6bd859ed62`. Twelve command-buffer execution errors followed/including it. No low GPU addresses were recorded in the first failed buffer. This does not establish correct residency or identify which encoder faulted.
- **Audio:** 37 underruns / 171.0 ms of zero padding over 38,000 reported callbacks (about 190 s). The earlier run was longer and had different scenes/settings; do not claim a controlled improvement from the raw totals.
- **Conclusion:** the fault persists with the intended pipeline path and without frame generation. V36's stamp fixes do not claim to resolve it; importing V36 merely to retest black areas is unnecessary. Next diagnostic should distinguish the three compute kernels from the render pass and trace their actual buffer lifetimes/residency around the failing submission, without globally splitting every draw or deleting caches.
- Raw logs remain local; only this sanitized summary is shared. V36 remains copied to Strata's Files folder, not imported by this agent. Next numbered build is V37.

## V37 — targeted fault isolation and background shader loading (2026-12-03)

- **Reference reviewed:** [Bad-Man-Will-Cry-5](https://github.com/huzaifahshahid71-ops/Bad-Man-Will-Cry-5), commit `fde6b15803a3fce35fe311ebc62fdae0eac68111` (MIT). Its DMC5 note reports a fill-kernel race improved by full compute ordering. PRAGMATA already implements that diagnostic switch, so it was tested without copying DMC5's game-specific data or changing the shader chain.
- **Ordering comparison on existing V35:** `DM_NVN_DISPATCH_BARRIER=full`, handheld/native 30, frame generation off. User reports slightly improved pacing but black areas persist. The copied log reproduces the same five-shader GPU page fault at frame 818/fence 5462, with 12 command-buffer errors. Audio reports total zero underruns in the collected snapshot. Different scene/run lengths prevent a controlled audio-performance claim. The ordering change alone does not fix the fault.
- **Adapted background loading:** speculative pipeline descriptors are made on their workers instead of loading variant libraries on the submit thread. A real draw reaching a still-queued prediction builds/takes it immediately, and the canceled worker cannot build it twice. Program-library prefetch uses separate bounded user-initiated queues instead of sitting behind utility pipeline compiles. Every required draw remains rendered; no async draw skipping is enabled.
- **Bounded GPU-fault diagnostic:** `DM_NVN_ISOLATE_CS` accepts up to eight exact shader keys. For each selected key, only its first dispatch per frame is bracketed by command-buffer boundaries, optionally restricted by `DM_NVN_ISOLATE_FROM/TO`. No GPU work is skipped and no CPU completion wait is added. This isolates the three compute kernels from each other and the render pair, instead of globally splitting every draw/dispatch (the earlier allocator-heavy experiment).
- **Diagnostic preset:** `v25/env-v37-diagnostic.txt`, copied to the phone's existing `env.txt` for its next launch. It retains the alias, handheld/native-30 baseline, full compute ordering and marked-pool mode, selects the three suspect compute keys for frames 600–1800, and enables weak-reference residency checks. This capture changes scheduling and is not a sustained-FPS benchmark. The pre-diagnostic environment and logs are preserved locally.
- **Validation:** pending-pipeline tests 103 checks (including immediate take/canceled-worker regression), background archive lookup 17, lookup waits 9, raw-memory table 29, pool retirement 18, bounded isolation 16 real-GPU checks; all passed. The 16-check isolation fixture also passes with the separate encoding thread used on iPhone. Launcher settings: 17 tests passed. Other game inputs were unavailable for five-game route regressions. No shader-chain change; archive caches retained.
- **Package:** unsigned `Pragmata-V37.ipa`, separate RomFS, no bundled offline pipeline archive. All ZIP CRCs passed; 4,202,713,003 bytes, SHA-256 `8ad09ec1d0ab151635d1ccf3b27f8c512665e0996f86ab55ecc8c9efa16e36f4`. Copied successfully to Files → Strata → `Pragmata-V37.ipa`; no installation or launch was performed. Next build V38.
- **Open:** the actual address-fault mechanism and full-scene sustained 30 FPS are still unverified. Do not label V37 a confirmed rendering fix. Its performance improvements need phone measurement, and the first isolated fault will determine the next correction.

## V37 first phone result — 2026-12-03

- User reports a fully black screen with a 30 FPS counter after preparation; no successful title or gameplay rendering established for V37.
- Cache recheck completed in 352.3 s: 0 bases rebuilt, 10,628 already archived, 303 left to draws, zero failures. The old V35 stamp lacked pool-mark variant coverage; V37 wrote the new marked-only stamp after completion. The initial 3,000 archived lookups took 5 s, later lookups were slower. This was cache loading/validation, not recompilation. No archive invalidation warnings were present.
- The collected black-screen log reaches at least frame 2,700 with recurring render/compute passes and no GPU address fault or missing-residency warning. Only the raw-memory kernel among the selected keys is shown in the isolation messages. It does not reproduce the previous five-shader movie fault and does not prove rendering correct.
- Restored the pre-isolation environment by file copy (full compute ordering, native handheld 30; removed isolation and residency-check variables). User was asked to fully close/reopen V37 and report whether logos/menu appear. No IPA reimport, cache deletion or remote launch was performed. Need the normal-settings result before attributing this new black screen to a code change or to the diagnostics.

## V37 normal-settings gameplay and spreading blackness — 2026-12-03

- User reopened with isolation/residency diagnostics removed, entered gameplay and reached the affected area. Current log reaches frame 4,585 with zero recorded command-buffer faults; black rendering can therefore occur without the earlier page-fault report. This single run does not establish the intermittent GPU fault fixed.
- Preparation took 0.28 s with zero bases compiled and no bulk prebuild. The completed V37 stamp correctly skipped the expensive pair-validation pass on this launch.
- User describes a spreading void: the scene is present, then everything becomes black. A non-finite lighting/post-processing value propagating through history buffers is a hypothesis, not a confirmed cause. Frame timing is still uneven (one 300-frame window GPU p95 50.48 ms); do not claim stable full-scene 30 FPS.
- Launcher texture saver is enabled with strength 2: it removes two finest mip levels on eligible textures. It does NOT cap the retained chain to two levels. No texture-quality setting was changed.
- Next launch preset copies only diagnostic keys into the preserved native handheld-30/full-ordering environment: `DM_NVN_MAGSCAN=scan-only:60:1000000000` and `DM_NVN_PASSDUMP=every:120`. The fake fragment key matches no game shader; phase remains normal for the test, so no shader draws are dropped/replaced. Render-target scans check non-finite values every 60 frames, with binding/pass logs on alternating scan frames. This may hitch and is not an FPS benchmark.
- User asked to reopen the existing V37, visit the same area and close shortly after blackness spreads. Collect fresh log before changing settings. No new IPA, cache deletion or remote launch performed. Raw logs remain local. Next numbered build remains V38.

## V37 sampled colour scan — 2026-12-03

- Completed scan-only run, collected after user reported done. Log contains no GPU command-buffer errors and 21 magenta-pattern notices; every notice reports zero non-finite pixels. No non-finite anomaly was reported in supported sampled colour attachments. This does not support the NaN/infinity propagation hypothesis, and is not proof about unscanned formats, transient values or vertex data.
- Do not implement a speculative float clamp or texture-quality reduction from that hypothesis. No such code/settings change was made.
- Staged a lighter visual capture for the existing V37: four presented-frame PNGs at frames 900/1200/1500/1800, `v37_scene_%d.png`, and pass bindings at frame 1500. MAGSCAN/isolation/residency diagnostics are removed. User asked to enter same area promptly, play for about 70 s after rendering starts, then close and report done. Last copied log still belonged to the previous scan, so the new image run has not yet been observed.
- Next action: copy the four PNGs and new log from guest Documents, inspect actual void progression and relate it to the recorded pass/geometry/shader data. No new build is justified before this evidence. Next build number remains V38; caches and alias setting retained.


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
