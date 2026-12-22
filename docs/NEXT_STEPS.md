# Development Handoff — Daily English

Date: 2026-12-20

## Accepted work

- PR #1 merged: V8 Piper runner bootstrap fix.
- Merge commit: 99de33068a6d4b17a2c1cc69cae2650dbaf6a4bb.
- PR CI run: 50630318343 — success.
- V8 artifact: airport-v8, artifact ID 17367463738.
- Measured output: 19.36s, 1920x1080, 25fps, H.264/AAC, 1,750,929 bytes; render + verification 54.23s.
- Piper voices: en_US-lessac-medium and en_US-amy-medium.
- Remaining V8 limitations: amplitude-driven rather than phoneme-aligned lipsync; listen/voice quality review and model license review pending; animation visual review pending.

## Next product milestone

Start Daily English course data foundation. Do not build IELTS-only flows.

### First pilot
- Track: Daily English A1–A2.
- Scenario: Airport check-in.
- Lesson units: greetings, passport, checked baggage, seat preference, boarding pass.
- Deliverables: versioned lesson JSON schema, one reviewed pilot lesson, vocabulary and phrase metadata, bilingual subtitle segments, comprehension quiz, pronunciation/audio metadata, validation tests.
- Keep English dialogue authoritative; translations are locale-specific resources.
- Do not copy proprietary exam materials or claim official exam endorsement.

### Follow-up
1. Add restaurant and hotel lesson packs.
2. Build reusable lesson validation and rendering adapters.
3. Improve phoneme-level lip sync.
4. Review Piper voice licenses and audio quality before commercial release.
5. Separate visual acceptance from CI technical success.

## Execution rules
- Feature branch + PR; do not work directly on main.
- Query real CI and inspect job logs.
- On failure, fix and update the same PR; on success, merge and update progress/handoff.
- Never claim tests or visual review that have not occurred.


## Accepted Daily English foundation — 2026-12-20

- PR #2 merged (merge commit 478420f1007aeaf9845ba1a1e61560f51c6c5bb2).
- CI run 50631277156 passed.
- Actual validator output: PASS airport-check-in-a1-001: 8 dialogue lines, 5 words, 2 quiz questions.
- Current accepted scope: reusable lesson schema + A1 airport check-in sample + zh-CN dialogue translations + schema/translation/quiz validation.

## Next PR scope

- Add A1 restaurant ordering and hotel check-in lessons using the same schema.
- Add lesson-content tests for vocabulary coverage, translation completeness and valid quiz answers.
- Add a small content index/manifest so the renderer can discover lessons by track, level and scenario.
- Keep dialogue English canonical; store translations by locale.
- Validate with GitHub Actions, repair failures in the same PR, merge only after success, then update this handoff.


## Accepted scenario catalog — 2026-12-21

- PR #3 merged at 69a62504344373fa9f000e9f4279851301986c16.
- CI run 50647632051 passed after fixing the missing shared schema and airport lesson dependency on the PR branch.
- Actual validator results: airport 8 dialogue / 5 vocabulary / 2 quiz; restaurant 6 / 5 / 2; hotel 6 / 5 / 2; 3 unique manifest entries.

## Next PR: lesson JSON to video renderer

- Refactor renderer input so lesson JSON is the canonical source of dialogue, speaker, locale translations and vocabulary.
- Add CLI options for lesson path, locale, output path.
- Generate dialogue audio timeline from lesson lines and use localized subtitle text.
- Validate required speaker voices, translation completeness, output MP4 streams and duration.
- First render target: airport A1 lesson; do not claim restaurant/hotel videos until rendered and verified.
- Keep animation artwork and renderer versions backward compatible.


## Accepted Daily English audio pipeline — 2026-12-21

- PR #4 merged at 820edf643adaa6059441babd92a00c08cbe9205d.
- CI run 50650795898 passed.
- Actual output: airport A1 zh-CN; 8 dialogue lines; 8 subtitle lines; 20.54s WAV; 905,852 bytes.
- Audio SHA256: 7dacaec014e55510f6588d12cf9e4645d5ca7667ed53c239b3e4ddda5cb105c4.
- Artifact ID: 17374869863.

## Next PR: JSON-driven animated MP4 composition

- Read lesson ID, locale, audio WAV and SRT from the validated course pipeline.
- Render an airport A1 MP4 using the existing approved SVG scene/motion renderer.
- Keep English dialogue canonical and locale subtitle strings data-driven.
- Add automated checks: H.264/AAC streams, 1920x1080, 25fps, audio duration alignment, subtitle line count and full decode.
- Do not claim visual quality acceptance based only on successful encoding.


## Accepted first Daily English animated MP4 — 2026-12-21

