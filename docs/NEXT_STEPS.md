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


## SVG track: accepted PR #29
- Merge dfd55d879970f83bcd7df9335dd20543ab59fd21; CI 50733265119 job 156551821988 passed; 513 frames, 20.52s video / 20.516644s audio, 1080p25, 107 boarding pass frames, numerical boarding anchor error 1.14e-13 SVG units.
- Visual acceptance pending; next SVG-only stage: native 30fps and time-based easing. Blender track remains independent.


## SVG track: accepted PR #30
- Merge 0db857b5d05d73d0b3fc6b2cfb244061efcd01df; CI 50735669188 job 156559288378 success; native 30fps, 609 frames, 20.30s video / 20.296054s audio, 1080p H264/AAC, 946737 bytes, SHA256 37a421754ca8c0b5706a897f8496f9de6105d6bcb441bdc2f4e2a8d1b9acad32.
- 60fps and visual acceptance pending. Next SVG-only stage: improve dimensional lighting and character materials; preserve Blender track.


## SVG track: accepted PR #31
- Merge 46266b23271197ec87e4f2769492c78ff4518052; CI 50739060365 job 156569812579 success; 607 native 30fps frames, 20.233333s video / 20.203175s audio, 1080p H264/AAC, 1005280 bytes; artifact 17411661603; SHA256 22afdf54d2f8b015499d4f4ccf5457382f8005629c73b82c68889df4f45041f1.
- Dimensional lighting scene rendered successfully; visual acceptance pending. Next SVG-only stage: background parallax with independent plane/window depth, preserving character and prop coordinates.


## SVG track: accepted PR #32
- Merge 4bcedd4779150c71406b83f2554aff6e3ad4eb3c; CI 50742509250 job 156580780180 success; 611 frames, 20.366984s video / 20.354104s audio, 1080p30, 1000725 bytes, SHA256 6186ba2be10117663a332e6d3586bb20b1b9ec45c94b6979da4885ca62d053c5.
- Far layer compensation range 57.6 SVG units, relative camera motion 28%; visual acceptance pending. Next: coordinated breathing and shoulder motion preserving prop anchors.


## SVG track: accepted PR #33
- Merge 92570c0adc185a1d61fb021652fdaee07408cde3; CI 50754047624 job 156617327388 success; 613 frames, 20.433333s video / 20.423764s audio, 1080p30; breathing ranges 3.59863/3.59885 SVG units; boarding anchor error 1.14e-13; SHA256 dff880eedab8beb1cb5d277c87d0a456b9b48005471e5c8a5ea4f47afc2531d1.
- Procedural breathing only; visual acceptance pending. Next S34: differentiated faces, hair, clothing details and contour shading without changing IK anchors.


## SVG track: accepted PR #34
- Merge 099f62258c39d84f266c37e5477bc7ad155d6dd2; CI 50763963305 job 156649975096 success; 611 frames, 20.366984s video / 20.365714s audio, 1080p30, 1162576 bytes; SHA256 3afde767c8b7024f9ba4660b977285dd01b80ad4efde4fbb73c73ce243afa295.
- Refined character art rendered; proportions unchanged and visual approval pending. Next S35: layered airport environment motion, retaining character anchors.


## SVG track: accepted PR #35
- Merge ebf606e52040ae39ccdf9214c388df00fc068746; CI 50771869648 job 156676302232 success; 615 frames, 20.5s video / 20.493424s audio, 1080p30, 1250606 bytes; SHA256 fc59fe3a815e689f6a65fe4bb6c22a42f6195e4e6d335659824c648e3d819de9.
- Environment compensation ranges: cloud 72, window 40, mid 20, near 12; aircraft independent motion 30.7 SVG units. Visual acceptance pending. Next S36: staged boarding pass grip/release and visible contact review.


## SVG track: accepted PR #36
- Merge c48157d44771c8d9b0d5b4c3def0e6b1d1dfd62a; CI 50815117742 job 156822983568 success; 605 frames, 20.166984s video / 20.145125s audio, 1080p30, 1269680 bytes; SHA256 511ab81fde10a4dcfa62c80640769316c717e83447ff1ddce1e7cea262a0c334.
- Boarding phases shared 69, release 12, traveler 45 frames; 18 boarding review frames. Visual acceptance pending. Next S37: improve mouth shapes and expression; distinguish approximate audio-driven motion from phoneme alignment.


