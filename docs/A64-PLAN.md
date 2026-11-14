# 64-bit image atomics (SURED.MIN/MAX.U64) — plan and parked work

## Why
330 PRAGMATA shaders (307 compute, 23 pixel) each contain exactly one SURED.MAX.U64 on a 2D image: a visibility buffer. They fail to translate today
("SURED form 0110e400"). Two of them (26166d37ed56d6bb, 3bc957e2739551e7) are requested in the opening scene and are missing at runtime.

## Verified
- Metal: `texture2d<ulong, access::read_write>.atomic_max(uint2, ulong)` compiles for macOS and iOS (metal3.1), and a GPU test on this M5
  (MTLGPUFamilyApple9 = yes) gave correct results on an RG32Uint texture with MTLTextureUsageShaderAtomic: 16/16 texels. Word order is R = low 32, G = high 32.
  Test: /private/tmp/claude-501/a64/run.m (temporary).
- Translator draft (parked in a64-stash/, built once as build/xlate-a64): emits an R64Uint image (SPIR-V R64ui, Int64ImageEXT,
  SPV_EXT_shader_image_int64) and OpAtomicUMax of (hi<<32|lo). The SURED from 26166d37ed56d6bb translated OK.
- The pinned SPIRV-Cross (vulkan-sdk-1.4.363.0) throws "MSL currently does not support 64-bit atomics" on it.

## Parked pieces
1. a64-stash/: complete edited copies of TextureFormat.cs, Instructions/InstEmitSurface.cs, Instructions/InstEmitAmpereMem.cs,
   CodeGen/Spirv/Declarations.cs, CodeGen/Spirv/Instructions.cs (Ryujinx.Graphics.Shader), nvn_refl.m/.h. NOTE: InstEmitAmpereMem.cs in the stash
   also contains the 0xf66/0xf6f/0x3a9 changes, which are already in the tree. Copy it back only together with the others.
2. spirv-cross-msl-64bit-texture-atomics.patch: 18 lines in CompilerMSL::emit_atomic_func_op. A native image UMax/UMin of a 64-bit uint becomes
   `img.atomic_max(coord, value);` (result 0ul); everything else still throws.
   Building it was blocked by the tool permission check in the Claude session. **The user must approve**: building a patched SPIRV-Cross
   and changing spirv_cross_bin/build.sh to apply the patch (a policy change: today it is pure pinned upstream).
3. pending-atomic64-dmsh_build.txt: one line for dmsh_build.py marking `atomic64` on ulong image slots.
4. Host (not written yet), nvn_mtl.m: on GPUs that support Apple9, give RG32Uint shader-writable images MTLTextureUsageShaderAtomic
   (img_usage / tex_atomic_capable / pf_r32i); img_atomic_ok for atom==2 requires RG32Uint; dummy_img_atomic gets an RG32Uint variant; and in nvn_refl.m,
   dummy_kind maps "<ulong" to NVN_DPF_UINT.

## Order once approved
Patch and build SPIRV-Cross (build.sh + patch), restore a64-stash, apply 3 and 4, add tests (translator SPIR-V, reflection, GPU), then
tool_lock --update-lock, dmsh_chain --header, chain tests, and a full build.
