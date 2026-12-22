"""Validate reusable v1 character geometry and material definitions."""
from pathlib import Path
import copy
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = "{http://www.w3.org/2000/svg}"

def canonical(node):
    return ET.canonicalize(ET.tostring(node, encoding="unicode"), strip_text=True)

def compose(scene, assets):
    result = copy.deepcopy(scene)
    defs = result.find(NS + "defs")
    for role, asset in assets.items():
        original = next(n for n in result if n.get("id") == role)
        group = next(n for n in asset if n.get("id") == role)
        for material in asset.find(NS + "defs"):
            existing = next((n for n in defs if n.get("id") == material.get("id")), None)
            if existing is None:
                defs.append(copy.deepcopy(material))
            elif canonical(existing) != canonical(material):
                raise ValueError("material collision: " + material.get("id"))
        index = list(result).index(original)
        result.remove(original)
        result.insert(index, copy.deepcopy(group))
    ids = [n.get("id") for n in result.iter() if n.get("id")]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate SVG IDs")
    for n in result.iter():
        for value in n.attrib.values():
            for ref in re.findall(r"url\(#([^)]*)\)", value):
                if ref not in ids:
                    raise ValueError("missing SVG material: " + ref)
    return result

def main():
    scene = ET.parse(ROOT / "assets/scenes/airport-svg-s35.svg").getroot()
    assets = {r: ET.parse(ROOT / f"assets/characters/v1/{r}.svg").getroot()
              for r in ("traveler", "staff")}
    rebuilt = compose(scene, assets)
    assert canonical(scene) == canonical(rebuilt), "character reconstruction changed scene"
    import cairosvg
    def render(root):
        return cairosvg.svg2png(bytestring=ET.tostring(root), output_width=1920, output_height=1080)
    assert render(scene) == render(rebuilt), "static render mismatch"
    print("PASS: 2 character assets; exact canonical scene and 1080p PNG reconstruction")

if __name__ == "__main__":
    main()
