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
