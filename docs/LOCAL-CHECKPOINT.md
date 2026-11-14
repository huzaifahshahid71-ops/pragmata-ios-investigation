# PRAGMATA — paused at user request, 2026-11-12

Resume from this file and STATUS.md latest entries. Do not repeat old diagnostics blindly.

## Current result
- iPhone Diagnostic0.7: some artwork missing, title roughly17–24FPS, opening falls to0–2FPS; MetalHUD canreport~33FPS/~30–40ms. Counter disagreement unresolved. Repeated GPU Hang -> recovery -> GPUaccessrevoked -> fatal exit. No playable phone gameplay verified.
- Shader library chain02c66797f210, partial iOSlibrary ios-observed-nov12-r4,1858entries. Added2missingtitlekeys then8openingkeys plusrelatedshadergroupoutputs. Fullshaderbuild stillnotcomplete; nofullstamp fabricated.
- No working render-resolution slider. One logged scaler640x360->1280x720 doesnotprove everypasssize; userHUD says1600x900. Do not expose no-opslider or assert whole-game360p.

## Phone state (preserve data)
- iPhone16Pro UDID<DEVICE_UDID>; Strata com.kdt.livecontainer.<SIGNING_TEAM>.
- Guest apporg.nxnative.0400c76024710000; guestdata<GUEST_DATA_UUID>.
- ExistingDiagnostic0.7, JITdisabled. RomFS13,811,265,696bytes alreadyinDocuments/romfs.img; do NOT retransfer/delete. Savesunchanged.
- CurrentDocuments/env.txt: alias40GiB(0xa00000000), FLIGHTREC8192,SNAPN8192,SNAP2,absoluteFLIGHTREC_DIR andPOOLDUMP=pools-culling.tsv,mip_skip0. Bundle retainsGMEM_RES0,XQ_EVENTS1,CPUPROF1,WAITS1,CAPTURE_RECOVERY1. NormalMetalFX restored; CUT/CUT_BUSY overridesremoved.
- Original48GiBenv backup: session2-artifacts/iphone-0.7-crash/env-before-isolation.txt. Othercomparisonenv at iphone-0.7-alias40/env.txt.

## Experiments and limits
1. Mip reductiondisabled: textures stillmissing. Not solecause.
2. Two missing shadersadded: partialartworkrestored; notcompletefix.
3. Uploadprofiling: conversionusually<3ms; large0.5–2.1sdelays specificallyup_begin/uploadslot, notstagingallocation/res_add. GPUerrorcomesfirst in manyruns, so delaycanbeaftermath.
4. CUT1/CUT_BUSY0: earlyMetalassert Failed to allocateIOGPUDeviceShmem at~31s, beforeusefulhangisolation. Removed/restored; do NOTrepeat.
5. Alias48->40GiB: Mac45sstartupcheckfits measured38.41GiBhigh-water; phonecapturedlogs noVAresevefailuresafterchange, butGPUhangpersists. Notlate-gamecapacityproof; doesn'treducephysicalRAMpool.
6. MetalFXoff/bilinear: sameGPUhang, thenGPUaccessrevoked. Restorednormalupscaler. Notnecessarycause.
7. LatestSNAP2run: allrecordedculling12a52b683eec95c1hascompletionevidence; notestablisheduniversalculprit. Render/resourcepath remainsopen.
8. GMEM_RES1 previouslyfrozewholephoneatframe0 under0.4/48GiBalias. Do NOTrepeatblindly. GMEM_RES0isdiagnosticandallowsnonresidentraw-tablebuffers; correctnessrisk remainsunresolved.

## Most useful artifacts
- session2-artifacts/iphone-0.7-culling/: latestcomplete collection log,pools.tsv,all6pid1549flightfiles,decoded.txt,FINDINGS,checksums. Pool1629entries:66resident1563nonresident; countsarenotphysicalRAMmeasurement.
- iphone-0.7-crash/: pid1142original07crash +decoded-corrected.txt.
- iphone-0.7-bilinear/: pid1457bypasscrash +decoded-corrected.txt.
- iphone-0.7-isolated-crash/: smallbatchdriverallocationfailure.
- iphone-0.7-alias40/: smallerreservationrunlog/env.
- flight_decode.py +flight_marks.py: FIXEDreader. MARKS1storespreviousDISPATCHserial; drawscreategaps. MARKS2usesownslotend. Fiveunittestsin test_flight_marks.py pass. Captureuptimecannotorderacrossreboots; automaticselectionnowpicksmostrecentfile'sPIDfirst. PreferexplicitFLIGHT_JSON.
- analyze_culling_flight.py andinspect_culling_inputs.py areofflineanalysishelpers. Poolownershipdoesnotproveresidencyatdispatch; snapshotiserrorcallbacktime.

## Next useful work
- Re-readlatestcberrcapture withcorrectedreader; do not nameculpritsolelyfromlastmissingmark. Latestfailedfence44025/frame3395has63renderpasses,552compute,537starts/537completionreferencesbutdifferentmembers.
- Investigate raw-global-table residency andsparsevirtual->physicalmapping semantics; bothmeshterrainandcullingusegmem_map. Needrootfix, notblindlyskipkernels/reducecap/turnresidencyallonphone.
- Avoid more usertests untilspecificfalsifiablechange/capturegap identified.

## Repository precautions
- vendor/nxnative-pr1407 isINTENTIONALLYdirty withCodex+Claudechanges. Claude patchalreadyapplied; reverseapplycheckpassed. Neverreset/clean/reapplypatch.
- Preserveoldvendor/nxnative, originalNUP/extractedinputs,shaderlibraries andlastdiagnosticIPA.
- No commits orpublishingauthorized. No sourceeditsunder sources/.
- Currentunsigned0.7built/validated. No newruntimefixclaimed. DocsLinkscheckpassed; fullDocssuitehas2existingfailures(gallerymismatch,05-debugginglength).
- Userasksstop/checkpointnow. Workpaused; no backgroundbuild/processleftbythischeckpoint. LastboundedMacprobecompletedexit0.
