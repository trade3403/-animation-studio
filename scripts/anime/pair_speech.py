"""Offline Piper dialogue preview, independent of Blender."""
import json, subprocess, wave, array, math, sys
from pathlib import Path

def main():
    out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
    models=Path(sys.argv[2])
    rate=22050
    total=rate*5
    mix=array.array("h",[0])*total
    timeline=[]
    for role,voice,line,start,end in [
        ("female","en_US-amy-medium","May I see your passport?",0,2.5),
        ("male","en_US-lessac-medium","Sure. Here it is.",2.5,5)]:
        raw=out/(role+"-raw.wav")
        subprocess.run(["piper","--model",str(models/(voice+".onnx")),"--output_file",str(raw)],input=line+"\n",text=True,check=True)
        wav=out/(role+".wav")
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(raw),"-ar",str(rate),"-ac","1","-c:a","pcm_s16le",str(wav)],check=True)
        with wave.open(str(wav),"rb") as w:
            assert w.getframerate()==rate and w.getsampwidth()==2 and w.getnchannels()==1
            samples=array.array("h",w.readframes(w.getnframes()))
        if sys.byteorder!="little": samples.byteswap()
        assert samples and max(abs(s) for s in samples)>500
        offset=round(start*rate)
        assert len(samples)<=round((end-start)*rate),(role,len(samples)/rate)
        mix[offset:offset+len(samples)]=samples
        timeline.append({"role":role,"voice":voice,"text":line,"start":start,"end":start+len(samples)/rate,"window_end":end})
        raw.unlink()
    with wave.open(str(out/"dialogue.wav"),"wb") as w:
        w.setparams((1,2,rate,total,"NONE","not compressed"))
        if sys.byteorder!="little": mix.byteswap()
        w.writeframes(mix.tobytes())
    (out/"speech.json").write_text(json.dumps({"sample_rate":rate,"duration":5,"lines":timeline,"phoneme_alignment":False},indent=2))
if __name__=="__main__":
    main()
