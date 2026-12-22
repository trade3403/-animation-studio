"""Consume actual forced-alignment phone intervals in seconds, not estimated text timing."""
import json, math, sys
from pathlib import Path

GROUPS={
    "a":"AA AE AH AW AY",
    "i":"IH IY Y",
    "u":"UH UW W",
    "e":"EH EY",
    "o":"AO OW OY ER R",
    "closed":"P B M SIL SP SPN",
}
MAP={p:v for v,phones in GROUPS.items() for p in phones.split()}
CONSONANTS=set("CH D DH F G HH JH K L N NG S SH T TH V Z ZH".split())
VOWELS=("a","i","u","e","o")

def track(phones,duration,fps=30):
    assert math.isfinite(duration) and duration>0
    last=0
    for p in phones:
        start,end=float(p["start"]),float(p["end"])
        assert 0<=last<=start<end<=duration+1e-6
        phone=p["phone"].upper().rstrip("012")
        assert phone in MAP or phone in CONSONANTS,phone
        last=end
    assert phones
    result=[]
    for n in range(round(duration*fps)):
        t=(n+.5)/fps
        weights=dict.fromkeys(VOWELS,0.0)
        for p in phones:
            start,end=p["start"],p["end"]
            phone=p["phone"].upper().rstrip("012")
            if start<=t<end and MAP.get(phone)=="closed":
                weights=dict.fromkeys(VOWELS,0.0)
                break
            v=MAP.get(phone,"e")
            if v not in weights: continue
            # Bounded 40 ms coarticulation; consonants use an approximate small opening.
            strength=0.85 if phone in MAP else .18
            w=max(0,min(1,(t-start+.04)/.04,(end-t+.04)/.04))*strength
            weights[v]=max(weights[v],w)
        total=sum(weights.values())
        if total>1: weights={k:v/total for k,v in weights.items()}
        result.append(weights)
    return result

def main():
    src=json.loads(Path(sys.argv[1]).read_text())
    assert src["alignment_method"]=="forced_alignment"
    output={"fps":30,"alignment_method":src["alignment_method"],"tracks":[track(x["phones"],src["duration"]) for x in src["characters"]]}
    Path(sys.argv[2]).write_text(json.dumps(output,indent=2))
if __name__=="__main__":
    main()
