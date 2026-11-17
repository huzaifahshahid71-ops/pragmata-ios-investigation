# Build inputs and reproducibility boundaries

This is a source checkpoint, not a copy of the original 50+ GB development environment. A teammate on a different Mac must install the pinned upstream tool requirements and regenerate game-derived inputs. They need a compatible Apple Silicon Mac/Xcode/Metal toolchain and their own matching game package.

After `tools/bootstrap.py`, use the reconstructed upstream `scripts/build_ipa_from_nsp.py --help` and `docs/development.md` for package extraction and module/shader generation. Choose an external work directory with enough space. Supply title/version/build IDs matching `UPSTREAM.json`. The profile under `profile/` includes current settings; generated shader maps, facts, extent tables and pipeline manifests must be regenerated beside it locally. Those metadata/generated files were not copied from the original game build into this repository.

Since 2026-11-16 the source expects chain `658e48cd6bf7` (upstream main plus the loop guard); the old base used chain `02c66797f210`, and its libraries and the ARTIFACTS.md ZIP do not match this runtime. Check the reconstructed `dm/gfx/tools/dmsh_chain.lock` and tool fingerprint checks; do not edit the lock merely to bypass a mismatch. Regenerate matching shaders if a tool changes. Do not mix old libraries from chains `d172a89ecf48` or other revisions with this runtime.

To package a diagnostic from already regenerated local inputs:

```sh
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
# Select the matching installed Metal toolchain, if needed:
export TOOLCHAINS=com.apple.dt.toolchain.Metal.32023.922.4
python3 tools/build_diagnostic.py \
  --work /path/to/game-work \
  --patched /path/to/patched_v196608 \
  --romfs /path/to/RomFS.img \
  --ios-shaders /path/to/ios-library-parent \
  --env-file /path/to/reviewed-diagnostic.env \
  --output /path/to/PRAGMATA-Diagnostic-Unsigned.ipa
```

`--ios-shaders` contains `b-<matching-chain>.img` or its library folder. The wrapper explicitly permits a **partial diagnostic**, excludes RomFS from the IPA and does not supply personal signing credentials. It does not generate missing modules or shaders. Supply the original game image separately to the test guest, and keep JIT disabled for the same comparison path. Use your own guest/container paths; preserve existing data when replacing a diagnostic.

Do not bundle the last device's absolute recorder paths. Configure flight/pool report paths inside your guest Documents. Raw captures can contain game bytes and user/device information, so review any separately shared diagnostic before transmission.