- PR #5 merged at 3f9c2fce09a43ed4e45d4656ec1590806a515cc2.
- CI run 50659700517 succeeded; audio regression run 50659700497 succeeded.
- Actual airport A1 zh-CN MP4: 20.714 seconds, 1920x1080, 25fps, H.264/AAC, 532,181 bytes.
- 8 English dialogue lines and 8 bilingual subtitle entries verified.
- Artifact ID 17379257584.
- The SRT bug was fixed at source: subtitle records now contain actual line breaks. Absolute subtitle path is used by FFmpeg.
- Visual limitation: one still SVG scene with gentle camera movement; no line-by-line character action synchronization yet.

## Next PR: speaker-aware scene timing

- Parse lesson dialogue and generated audio timeline.
- Add per-line scene cues: active speaker, camera focus and simple character idle/speaking gestures.
- Keep subtitles and voice aligned to the same dialogue timestamps.
- Add deterministic tests for cue count, speaker mapping, timestamps and no-overlap/monotonic timing.
- Render airport A1 sample MP4 and verify streams, duration, decode and cue coverage.


## Accepted speaker cue timeline — 2026-12-21

- PR #6 merged at b440cc2a632d462cc5a032ef67e4e81cf43ca7d1.
- CI run 50662829486 succeeded.
- Actual test output: 8 cues generated; all 8 chronological speaker/camera/gesture cues passed.
- Artifact ID: 17381455071.
- Scope: cue metadata only; character full-body gestures are not yet synchronized.

## Next PR: apply speaker cues in animated scene

- Integrate scene-cues.json into the airport MP4 renderer.
- Use cue intervals to switch speaker focus and render distinct speaking/idle visual states.
- Ensure subtitle and speaker indicator intervals use the same timestamps.
- Add deterministic tests for cue-to-dialogue identity, speaker focus, cue intervals and frame-level visual changes.
- Render airport A1 MP4; verify 1080p, 25fps, H.264/AAC, full decode and artifact.
- Explicitly label the current result as prototype until visual quality is reviewed.


## Accepted speaker-synchronized video — 2026-12-21

- PR #7 merged at c5927f560ca7c1c9c9840083ae4e1742ff9ae309.
- CI run 50665785848 passed.
- Airport A1 zh-CN output: 20.36 seconds, 1920x1080, 25fps, H.264/AAC, 551,862 bytes.
- 8 dialogue lines, 8 subtitle entries and 8 speaker cues verified.
- Artifact ID: 17382033280.
- Current limitation: visible speaker labels are timed; character body motion and actual camera cuts remain unimplemented.

## Next PR: approximate mouth motion from audio envelope

- Analyze generated dialogue WAV in short frames and compute normalized RMS envelope.
- Map envelope frames to the active speaker cue.
- Produce mouth-open/closed state metadata per frame for later SVG character adapter.
- Explicitly describe as amplitude-driven approximation, not phoneme/viseme lip sync.
- Add deterministic tests for envelope bounds, cue clipping, speaker isolation and frame count.
- Preserve renderer and existing course output; do not claim visual acceptance until a rendered preview is reviewed.


## Accepted mouth-envelope metadata — 2026-12-21

- PR #8 merged at 761c6d051fa36785259c86826ae7509813024dc3.
- CI run 50668808203 passed.
- Actual output: 259 ordered 80ms frames; 146 mouth-open frames; 8 speaker cues.
- Artifact ID: 17382822871.
- Method is RMS/amplitude threshold approximation, not phoneme/viseme lip sync.

## Next PR: apply mouth states to SVG characters

- Read generated mouth-envelope frame metadata and speaker cues.
- Update the matching SVG character mouth path per frame (open/closed variants).
- Keep inactive speaker mouth in neutral state.
- Render frame-varying airport preview with existing audio/subtitles.
- Add tests that both character mouth paths change across active speaker frames, inactive character remains neutral, frame count/timebase matches audio, and MP4 decodes.
- Report this as approximate amplitude-driven mouth animation, not accurate phoneme sync.


## Accepted SVG mouth animation — 2026-12-21

- PR #9 merged at bfa65eaf32ef2d46da253f8386409f99ea3257d8.
- CI run 50671701433 passed.
- Actual MP4: 20.551s, 1920x1080, 25fps, H.264/AAC, 534,121 bytes.
- Frame count: 514; mouth-open frames: 272.
- Artifact ID: 17384885774.
- Mouth motion is RMS amplitude-driven open/closed approximation, not phoneme/viseme lip sync.

## Next PR: expressive character timing

- Derive blink events and expression states from deterministic scene cues (not random frame flicker).
- Keep the speaking character mouth animation and inactive speaker neutral.
- Add timed gesture cues per dialogue line (small nod / hand gesture only where appropriate).
- Render a short airport sample and verify frame count, event boundaries, role isolation, video decode.
- Visual acceptance remains a separate manual review; do not equate successful encoding with good animation.


## Accepted expressive cue metadata — 2026-12-21

