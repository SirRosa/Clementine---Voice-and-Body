"""Manual review of E omitted by ASR; no production activation."""
import argparse
import json
import wave
import numpy as np
from pathlib import Path
import repair_alphabet_full as full
import clementine_voice as cv
import agent_voice
import voice_lab

SOURCE=full.file("E","sources",2)
SHA="50b95ec049b6b0cc657167e25d78ca27e0c4e805ba3c30cc07a729a460399209"
BANK=full.BANK/"manual-E"
def audio():
    cv.verify(SOURCE,SHA)
    with wave.open(str(SOURCE),"rb") as f:
        return np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").astype(np.float32)/32768,f.getframerate()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=("inspect","crop","listen"))
    p.add_argument("--start",type=float)
    p.add_argument("--end",type=float)
    p.add_argument("--label",choices=("a","b","c"))
    a=p.parse_args()
    x,sr=audio()
    if a.command=="inspect":
        for i in range(int(.7*sr),int(2.4*sr),int(.02*sr)):
            y=x[i:i+int(.02*sr)]
            rms=20*np.log10(max(1e-8,np.sqrt(np.mean(y*y))))
            print(f"{i/sr:.2f} {rms:.1f}")
    elif a.command=="crop":
        if not a.label or a.start is None or a.end is None or not 0<=a.start<a.end<=len(x)/sr:raise ValueError("Invalid crop")
        y=x[round(a.start*sr):round(a.end*sr)].copy()
        n=min(sr//200,len(y)//2)
        y[:n]*=np.linspace(0,1,n)
        y[-n:]*=np.linspace(1,0,n)
        if len(y)<=sr//4:y=np.pad(y,(0,sr//4+1-len(y)))
        out=BANK/(a.label+".wav")
        if out.exists():raise FileExistsError(out)
        agent_voice.save_audio(y,sr,out)
        print("MANUAL_CROP",json.dumps({"source_sha256":SHA,"bounds":[a.start,a.end],**cv.verify(out)}))
    else:
        for path in sorted(BANK.glob("*.wav")):
            voice_lab.play(path)
            print("PLAYED",path.name,flush=True)
if __name__=="__main__":main()
