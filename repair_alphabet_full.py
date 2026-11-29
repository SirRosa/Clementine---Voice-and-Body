"""Offline full alphabet candidate bank. Never unquarantines the old alphabet."""
import argparse
import json
import random
import shutil
import subprocess
import repair_alphabet_pilot as pilot
import repair_clementine_alphabet as old
import clementine_voice as cv
import agent_voice
import voice_lab

BANK=old.ids.BANK/"alphabet-context-v3"
NAMES=old.NAMES
KEYS=old.KEYS
# Natural varied contexts, with the target isolated by punctuation.
CONTEXTS=[
    ("Wybierz teraz","i zatwierdź."),
    ("Na końcu wpisz","i zapisz wynik."),
    ("Moim zdaniem","będzie najlepszym wyborem."),
    ("Zaznacz znak","a potem naciśnij przycisk."),
    ("Na ekranie widzę","to właściwa odpowiedź."),
    ("Tym razem wybieram","bo tak będzie lepiej."),
    ("Powiedz proszę","bardzo wyraźnie."),
    ("W tym polu jest","sprawdź jeszcze raz."),
]
# Successful pilot clips are copied with their exact hashes.
def file(key,kind,attempt=0):
    return BANK/kind/(f"u{ord(key):04x}"+(f"-{attempt}" if kind=="sources" else "")+".wav")

TARGETED={
    "E":("Zaznacz literę","e","na czerwono."),
    "Q":("Kieruj się","ku","światłu."),
    "V":("Proszę zaznacz literę","fau","na ekranie."),
    "Ą":("Zapisz samogłoskę","ą","na kartce."),
    "Ć":("Znak o nazwie","cie","znajduje się tutaj."),
    "Ę":("Zapisz samogłoskę","ę","na kartce."),
    "Ź":("Wybierz znak","ziet","na ekranie."),
}
def parts(key,attempt):
    if attempt==3 and key in TARGETED:return TARGETED[key]
    pre,post=CONTEXTS[(KEYS.index(key)+attempt*3)%len(CONTEXTS)]
    return pre,NAMES[key],post

def seed_manual_e():
    """Owner selected the second E crop despite imperfect naturalness."""
    src=BANK/"manual-E"/"b.wav"
    if not src.exists(): return
    info=cv.verify(src,"935ce327fadd1a0f067ebd51d57628ae4ea3a46793e75104a0718f0a0fe2c9a4")
    dst=file("E","candidates")
    dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists(): shutil.copyfile(src,dst)
    cv.verify(dst,info["sha256"])

def seed_pilot():
    seed_manual_e()
    rows=json.loads((pilot.BANK/"report.json").read_text(encoding="utf-8"))
    for row in rows:
        key=row["letter"]
        if not row["accepted"]:continue
        src=pilot.path(key,"candidates")
        info=cv.verify(src,row["clip"]["sha256"])
        dst=file(key,"candidates")
        dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists():shutil.copyfile(src,dst)
        cv.verify(dst,info["sha256"])

def render(device,attempt,limit):
    seed_pilot()
    pending=[k for k in KEYS if not file(k,"candidates").exists() and not file(k,"sources",attempt).exists()]
    if not pending:return
    import numpy as np
    import torch
    torch.set_num_threads(4)
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    if device=="cuda" and (not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20):raise RuntimeError("CUDA preflight")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    for key in pending[:limit]:
        if device=="cuda":
            task=subprocess.run(["tasklist","/FI","IMAGENAME eq UnrealEditor.exe","/FO","CSV","/NH"],capture_output=True,check=True)
            if b"unrealeditor.exe" in task.stdout.lower() or torch.cuda.mem_get_info()[0]<512*2**20:raise RuntimeError("CUDA render guard")
        seed=719+KEYS.index(key)+attempt*101
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        if device=="cuda":torch.cuda.manual_seed_all(seed)
        text=", ".join(parts(key,attempt))
        audio=model.generate(text,language_id="pl",cfg_weight=.35,exaggeration=.35)
        p=file(key,"sources",attempt)
        agent_voice.save_audio(audio.detach().cpu().numpy(),model.sr,p)
        print("FULL_RENDERED",key,attempt,json.dumps(cv.verify(p)),flush=True)

