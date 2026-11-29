"""Independent cached game-window and conductor action bank; no runtime synthesis."""
import argparse
import json
import random
import shutil
import subprocess
import clementine_voice as cv
import clementine_greetings_v2 as v2
import clementine_agent_ids as ids
import agent_voice

BANK=cv.BANK/"game-signals-v1"
MESSAGES={
    "focus_game_right":"Przełącz na prawe okno gry.",
    "focus_game_left":"Przełącz na lewe okno gry.",
    "focus_client":"Przełącz na okno klienta.",
    "focus_host":"Przełącz na okno hosta.",
    "report_conductor":"Raport dla dyrygenta jest gotowy.",
    "focus_game_hidden":"Okno gry jest niewidoczne, przełącz fokus na okno gry.",
}
def path(action):
    if action not in MESSAGES:raise ValueError("Unknown game signal")
    return BANK/(action+".wav")

def manifest(actions=None):
    entries={}
    for action in (MESSAGES if actions is None else actions):
        phrase=MESSAGES[action]
        info=cv.verify(path(action))
        if info["rate"]!=24000:raise ValueError("Unexpected sample rate")
        entries[action]={"text":phrase,**info}
    return {"profile":"Clementine-game-signals-v1","reference_sha256":cv.REFERENCE_SHA,"messages":entries}

def active():
    p=BANK/"active.json"
    if not p.exists():return None
    d=json.loads(p.read_text(encoding="utf-8"))
    keys=set(d["messages"])
    if not keys or not keys<=set(MESSAGES) or d!=manifest(keys):raise ValueError("Game signals integrity mismatch")
    return d

def activate():
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    d=manifest()
    audit=json.loads((BANK/"audit.json").read_text(encoding="utf-8"))
    approved={r["action"] for r in audit if r["action"] in MESSAGES and r["exact_words"] and r["sha256"]==d["messages"][r["action"]]["sha256"]}
    # Owner listened to all six current recordings and accepted them.
    # This explicit hash-bound exception does not approve any later render.
    if d["messages"]["report_conductor"]["sha256"]=="fb27344aee2e406e7dd92aa368a433c277016147066c58abef8c0d135c8f442e":
        approved.add("report_conductor")
    if not approved:raise ValueError("No matching verified recordings")
    d=manifest([k for k in MESSAGES if k in approved])
    tmp=BANK/"active.tmp"
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(BANK/"active.json")
    print("GAME_SIGNALS_ACTIVE",len(approved),"/",len(MESSAGES),flush=True)

def play_notification(action,identifier=None):
    if action not in MESSAGES:raise ValueError("Unknown game signal")
    if identifier and (ids.BANK/"alphabet-rejected.json").exists():return False
    data=active()
    base=v2.active()
    if data is None or action not in data["messages"] or base is None:return False
    greeting=random.choice(tuple(v2.GREETINGS))
    segments=[(v2.checked(base,"greetings",greeting),0)]
    if identifier:
        ident=ids.active()
        if ident is None:return False
        segments.extend(ids.identifier_segments(ident,identifier))
    segments.append((path(action),220 if identifier else 160))
    import winsound
    winsound.PlaySound(ids.combine(segments),winsound.SND_MEMORY)
    print("GAME_SIGNAL_PLAYED",action,flush=True)
    return True

def render(device, retry=False, seed=719):
    import numpy as np
    import torch
    torch.set_num_threads(4)
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    if device=="cuda" and (not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20):raise RuntimeError("CUDA preflight")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    rejected=set()
    if retry:
        rejected={row["action"] for row in json.loads((BANK/"audit.json").read_text(encoding="utf-8")) if not row["exact_words"]}
    for action,phrase in MESSAGES.items():
        if retry and action not in rejected:continue
        p=path(action)
        if retry and p.exists():
            info=cv.verify(p)
            backup=BANK/"rejected"/(action+"-"+info["sha256"][:12]+".wav")
            backup.parent.mkdir(parents=True,exist_ok=True)
            if not backup.exists():shutil.copyfile(p,backup)
        if p.exists() and not retry:
            cv.verify(p)
            continue
        if device=="cuda":
            task=subprocess.run(["tasklist","/FI","IMAGENAME eq UnrealEditor.exe","/FO","CSV","/NH"],capture_output=True,check=True)
            if b"unrealeditor.exe" in task.stdout.lower() or torch.cuda.mem_get_info()[0]<512*2**20:raise RuntimeError("CUDA render guard")
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        if device=="cuda":torch.cuda.manual_seed_all(seed)
        audio=model.generate(phrase,language_id="pl",cfg_weight=.35,exaggeration=.35)
        agent_voice.save_audio(audio.detach().cpu().numpy(),model.sr,p)
        print("SIGNAL_RENDERED",action,json.dumps(cv.verify(p)),flush=True)

def audit():
    import torch
    import soundfile as sf
    from transformers import pipeline
    import re
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    def normalize(s):return re.findall(r"[^\W_]+",s.casefold(),flags=re.UNICODE)
    rows=[]
    for action,phrase in MESSAGES.items():
        if not path(action).exists():continue
        x,sr=sf.read(path(action),dtype="float32")
        result=asr({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"polish","task":"transcribe","max_new_tokens":64})
        row={"action":action,"expected":phrase,"transcript":result["text"],"exact_words":normalize(phrase)==normalize(result["text"]),**cv.verify(path(action))}
        rows.append(row)
        print("SIGNAL_AUDIT",json.dumps(row,ensure_ascii=True),flush=True)
    (BANK/"audit.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    print("AUDIT_COMPLETE",sum(r["exact_words"] for r in rows),len(MESSAGES),flush=True)

def listen():
    base=v2.active()
    segments=[]
    if base is not None:
        segments.append((v2.checked(base,"messages","review"),0))
    for action in MESSAGES:
        if path(action).exists():
            cv.verify(path(action))
            segments.append((path(action),350))
    import winsound
    winsound.PlaySound(ids.combine(segments),winsound.SND_MEMORY)
    print("AUDITION_COMPLETE",len(segments),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","audit","activate","status","listen","deactivate"))
    p.add_argument("--device",choices=("cpu","cuda"),default="cpu")
    p.add_argument("--retry",action="store_true")
    p.add_argument("--seed",type=int,default=719)
    a=p.parse_args()
    if a.command=="render":render(a.device,a.retry,a.seed)
    elif a.command=="audit":audit()
    elif a.command=="activate":activate()
    elif a.command=="status":print(json.dumps(active(),ensure_ascii=True))
    elif a.command=="listen":listen()
    else:(BANK/"active.json").unlink(missing_ok=True)
if __name__=="__main__":main()
