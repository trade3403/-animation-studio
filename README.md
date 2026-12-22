# Animation Studio

Original multilingual English-learning animation production engine.

## Verified milestones

- P0 CPU MP4 smoke test: passed, 1920x1080, 25 fps, H.264/AAC.
- V2–V7 animation previews: CI passed; visual acceptance remains separate from technical render checks.
- V8 neural TTS bootstrap: repaired and merged in PR #1.
- V8 PR CI: run 50630318343, success; output 19.36 seconds, 1920x1080 at 25 fps, 1,750,929 bytes; render and verification 54.23 seconds. Voices: Piper en_US-lessac-medium and en_US-amy-medium.
- V8 limitations: mouth movement remains amplitude-driven, not phoneme-aligned; voice listening quality and model-license review are pending; walk/passport interaction still needs visual review.

## Product direction

First product line: **Daily English**, not an IELTS-only product. IELTS, TOEFL, CET-4/6, postgraduate entrance English, business English, kids English and academic English may become later course tracks on the same platform.

Daily English initial scope:
- Situations: greetings, restaurant, airport, hotel, shopping, transport, health, work and social conversation.
- Levels: A1–B2.
- Lesson format: short original dialogue animation, English audio, selectable native-language subtitles/explanations, vocabulary, useful phrases, comprehension and speaking practice.
- First pilot: airport / restaurant / hotel; start with airport.

## Engineering rules

- Preserve previous versions; develop new work on feature branches and submit PRs to main.
- Check current trade3403 GitHub authorization before API operations.
- Do not start duplicate CI runs while a run is active.
- Failed CI: inspect logs, fix, and submit a new PR or update the same PR.
- Successful PR: merge only after checking its real CI result; update progress and handoff documents.
- Report actual commit, run ID, job result and artifact measurements. Never invent results.
- Hosted runners are for development validation; evaluate dedicated runners for sustained production rendering.


## Daily English content foundation — accepted

- PR #2 merged; merge commit: 478420f1007aeaf9845ba1a1e61560f51c6c5bb2.
- CI run 50631277156: success.
- Validator output: PASS airport-check-in-a1-001: 8 dialogue lines, 5 words, 2 quiz questions.
- Added versioned lesson schema, first A1 airport check-in lesson, translation coverage checks and quiz answer-index checks.
- Next milestone: expand the A1–A2 daily English pilot with restaurant and hotel scenarios, then connect validated lesson JSON to the animation renderer.


## Daily English A1 scenario catalog accepted

- PR #3 merged: 69a62504344373fa9f000e9f4279851301986c16.
- CI run 50647632051: success.
- Validator output: airport (8 dialogue lines, 5 vocabulary, 2 quiz), restaurant (6/5/2), hotel (6/5/2); manifest contains 3 unique lessons.
- The initial PR run failed because the feature branch did not contain the shared schema and airport lesson; both prerequisites were added to the same PR. The latest run passed.
- Next: connect validated lesson JSON to the video renderer, starting with the airport lesson and generated audio/subtitle timeline.


## Daily English JSON-to-audio pipeline accepted

- PR #4 merged: 820edf643adaa6059441babd92a00c08cbe9205d.
- CI run 50650795898: success.
- Airport A1 / zh-CN output: 8 dialogue lines, 8 subtitle lines, 20.54 seconds audio, 905,852-byte WAV.
- Audio SHA256: 7dacaec014e55510f6588d12cf9e4645d5ca7667ed53c239b3e4ddda5cb105c4.
- Artifact: daily-english-airport-a1-audio, ID 17374869863.
- Next: compose the validated lesson audio/subtitle output with the existing airport animation scene to produce a lesson-driven MP4; verify duration, audio stream, subtitle coverage and decode.


## First Daily English animated MP4 accepted

