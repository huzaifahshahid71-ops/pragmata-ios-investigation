# V25 track: queue-stall fix over Guy with a Kid on His Back V25

This track continues the investigation on cheemu21's V25 line instead of the older nxnative checkpoint at the repository root. The root `UPSTREAM.json` / `patches/current.patch` checkpoint is unchanged and still reconstructs with `tools/bootstrap.py`.

## Reconstruct

```sh
git clone https://github.com/cheemu21/guy-with-a-kid-on-his-back.git work/guy-v25
cd work/guy-v25
git checkout 6e3855c1dd3ff198f7a24cdd581641c23b3da5e7
git apply ../../v25/queuefix.patch
```

Check the patch first with `shasum -a 256 v25/queuefix.patch` against `patch_sha256` in `v25/UPSTREAM.json`. `work/` is ignored. Build as the V25 README describes (`scripts/build_ipa_from_nsp.py <your .nup> --platform ios --romfs separate`, Python 3.14, Xcode 27.2 with Metal 32023.922.4).

## What the patch changes

- `dm/gfx/nvn/nvn_mtl.m`
  - **Queue group cap (`DM_LOOP_GROUPS`, default 16):** PRAGMATA's persistent queue kernels `12a52b683eec95c1`, `251426e9d44fd558`, `a39d5e8748386dea` and `8c48c7ffd257c63d` launch at most 16 threadgroups per direct 1D dispatch instead of 128. `DM_LOOP_GROUPS=0` restores the game's count; `DM_LOOP_GROUPS_KEYS` replaces the kernel list.
  - **Loop-cap diagnostic (`DM_LOOP_DIAG=1`, off by default):** on a loop cap hit, logs `[loopdiag]` lines with each bounded storage binding (guest address, holding Metal buffer, words before and after the address, words 0-3 and 512-515 at completion) and every dispatch of the kernel in that submission (group counts, and s0/s1 counter words at encode).
- `dm/games/0400C76024710000/pso_manifest.tsv`: 1,672 prewarm rows (915 S, 484 R, 233 C, 40 M) recorded on an iPhone 17 Pro, shipped so a fresh install builds them before the first frame. The build uses a derived profile copied at the shader split (`<build>/profile/0400C76024710000/`); a manifest edit after that split must be copied there too.

See [QUEUE-STALL.md](QUEUE-STALL.md) for the evidence and the open problems.
