# Indexed NVN2 compute constants — 2026-11-06

## Root cause and evidence

NVN2 control +0xa9..+0xb0 holds eight byte-sized push-bank word counts. The old reader used only +0xa9, placing all later resource tables too early whenever another bank had data. In PRAGMATA, 5,889 of 6,848 compute programs use bank 1. The maximum bank sizes observed are 56 bytes (bank 0) and 256 bytes (bank 1).

Layout: 16-byte system header; banks 0..7, each rounded independently to 16 bytes; uniform-buffer rows (16 bytes each); storage-buffer rows (16 bytes each); combined-texture, separate-texture, separate-sampler and image handle rows (8 bytes each). The resulting extent equals the control's declared c0 length in all 6,848 programs. See compute-layout-validation.json and the read-only helper verify_compute_layouts.py.

The runtime trace compute-bind-trace.log (beside the original package) shows the previously failing b7e677aa664566c0 program receiving addresses and lengths through push bank 1, with no SSBO binds. Its original shader loads c0[0x10] and c0[0x20]. With only bank 0 counted, these became image-table words at c2[0x120]/c2[0x130] and failed storage reflection. With all banks counted, they become bank 25 byte offsets 0/16, matching the supplied descriptor addresses.

## Change

The extractor carries all eight push-bank sizes into the translator; it validates the full c0 extent instead of guessing. The translator maps packed ranges to distinct constant banks 24..31, then starts the resource tables after all push banks. Legacy five/seven-field synthetic jobs retain their original single-bank interpretation.

Reflection has a separate sbuf_push kind. The runtime obtains its address from the indexed push data, checks its mapped GPU pool and uses the existing indirect-buffer binding path. Invalid bank/offset metadata is rejected. Pending uniform updates land conservatively; compute-hoisting shortcuts reject these indirect accesses rather than assuming a fixed buffer slot.

## Validation and limits

- Original isolated program translates; both address-source assertions pass (bank 25, offsets 0/16, read-only/write flags preserved).
- 79 Ampere instruction/layout checks passed.
- 58 reflection checks passed; two old external Wonder sample files were absent and their checks skipped.
- 17 chain checks passed.
- Full chain 1dd325b72cf1 passed the earlier runtime stall, reached the title menu and opening credits. Rendering remains incomplete, and a later GPU stall prevents gameplay verification. CSMTEST rendering equivalence and other unsupported shader instructions remain open.
- No other local Switch game input is available for real cross-game regression; no claim those games were tested.

The diagnostic host also has opt-in bounded DM_NVN_COMPUTE_BIND_TRACE logging, disabled by default. Mac diagnostic builds honor DM_PSO_PREBUILD=0, avoiding an unnecessary all-pairs prebuild while investigating correctness.
