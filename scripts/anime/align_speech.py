"""Offline acoustic alignment of known English transcripts."""
import json, subprocess, sys, wave
from pathlib import Path
from pocketsphinx import Decoder
from phoneme_visemes import track

def main():
    source,out=map(Path,sys.argv[1:3])
    timeline=json.loads((source/"speech.json").read_text())
    characters=[]
    for line in timeline["lines"]:
        pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(source/(line["role"]+".wav")),"-ar","16000","-ac","1","-f","s16le","-"])
        decoder=Decoder(samprate=16000)
        transcript=line["text"].lower().replace(".","").replace("?","").replace(",","")
        decoder.set_align_text(transcript)
        decoder.start_utt()
        decoder.process_raw(pcm,False,True)
        decoder.end_utt()
        assert decoder.hyp() is not None
        decoder.set_alignment()
        decoder.start_utt()
        decoder.process_raw(pcm,False,True)
        decoder.end_utt()
        alignment=decoder.get_alignment()
        phones=[]
        previous_tick=0
        for word in alignment:
            for phone in word:
                tick=int(phone.start)
                stop=tick+int(phone.duration)
                assert tick>=previous_tick, ("overlapping acoustic frames",phone.name,tick,previous_tick)
                previous_tick=stop
                start=round(line["start"]+tick/100,9)
                end=min(line["end"],round(line["start"]+stop/100,9))
                if end>start:
                    phones.append({"phone":phone.name.upper(),"start":start,"end":end})
        assert len(phones)>3 and any(p["phone"] not in ("SIL","SP","SPN") for p in phones)
        print("Acoustic phone intervals:",line["role"],json.dumps(phones),flush=True)
        weights=track(phones,timeline["duration"])
        assert len(weights)==150 and any(sum(w.values())>.1 for w in weights)
        characters.append({"role":line["role"],"phones":phones})
    out.mkdir(parents=True,exist_ok=True)
    (out/"alignment.json").write_text(json.dumps({"alignment_method":"forced_alignment","engine":"PocketSphinx","duration":timeline["duration"],"characters":characters},indent=2))
if __name__=="__main__":
    main()