- PR #5 merged: 3f9c2fce09a43ed4e45d4656ec1590806a515cc2.
- CI run 50659700517: success; audio integration regression run 50659700497: success.
- Lesson: airport-check-in-a1-001, locale zh-CN.
- Actual MP4: 1920x1080, 25 fps, H.264 video, AAC audio, 20.714 seconds, 532,181 bytes.
- Dialogue/subtitle coverage: 8 lines / 8 lines.
- Audio WAV: 913,532 bytes; SHA256 78e9f1e3b2dcc65e184c25fa722a86927d99010a8fbd9b008deb7daaeed0c932.
- Artifact: daily-english-airport-a1-mp4, ID 17379257584.
- Limitation: current composition uses a single illustrated scene with slow camera movement; character actions are not yet synchronized line-by-line.
- Next: add speaker-aware character focus/action cues from lesson JSON, retaining the existing MP4 pipeline and automated media checks.


## Daily English speaker cue timeline accepted

- PR #6 merged: b440cc2a632d462cc5a032ef67e4e81cf43ca7d1.
- CI run 50662829486: success.
- Actual job output: PASS speaker cues: 8; PASS: 8 chronological speaker/camera/gesture cues.
- Artifact: daily-english-airport-speaker-cues, ID 17381455071.
- This milestone generates deterministic per-dialogue speaker, timing, camera-focus and speaking-gesture metadata. It does not yet animate character bodies per line.
- Next: apply cue timeline to the existing airport scene renderer, with timed speaker focus and character visual state changes; render and verify an updated MP4.


## Speaker-synchronized Daily English airport video accepted

- PR #7 merged: c5927f560ca7c1c9c9840083ae4e1742ff9ae309.
- CI run 50665785848: success.
- Actual airport A1 zh-CN video: 20.36s, 1920x1080, 25fps, H.264/AAC, 551,862 bytes.
- Dialogue/subtitle/speaker cue coverage: 8 / 8 / 8.
- MP4 SHA256: 68652fc1ce3aeb971be5bf9e5a17ecb61d402c1b5095689c7cf443cc35a1290e.
- Artifact ID: 17382033280.
- Limitation: timed speaker labels are synchronized, but character bodies do not yet perform line-specific gestures and no true camera cuts are implemented.
- Next: derive per-speaker mouth-open/closed timing from the generated speech audio envelope, label it as amplitude-driven approximation (not phoneme lip-sync), and validate timing against dialogue cues.


## Daily English mouth-envelope metadata accepted

- PR #8 merged: 761c6d051fa36785259c86826ae7509813024dc3.
- CI run 50668808203: success.
- Actual validation: 259 ordered 80ms frames, 146 mouth-open frames, 8 speaker cues.
- Artifact: daily-english-mouth-envelope, ID 17382822871.
- Method: amplitude/RMS threshold approximation; this is not phoneme/viseme lip synchronization and has not yet been applied to character artwork.
- Next: integrate the generated mouth states with the SVG character mouth paths and render a frame-varying preview.


## SVG mouth animation accepted

- PR #9 merged: bfa65eaf32ef2d46da253f8386409f99ea3257d8.
- CI run 50671701433: success.
- Airport A1 zh-CN MP4: 20.551s, 1920x1080, 25fps, H.264/AAC, 534,121 bytes.
- Rendered frames: 514; mouth-open frames: 272.
- MP4 SHA256: b86e41ace7efcfd7180d33e888e88bb9b75efbf0a1dba4aadfcd8054f908aded.
- Artifact: daily-english-airport-mouth-animation, ID 17384885774.
- Method remains RMS amplitude-driven open/closed SVG mouth approximation, not phoneme/viseme lip sync.
- Next: improve expressive character performance with timed blink, expression and gesture cues, and inspect visual quality separately from encoding success.


## Expressive animation cue metadata accepted

- PR #10 merged: 45de8f996289b67351d217a2e5cf74719e5512bb.
- CI run 50674673661: success.
- Actual validation: 8 ordered blink/expression/gesture events generated for 3 dialogue turns.
- Artifact was not produced by this workflow (metadata contract validation only).
- This milestone produces deterministic expression and small-nod cue metadata; it does not yet apply those events to SVG eye/head/body paths.
- Next: integrate timed blink and nod cues into SVG frame rendering, and validate actual pixel/frame changes.


