# PR #1407 comparison checkpoint

Source: https://github.com/seedds/nxnative/pull/1407
Reviewed snapshot: 6fd13a373bfc4682a557e2d8b0506c83c628105f
Separate checkout: vendor/nxnative-pr1407
Original modified checkout: vendor/nxnative (unchanged by this review).

## Relevant changes

- NVN2 mesh/task rendering and indirect mesh draw records.
- Sparse memory mapping and GPU resource lifetime fixes; latest large-pool lookup fix is present at nvn_mtl.m pool_run.
- Deferred pool-table replacement, upload staging limits, texture retirement and residency fixes.
- New matching shader translation chain: 02c66797f210. Existing d172a89ecf48 libraries cannot be used with this host as a matched build.
- Tool lock requests Metal 32023.922.4, matching our installed selected Metal toolchain. Translator and SPIRV-Cross binaries still require verification/build.

## Limits of the reported success

PR discussion reports Mac gameplay around 38 FPS, but with private guarded shader libraries. The public source alone is not established as reproducing that run. The checked-in game note is older than the latest comments and still describes skipped kernels and opening rendering problems. No iPhone launch/performance is verified.

The author independently observes an effect scratch block containing stale float bits before initialization. This resembles our invalid indirect-dispatch evidence; it does not establish an identical root cause. Do not import per-kernel clamps or skips as a root fix.

## Local evidence retained

The bounded CPU hardware write-watch completed with zero writes during its 40-second watch window. It does not exclude earlier writes or GPU writes. Logs remain under the game build manual-run folder.

## Safe next experiment

1. Build/check the PR translator and host in the isolated checkout.
2. Use a distinct external build folder via --work-dir; preserve existing extraction and libraries. Review cache deletion behavior before reuse.
3. Rebuild matching shader libraries, including fresh shader discovery (the PR reports 36,779 rather than the old 36,514).
4. Run bounded diagnostics without private clamps/skips, then compare the first actual failure. Mac remains only a diagnostic step toward iOS.

No new PR-based host or shader build has run yet. No original packages were modified.

## Comparison update
Bundled tool lock passed; host built; sparse-memory test56/56and chain tests17/17passed. New executable rewrites complete. Startup selection expanded486observedkeys to6,660and allcompiled. Two bounded runs rendered setup without GPU watchdog, but initial setup remains in progress and two missing keys were found. See STATUS.md latest checkpoint for exact keys and continuation. No title/gameplay/iPhone claim.
