# The 330 ms GPU stalls in play: persistent queue kernels without forward progress

Tested on an iPhone 17 Pro (A19 Pro, 12 GB), iOS 27.2, Strata/LiveContainer with JIT off, V25 source at `6e3855c` plus `queuefix.patch`, shader chain `63853cc4c4e3`, 2026-11-29. Handheld mode unless stated. Raw logs are not committed; the numbers below are taken from them.

## Before

- Boot needs `DM_ALIAS_SIZE=0xC00000000` in the game's `Documents/env.txt` (under LiveContainer: the nested guest container that holds `RomFS.img`). Without it: `SIGSEGV` at `0x10`, `main+0x788f0`, about 1 s after `nnMain`, with `guest AS … +0x140000000` in the log. Already documented in the V25 game README.
- Handheld play: GPU p50 23–27 ms, but frames of **330–440 ms** (up to 675 ms) every few frames. Looking forward gave 2–3 fps on screen, looking down 35–40.
- `DM_NVN_GPUPROF` caught one: a 3-dispatch compute encoder that normally takes about 0.2 ms took **333 ms**, with 13 ms of rendering in the same frame.
- `[RED] loop cap hit` for four kernels, each at its outer `do { … } while (true)` loop with no barrier: `12a52b683eec95c1` site 12, `251426e9d44fd558` site 13, `a39d5e8748386dea` site 10, `8c48c7ffd257c63d` site 19. All have 32-thread groups. They are persistent work queues: work is taken with `atomic_fetch_add` on s0, ring entries are s1[0..511] (`& 2044`), and the pending count is s1[513]; the loop ends when that count reaches 0.

## Ruled out

- **GPU memory pressure:** footprint about 1.3 GB, headroom about 6.8 GB in the same runs.
- **Storage binding cut at a pool end:** both queue buffers start near the end of 4 MiB memory pools (s0 has 192 words to the end, s1 704), and the host bounds each `SBUFQ` binding by its holding Metal buffer (`sblen_put`). But the kernels read s0 only at `c1.x + 0…108` bytes (its header changes every submission, so `c1.x` is about 0) and s1 at words 0–513, so both fit.
- **Group ID or grid-size partitioning:** none of the four kernels reads `gl_WorkGroupID`, `gl_NumWorkGroups` or the global invocation ID.

## Evidence for the cause

`DM_LOOP_DIAG=1`: every capped dispatch is a direct **128×1×1** dispatch of 32-thread groups, three in a row per submission; the s1 counter words 512–515 are 0 at encode. The kernels are about 8,600 lines of MSL, so far fewer than 128 such groups are likely to be resident on the A19 Pro's 6 GPU cores at once. Groups that spin waiting for work that unscheduled groups would add never see it, and each dispatch runs until the 2^18-check containment cap.

## Fix and result

`DM_LOOP_GROUPS=16` (now the default) launches 16 groups per dispatch, 48 for the three. About 12 minutes of play: the **worst GPU frame was 99 ms** (before: 330–675 ms), GPU p50 27–43 ms, and the user saw nothing missing. It "ran great" by the user's report. A few loop cap hits remained, all inside one burst around a GPU fault (below).

Limits: 16 is one tested value, not a measured occupancy bound; it was not compared against 8, 32 or 64. This is a mitigation of the forward-progress assumption, not proof that no other kernel shares it. Upstream's docs (`docs/reference/shaders.md`, *Compute loops that outlive the process*, issue seedds/nxnative#2664) describe PRAGMATA's persistent queue kernels polling shared counters with the cause open; this result is a candidate answer to offer there.

## Still open

1. **Pipeline compiles at first use** cause every frame of 0.4–5.1 s (100–400 ms per pipeline; e.g. 8 pipelines, 5.1 s). `DM_PSO_MTL4=0` is the iOS default, so hybrid pipelines are off and a draw waits. The launcher's *Metal 4 pipelines* switch is untested with PRAGMATA on an iPhone. A pipeline archive for applegpu_g18p (`--gpu g18p`) would need it on.
2. **GPU time in play is 27–43 ms against a 33 ms budget** at 30 fps, so frame generation shows 20–60 fps. The test phone started every late run at thermal state 2, so part of this is throttling. Largest passes at 640×360: the G-buffer pass about 10 ms, the depth pre-pass about 6 ms.
3. **GPU address faults** (`kIOGPUCommandBufferCallbackErrorPageFault`) at about 54 s, around a movie, in 2 of the 5 runs that got that far (both on patched builds); the one unmodified-V25 run that reached play had a GPU error/recovery too (innocent-victim command buffers only), and the V25 README lists a title-movie address fault as known. Recovery then slows the game for a while.
4. **Corrupted loop-cap hit records:** one burst of about 50 `[RED] loop cap hit` lines with impossible site numbers (0, 262144, 3236755200), consistent with the 16-byte hit records in the per-submission arena being overwritten before readback. If the shared abort word is overwritten too, contained loops could stop early. Not investigated.
5. **Frame Gen in the launcher** unlocks only after the Frame Rate node is tapped to 30; this confused testing but works as designed.