- PR #10 merged at 45de8f996289b67351d217a2e5cf74719e5512bb.
- CI run 50674673661 passed.
- Actual result: 8 ordered blink/expression/gesture events for 3 dialogue turns.
- Workflow validated metadata only; no video artifact or visual acceptance was produced.

## Next PR: apply expressive cues to SVG animation

- Consume generated expressive cue JSON in frame renderer.
- Apply blink cues to active character eye groups.
- Apply small nod cues as a bounded head rotation; reset to neutral outside event interval.
- Keep mouth-envelope animation and speaker role isolation intact.
- Add deterministic tests for eye-state frame changes, head-angle bounds, neutral reset, event target isolation and output frame count.
- Render MP4 and verify 1080p/25fps/H.264/AAC/full decode; visual review remains separate.


## Accepted SVG expressive animation — 2026-12-21

- PR #12 merged at 8589065dbd9a354b406c7f719b4a61a75cf57e1b.
- CI run 50677626073 passed.
- Actual MP4: 20.250s, 1920x1080, 25fps, H.264/AAC, 543,617 bytes.
- 507 frames; 275 mouth-open frames; 6 blink events; 8 nod events.
- Artifact ID: 17387440071.
- Mouth animation remains RMS approximation, not phoneme lip sync.

## Next PR: speaker-timed arm and hand gestures

- Add deterministic gesture cue metadata for each speaker turn: neutral, small hand gesture, passport presentation.
- Keep gestures within the active dialogue cue interval and clamp arm rotations to safe bounds.
- Integrate cues into SVG arm/hand groups for airport scene; inactive character remains neutral.
- Add unit checks for cue ordering, role isolation, rotation bounds and gesture duration.
- Render airport MP4; verify media streams, duration, decode and artifact.
- Treat body gesture quality as pending visual review.


## Accepted arm gesture cue metadata — 2026-12-21

- PR #13 merged at 307dd516a4f51c8cd419781b4e27ed1a311b049a.
- CI run 50680576269 passed.
- Actual output: 8 speaker cues and 8 bounded arm gesture events passed.
- Artifact ID: 17387778875.
- This is cue metadata only; SVG arm deformation and visible passport transfer are not yet implemented.

## Next PR: render arm gestures and passport handoff

- Apply timed arm cue rotations to the airport SVG arm group.
- Keep rotations bounded and return the arm to neutral after each cue.
- Add a passport prop state transition between traveler and staff during the relevant cue.
- Verify no cue overlap, no out-of-range transforms and visible frame differences at cue start/end.
- Render MP4 and check 1080p/25fps/H.264/AAC/full decode; visual review remains separate.


## Accepted airport arm gesture video — 2026-12-21

- PR #14 merged at 9a500810b0d8b95865f4267da043fe7fd14a6dab.
- CI run 50686419342 passed after correcting audio/video duration truncation.
- Actual MP4: 20.6s, 1920x1080, 25fps, H.264/AAC, 574,837 bytes.
- 515 frames; 8 arm gesture events; 2 passport presentation events.
- Artifact ID: 17389649634.
- Limitation: arm rotation and staff hand reveal only; no finger grip or physical passport transfer.

## Next PR: passport prop handoff and grip cues

- Define prop ownership states: traveler-held, in-transfer, staff-held.
- Align ownership transitions to the existing passport presentation cue interval.
- Add finger/grip visual cues for both characters and hide/reveal the passport consistently.
- Validate exactly one owner at each frame, no ownership gaps/overlap, bounded hand/arm transforms and timeline ordering.
- Render airport MP4 and verify H.264/AAC, 1080p, 25fps, duration, decode and artifact.
- Visual review remains separate; avoid claiming realistic hand interaction until reviewed.


## Accepted passport handoff states — 2026-12-21

- PR #15 merged at fc9cc06730d08458588fdd4e89bcfb00b1943dc3.
- CI run 50689437102 passed.
- Actual output: 494 contiguous frame states and 2 handoff cues; exclusive ownership/grip validation passed.
- Artifact ID: 17392225495.
- Current scope is state metadata only, not rendered finger contact or visible prop travel.

## Next PR: render visible passport transfer

- Read frame-level passport ownership states.
- Move passport between traveler hand and staff receiving hand across the in-transfer phase.
- Draw restrained finger/grip cues and hide duplicate prop copies.
- Validate exactly one visible passport per frame and expected position progression.
- Render airport MP4 and verify H.264/AAC, 1080p, 25fps, frame count, duration and full decode.
- Visual realism remains pending manual review.


## Accepted visible passport transfer — 2026-12-21

