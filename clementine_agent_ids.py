"""V14 cached agent identification and additional test-control messages."""
import argparse
import io
import json
import random
import re
import subprocess
import unicodedata
import wave
import agent_voice
import voice_lab
import clementine_voice as cv
import clementine_greetings_v2 as v2
import clementine_pronunciation as pronunciation

BANK=cv.BANK/"agent-id-v1"
MESSAGES={
    "focus_unreal":"Przełącz proszę okno na otwarty edytor Unreal Engine",
    "tests_wait":"Testy nadal trwają, poczekaj jeszcze chwilę",
    "controls_wait":"Nadal czekam aż zwolnisz mi dostęp do komputera",
}
DIGITS=dict(zip("0123456789",("zero","jeden","dwa","trzy","cztery","pięć","sześć","siedem","osiem","dziewięć")))
LETTERS=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",("a","be","ce","de","e","ef","gie","ha","i","jot","ka","el","em","en","o","pe","ku","er","es","te","u","fał","wu","iks","igrek","zet")))
LETTERS.update({"Ą":"ą","Ć":"cie","Ę":"ę","Ł":"eł","Ń":"eń","Ó":"u kreskowane","Ś":"eś","Ź":"ziet","Ż":"żet"})
GROUPS={"messages":MESSAGES,"digits":DIGITS,"letters":LETTERS}

def file_for(group,key):
    # ASCII file names even for Polish letters and case-insensitive Windows.
    filename=f"u{ord(key):04x}" if group=="letters" else key
    return BANK/group/(filename+".wav")

def verified_manifest():
    data={"profile":"Clementine-agent-id-v1","reference_sha256":cv.REFERENCE_SHA}
    for group,phrases in GROUPS.items():
        data[group]={}
        for key,phrase in phrases.items():
            info=cv.verify(file_for(group,key))
            if info["rate"]!=24000: raise ValueError("Unexpected sample rate")
            data[group][key]={"text":phrase,**info}
    return data

def active():
    p=BANK/"active.json"
    if not p.is_file(): return None
    d=json.loads(p.read_text(encoding="utf-8"))
    if d["profile"]!="Clementine-agent-id-v1" or d["reference_sha256"]!=cv.REFERENCE_SHA:
        raise ValueError("Invalid extension")
    for group,phrases in GROUPS.items():
        if set(d[group])!=set(phrases) or any(d[group][k]["text"]!=t for k,t in phrases.items()):
            raise ValueError("Incomplete extension")
    return d

def message_manifest():
    data={"profile":"Clementine-agent-messages-v1","reference_sha256":cv.REFERENCE_SHA,"messages":{}}
    for key,phrase in MESSAGES.items():
        info=cv.verify(file_for("messages",key))
        if info["rate"]!=24000: raise ValueError("Unexpected sample rate")
        data["messages"][key]={"text":phrase,**info}
    return data

def messages_active():
    p=BANK/"messages-active.json"
    if not p.is_file(): return None
    d=json.loads(p.read_text(encoding="utf-8"))
    if d["profile"]!="Clementine-agent-messages-v1" or d["reference_sha256"]!=cv.REFERENCE_SHA:
        raise ValueError("Invalid message extension")
    if set(d["messages"])!=set(MESSAGES) or any(d["messages"][k]["text"]!=t for k,t in MESSAGES.items()):
        raise ValueError("Incomplete message extension")
    return d

def activate_messages():
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    d=message_manifest()
    tmp=BANK/"messages-active.tmp"
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(BANK/"messages-active.json")
    print("MESSAGES_ACTIVE",len(MESSAGES),flush=True)

def activate():
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    d=verified_manifest()
    tmp=BANK/"active.tmp"
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(BANK/"active.json")
    print("EXTENSION_ACTIVE",sum(len(p) for p in GROUPS.values()),flush=True)

def parse_id(identifier):
    # Preserve leading zeros, letter order and group boundaries.
    identifier=unicodedata.normalize("NFC",identifier).upper().strip()
    if not identifier or len(identifier)>64: raise ValueError("Invalid identifier length")
    groups=re.split(r"[ _-]+",identifier)
    if any(not g for g in groups): raise ValueError("Empty identifier group")
    if any(c not in DIGITS and c not in LETTERS for g in groups for c in g):
        raise ValueError("Unsupported identifier character")
    if sum(map(len,groups))>32: raise ValueError("Identifier too long")
    return groups

def checked(data,group,key):
    p=file_for(group,key)
    cv.verify(p,data[group][key]["sha256"])
    return pronunciation.override(group,key) or p

def identifier_segments(data,identifier):
    segments=[]
    for group in parse_id(identifier):
        for i,c in enumerate(group):
            category="digits" if c in DIGITS else "letters"
            segments.append((checked(data,category,c),85 if i else 220))
    return segments

