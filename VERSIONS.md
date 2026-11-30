# Versions after V25

Builds made in this repository's investigation on top of cheemu21's [Guy with a Kid on His Back](https://github.com/cheemu21/guy-with-a-kid-on-his-back) V25 (`6e3855c`), numbered on from it. Every one was built on an Apple M5 MacBook Pro (Xcode 27.2, Metal 32023.922.4, shader chain `63853cc4c4e3`) and tested on an **iPhone 17 Pro** (A19 Pro, 12 GB, iOS 27.2, Strata with JIT off) in handheld mode unless stated. The IPAs themselves are not published; the source changes are in [`v25/`](v25/README.md).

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

## V32 — hidden surface removal (in progress)

- Port of upstream nxnative `c0fdbda57d` (2026-11-28). Every pixel shader that reads the game's texture pools writes a read mark to memory (`dm_pool_mark`, 95,953 calls in PRAGMATA's library), and that write turns off the GPU's hidden surface removal. A function constant compiles the mark out on steady frames, keeping it at startup, during streaming and in periodic probes.
- On Cyberpunk 2077 upstream measured the G-buffer pass 43 % faster. The target here is docked play at 30 fps and faster cutscenes.
- A shader chain change, so every shader and the archive are rebuilt.

## Still open after V31

- Docked and cutscenes above the 33 ms budget (V32 targets this).
- A true full screen (game-code patches).
- The GPU address fault at a movie start (random, recovered).
- Corrupted loop-cap hit records in one burst (see [v25/QUEUE-STALL.md](v25/QUEUE-STALL.md)).