- PR #16 merged at ce619421845fc265630c5b7827a1f7b1fecb9bd6.
- CI run 50695140772 passed after correcting the scene frame count to cover the complete dialogue audio.
- Actual MP4: 20.56s; audio: 20.528s; 1920x1080; 25fps; H.264/AAC; 535,332 bytes.
- 514 frames; 14 transfer frames; owner states traveler / in_transfer / staff.
- Artifact ID: 17393552761.
- Limitation: single-prop interpolation and simplified grip marks, no physically simulated fingers; visual review pending.

## Next PR: improve hand contact and finger poses

- Add deterministic finger/grip pose variants for traveler and staff around the existing passport transfer interval.
- Keep one passport prop and avoid duplicate visibility.
- Add frame-level checks for prop continuity, hand pose activation and bounded transforms.
- Render an airport MP4 preview; verify media streams, duration and decode.
- Review selected frames for clipping and alignment before calling visual acceptance.


## Accepted PR #17 — finger grip preview
- Merge: e3c9bf9da2614f79ad433f80617074dc543b85aa; CI 50700968058, job 156449507566 passed.
- 508 frames, 117 traveler grip frames, 404 staff grip frames, 13 transfer frames; 1080p25 H264/AAC; video 20.32s, source audio 20.307664s; 527616 bytes; artifact 17396551146.
- Audio truncation regression corrected. Stylized grip overlays only; visual review pending.
- Next: integrate mouth, blink, nod, arm and prop animation in one renderer, with full audio coverage and regression checks.


## Accepted PR #18 — unified airport animation
- Merge 8c8e1b220aa1d8049c6636f7ce11364433e31729; CI 50704104247 job 156459505935 success.
- 502 frames, mouth 264, blink 18, nod 48, arm 40, transfer 12; video 20.08s, source audio 20.063855s; 1080p25 H264/AAC; 558145 bytes; artifact 17397686537 (533023 bytes).
- Procedural preview; visual review and anatomical contact pending.
- Next: speaker-focused eased camera framing and visual review keyframes, preserving full audio and subtitles.


## Accepted PR #19 — speaker camera
- Merge d2c33fe79773cb1332fcc4045fed13b9d4ef8c8d; CI 50707212493 job 156469336235 success.
- 511 frames, 20.44s video / 20.423764s audio, 1080p25 H264/AAC; camera pan 239.948 SVG units; 8 review keyframes; artifact 17399390142.
- Visual review pending; automated camera and media checks passed.
- Next: correct repeated passport ownership reset and add continuity regression tests before further visual polish.


## Accepted PR #20 — single passport transfer
- Merge 809174e29279093fb0112e9f68a450b12fb9c9a7; seven PR workflows passed: 50710294556, 50710294569, 50710294567, 50710294618, 50710294614, 50710294526, 50710294571.
- Camera job 156479051131 verified single forward transfer, 520 frames, 6 transfer frames, 20.8s video / 20.760454s audio, 1080p25 H264/AAC.
- Visual contact remains unverified. Next: add connected staff receiving arm and align hand contact to prop position in camera renderer; retain continuity checks.


## Accepted PR #21 — staff contact anchor
- Merge bea2f8e59c74ca14854759c91a8eb0049a161156; CI 50713593835 job 156489456373 success.
- 506 frames, 405 staff contact frames, maximum numerical anchor error 0.0005883 SVG units, 6 transfer frames; video 20.24s / audio 20.226395s; 1080p25 H264/AAC; artifact 17400739461.
- Numerical alignment only, visual occlusion and anatomy unverified. Next: connect traveler hand to prop edge and preserve continuous shoulder-to-hand path, then inspect review frames.


## Accepted PR #22 — bilateral passport contact
- Merge 257077b9718230b2fc9dc362a3ca46e0d0a4e957; CI 50716738279 job 156499506687 success.
- 507 frames, 111 traveler and 402 staff contact frames, max numerical anchor error 0.000575202 SVG units for each; 6 transfer frames; 20.28s video / 20.261224s audio; artifact 17402349591.
- Numeric contact only; visual review pending. Next: ease approach/release transitions and measure frame-to-frame palm displacement.


## Accepted PR #23 — hand motion easing
- Merge 36b6c432ca7af2ecbfa0a9973256160122f025d6; CI 50719934984 job 156509579408 success.
- 517 frames; maximum palm step 46.099142 SVG units for both roles; 6 transfer frames; 20.68s video / 20.655964s audio; artifact 17403623588.
- Numerical motion checks passed; visual review pending. Next: constrain reach using two-link arm geometry and reduce the transfer distance to a reachable shared contact region.


## Accepted PR #24 — two-link IK
- Merge 3f8ae3c8f317c46c2a9e91a78bb7d0d6a8a05d09; CI 50723174545 job 156519909753 success.
- 518 frames, 20.72s video / 20.690794s audio; max segment error 8.5265e-14 SVG units; max palm step 45.9557; artifact 17405745243.
- Numerical geometry passed; provisional arm proportions and visual quality pending. Next: improve prop/hand layering and export transfer-specific review frames.


