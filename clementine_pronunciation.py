"""Offline pronunciation corrections; original agent-id-v1 bank stays intact."""
import argparse
import io
import json
import random
import shutil
import subprocess
import wave
import agent_voice
import voice_lab
import clementine_voice as cv
import clementine_greetings_v2 as v2

SOURCE=cv.BANK/"agent-id-v1"
BANK=SOURCE/"pronunciation-v1"
POLISH="Przełącz proszę okno na otwarty edytor"
ENGLISH="Unreal Engine"
FULL=POLISH+" "+ENGLISH
KEYS={("letters","Ó"):"o_acute.wav",("messages","focus_unreal"):"focus_unreal.wav"}

def manifest():
    base=json.loads((SOURCE/"active.json").read_text(encoding="utf-8"))
    u=SOURCE/"letters"/"u0055.wav"
    cv.verify(u,base["letters"]["U"]["sha256"])
    return {"profile":"Clementine-pronunciation-v1","reference_sha256":cv.REFERENCE_SHA,
            "u_sha256":cv.verify(BANK/"o_acute.wav",base["letters"]["U"]["sha256"])["sha256"],
            "focus_sha256":cv.verify(BANK/"focus_unreal.wav")["sha256"],
            "focus_text":FULL,"english_language":"en"}

def active():
    p=BANK/"active.json"
    if not p.is_file(): return None
    d=json.loads(p.read_text(encoding="utf-8"))
    if d["profile"]!="Clementine-pronunciation-v1" or d["reference_sha256"]!=cv.REFERENCE_SHA or d["focus_text"]!=FULL or d["english_language"]!="en":
        raise ValueError("Invalid pronunciation manifest")
    return d

def override(group,key):
    if (group,key) not in KEYS: return None
    data=active()
    if data is None: return None
    p=BANK/KEYS[(group,key)]
    cv.verify(p,data["u_sha256" if group=="letters" else "focus_sha256"])
    return p

def activate():
    d=manifest()
    tmp=BANK/"active.tmp"
    tmp.write_text(json.dumps(d,ensure_ascii=False),encoding="utf-8")
    tmp.replace(BANK/"active.json")
    print("PRONUNCIATION_ACTIVE",json.dumps(d,ensure_ascii=True),flush=True)

def copy_u():
    base=json.loads((SOURCE/"active.json").read_text(encoding="utf-8"))
    src=SOURCE/"letters"/"u0055.wav"
    cv.verify(src,base["letters"]["U"]["sha256"])
    BANK.mkdir(parents=True,exist_ok=True)
    dst=BANK/"o_acute.wav"
    if not dst.exists(): shutil.copyfile(src,dst)
    cv.verify(dst,base["letters"]["U"]["sha256"])

def join_parts(pl,en,gap_ms=65):
    import numpy as np
    return np.concatenate([pl,np.zeros(24000*gap_ms//1000,dtype=np.float32),en])

def render(device):
    copy_u()
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    target=BANK/"focus_unreal.wav"
    if target.exists():
        cv.verify(target)
        print("EXISTS",target,flush=True)
        return
    import numpy as np
    import torch
    torch.set_num_threads(4)
    if device=="cuda":
        if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20:
            raise RuntimeError("CUDA memory guard")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    parts=[]
    for language,text in (("pl",POLISH),("en",ENGLISH)):
        if device=="cuda":
            task=subprocess.run(["tasklist","/FI","IMAGENAME eq UnrealEditor.exe","/FO","CSV","/NH"],capture_output=True,check=True)
            if b"unrealeditor.exe" in task.stdout.lower() or torch.cuda.mem_get_info()[0]<512*2**20:
                raise RuntimeError("CUDA render guard")
        random.seed(719)
        np.random.seed(719)
        torch.manual_seed(719)
        if device=="cuda": torch.cuda.manual_seed_all(719)
        audio=model.generate(text,language_id=language,cfg_weight=.35,exaggeration=.35)
        y=v2.trim_edges(audio.detach().cpu().numpy(),model.sr)
        if model.sr!=24000: raise ValueError("Unexpected rate")
        parts.append(y)
        print("PART_RENDERED",language,len(y)/model.sr,flush=True)
    agent_voice.save_audio(join_parts(*parts),24000,target)
    print("PRONUNCIATION_RENDERED",json.dumps(cv.verify(target)),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","activate","status","listen","deactivate"))
    p.add_argument("--device",choices=("cpu","cuda"),default="cpu")
    a=p.parse_args()
    if a.command=="render": render(a.device)
    elif a.command=="activate": activate()
    elif a.command=="status":
        d=active()
        if d and d!=manifest(): raise ValueError("Pronunciation checksum mismatch")
        print(json.dumps(d,ensure_ascii=True))
    elif a.command=="deactivate": (BANK/"active.json").unlink(missing_ok=True)
    else:
        for group,key in KEYS:
            path=override(group,key)
            if path is None: raise RuntimeError("Correction inactive")
            voice_lab.play(path)
            print("CORRECTION_PLAYED",group,key,flush=True)

if __name__=="__main__":
    main()
