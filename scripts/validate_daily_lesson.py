import json
from pathlib import Path
import jsonschema

schema=json.loads(Path("schemas/daily-english-lesson.schema.json").read_text())
lesson=json.loads(Path("lessons/daily-english/airport-check-in-a1-001.json").read_text())
jsonschema.validate(lesson,schema)
ids={d["id"] for d in lesson["dialogue"]}
for locale,data in lesson["locales"].items():
    missing=ids-set(data["translations"])
    if missing:
        raise SystemExit(f"{locale}: missing dialogue translations: {sorted(missing)}")
for q in lesson["quiz"]:
    if q["answer"] >= len(q["options"]):
        raise SystemExit("quiz answer index out of range")
print(f"PASS {lesson['id']}: {len(ids)} dialogue lines, {len(lesson['vocabulary'])} words, {len(lesson['quiz'])} quiz questions")
