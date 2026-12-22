"""Sequential scene batch with verified outputs and independent failure status."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from scene_config import ROOT, load_scene

RENDERERS = {
    "airport-checkin": ("render_composed_checkin.py", "daily-english-airport-camera.mp4"),
    "airport-boarding": ("render_airport_boarding.py", "daily-english-airport-boarding.mp4"),
    "hotel-checkin": ("render_hotel.py", "daily-english-hotel-checkin.mp4"),
    "restaurant-ordering": ("render_restaurant.py", "daily-english-restaurant-ordering.mp4"),
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def batch(scenes, root=ROOT, runner=subprocess.run):
    if len(set(scenes)) != len(scenes):
        raise ValueError("duplicate scene")
    configs = [(s, load_scene(s, "v1", root)) for s in scenes]
    if len({c["output"] for _, c in configs}) != len(configs):
        raise ValueError("output collision")
    results = []
    protected = {}
    for scene, cfg in configs:
        out = root / cfg["output"]
        script, filename = RENDERERS[scene]
        report = out / "report.json"
        video = out / filename
        try:
            for p in (report, video):
                if p.is_symlink():
                    raise ValueError("symlink output")
                p.unlink(missing_ok=True)
            runner([sys.executable, str(root/"scripts"/script), "--scene", scene,
                    "--scene-version", "v1", "--locale", "zh-CN"], cwd=root, check=True)
            data = json.loads(report.read_text())
            if (data["status"], data["scene_id"], data["scene_version"], data["character_version"],
                data["resolution"], data["fps"]) != ("passed", scene, "v1", "v1", "1920x1080", 30):
                raise ValueError("report contract mismatch")
            if data["sha256"] != digest(video) or data["bytes"] != video.stat().st_size:
                raise ValueError("video integrity mismatch")
            results.append({"scene": scene, "status": "passed", "sha256": data["sha256"]})
            protected[video] = data["sha256"]
            protected[report] = digest(report)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            results.append({"scene": scene, "status": "failed", "error": str(exc)})
        for p, expected in protected.items():
            if not p.is_file() or digest(p) != expected:
                raise RuntimeError("cross-scene output changed: " + str(p))
    return results

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--scene", action="append", choices=RENDERERS)
    args = p.parse_args()
    results = batch(args.scene or list(RENDERERS))
    print(json.dumps(results, indent=2))
    (ROOT/"scene-batch-report.json").write_text(json.dumps(results, indent=2))
    return int(any(r["status"] != "passed" for r in results))

if __name__ == "__main__":
    sys.exit(main())