def match(key,attempt,chunks):
    # Reuse the pilot's exact-context gate without changing its source files.
    original=pilot.PHRASES
    try:
        pilot.PHRASES={key:parts(key,attempt)}
        return pilot.match(key,chunks)
    finally:pilot.PHRASES=original

def extract(attempt):
    seed_pilot()
    pending=[k for k in KEYS if not file(k,"candidates").exists() and file(k,"sources",attempt).exists()]
    if not pending:return
    import numpy as np
    import soundfile as sf
    import torch
    from transformers import pipeline
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    rows=[]
    for key in pending:
        p=file(key,"sources",attempt)
        x,sr=sf.read(p,dtype="float32")
        result=asr({"raw":x,"sampling_rate":sr},return_timestamps="word",generate_kwargs={"language":"polish","task":"transcribe","max_new_tokens":64})
        bounds=match(key,attempt,result.get("chunks",[]))
        row={"letter":key,"attempt":attempt,"expected":", ".join(parts(key,attempt)),"transcript":result["text"],"chunks":result.get("chunks",[]),"accepted":bool(bounds),"source":cv.verify(p)}
        if bounds:
            a,b=bounds
            y=x[round(a*sr):round(b*sr)].copy()
            if len(y)==0 or np.max(np.abs(y))<.001:row["accepted"]=False
            else:
                n=min(sr//200,len(y)//2)
                if n:
                    y[:n]*=np.linspace(0,1,n)
                    y[-n:]*=np.linspace(1,0,n)
                if len(y)<=sr//4:y=np.pad(y,(0,sr//4+1-len(y)))
                out=file(key,"candidates")
                agent_voice.save_audio(y,sr,out)
                row["clip"]={"bounds":bounds,**cv.verify(out)}
        rows.append(row)
        print("FULL_ALIGNMENT",json.dumps(row,ensure_ascii=True),flush=True)
        # Persist after each completed item, including failures.
        report=BANK/f"attempt-{attempt}.json"
        existing=json.loads(report.read_text(encoding="utf-8")) if report.exists() else []
        tmp=report.with_suffix(".tmp")
        tmp.write_text(json.dumps(existing+[row],ensure_ascii=False,indent=2),encoding="utf-8")
        tmp.replace(report)
    if file("U","candidates").exists() and not file("Ó","candidates").exists():shutil.copyfile(file("U","candidates"),file("Ó","candidates"))
    status()

def status():
    seed_pilot()
    if file("U","candidates").exists() and not file("Ó","candidates").exists():shutil.copyfile(file("U","candidates"),file("Ó","candidates"))
    result={k:cv.verify(file(k,"candidates")) for k in NAMES if file(k,"candidates").exists()}
    if "Ó" in result and result["Ó"]["sha256"]!=result["U"]["sha256"]:raise ValueError("U/Ó mismatch")
    report={"profile":"context-v3","quality":"PENDING_OWNER_LISTENING","candidates":result,"missing":[k for k in NAMES if k not in result]}
    (BANK/"review.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("FULL_STATUS",len(result),"/35",json.dumps(report["missing"],ensure_ascii=True),flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=("render","extract","status","listen"))
    p.add_argument("--device",choices=("cuda","cpu"),default="cpu")
    p.add_argument("--attempt",type=int,choices=range(4),default=0)
    p.add_argument("--limit",type=int,default=34)
    a=p.parse_args()
    if a.command=="render":render(a.device,a.attempt,a.limit)
    elif a.command=="extract":extract(a.attempt)
    elif a.command=="status":status()
    else:
        import time
        for key in NAMES:
            p=file(key,"candidates")
            if p.exists():
                voice_lab.play(p)
                print("FULL_PLAYED",key,flush=True)
                time.sleep(.25)
if __name__=="__main__":main()