## SVG track: accepted PR #37 (S37a)
- Merge 30fe648460a56ba47d9bc1ab81a05f4b037ff882; CI 50848099259 job 156937576610 success; 610 frames, 20.333333s video / 20.307664s audio, 1080p30, 1264152 bytes; SHA256 7b3378ed215277a4113f3ea0c2eb2ed41bf6a53bc3f634b680d188c80c793f6d.
- Mouth pose counts across both characters: closed 842, small 79, wide 165, round 134. RMS approximation, not phoneme alignment; visual acceptance pending. Next S37b: phoneme-informed viseme timing with explicit approximation limits.


## SVG track: accepted PR #38 (S37b)
- Merge d6121070e51bec37dce57528a605036e3eb87f63; CI 50864348228 job 156994262870 success; 617 frames, 20.566984s video / 20.563084s audio, 1080p30, 1274405 bytes; SHA256 7d5c449875da44a0508ae8500f494cf8201d766dfcf9879c91b876a4226c9899.
- Five mouth poses rendered; eSpeak IPA uniform cue allocation with RMS gating, not forced alignment. Next S37c: improve timing and expression; visual acceptance pending.


## SVG track: accepted PR #39 (S37c)
- Merge 0eb262d5c5787d5c9a15e805661fa4d446d51cfd; CI 50948728654 job 157282542022 success; 625 frames, 20.833333s video / 20.806893424s audio, 1080p30 H264/AAC, 1253385 bytes; artifact 17500004876; SHA256 96237887a8856569e3afd9683eff8d16c3646359b835393be5e0963fcc2c5719.
- Weighted IPA timing with RMS gating, not forced alignment. Brow ranges staff 3.5 / traveler 1.225 SVG units. Visual acceptance pending.
- User-approved next direction: S42 lock stable check-in baseline, S43 extract shared characters, S44 decouple engine, S45 independent scene/version configuration, S46 boarding gate, S47 dual-scene regression. Preserve existing renderer and separate Blender track; defer 60fps.


## SVG track: accepted PR #40 (S42)
- Merge f21f8cea8ed6226f01b28803e7a35d3f3f7a0071; CI 50953363586 job 157297965313 success; 9 locked source blobs passed; 618 frames, 20.6s, 1080p30, 1281568 bytes; SHA256 f10c5bacb7eb3e446dc91917ef3ec62d785b106b13ded025798a8096a24c700a.
- Strict baseline lock preserves existing source, not bit-identical stochastic audio. Next S43: extract versioned character assets and verify reconstruction; retain legacy renderer.


## SVG track: accepted PR #41 (S43)
- Merge 60cc6598e88f32fd6aeb3beb6c8d25a0d7716b1d; CI 50954338361 job 157301242638 success; 9 locked inputs, 2 character assets, exact canonical scene and 1080p PNG reconstruction passed. Legacy render 614 frames, 20.466984s, 1080p30, 1270941 bytes; SHA256 993ffc2119bb75c93fa40a4d10bc64beb69e1490631ba447465bd4cc7560bd00.
- Next S44: integrate versioned character composition into separate renderer entrypoint while retaining locked legacy renderer. Embedded props and placement still legacy; general scene actions pending.


## SVG track: accepted PR #42 (S44a)
- Merge 5c3f584ed16ac0fcf65d3c3f928e6323bfc5103a; CI 50954934878 job 157303182356 success. Legacy 608 frames / 20.266984s; composed v1 611 frames / 20.366984s, both 1080p30. Composed SHA256 24ad16e1896fc88eb17d7553edca07c782bbeb751b0003ac08549819d6668377. Nine locked inputs and exact static reconstruction passed.
- Next S44b extract shared speech/animation runtime from composed renderer; keep legacy locked. Audio generated independently, not bit-identical. Visual review pending.


## SVG track: accepted PR #43 (S44b)
- Merge bd99600850173551eeb3b64ac80f0e583a98d2e3; CI 50961694131 job 157325414342 success; 2 speech runtime tests, 9 locked inputs, 2 exact character reconstruction checks and full dual render passed. Composed 608 frames, 20.266984s, 1080p30, SHA256 8f52a4ba9aa8d75011226ca9a3df34cdd54aa417567a885c572ee1819d4cacf2.
- Next S44c extract reusable facial and breathing animation; airport prop logic remains separate. Visual acceptance pending.


