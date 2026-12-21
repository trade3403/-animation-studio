"""Inspect VRM 0 humanoid candidates without approving or modifying assets."""
import hashlib
import json
import struct
import sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs

REQUIRED = {"hips","spine","head","neck","leftUpperArm","rightUpperArm",
            "leftLowerArm","rightLowerArm","leftHand","rightHand",
            "leftUpperLeg","rightUpperLeg","leftLowerLeg","rightLowerLeg","leftFoot","rightFoot"}

def inspect(path):
    raw = Path(path).read_bytes()
    if len(raw)<20 or raw[:4]!=b"glTF" or struct.unpack_from("<II",raw,4)!=(2,len(raw)):
        raise ValueError("Invalid GLB")
    n,kind=struct.unpack_from("<II",raw,12)
    if kind!=0x4e4f534a or n>len(raw)-20:
        raise ValueError("Invalid JSON chunk")
    g=json.loads(raw[20:20+n])
    vrm=g["extensions"]["VRM"]
    mapping={}
    for b in vrm["humanoid"]["humanBones"]:
        role,idx=b["bone"],b["node"]
        if role in mapping or not isinstance(idx,int) or not 0<=idx<len(g["nodes"]):
            raise ValueError("Invalid humanoid mapping")
        mapping[role]=g["nodes"][idx]["name"]
    missing=sorted(REQUIRED-mapping.keys())
    meta=vrm["meta"]
    url=urlparse(meta.get("otherLicenseUrl",""))
    terms=parse_qs(url.query) if url.scheme=="https" and url.hostname=="hub.vroid.com" and url.path=="/license" else {}
    rights=all(terms.get(k)==[v] for k,v in {"corporate_commercial_use":"allow","personal_commercial_use":"profit","modification":"allow","redistribution":"allow","allowed_to_use_user":"everyone"}.items())
    return {"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"metadata":meta,
            "humanoid":mapping,"missing_roles":missing,"skins":len(g.get("skins",[])),
            "images":len(g.get("images",[])),"embedded_rights_match":rights,
            "technical_candidate":not missing and bool(g.get("skins")) and bool(g.get("images")),
            "approved":False}

if __name__=="__main__":
    print(json.dumps(inspect(sys.argv[1]),ensure_ascii=False,indent=2))
