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