## SVG expressive animation integration accepted

- PR #12 merged: 8589065dbd9a354b406c7f719b4a61a75cf57e1b.
- CI run 50677626073: success.
- Airport A1 zh-CN output: 20.250s, 1920x1080, 25fps, H.264/AAC, 543,617 bytes.
- Rendered frames: 507; mouth-open frames: 275; blink events: 6; nod events: 8.
- MP4 SHA256: e632d5c6d81353e93f8f69be80075a20ce00eb7452da251828587b1a793198a2.
- Artifact ID: 17387440071.
- Mouth movement remains RMS approximation, not phoneme/viseme lip sync. Blink/nod are procedural cues.
- Next: add speaker-timed arm/hand gestures and prop interaction cues, starting with a modest passport presentation gesture.


## Speaker-timed arm gesture cues accepted

- PR #13 merged: 307dd516a4f51c8cd419781b4e27ed1a311b049a.
- CI run 50680576269: success.
- Actual validator output: 8 speaker cues and 8 bounded arm gesture events passed.
- Artifact: daily-english-arm-gesture-cues, ID 17387778875.
- Scope: gesture cue metadata only; SVG arm deformation and rendered prop handoff are not yet implemented.
- Next: apply the cue timeline to the airport SVG arm groups and render a passport handoff preview.


## Airport arm gesture video accepted

- PR #14 merged: 9a500810b0d8b95865f4267da043fe7fd14a6dab.
- CI run 50686419342: success after fixing audio-shortest truncation by padding audio and enforcing target duration/frame count.
- Airport A1 zh-CN MP4: 20.6s, 1920x1080, 25fps, H.264/AAC, 574,837 bytes.
- Rendered frames: 515; arm gesture events: 8; passport presentation events: 2.
- MP4 SHA256: 0b2aa89ba625bdf9a3d1f31fe8eb89660f57ad01f8bcb70a9ab9a283b3757dc7.
- Artifact ID: 17389649634.
- Limitation: procedural arm rotation and staff receiving-hand reveal only; no finger-level grip or physically simulated passport ownership transfer. Visual acceptance pending.
- Next: improve prop handoff state and finger/grip visual cues, then inspect actual rendered frames.


## Passport handoff state model accepted

- PR #15 merged: fc9cc06730d08458588fdd4e89bcfb00b1943dc3.
- CI run 50689437102: success.
- Actual validation: 494 frame states, 2 passport handoff cues; exclusive owner/grip states and contiguous frame numbering passed.
- Artifact: daily-english-passport-handoff-states, ID 17392225495.
- Scope is state metadata only; rendered finger-level contact/prop movement remains unimplemented.
- Next: apply traveler/staff ownership states to visible passport placement and hand grip in the SVG frame renderer, then render and verify the MP4.


## Visible passport transfer video accepted

- PR #16 merged: ce619421845fc265630c5b7827a1f7b1fecb9bd6.
- CI run 50695140772: success after fixing video frame duration to cover the complete dialogue audio.
- Airport A1 zh-CN MP4: 20.56s, audio 20.528s, 1920x1080, 25fps, H.264/AAC, 535,332 bytes.
- Frames: 514; passport handoff frames: 14; ownership states: traveler / in_transfer / staff.
- MP4 SHA256: a5b932b8c4f1a07f2f0bfdefcae3992ca205d4a23e38bdeaaa7c68b33d285447.
- Artifact: daily-english-airport-passport-video, ID 17393552761.
- Limitation: stylized single-prop interpolation and simplified grip marks; no physically simulated fingers. Visual review pending.
- Next: improve hand contact and finger pose visuals around the single passport prop, then review rendered frames for clipping and hand alignment.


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