## Accepted PR #25 — grip layering
- Merge 7e190e0659c64475727d1a3125d64f43ddb89e3f; CI 50726327124 job 156529895174 success.
- 505 frames, 16 review frames including 9 transfer review frames; video 20.2s / audio 20.191565s; artifact 17406343635; MP4 SHA256 348b195ecb500140ebdeac3b11af739bd104724892a81ec5f8aed27d1f2512dc.
- Visual acceptance pending. Next: preserve original SVG facial transforms and export visual review evidence.


## Accepted PR #26 — reach and framing
- Merge 34bb68ddf284cb22a0e36e6927fcbe3d050f6c20; CI 50728647807 job 156537186347 success; 512 frames, 20.48s video / 20.458594s audio; artifact 17406993079; MP4 SHA256 45205994bbbed5e1b081c413c488243a93ddf17c52fb5afa8dd1306eabc889b4 verified after download.
- Frame 110 inspected: signage visible, arms still overly long and staff elbow obscured by desk. Visual acceptance pending.
- Next: soften elbow geometry and add boarding pass as separate prop, with explicit handoff semantics.


## Accepted PR #27 — legacy SVG baseline
- Merge bb4f00d8b2f7486767de652dc56991e51c47b827; CI 50729729951 job 156540604547 success; 509 frames, 107 boarding-pass visible frames, 20.36s video; artifact 17406989469.
- Boarding pass floats without hand attachment; user requested improved anime appearance and smoother movement. Preserve SVG baseline; next experimental track is 3D-to-2D anime rendering with Blender CPU first, no paid runner. Initial procedural prototype is not final artwork.


## V28 CPU render technical checkpoint (visual acceptance pending)
- Tested head 42755507679384f3152d14618cd01accd5647fcb; CI 50735778217, job 156559600334 success; artifact 17410586898.
- Blender 4.0.2 Cycles CPU, 960x540, 64 samples, denoising off; render 33.409273158 s, peak RSS 268120 KiB; PNG 766904 bytes; reported SHA256 3b4988a33ab3fb33901fce4c1dc856a0c334018fdf80aaf47a3f4339342b68b0 (log evidence, not independently downloaded).
- Procedural mannequin only; no production character, rig, animation or visual acceptance. Next: licensed anime character static render, then 3–5 s native skeletal motion; no paid runner. Four reusable character roles, shared rig, asset provenance/version/license/hash, generic lesson JSON timeline and separate human visual gate required. No batch production before visual acceptance.


## V28 rigged GLB integration technical checkpoint
- Tested commit e7dd075fcd573bb3349c5d40068d8225afc50169; push CI 50751120685, job 156608066286 success; artifact 17417036739.
- Blender 4.0.2, Python 3.12.3, NumPy 1.26.4. GLB export/import, corrupted digest rejection, armature modifier and PNG integrity checks passed.
- CPU 1280x720, 9.039641302 s, peak RSS 313600 KiB, PNG 766288 bytes; SHA256 0b4af30103374144f174f956fa2c3b991c679d376be0745f8b6fe9734812f5fb (CI verified; not independently downloaded).
- Fixture only: 2 meshes, 1 bone; no anime art or motion acceptance. Next: acquire and verify a commercially usable and redistributable rigged anime character, render real portrait before native motion sample. No paid runner or production batch.


## V28 real rigged anime portrait technical checkpoint
- Tested 2aeefe6483df90d00ee53593a96fba081b40013b; CI 50767570939 job 156661993396 success; artifact 17423163540.
- 1280x720 Cycles CPU, 1.84627192 s, peak RSS 470320 KiB, 4 meshes, 166 bones; PNG 930011 bytes, SHA256 2eec495b867d06b386e8647280b08b0b2209db9c4ccf2637d691ca561543b36f independently downloaded and verified.
- Visual inspection: rear-facing T pose, washed-out materials, cropped head/feet. Visual gate NOT passed. Next fix orientation, full-body framing, color and natural pose before 3–5s skeletal animation. Candidate embedded VRoid terms verified; official distribution equivalence not independently established.


## V28 front-facing portrait technical checkpoint
- Tested 6944d7ecf1ebcca47d73c98be092852a13166dd2; CI 50769932051 job 156669842009 success; artifact 17424776805.
- CPU 1280x720, 1.732807698 s, peak RSS 463328 KiB, 166 bones, 4 meshes; PNG 828339 bytes; SHA256 14221196782b408124490a9de93755f522a3285bcc7d3a9c02768c2de65ddbef independently downloaded and verified.
- Visual inspection: front-facing, head and feet visible; small and high in frame, T-pose, washed-out materials, costume unsuitable for airport. Visual gate pending. Next: natural arm pose and native skeletal motion preview, not production artwork.