def combine(segments):
    result=io.BytesIO()
    with wave.open(result,"wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        for path,gap_ms in segments:
            w.writeframes(b"\x00\x00"*(24000*gap_ms//1000))
            with wave.open(str(path),"rb") as f:
                if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,24000):
                    raise ValueError("Incompatible PCM format")
                w.writeframes(f.readframes(f.getnframes()))
    return result.getvalue()

def play_notification(action,identifier=None,greeting=None):
    if action not in MESSAGES and action not in v2.MESSAGES: raise ValueError("Unknown action")
    # Owner rejected the first alphabet after listening. Do not speak those
    # identifiers in production, even when their WAV hashes are valid.
    if identifier and (BANK/"alphabet-rejected.json").is_file(): return False
    data=active()
    base=v2.active()
    if base is None: return False
    if data is None:
        if identifier or action not in MESSAGES: return False
        data=messages_active()
        if data is None: return False
    greeting=greeting or random.choice(tuple(v2.GREETINGS))
    segments=[(v2.checked(base,"greetings",greeting),0)]
    if identifier: segments.extend(identifier_segments(data,identifier))
    message=checked(data,"messages",action) if action in MESSAGES else v2.checked(base,"messages",action)
    segments.append((message,220 if identifier else 160))
    import winsound
    winsound.PlaySound(combine(segments),winsound.SND_MEMORY)
    print("EXTENSION_PLAYED",greeting,identifier or "-",action,flush=True)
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
    for group,phrases in GROUPS.items():
        for key,phrase in phrases.items():
            path=file_for(group,key)
            if path.exists():
                cv.verify(path)
                continue
            if device=="cuda":
                # Abort this offline render at a safe clip boundary if an
                # Unreal Editor session starts after the initial preflight.
                running=subprocess.run(["tasklist","/FI","IMAGENAME eq UnrealEditor.exe","/FO","CSV","/NH"],capture_output=True,check=True)
                if b"unrealeditor.exe" in running.stdout.lower() or torch.cuda.mem_get_info()[0]<512*2**20:
                    raise RuntimeError("CUDA render guard: Unreal active or VRAM exhausted; existing clips preserved")
            random.seed(719)
            np.random.seed(719)
            torch.manual_seed(719)
            if device=="cuda": torch.cuda.manual_seed_all(719)
            audio=model.generate(phrase+("." if group!="messages" else ""),language_id="pl",cfg_weight=.35,exaggeration=.35)
            y=audio.detach().cpu().numpy()
            if group!="messages": y=v2.trim_edges(y,model.sr)
            # Existing PCM validator requires >250 ms; pad short valid syllables.
            if y.size<=model.sr//4:
                y=np.pad(y,(0,model.sr//4+1-y.size))
            agent_voice.save_audio(y,model.sr,path)
            print("ID_RENDERED",group,key,json.dumps(cv.verify(path)),flush=True)
    print("ID_RENDER_COMPLETE",flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","activate","activate-messages","status","listen","symbols","deactivate"))
    p.add_argument("--device",choices=("cpu","cuda"),default="cpu")
    p.add_argument("--action",choices=tuple(v2.MESSAGES)+tuple(MESSAGES),default="focus_unreal")
    p.add_argument("--agent-id")
    p.add_argument("--greeting",choices=v2.GREETINGS)
    p.add_argument("--group",choices=("digits","letters"),default="digits")
    a=p.parse_args()
    if a.command=="render": render(a.device)
    elif a.command=="activate": activate()
    elif a.command=="activate-messages": activate_messages()
    elif a.command=="status":
        d=active()
        if d and d!=verified_manifest(): raise ValueError("Checksum mismatch")
        m=messages_active()
        if m and m!=message_manifest(): raise ValueError("Message checksum mismatch")
        fix=pronunciation.active()
        if fix and fix!=pronunciation.manifest(): raise ValueError("Pronunciation checksum mismatch")
        print(json.dumps({"identifier_quarantined":(BANK/"alphabet-rejected.json").is_file(),"pronunciation_corrected":bool(fix),"full":{g:len(d[g]) for g in GROUPS} if d else None,"messages_only":len(m["messages"]) if m else None}))
    elif a.command=="deactivate":
        (BANK/"active.json").unlink(missing_ok=True)
        (BANK/"messages-active.json").unlink(missing_ok=True)
    elif a.command=="symbols":
        d=active()
        if not d: raise RuntimeError("Extension inactive")
        for key in GROUPS[a.group]:
            voice_lab.play(checked(d,a.group,key))
            print("SYMBOL_PLAYED",key,flush=True)
    else:
        if not play_notification(a.action,a.agent_id,a.greeting): raise RuntimeError("Extension inactive")

if __name__=="__main__":
    main()
