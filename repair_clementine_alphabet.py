"""Alphabet v2 candidates. No automatic production activation."""
import argparse
import json
import random
import re
import subprocess
import shutil
from pathlib import Path
import clementine_voice as cv
import clementine_agent_ids as ids
import clementine_greetings_v2 as v2
import agent_voice
import voice_lab

BANK=ids.BANK/"alphabet-context-v1"
NAMES={**ids.LETTERS,"Ó":"u"}
KEYS=[k for k in NAMES if k!="Ó"]
# Small contextual groups. Letter names written explicitly, never as acronyms.
GROUPS=[KEYS[i:i+5] for i in range(0,len(KEYS),5)]
def carrier(group):
    return " ".join("Litera "+NAMES[k]+"." for k in group)+" Koniec."
def tokens(text):
    return re.findall(r"[^\W_]+",text.casefold(),flags=re.UNICODE)
def source(i):
    return BANK/"sources"/f"group-{i:02d}.wav"
def dest(key):
    return BANK/"letters"/f"u{ord(key):04x}.wav"

def render(device):
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    import numpy as np
    import torch
    torch.set_num_threads(4)
    if device=="cuda" and (not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20):
        raise RuntimeError("CUDA preflight")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    for i,group in enumerate(GROUPS):
        p=source(i)
        if p.exists():
            cv.verify(p)
            continue
        if device=="cuda":
            task=subprocess.run(["tasklist","/FI","IMAGENAME eq UnrealEditor.exe","/FO","CSV","/NH"],capture_output=True,check=True)
            if b"unrealeditor.exe" in task.stdout.lower() or torch.cuda.mem_get_info()[0]<512*2**20:
                raise RuntimeError("CUDA render guard")
        random.seed(821+i)
        np.random.seed(821+i)
        torch.manual_seed(821+i)
        if device=="cuda": torch.cuda.manual_seed_all(821+i)
        audio=model.generate(carrier(group),language_id="pl",cfg_weight=.35,exaggeration=.35)
        agent_voice.save_audio(audio.detach().cpu().numpy(),model.sr,p)
        print("CARRIER_RENDERED",i,json.dumps(cv.verify(p)),flush=True)
    print("CARRIERS_COMPLETE",flush=True)

def match_chunks(chunks,group):
    # Reject unexpected words, missing anchors, repetitions or mismatched order.
    words=[]
    for chunk in chunks:
        ts=chunk.get("timestamp")
        if not ts or ts[0] is None or ts[1] is None: return None
        for word in tokens(chunk["text"]):
            words.append((word,float(ts[0]),float(ts[1])))
    if len(words)!=2*len(group)+1 or words[-1][0]!="koniec": return None
    result=[]
    for i,key in enumerate(group):
        anchor,target,next_anchor=words[2*i:2*i+3]
        if anchor[0]!="litera" or next_anchor[0] not in ("litera","koniec"): return None
        if target[0] not in {key.casefold(),NAMES[key].casefold()}: return None
        # Reject overlapping/broken word timings.
        start,end=target[1:]
        if not (anchor[1]<=anchor[2]<=start<end<=next_anchor[1]+.04): return None
        if not .12<=end-start<=1.25: return None
        result.append((key,start,end))
    return result

def extract():
    import numpy as np
    import soundfile as sf
    import torch
    from transformers import pipeline
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    rows=[]
    for i,group in enumerate(GROUPS):
        p=source(i)
        if not p.exists(): continue
        x,sr=sf.read(p,dtype="float32")
        result=asr({"raw":x,"sampling_rate":sr},return_timestamps="word",generate_kwargs={"language":"polish","task":"transcribe","max_new_tokens":96})
        aligned=match_chunks(result.get("chunks",[]),group)
        row={"group":group,"expected":carrier(group),"transcript":result["text"],"chunks":result.get("chunks",[]),"accepted":bool(aligned)}
        if aligned:
            row["clips"]={}
            for key,start,end in aligned:
                y=x[round(start*sr):round(end*sr)].copy()
                if len(y)==0 or np.max(np.abs(y))<.001: raise ValueError("Empty crop")
                n=min(sr//200,len(y)//2)
                if n:
                    y[:n]*=np.linspace(0,1,n)
                    y[-n:]*=np.linspace(1,0,n)
                if len(y)<=sr//4: y=np.pad(y,(0,sr//4+1-len(y)))
                path=dest(key)
                if not path.exists(): agent_voice.save_audio(y,sr,path)
                row["clips"][key]={"start":start,"end":end,**cv.verify(path)}
        rows.append(row)
        print("ALIGNMENT",i,json.dumps(row,ensure_ascii=True),flush=True)
    if dest("U").exists() and not dest("Ó").exists(): shutil.copyfile(dest("U"),dest("Ó"))
    (BANK/"alignment.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    print("EXTRACTED",sum(dest(k).exists() for k in NAMES),"/35",flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","extract","listen"))
    p.add_argument("--device",choices=("cpu","cuda"),default="cpu")
    a=p.parse_args()
    if a.command=="render": render(a.device)
    elif a.command=="extract": extract()
    else:
        import time
        for key in NAMES:
            path=dest(key)
            if path.exists():
                voice_lab.play(path)
                print("CANDIDATE_PLAYED",key,flush=True)
                time.sleep(.2)

if __name__=="__main__":
    main()