## V28 natural-pose technical checkpoint
- Commit a4d691e1dd2e1439796e43caef94b7c948eff58f: fixture regression CI 50772532279 job 156678517955 and real portrait CI 50772532345 job 156678518082 both success.
- Real portrait artifact 17425461231; 1280x720 CPU 1.389450451 s, RSS 493080 KiB, 166 bones, 4 meshes, PNG 825314 bytes, SHA256 0356528a4979ef4940d1f629d20efbb20912b8e2183f906c122414ef0416393f (CI report; independent visual review pending).
- Next: optional native 90-frame skeletal motion preview at 30 FPS, no interpolation; visual acceptance remains false.


## V28 native skeletal motion technical checkpoint
- Commit 74a1ee14c67974c6d4edba7e302ff3c8891bca8c; CI 50782109647 job 156710824025 success; artifact 17429202287.
- Independently downloaded MP4 SHA256 eea7f441f0889ab166b1a2d1a8838b7a4302387b136e0c27272a0fbbe7e865c8; ffprobe confirms 1280x720, 30 FPS, 90 decoded frames, 3 seconds. Motion report: 90 unique source frame hashes, 78.780315147 s CPU render.
- Visual contact sheet: character small/high, unnatural arms, subtle motion. Visual acceptance remains false. Next: evaluated mesh bounds framing and measurable head/arm motion; no production release.


## V28 measurable skeletal motion checkpoint
- Commit 017c65a7dda630ab952a65a51a67156b3ce924c6; fixture CI 50786805478 job 156726813421 and motion CI 50786805162 job 156726812813 success.
- Artifact 17430534911 independently downloaded; MP4 SHA256 3077279b048d0fd6b706d6deabe23a7a3c5e2e8099ede00163cbd1142bc126d6 verified; ffprobe 1280x720 30 FPS 90 frames 3 s; motion report 90 unique hashes, 108.989332128 s CPU render. Pose samples confirm head/chest/upper arm rotations.
- Contact sheet shows small/high character and unnatural raised arms; visual gate false. Next correct camera using visible rendered bounds and anatomical joint directions, then material refinement.


## V28 anatomical pose and silhouette framing checkpoint
- Commit 9e82ad9052ae2b3b6a8d5964079fa9718da6c4b1; fixture CI 50796188965 job 156758553075 and motion CI 50796189109 job 156758552654 success.
- Artifact 17435862992 independently downloaded; MP4 SHA256 361bf917aa54597a552db46fd14c0fe0d50af2cf9945e09b44378871caaae175 verified; ffprobe 1280x720 30 FPS 90 frames 3 s; 90 unique frame hashes, CPU motion render 85.405874857 s.
- Static portrait inspected: centered full body, arms lowered, improved framing; pale materials and unsuitable costume remain. Visual acceptance false. Next controlled lighting/material preview, preserving textures and alpha.


## V28 contrast lighting technical checkpoint
- Commit 7697fda9782795433f2b55dc5b2aa8a7cd89337e; fixture CI 50801051242 job 156774971277 and motion CI 50801051310 job 156774971630 success.
- Artifact 17437164789 independently verified MP4 SHA256 c9f35a561cae2125a0cab0bdf18b85b6ac4397c65c1493cb38ba06e0b3db69a2; 1280x720 30 FPS 90 frames 3 s, CPU render 85.447875725 s.
- lighting.json materials_adjusted=0: Principled-only adjustment did not affect imported material graph. Portrait remains pale; visual acceptance false. Next explicitly handle emission-based textured surfaces and verify nonzero conversions.


## V28 two-band cel shading checkpoint
- Commit 2321fdd91f2c3e07eccd41179eba878d24029254; CI 50810874740 job 156808367796 and fixture CI 50810874633 success.
- Logs confirm 16 emission nodes converted, 90-frame 720p30 MP4 verified by CI; artifact 17440964514, MP4 SHA256 ad6a1b6e0b29ce8483ac11add2e25e664460e7370fc668ec99c5ce2c9b2d7aeb. Independent visual review pending; visual gate false.
- Next: alpha-aware silhouette outline and facial shading refinement.


## V28 outline checkpoint
- Commit 96124d87345d9ac2948f5ee413aaba3b1ab54beb; CI 50825418567 job 156858601094 and regression 50825419085 job 156858603909 success. Artifact 17449405640; MP4 SHA256 567c011565ae0d9853aebc6dbadee92afffa34339f8e046198fd3fc50f2eeb3f (CI evidence; independent visual review pending).
- Next: adult male candidate provenance, shared humanoid rig contract, then two-character native animation. Visual gate remains false.


## V28 shared humanoid inspection checkpoint
- Commit a7de15ff7e05491fc4d41adc923a091dca970172; CI 50830876742 job 156877462777 success; inventory artifact 17450677952. Victoria passes required humanoid roles and embedded rights checks; eight VRM paths discovered. Male identity and rights not yet verified.
- Next inspect pinned ren, fumiriya and shibu candidates; no automatic production approval.


