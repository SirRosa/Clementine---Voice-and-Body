"""V14 Clementine notification profile. Playback never imports an AI model."""
import argparse
import hashlib
import json
import random
from pathlib import Path
import agent_voice
import voice_lab

ROOT = voice_lab.ROOT
BANK = ROOT / "local" / "notifications" / "clementine-v14"
REFERENCE = ROOT / "local" / "references" / "A" / "consensus-v1" / "consensus-08-18.wav"
REFERENCE_SHA = "7b0706c37f68672cab72040fdb8cff6c0ab91ee680a0333f32f5fbf8606cbd84"
AUDITION = agent_voice.audition_path("chatterbox", "A", "v3-consensus-08-18-v1")
AUDITION_SHA = "f5370d0a16babb67ea9c53acb4fe069c2534fe1bf0353d037455aed1f1009760"
MODEL = ROOT.parent / "cache" / "hf" / "hub" / "models--ResembleAI--chatterbox" / "snapshots" / "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18"
PHRASES = {
    "decision": "Tu Clementine. Potrzebuję twojej decyzji.",
    "review": "Tu Clementine. Wróć do komputera i sprawdź wynik.",
    "controls": "Tu Clementine. Zwolnij proszę mysz i klawiaturę.",
    "continue": "Tu Clementine. Potrzebuję dalszych instrukcji.",
    "transfer": "Tu Clementine. Przekaż raport do następnego czatu.",
    "error": "Tu Clementine. Potrzebuję twojej pomocy, aby kontynuować.",
}
KIND_ACTION = {"success": "continue", "decision": "decision", "error": "error"}

def verify(path, expected=None):
    info=agent_voice.verify_cached(path)
    if expected is not None and info["sha256"] != expected:
        raise ValueError(f"Checksum mismatch: {path}")
    return info

def read_active():
    path=BANK/"active.json"
    if not path.is_file():
        return None
    data=json.loads(path.read_text(encoding="utf-8"))
    if data["profile"]!="Clementine" or data["reference_sha256"]!=REFERENCE_SHA or data["audition_sha256"]!=AUDITION_SHA:
        raise ValueError("Invalid Clementine profile")
    if set(data["events"])!=set(PHRASES):
        raise ValueError("Incomplete Clementine profile")
    return data

def cached(action):
    if action not in PHRASES:
        raise ValueError("Unknown Clementine action")
    data=read_active()
    if data is None:
        return None
    entry=data["events"][action]
    path=BANK/(action+".wav")
    verify(path,entry["sha256"])
    return path

def render():
    verify(REFERENCE,REFERENCE_SHA)
    verify(AUDITION,AUDITION_SHA)
    import numpy as np
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(4)
    model=ChatterboxMultilingualTTS.from_local(MODEL,device="cpu",t3_model="v3")
    model.prepare_conditionals(str(REFERENCE),exaggeration=.35)
    BANK.mkdir(parents=True,exist_ok=True)
    for action,phrase in PHRASES.items():
        path=BANK/(action+".wav")
        if path.exists():
            print("EXISTS",action,json.dumps(verify(path)),flush=True)
            continue
        random.seed(719)
        np.random.seed(719)
        torch.manual_seed(719)
        audio=model.generate(phrase,language_id="pl",exaggeration=.35,cfg_weight=.35)
        agent_voice.save_audio(audio.detach().cpu().numpy(),model.sr,path)
        print("RENDERED",action,json.dumps(verify(path)),flush=True)

def activate():
    verify(REFERENCE,REFERENCE_SHA)
    verify(AUDITION,AUDITION_SHA)
    events={action:verify(BANK/(action+".wav")) for action in PHRASES}
    data={"profile":"Clementine","reference_sha256":REFERENCE_SHA,"audition_sha256":AUDITION_SHA,"events":events}
    target=BANK/"active.json"
    tmp=target.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,indent=2),encoding="utf-8")
    tmp.replace(target)
    print("CLEMENTINE_ACTIVE",json.dumps(data),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","activate","status","listen","deactivate"))
    p.add_argument("--action",choices=PHRASES)
    a=p.parse_args()
    if a.command=="render": render()
    elif a.command=="activate": activate()
    elif a.command=="status":
        data=read_active()
        if data:
            for action in PHRASES: cached(action)
        print(json.dumps(data))
    elif a.command=="listen":
        for action in ([a.action] if a.action else PHRASES):
            path=BANK/(action+".wav")
            verify(path)
            voice_lab.play(path)
            print("PLAYED",action,flush=True)
    else:
        (BANK/"active.json").unlink(missing_ok=True)
        print("CLEMENTINE_INACTIVE")

if __name__=="__main__":
    main()