## SVG track: accepted PR #44 (S44c)
- Merge 527a973256afef4f96a517513982e94362d61f2d; CI 50965750919 job 157338848997 success; nine locked inputs and exact character reconstruction passed; composed 615 frames, 20.5s, 1080p30, SHA256 de2934b4bb43f432c12b8762a9aeb3521049b1c068ba4fdc1add0472af18ecc2.
- Shared facial and breathing runtime integrated; next S45 versioned scene configuration and isolated output. Airport arm/prop timeline remains specialized. Visual acceptance pending.



## SVG track: accepted PR #45 (S45)
- Merge 8ad363e03e17ca3ae463d5e8c76d773e1adcbc1d; CI run 50967073148, job 157343184734: success. Three scene configuration tests, shared runtime tests, nine locked inputs, exact character reconstruction and both full video renders passed.
- Composed check-in: 621 frames, 20.7 seconds, 1920x1080 at 30 fps; SHA256 7029a1c245a6e61bcaaaba5c8a6efefb615d555f4257b2965c5062b923139819. Artifact 17508968953. Visual review remains pending.
- Next S46: independent airport boarding gate scene and action adapter using v1 characters and shared speech/motion runtime. Keep check-in and Blender tracks isolated.


## SVG track: accepted PR #46 (S46) — 2026-12-22
- Verified implementation commit 8677236316584fa17928566b24bedf1a9d6e3b98: all 14 PR workflows succeeded. Primary render CI 50971021681, job 157356172952; catalog CI 50971021525 validated four registered lessons, including boarding (8 dialogue lines, 5 vocabulary entries, 2 quizzes).
- Added a distinct airport gate environment, boarding lesson, scanner contact/withdrawal and staff direction gesture. Reuses v1 characters and unchanged shared speech/facial/breathing runtime. Check-in assets and Blender track remain separate.
- Final boarding MP4: 18.7s, 561 frames, 1920x1080 at 30 fps, H.264/AAC, 1846715 bytes. Full decode and audio-duration checks passed. SHA256 eb3edf2ad0d991f19672e9d5fdb9bed7af3392334598e7f6e5320e96c3bad7d7.
- Actual phase frame counts: hold 157, present 97, scan 27, return 76, ready 204. Measured pass-grip and barcode-to-scanner anchor errors: 0 SVG units; maximum palm step 1.771450 SVG units/frame. These are animation-coordinate checks, not physical contact validation.
- Artifact: [daily-english-airport-boarding-v1](https://github.com/trade3403/-animation-studio/actions/runs/50971021681/artifacts/17510039538), including MP4, report, action states, subtitles and 26 review frames.
- Run from repository root: `python scripts/render_airport_boarding.py --scene airport-boarding --scene-version v1 --locale zh-CN`. Output: `artifacts-airport-boarding/`; check-in output remains `artifacts-camera-composed/`.
- Visual and voice acceptance pending. Arms use stylized two-bone IK; IPA timing remains approximate, not forced alignment. Source changes in this acceptance update are documentation only; CI evidence above pins the tested implementation commit.
- Next S47: dual-scene batch regression and failure/output isolation checks. Keep the locked legacy baseline and independent Blender track intact.


## SVG track: accepted PR #47 (S47)
- Merge 301db9504385da96eca80516594d7f8c544f7535; CI 50974874011 job 157368841168 success. Batch check-in 624 frames / 20.8s / 1255448 bytes; boarding 565 frames / 18.833333s / 1831627 bytes; both 1080p30 H264/AAC. SHA256 check-in de2b6800a2e7974e2b65af0b86827285515d2a826adadde4ebb6d5a184aa5134; boarding 00543774b2c3a0ba635d398ec7101c6a02a0fca273e4d6001debcc0c2575cf98. Batch integrity and isolation regression passed.
- Next S48a restaurant scene adapter, then hotel. Visual acceptance pending; sequential batch only.

## SVG track: accepted PR #48 (S48a) — 2026-12-22
- Tested implementation dfa55b7b002187e59cce10e5bf178e92ca02bb2a; squash merge a31f802ae5e49c29c9e35d39a4dba832e885b3c3; CI 50980271116, job 157386443016: success. All 14 unit tests, nine locked inputs, exact character reconstruction, full legacy render and three-scene batch passed.
- Restaurant: 6 dialogue lines, 452 frames, 15.066984s, 1920x1080 at 30 fps, H.264/AAC, 1410539 bytes. SHA256 245a37895dec7cfee6cb9e52ff02f54bd2c16153881ed26dcad1a6f36dc030b8. Menu/serve/release/water-ready/bill-request phases: 220/48/10/52/122 frames. Max IK segment error 5.684341886080802e-14 SVG units, max palm step 14.134013882549414 SVG units/frame. Full decode and duration checks passed.
- Batch check-in: 604 frames, 20.133333s, 1274810 bytes, SHA256 ba958865a068a58cbe81a1172049c67b7d96a99f32d2140f564fd3aac43437ef; boarding: 565 frames, 18.833333s, 1825173 bytes, SHA256 48f88ea1dfa6941408999e5a0ff07a6e76c9fcf33abbda9edf955411c0bed54c. All outputs independently verified.
- [Restaurant artifact](https://github.com/trade3403/-animation-studio/actions/runs/50980271116/artifacts/17515348221): MP4, report, motion states, bilingual subtitles and 27 review frames. Render: `python scripts/render_restaurant.py --scene restaurant-ordering --scene-version v1 --locale zh-CN`. Output: `artifacts-restaurant-ordering/`.
- Visual and voice acceptance pending; stylized standing dialogue, menu grip and water placement, bill request only; no physical simulation or forced alignment.
- Next S48b: hotel check-in adapter with existing A1 lesson, receptionist/guest mapping and ID presentation/return. S48c: four-scene production regression. Keep locked legacy inputs and Blender track separate.


## SVG track: accepted PR #49 (S48b)
- Tested bbcb1484b44657e6c43ec227f40eae840dd871ec; merge b70feed6e5feee9cd228104f7165dd12ca55b2d6; CI 50990926012 job 157421057652 success. Four scene renders passed: check-in 607 frames, boarding 567, restaurant 459, hotel 488.
- Hotel 16.266984s, 1080p30 H264/AAC, 1127531 bytes, SHA256 a6829ff7b1a21d89c1a02b609a9ae8e5257b084dd02efe90941e71673fdb0ad2; six subtitle cues, 24 review frames, artifact 17518956861. ID remains guest-owned; room key placement stylized. Visual/voice acceptance pending.
- Next S48c independent production output verification and negative tests; preserve locked baseline and Blender track.

## SVG track: accepted PR #50 (S48c) — 2026-12-22
- Tested implementation 34c08a77ac7dca0e139783247e0c3515d27e8875; squash merge 358dc57dfa63fbe08481f2267ee614e7e4108c38; CI [50993283969](https://github.com/trade3403/-animation-studio/actions/runs/50993283969), job 157428663653: success. Locked check-in baseline, reusable character reconstruction, regression suite, production rejection cases and all four independent output validations passed.
- All four videos 1920x1080, 30 fps, H.264/AAC, full decode passed. Output hashes, bytes, scene identity, frame count, dialogue cue order/completeness, timing bounds, subtitle count and batch/report agreement verified.
| Scene | Frames | Duration (s) | Cues | SHA256 | Artifact ID |
| --- | ---: | ---: | ---: | --- | ---: |
| airport-checkin | 603 | 20.1 | 8 | 548b740c33ee4bd616930d330426a37b00cd19a4fad7cffcb1c391462d6890f5 | 17520465604 |
| airport-boarding | 566 | 18.866984 | 8 | 2c61ba5b1378e5705748486e72e494b8e511270d747dfb9f856eb18c258853d6 | 17519223406 |
| restaurant-ordering | 461 | 15.366984 | 6 | a1bd8c60891bfc1ed0b84982d807a8b154545a3877f39ecedad59b9522000383 | 17519203355 |
| hotel-checkin | 480 | 16.0 | 6 | 8e1789457bf18fcf9a9124d9314675eaa0969138b0931f88880cfb08dd8b1dc2 | 17520615269 |
- Independent verification report: [artifact 17519996538](https://github.com/trade3403/-animation-studio/actions/runs/50993283969/artifacts/17519996538); batch report artifact 17519981477. Run batch renderer before `python scripts/verify_production.py`.
- Machine verification is not human visual or voice acceptance; stylized contact and approximate IPA timing limitations remain. Preserve v1 and the separate Blender track.
- Next S49: opt-in visual/character art and animation quality upgrade; maintain locked v1 regression and four-scene production checks.
