"""Generate and evaluate varied Polish carrier phrases, without production activation."""
import argparse
import json
import random
import subprocess
import repair_clementine_alphabet as old
import clementine_voice as cv
import agent_voice
import voice_lab

BANK=old.ids.BANK/"alphabet-pilot-v2"
# Test high-value letters in GP-010-F2 plus U, and a known badly hallucinated Z.
PHRASES={
    "G":("Wybierz teraz","gie","i zatwierdź."),
    "P":("Na końcu wpisz","pe","i zapisz wynik."),
    "F":("Moim zdaniem","ef","będzie najlepszym wyborem."),
    "U":("W tym miejscu wpisz","u","zamiast cyfry."),
    "Z":("Proszę wybierz","zet","z tej listy."),
}
def path(key,kind):
    return BANK/kind/(key+".wav")

def render(device):
    import numpy as np
    import torch
    torch.set_num_threads(4)
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    if device=="cuda" and (not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20):
        raise RuntimeError("CUDA preflight")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    for i,(key,parts) in enumerate(PHRASES.items()):
        p=path(key,"sources")
        if p.exists():
            cv.verify(p)
            continue
        if device=="cuda":
            task=subprocess.run(["tasklist","/FI","IMAGENAME eq UnrealEditor.exe","/FO","CSV","/NH"],capture_output=True,check=True)
            if b"unrealeditor.exe" in task.stdout.lower() or torch.cuda.mem_get_info()[0]<512*2**20:
                raise RuntimeError("CUDA render guard")
        seed=719+i
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        if device=="cuda": torch.cuda.manual_seed_all(seed)
        text=parts[0]+", "+parts[1]+", "+parts[2]
        audio=model.generate(text,language_id="pl",cfg_weight=.35,exaggeration=.35)
        agent_voice.save_audio(audio.detach().cpu().numpy(),model.sr,p)
        print("PILOT_RENDERED",key,json.dumps(cv.verify(p)),flush=True)

def match(key,chunks):
    prefix,name,suffix=PHRASES[key]
    pre=old.tokens(prefix)
    post=old.tokens(suffix)
    words=[]
    for chunk in chunks:
        ts=chunk.get("timestamp")
        if not ts or ts[0] is None or ts[1] is None: return None
        t=old.tokens(chunk["text"])
        if len(t)!=1: return None
        words.append((t[0],float(ts[0]),float(ts[1])))
    names=[w[0] for w in words]
    if len(names)!=len(pre)+1+len(post): return None
    if names[:len(pre)]!=pre or names[len(pre)+1:]!=post: return None
    if names[len(pre)] not in (key.casefold(),name.casefold()): return None
    a,b=words[len(pre)][1:]
    if not .12<=b-a<=1.2: return None
    if words[len(pre)-1][2]>a or b>words[len(pre)+1][1]+.02: return None
    return a,b

def extract():
    import numpy as np
    import soundfile as sf
    import torch
    from transformers import pipeline
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    rows=[]
    for key in PHRASES:
        p=path(key,"sources")
        if not p.exists(): continue
        x,sr=sf.read(p,dtype="float32")
        result=asr({"raw":x,"sampling_rate":sr},return_timestamps="word",generate_kwargs={"language":"polish","task":"transcribe","max_new_tokens":64})
        bounds=match(key,result.get("chunks",[]))
        row={"letter":key,"expected":" ".join(PHRASES[key]),"transcript":result["text"],"chunks":result.get("chunks",[]),"accepted":bool(bounds)}
        if bounds:
            a,b=bounds
            y=x[round(a*sr):round(b*sr)].copy()
            if len(y)==0 or np.max(np.abs(y))<.001: raise ValueError("Empty crop")
            n=min(sr//200,len(y)//2)
            if n:
                y[:n]*=np.linspace(0,1,n)
                y[-n:]*=np.linspace(1,0,n)
            if len(y)<=sr//4:y=np.pad(y,(0,sr//4+1-len(y)))
            out=path(key,"candidates")
            if not out.exists(): agent_voice.save_audio(y,sr,out)
            row["clip"]={"bounds":bounds,**cv.verify(out)}
        rows.append(row)
        print("PILOT_ALIGNMENT",json.dumps(row,ensure_ascii=True),flush=True)
    (BANK/"report.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    print("PILOT_COMPLETE",sum(r["accepted"] for r in rows),len(rows),flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=("render","extract","listen"))
    p.add_argument("--device",choices=("cuda","cpu"),default="cpu")
    a=p.parse_args()
    if a.command=="render": render(a.device)
    elif a.command=="extract": extract()
    else:
        for key in PHRASES:
            p=path(key,"candidates")
            if p.exists():
                voice_lab.play(p)
                print("PILOT_PLAYED",key,flush=True)
if __name__=="__main__":main()
