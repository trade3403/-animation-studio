import json
from pathlib import Path
import jsonschema
schema=json.loads(Path("schemas/daily-english-lesson.schema.json").read_text())
manifest=json.loads(Path("lessons/daily-english/manifest.json").read_text())
seen=set()
for item in manifest["lessons"]:
    path=Path(item["path"])
    lesson=json.loads(path.read_text())
    jsonschema.validate(lesson,schema)
    if lesson["id"] != item["id"] or lesson["level"] != item["level"]:
        raise SystemExit(f"manifest mismatch: {path}")
    if lesson["id"] in seen: raise SystemExit(f"duplicate lesson id: {lesson['id']}")
    seen.add(lesson["id"])
    dialogue_ids={d["id"] for d in lesson["dialogue"]}
    for locale,data in lesson["locales"].items():
        missing=dialogue_ids-set(data["translations"])
        if missing: raise SystemExit(f"{lesson['id']} {locale}: missing translations {sorted(missing)}")
    for q in lesson["quiz"]:
        if q["answer"] >= len(q["options"]): raise SystemExit(f"{lesson['id']}: quiz answer out of range")
    print(f"PASS {lesson['id']}: {len(dialogue_ids)} dialogue lines, {len(lesson['vocabulary'])} words, {len(lesson['quiz'])} quiz questions")
print(f"PASS manifest: {len(seen)} unique lessons")
