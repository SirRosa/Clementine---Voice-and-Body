"""V14 natural-v2 bank; preserve v1 and reuse its verified message recordings."""
import argparse
import json
import random
import shutil
import wave
from pathlib import Path
import clementine_voice as cv
import clementine_greetings as v1
import agent_voice
import voice_lab

BANK=cv.BANK/"natural-v2"
GREETINGS={**v1.GREETINGS,"helol":"Heloł!"}
MESSAGES={**v1.MESSAGES,"release":"Skończyłam testy, możesz znowu korzystać z komputera!"}
EXPRESSIONS={"thanks":"Dzięki","please":"Proszę!","end":"To koniec"}
GROUPS={"greetings":GREETINGS,"messages":MESSAGES,"expressions":EXPRESSIONS}
# Polish phonetic spelling and punctuation for shorter natural intonation.
PROMPTS={"hej":"Hej!","hejj":"Heej!","hejka":"Hejka!","hejo":"Hejo!","hai":"Haj!","halo":"Halo?","helol":"Heloł!"}

def file_for(group,key):
    return BANK/group/(key+".wav")

def verified_manifest():
    data={"profile":"Clementine-natural-v2","reference_sha256":cv.REFERENCE_SHA}
    for group,phrases in GROUPS.items():
        data[group]={}
        for key,phrase in phrases.items():
            info=cv.verify(file_for(group,key))
            if info["rate"]!=24000:
                raise ValueError("Unexpected sample rate")
            data[group][key]={"text":phrase,**info}
    return data

def active():
    target=BANK/"active.json"
    if not target.is_file():
        return None
    data=json.loads(target.read_text(encoding="utf-8"))
    if data["profile"]!="Clementine-natural-v2" or data["reference_sha256"]!=cv.REFERENCE_SHA:
        raise ValueError("Invalid v2 bank")
    for group,phrases in GROUPS.items():
        if set(data[group])!=set(phrases) or any(data[group][key]["text"]!=phrase for key,phrase in phrases.items()):
            raise ValueError("Incomplete v2 bank")
    return data

def activate():
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    data=verified_manifest()
    tmp=BANK/"active.tmp"
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(BANK/"active.json")
    print("V2_ACTIVE",json.dumps(data,ensure_ascii=True),flush=True)

def checked(data,group,key):
    p=file_for(group,key)
    cv.verify(p,data[group][key]["sha256"])
    return p

def play_notification(action,greeting=None):
    if action not in MESSAGES:
        raise ValueError("Unknown notification action")
    data=active()
    if data is None: return False
    greeting=greeting or random.choice(tuple(GREETINGS))
    if greeting not in GREETINGS: raise ValueError("Unknown greeting")
    import winsound
    winsound.PlaySound(v1.combine(checked(data,"greetings",greeting),checked(data,"messages",action)),winsound.SND_MEMORY)
    print("V2_PLAYED",greeting,action,flush=True)
    return True

def play_expression(key):
    data=active()
    if data is None: raise RuntimeError("v2 bank inactive")
    voice_lab.play(checked(data,"expressions",key))
    print("EXPRESSION_PLAYED",key,flush=True)

def trim_edges(audio,rate):
    # Only remove quiet edges, not voiced syllables or duration inside speech.
    import numpy as np
    y=np.asarray(audio,dtype=np.float32).reshape(-1)
    peak=float(np.max(np.abs(y)))
    if peak<.001: raise ValueError("Silent greeting")
    block=max(1,rate//100)
    padded=np.pad(y,(0,(-len(y))%block))
    rms=np.sqrt(np.mean(padded.reshape(-1,block)**2,axis=1))
    active=np.flatnonzero(rms>=max(peak*.018,.0002))
    if not len(active): raise ValueError("No active greeting")
    start=max(0,int(active[0])*block-rate//20)
    end=min(len(y),(int(active[-1])+1)*block+rate//15)
    out=y[start:end].copy()
    n=min(rate//200,len(out)//2)
    if n:
        out[:n]*=np.linspace(0,1,n)
        out[-n:]*=np.linspace(1,0,n)
    return out

def render(device):
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    old=v1.active()
    if not old: raise RuntimeError("Verified v1 bank required")
    # Keep six approved message waveforms byte-identical.
    for key in v1.MESSAGES:
        src=v1.file_for("messages",key)
        cv.verify(src,old["messages"][key]["sha256"])
        dst=file_for("messages",key)
        dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists(): shutil.copyfile(src,dst)
        cv.verify(dst,old["messages"][key]["sha256"])
    import numpy as np
    import torch
    torch.set_num_threads(4)
    if device=="cuda":
        if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20:
            raise RuntimeError("CUDA memory guard")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    for group,phrases in GROUPS.items():
        for i,(key,phrase) in enumerate(phrases.items()):
            path=file_for(group,key)
            if path.exists(): continue
            seed=811+i if group=="greetings" else 719
            random.seed(seed)
            np.random.seed(seed)
            torch.manual_seed(seed)
            if device=="cuda": torch.cuda.manual_seed_all(seed)
            prompt=PROMPTS[key] if group=="greetings" else phrase
            audio=model.generate(prompt,language_id="pl",cfg_weight=.35,exaggeration=.35)
            y=audio.detach().cpu().numpy()
            raw_seconds=y.size/model.sr
            if group=="greetings": y=trim_edges(y,model.sr)
            agent_voice.save_audio(y,model.sr,path)
            print("RENDERED_V2",group,key,json.dumps({"raw_seconds":raw_seconds,**cv.verify(path)}),flush=True)
    print("V2_RENDER_COMPLETE",flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","activate","status","listen","expressions","greetings","deactivate"))
    p.add_argument("--device",choices=("cpu","cuda"),default="cpu")
    p.add_argument("--action",choices=MESSAGES)
    p.add_argument("--greeting",choices=GREETINGS)
    p.add_argument("--expression",choices=EXPRESSIONS)
    a=p.parse_args()
    if a.command=="render": render(a.device)
    elif a.command=="activate": activate()
    elif a.command=="status":
        data=active()
        if data and data!=verified_manifest(): raise ValueError("Bank checksum mismatch")
        print(json.dumps(data,ensure_ascii=True))
    elif a.command=="deactivate":
        (BANK/"active.json").unlink(missing_ok=True)
        print("V2_INACTIVE")
    elif a.command=="expressions":
        for key in ([a.expression] if a.expression else EXPRESSIONS): play_expression(key)
    elif a.command=="greetings":
        data=active()
        if not data: raise RuntimeError("v2 bank inactive")
        for key in ([a.greeting] if a.greeting else GREETINGS):
            voice_lab.play(checked(data,"greetings",key))
            print("GREETING_PLAYED",key,flush=True)
    else:
        for key in ([a.action] if a.action else MESSAGES):
            if not play_notification(key,a.greeting): raise RuntimeError("v2 bank inactive")

if __name__=="__main__":
    main()
