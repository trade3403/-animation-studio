"""Versioned scene configuration; explicit supported profiles only."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = {("airport-checkin","v1"): "scenes/airport-checkin/scene-v1.json"}

def load_scene(scene_id, version, root=ROOT):
    key=(scene_id,version)
    if key not in REGISTRY:
        raise ValueError("unsupported scene/version")
    data=json.loads((root / REGISTRY[key]).read_text())
    if data.get("schema_version")!=1 or (data.get("scene_id"),data.get("version"))!=key:
        raise ValueError("scene identity mismatch")
    if data.get("action_profile")!="checkin-v1" or data.get("character_version")!="v1":
        raise ValueError("unsupported action or character version")
    if data.get("output")!="artifacts-camera-composed":
        raise ValueError("unexpected output directory")
    for field, prefix in (("background","assets/scenes"),("lesson","lessons/daily-english")):
        p=(root / data[field]).resolve()
        if not p.is_relative_to((root / prefix).resolve()) or not p.is_file():
            raise ValueError("invalid scene asset: "+field)
    output=(root / data["output"]).resolve()
    if output != root.resolve() / "artifacts-camera-composed":
        raise ValueError("output symlink or escape")
    return data
