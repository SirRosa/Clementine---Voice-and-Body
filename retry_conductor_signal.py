"""Offline candidate selection for the difficult conductor notification."""
import argparse
import json
import random
import re
import shutil
import subprocess
import clementine_game_signals as game
import clementine_voice as cv
import agent_voice

KEY="report_conductor"
BANK=game.BANK/"conductor-candidates"
SEEDS=(821,913,42)
def tokens(s):return re.findall(r"[^\W_]+",s.casefold(),flags=re.UNICODE)

def render():
    import numpy as np
    import torch
    torch.set_num_threads(4)
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<4800*2**20:raise RuntimeError("CUDA preflight")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device="cuda",t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    for seed in SEEDS:
        p=BANK/(str(seed)+".wav")
        if p.exists():cv.verify(p);continue
        task=subprocess.run(["tasklist","/FI","IMAGENAME eq UnrealEditor.exe","/FO","CSV","/NH"],capture_output=True,check=True)
        if b"unrealeditor.exe" in task.stdout.lower() or torch.cuda.mem_get_info()[0]<512*2**20:raise RuntimeError("CUDA render guard")
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        y=model.generate(game.MESSAGES[KEY],language_id="pl",cfg_weight=.35,exaggeration=.35)
        agent_voice.save_audio(y.detach().cpu().numpy(),model.sr,p)
        print("CONDUCTOR_RENDERED",seed,json.dumps(cv.verify(p)),flush=True)

def select():
    import torch
    import soundfile as sf
    from transformers import pipeline
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    rows=[]
    for seed in SEEDS:
        p=BANK/(str(seed)+".wav")
        if not p.exists():continue
        x,sr=sf.read(p,dtype="float32")
        result=asr({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"polish","task":"transcribe","max_new_tokens":64})
        row={"seed":seed,"action":KEY,"expected":game.MESSAGES[KEY],"transcript":result["text"],"exact_words":tokens(result["text"])==tokens(game.MESSAGES[KEY]),**cv.verify(p)}
        rows.append(row)
        print("CONDUCTOR_AUDIT",json.dumps(row,ensure_ascii=True),flush=True)
    (BANK/"audit.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    good=next((r for r in rows if r["exact_words"]),None)
    if good is None:
        print("CONDUCTOR_NO_MATCH",flush=True)
        return
    target=game.path(KEY)
    backup=game.BANK/"rejected"/(KEY+"-"+cv.verify(target)["sha256"][:12]+".wav")
    backup.parent.mkdir(parents=True,exist_ok=True)
    if not backup.exists():shutil.copyfile(target,backup)
    temp=target.with_suffix(".tmp")
    shutil.copyfile(BANK/(str(good["seed"])+".wav"),temp)
    cv.verify(temp,good["sha256"])
    temp.replace(target)
    audit=json.loads((game.BANK/"audit.json").read_text(encoding="utf-8"))
    audit=[good if r["action"]==KEY else r for r in audit]
    tmp=game.BANK/"audit.tmp"
    tmp.write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(game.BANK/"audit.json")
    print("CONDUCTOR_SELECTED",good["seed"],flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=("render","select"))
    a=p.parse_args()
    render() if a.command=="render" else select()
