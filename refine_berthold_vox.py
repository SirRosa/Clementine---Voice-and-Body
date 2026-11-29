"""Stage 28: controlled VoxCPM2 detail and style comparison against V6."""
import argparse
import json
import random
import subprocess
import time
from pathlib import Path
import agent_voice
import berthold_auditions as lab
from compare_berthold import available_ram
import voice_lab

ROOT=agent_voice.ROOT/"local"/"references"/"B"
REF=ROOT/"stage27-consensus"/"window-1-consensus.wav"
REF_SHA="b0d3f3177c3fd0f0e803c7d9a9764bcbdca3d6dcbbc49d6584a25b8c67d11b50"
BASE=agent_voice.audition_path("vox","B","law-v6-vox")
BASE_SHA="3d1fe829043e5270f343ba5114214246abab2c4d76394fa52eef8420ff797369"
STYLE="low resonant adult male baritone, dry and slightly gravelly, calm controlled conversational delivery, understated authority, natural breathing and Polish articulation, not theatrical"
JOBS=(("law-v7-vox20",20,""),("law-v8-vox20-style",20,STYLE))

def guard(min_ram):
    ram=available_ram()
    if ram<min_ram or b"unrealeditor" in subprocess.check_output(["tasklist","/FO","CSV"]).lower():
        raise RuntimeError(f"Resource guard: {ram} MiB or active Unreal Editor")
    return ram

def render():
    import numpy as np
    import torch
    import os
    if os.environ.get("CLEMENTINE_VOX_CPU_DTYPE")!="float32": raise RuntimeError("Require validated float32 CPU runtime")
    if lab.sha(REF)!=REF_SHA or lab.sha(BASE)!=BASE_SHA: raise ValueError("Reference or V6 baseline changed")
    root=ROOT/"stage28-vox"
    if root.exists(): raise FileExistsError(root)
    for label,_,_ in JOBS:
        if agent_voice.audition_path("vox","B",label).exists(): raise FileExistsError(label)
    preflight=guard(15360)
    before=lab.protected()
    root.mkdir()
    report={"baseline":BASE_SHA,"reference_sha256":REF_SHA,"seed":719,"cfg":2.0,"phrase":lab.PHRASE,"preflight_ram_mib":preflight,"results":[],"owner_review":"PENDING"}
    print("PREFLIGHT",preflight,flush=True)
    try:
        model,rate=voice_lab.load("vox","cpu")
        print("MODEL_READY",flush=True)
        for label,steps,style in JOBS:
            ram=guard(4096)
            random.seed(719);np.random.seed(719);torch.manual_seed(719)
            text=f"({style}){lab.PHRASE}" if style else lab.PHRASE
            t=time.perf_counter()
            audio=model.generate(text=text,reference_wav_path=str(REF),cfg_value=2.0,inference_timesteps=steps)
            out=agent_voice.audition_path("vox","B",label)
            agent_voice.save_audio(audio,rate,out)
            row={"label":label,"steps":steps,"style":style,"generation_seconds":time.perf_counter()-t,"ram_mib":ram,"path":str(out.relative_to(agent_voice.ROOT)),**agent_voice.verify_cached(out)}
            report["results"].append(row)
            print("CANDIDATE",json.dumps(row),flush=True)
    finally:
        report["protected_count"]=len(before)
        report["protected_unchanged"]=before==lab.protected()
        report["v6_unchanged"]=lab.sha(BASE)==BASE_SHA
        (root/"manifest.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        if not report["protected_unchanged"] or not report["v6_unchanged"]: raise RuntimeError("Baseline changed")

def listen():
    import io,wave,winsound
    report=json.loads((ROOT/"stage28-vox"/"manifest.json").read_text(encoding="utf-8"))
    if not report["protected_unchanged"] or not report["v6_unchanged"] or len(report["results"])!=len(JOBS): raise RuntimeError("Incomplete render")
    rows=[(BASE,BASE_SHA),*[(agent_voice.ROOT/r["path"],r["sha256"]) for r in report["results"]]]
    stream=io.BytesIO()
    with wave.open(stream,"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000)
        for i,(path,sha) in enumerate([rows[0],*rows]):
            if lab.sha(path)!=sha: raise ValueError("Hash mismatch")
            if i: w.writeframes(b"\0\0"*(48000*450//1000))
            with wave.open(str(path),"rb") as f:
                if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,48000): raise ValueError("PCM format mismatch")
                w.writeframes(f.readframes(f.getnframes()))
            print("QUEUED",path.name,flush=True)
    winsound.PlaySound(stream.getvalue(),winsound.SND_MEMORY)
    print("PLAYBACK_COMPLETE",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","listen"))
    a=p.parse_args()
    render() if a.command=="render" else listen()