## V28 additional humanoid checkpoint
- Commit 0fe6f92a386b14b7aa2b5c75d986cc2f26e168ee; CI 50831121404 job 156878312486 success; artifact 17449972515. Ren, fumiriya and shibu pass required roles and embedded rights checks. Ren metadata HairSample_Male, CC0, SHA256 4af2194f90ba846f3b13c00b50b14262419062d2171d17de922bcce2f89979c7; 25 images, 3 skins. Candidate only, visual and official distribution review pending.
- Next render Ren using shared renderer and verify motion.


## V28 male preview checkpoint
- Commit ed5e6407467fbc6ff12883f8ab4a54e7b43daea1; CI 50842347506 job 156917551975 success; female and fixture regression 50842306461 / 50842306139 success on feaa3ed8.
- Artifact 17456630622 independently verified PNG and MP4 SHA256 5eb262bdb47242d7802b726771292e07337d5e7dc0b3f2534273123272afe721; ffprobe 1280x720 30 FPS 90 frames 3 s. Ren 91 bones, 4 meshes, portrait 1.795394052 s. Static inspection: youthful male, hoodie and trousers, full-body front view, stiff pose; production visual approval pending.
- Next shared-scene two-character 150-frame preview.


## V28 rig export regression checkpoint
- 78c68f9d019c715cef3a2e14edfcfc65de391b2d: fixture 50848207431, female 50848207729, male 50848207464 all completed successfully. d4b8a77e5544587c399a366a01be7eb1bbcae514: fixture 50848214977 success. These are workflow status checks, not proof of pair rendering or save-rig branch coverage.
- Pair-specific validation remains pending; no visual acceptance claimed.


## V28 pair technical checkpoint
- Commit f8ff44e58ae131e43345029a477bc80cadf59705; CI 50858938189 job 156975303074 success; artifact 17462989200 independently verified MP4 SHA256 4d4a54239a28cc6fe12e3189e7a6f4d37a9c2922c13547fa88091794248b68b0; 1280x720, 150 frames, 30 FPS, 5 s, 166+91 bones, 313.866532188 s render.
- Visual inspection at 1 s reveals large white sphere occluding male legs. Visual gate false. Next preserve only scene-linked skinned meshes and their hierarchy, exclude helper objects and inspect output.


## V28 pair helper exclusion checkpoint
- aca93111760fa4743933c2472b2371ede38bba2a: pair CI 50864336005 job 156994223548 and fixture CI 50864335959 success. Logs exclude Icosphere and Icosphere.001; artifact 17466470506, MP4 SHA256 4732ea352d433f22bd11433b746330617a2e45c9de81e306bf3c0f9e6137127f. Independent visual review pending.
- Next: shared-scene conversation blocking with inward-facing characters and staggered gestures; visual gate remains false.


## V28 conversation blocking checkpoint
- Commit 4dc132247a8c290c2e39ae5bb92cab57403ef549; pair CI 50874794433 job 157030738037 and fixture CI 50874794595 success. Artifact 17471386019; MP4 SHA256 b25e179819189029d4bcfc7dcc1d7d6038c014cb9219dbc9823169d434ab2053 (CI evidence). Helper meshes excluded. Independent visual review pending.
- Next: anatomical eye target tracking with bounded rotations and measured angular improvement. No audio or visual acceptance yet.


## V28 gaze technical checkpoint
- 7d1f001cf2561065abcd14c98a0ddb9af28fc4ea: pair CI 50880040333 job 157048972534 and fixture 50880040259 success. Artifact 17471983022; CI MP4 SHA256 07cf07a73b756a42ba8c92ff6bc48492f0e0bd1faec787b79db3778d8d88c216. Bounded gaze diagnostics passed; visual eye contact and independent artifact review pending.
- Next: native blink shape-key discovery and animation, fail closed on missing morphs.


## V28 native blink checkpoint
- e244ab803b1a690af49c97124af646223d6b25e1: pair CI 50901070748 job 157121385384 and fixture 50901070747 success. VRM blink bindings Face.baked target_12 female and target_11 male, weight 1.0; evaluated key checks passed. CI MP4 SHA256 de24adfdc847fa4702c3cf6e88be00db9af315492732ad23e1294fc7be9dc7d7. Visual acceptance pending.
- Next: native joy expression mapping and evaluated animation, then speech and visemes.


## V28 native joy checkpoint
- 4f0c76824b7ad3aad691bf594518122158f33376: pair CI 50906435583 job 157139735029 and fixture 50906435567 success. Joy bindings female target_2 and male target_4; blink targets retained. CI MP4 SHA256 4ffa80217984eea850edfddc1a943f8b2695c87ed152541a45e53ca9d3f7c4ca. Visual acceptance pending.
- Next: offline two-voice speech timeline and audio mux validation, followed by native visemes.


