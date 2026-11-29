"""Natural V14 notifications: independently rendered greetings and messages."""
import argparse
import io
import json
import random
import wave
from pathlib import Path
import clementine_voice as cv
import agent_voice

BANK=cv.BANK/"natural-v1"
GREETINGS={
    "hej":"Hej",
    "hejj":"Hejj",
    "hejka":"Hejka",
    "hejo":"Hejo",
    "hai":"Hai!",
    "halo":"Halo?",
}
MESSAGES={
    "decision":"Potrzebuję, abyś podjął decyzję.",
    "review":"Skończyłam pracę, czekam na weryfikację.",
    "controls":"Przekaż mi proszę kontrolę nad myszą i klawiaturą na chwilę.",
    "continue":"Potrzebuję od ciebie dalszych instrukcji.",
    "transfer":"Skończyłam pracę i mam gotowy raport!",
    "error":"Przydałaby się mi tutaj twoja pomoc.",
}
KIND_ACTION={"success":"review","decision":"decision","error":"error"}
GAP_MS=160
def file_for(group,key):
    return BANK/group/(key+".wav")

def verified_manifest():
    data={"profile":"Clementine-natural-v1","reference_sha256":cv.REFERENCE_SHA}
    for group,phrases in (("greetings",GREETINGS),("messages",MESSAGES)):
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
    if data["profile"]!="Clementine-natural-v1" or data["reference_sha256"]!=cv.REFERENCE_SHA:
        raise ValueError("Invalid natural notification bank")
    for group,phrases in (("greetings",GREETINGS),("messages",MESSAGES)):
        if set(data[group])!=set(phrases) or any(data[group][key]["text"]!=phrase for key,phrase in phrases.items()):
            raise ValueError("Incomplete or outdated bank")
    return data

def activate():
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    data=verified_manifest()
    tmp=BANK/"active.tmp"
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(BANK/"active.json")
    print("NATURAL_ACTIVE",json.dumps(data,ensure_ascii=True),flush=True)

def combine(greeting,message):
    frames=[]
    for path in (greeting,message):
        with wave.open(str(path),"rb") as f:
            if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,24000):
                raise ValueError("Incompatible PCM format")
            frames.append(f.readframes(f.getnframes()))
    result=io.BytesIO()
    with wave.open(result,"wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(frames[0]+b"\x00\x00"*(24000*GAP_MS//1000)+frames[1])
    return result.getvalue()

def play_notification(action,greeting=None):
    if action not in MESSAGES:
        raise ValueError("Unknown notification action")
    data=active()
    if data is None:
        return False
    greeting=greeting or random.choice(tuple(GREETINGS))
    if greeting not in GREETINGS:
        raise ValueError("Unknown greeting")
    paths=[]
    for group,key in (("greetings",greeting),("messages",action)):
        path=file_for(group,key)
        cv.verify(path,data[group][key]["sha256"])
        paths.append(path)
    # A single synchronous PCM playback avoids interleaving the two segments
    # within this notification; no AI import or temporary audio file.
    import winsound
    winsound.PlaySound(combine(*paths),winsound.SND_MEMORY)
    print("NATURAL_PLAYED",greeting,action,flush=True)
    return True

def render(device):
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    import numpy as np
    import torch
    torch.set_num_threads(4)
    if device=="cuda":
        if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20:
            raise RuntimeError("CUDA memory guard")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    for group,phrases in (("greetings",GREETINGS),("messages",MESSAGES)):
        for i,(key,phrase) in enumerate(phrases.items()):
            path=file_for(group,key)
            if path.exists():
                print("EXISTS",group,key,json.dumps(cv.verify(path)),flush=True)
                continue
            # A different reproducible seed per greeting encourages variation.
            seed=719+i if group=="greetings" else 719
            random.seed(seed)
            np.random.seed(seed)
            torch.manual_seed(seed)
            if device=="cuda": torch.cuda.manual_seed_all(seed)
            audio=model.generate(phrase,language_id="pl",cfg_weight=.35,exaggeration=.35)
            agent_voice.save_audio(audio.detach().cpu().numpy(),model.sr,path)
            print("RENDERED",group,key,json.dumps(cv.verify(path)),flush=True)
    print("RENDER_COMPLETE",flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","activate","status","listen","deactivate"))
    p.add_argument("--device",choices=("cpu","cuda"),default="cpu")
    p.add_argument("--action",choices=MESSAGES)
    p.add_argument("--greeting",choices=GREETINGS)
    args=p.parse_args()
    if args.command=="render": render(args.device)
    elif args.command=="activate": activate()
    elif args.command=="status":
        data=active()
        if data and data!=verified_manifest():
            raise ValueError("Bank checksum mismatch")
        print(json.dumps(data,ensure_ascii=True))
    elif args.command=="deactivate":
        (BANK/"active.json").unlink(missing_ok=True)
        print("NATURAL_INACTIVE")
    else:
        for action in ([args.action] if args.action else MESSAGES):
            if not play_notification(action,args.greeting):
                raise RuntimeError("Natural bank not active")

if __name__=="__main__":
    main()
