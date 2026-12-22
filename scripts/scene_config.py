"""Versioned scene configuration; explicit supported profiles only."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = {(name,"v1"): f"scenes/{name}/scene-v1.json"
            for name in ("airport-checkin", "airport-boarding", "restaurant-ordering", "hotel-checkin")}
PROFILES = {"airport-checkin": ("checkin-v1", "artifacts-camera-composed"),
            "airport-boarding": ("boarding-v1", "artifacts-airport-boarding"),
            "restaurant-ordering": ("restaurant-v1", "artifacts-restaurant-ordering"),
            "hotel-checkin": ("hotel-v1", "artifacts-hotel-checkin")}

def load_scene(scene_id, version, root=ROOT):
    key=(scene_id,version)
    if key not in REGISTRY:
        raise ValueError("unsupported scene/version")
    data=json.loads((root / REGISTRY[key]).read_text())
    if data.get("schema_version")!=1 or (data.get("scene_id"),data.get("version"))!=key:
        raise ValueError("scene identity mismatch")
    profile, expected_output = PROFILES[scene_id]
    if data.get("action_profile")!=profile or data.get("character_version")!="v1":
        raise ValueError("unsupported action or character version")
    if data.get("output")!=expected_output:
        raise ValueError("unexpected output directory")
    for field, prefix in (("background","assets/scenes"),("lesson","lessons/daily-english")):
        p=(root / data[field]).resolve()
        if not p.is_relative_to((root / prefix).resolve()) or not p.is_file():
            raise ValueError("invalid scene asset: "+field)
    output=(root / data["output"]).resolve()
    if output != root.resolve() / expected_output:
        raise ValueError("output symlink or escape")
    return data

