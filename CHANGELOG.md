# Checkpoints

## 2026-11-30 — V32–V35: hidden surface removal and a shareable build

`v25/V35.patch` (V25 to V35); `VERSIONS.md` lists V32–V35.

- **V32:** upstream's pool-read-mark specialization, adapted. The archive holds both variants, under the new chain `d276e3d59713`.
- **V33:** a two-chip archive attempt, stopped for size.
- **V34:** a shareable build with no archive, which stalled in play.
- **V35:** shareable (4.2 GB), with the phone building the recorded pairs' bases on first launch.
- **Also added:** `env-hsr-on.txt` / `env-hsr-off.txt` for A/B testing.
- **Not tested on the phone yet;** V31 stays the last tested build.

## 2026-11-30 — V31 and the version timeline

`v25/V31.patch` (V25 to V31) and `v25/app-env.txt`; `VERSIONS.md` lists V26–V31 with each version's changes and results. V31: an A19 Pro pipeline archive limited to the recorded shader pairs (1.65 GB), `draw_barriers game` and `pso_mtl4 on` by default, the address-space setting baked in. Handheld holds about 30 fps on an iPhone 17 Pro with no pipeline hitches. `queuefix.patch` is kept as V29.

## 2026-11-29 — V25 track: queue-stall fix

New `v25/` track over cheemu21/guy-with-a-kid-on-his-back `6e3855c`: `queuefix.patch` (queue kernels capped at 16 threadgroups by default, `DM_LOOP_GROUPS`; an off-by-default loop-cap diagnostic, `DM_LOOP_DIAG`; 1,672 recorded prewarm pipelines), its base record and the investigation write-up. Measured on an iPhone 17 Pro: the worst GPU frame in play went from 330–675 ms to 99 ms. Raw logs, shader sources, IPAs and device identifiers excluded. The root nxnative checkpoint is unchanged.

## 2026-11-14 — initial private team handoff

Pinned upstream revision plus complete current tracked/untracked source delta, portable build/bootstrap/export helpers, corrected flight decoder and five tests. Sanitized investigation history and current state added. Game files, generated shaders, captures, device identifiers and signing material excluded. No new runtime/rendering fix is claimed.