## V28 offline speech checkpoint
- 31a077f2a28beeb323ef812a78bc126a77bca4bf: speech CI 50921828489 job 157192202510 success; artifact 17490975353. Piper 1.3.0, Amy and Lessac, 22050 Hz mono PCM, five-second nonoverlapping dialogue timeline verified by CI. Listening quality, voice revision pinning and license review pending.
- Next: mux verified pair video and speech artifacts with bilingual subtitle timeline; no phoneme alignment claimed.


## V28 audiovisual checkpoint
- a7384832f43df883447ecb969129f2490915a869: CI 50926802406 job 157208839306 success; artifact 17491492013; CI MP4 SHA256 49054db42b388f93c60ed31653a3e2c6d31b1af897c099f66a0e6eb38ab103a6. 1280x720, 150 frames, 30 FPS, AAC 22050 Hz and bilingual soft subtitles verified. Independent playback and visual acceptance pending.
- Next: native VRM vowel morph calibration, then speech-driven timing; no phoneme alignment claimed.


## V28 vowel calibration checkpoint
- ff997eaaab42a9e570498c9386a85daa35f247cc: pair CI 50936042135 job 157240072749 and fixture 50936042177 success. A/I/U/E/O female targets 29–33, male 28–32. CI MP4 SHA256 e301eddfe04fe8512507f1ce6f4cd841be6d8c0cc5180b3a7efe9fa0972a6ebb. Calibration only, visual acceptance pending.
- Next: speech PCM driven mouth opening baseline, then phoneme alignment.


## V28 speech-driven mouth checkpoint
- 238932970c36fbee7b13e1cf5ac04d23a7e2dee2: CI 50944992924 job 157270158243 success; artifact 17499927022; CI MP4 SHA256 571b88e713108d34e1ca797a9b73a6642997e7546f38e2820506ea4865324fe6. PCM amplitude baseline and AAC verified; visual review pending.
- Next: offline forced alignment and phoneme-to-viseme mapping. Do not label amplitude or uniform text timing as phoneme alignment.


## V28 phoneme conversion regression
- 027819df64a8f339fae956a9db431dd9543002f0: generic character import CI 50947750381 success; no dedicated phoneme alignment coverage yet.
- Next: offline acoustic forced alignment with actual WAV and transcript, then viseme integration.


## V28 acoustic alignment checkpoint
- 9f510ded3f5e5379db451bb69e958645acb6526d: alignment CI 50953651557 job 157298955851 and fixture 50953651564 success. Artifact 17502384295. Actual PocketSphinx intervals: female 17, male 12 including silence. Two 150-frame tracks validated. Alignment accuracy and visual acceptance not independently measured.
- Next: integrate verified tracks into native morph rendering, retain PCM fallback for legacy previews.


## V28 aligned render checkpoint
- 08619ce345f45f64aa571f0888e0c98b7d937c14: pair CI 50957993120 job 157313291082 success; artifact 17505348126; CI MP4 SHA256 ddf2449a9846d8bd384c37bc824544e0301fc780c09a5ac042e0be730970026b. Forced-aligned native viseme rendering and audio mux passed. Visual and listening acceptance pending.
- Next: reviewable close-up frames and bilingual subtitle delivery with verified aligned source.


## V28 aligned review checkpoint
- a395e0295025f41aeba6504e3afb9f374af138e8: CI 50962244178 job 157327241907 success; artifact 17506482928. Independently downloaded and verified MP4 SHA256 7dc84622104e3fc39e2ad0db48eeac265d327619866239f0c6da57272acca16b and contact sheet hash; ffprobe 150 frames, 1280x720, 30 FPS, 5 seconds, H264/AAC. Contact sheet shows no white helper sphere, readable bilingual captions, stiff full-body poses and small faces; wardrobe unsuitable for airport staff. Visual acceptance remains false.
- Next: waist-up two-shot framing to review facial animation, then scene and wardrobe.


## V28 conversation camera checkpoint
- ca9f0a9aa6f2f262eca193984fe0cb3ba29aba1c: pair CI 50966477785 job 157341246047 and fixture 50966477755 success; artifact 17509310960; CI MP4 SHA256 384c4310890fc56ec1d4373a88789ad8b8d6bbf28ab36285fbcb154cae4885c5. Upper-body camera candidate; independent visual review pending.
- Next: airport check-in environment blockout, preserve character and speech regression; not final artwork.


## V28 airport blockout checkpoint
- 6bbe96813c89fe72ca65d1a69c22e93cbc50c791: pair CI 50969341355 job 157350618910 and fixture 50969341264 success; artifact 17509273635; MP4 SHA256 00cf8181ce2ae6272f5825de692ec3c52e8275675e3df4517232d2c3c8929d3e. Visual acceptance pending.
- Next: check-in equipment and terminal signage blockout.
