# Checkpoints

## 2026-11-29 — V25 track: queue-stall fix

New `v25/` track over cheemu21/guy-with-a-kid-on-his-back `6e3855c`: `queuefix.patch` (queue kernels capped at 16 threadgroups by default, `DM_LOOP_GROUPS`; an off-by-default loop-cap diagnostic, `DM_LOOP_DIAG`; 1,672 recorded prewarm pipelines), its base record and the investigation write-up. Measured on an iPhone 17 Pro: the worst GPU frame in play went from 330–675 ms to 99 ms. Raw logs, shader sources, IPAs and device identifiers excluded. The root nxnative checkpoint is unchanged.

## 2026-11-14 — initial private team handoff

Pinned upstream revision plus complete current tracked/untracked source delta, portable build/bootstrap/export helpers, corrected flight decoder and five tests. Sanitized investigation history and current state added. Game files, generated shaders, captures, device identifiers and signing material excluded. No new runtime/rendering fix is claimed.
