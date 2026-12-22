"""Protect the accepted check-in source files until versioned migration."""
import json
import subprocess
from pathlib import Path

def verify(root):
    manifest = json.loads((root / "scenes/airport-checkin/baseline-v1.json").read_text())
    for path, expected in manifest["git_blobs"].items():
        actual = subprocess.check_output(["git", "hash-object", "--", path], cwd=root, text=True).strip()
        if actual != expected:
            raise SystemExit(f"Locked check-in input changed: {path}; preserve v1 before migration")
    print(f"PASS: {len(manifest['git_blobs'])} locked check-in inputs")

if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1])
