"""Generate the three requested V8 phrases, isolated from production."""
import argparse
import io
import json
import os
import random
import time
import wave
import agent_voice
import berthold_auditions as lab
import refine_berthold_vox as v
import voice_lab

V8=agent_voice.audition_path("vox","B","law-v8-vox20-style")
V8_SHA="11cffc0a5cb23a5a99f02a16621c53cf882008790f8ce5d75c30b15ac9be19b0"
ROOT=v.ROOT/"stage29-phrases"
JOBS=(("v8-hej","Hej, hej Ty"),("v8-scisz-gre","Możesz proszę ściszyć grę? przeszkadza mi w pracy"),("v8-nie-wolaj","Nie musisz go wołać, nie potrzebujemy jego tutaj"))

def render():
    import numpy as np
    import torch
    torch.set_num_threads(4)
    if os.environ.get("CLEMENTINE_VOX_CPU_DTYPE")!="float32": raise RuntimeError("Require validated CPU runtime")
    if lab.sha(V8)!=V8_SHA or lab.sha(v.REF)!=v.REF_SHA: raise ValueError("Approved baseline changed")
    preflight=v.guard(15360)
    protected=lab.protected()
    ROOT.mkdir(exist_ok=False)
    report={"approved_v8_sha256":V8_SHA,"reference_sha256":v.REF_SHA,"style":v.STYLE,"seed":719,"steps":20,"cfg":2.0,"preflight_ram_mib":preflight,"results":[]}
    print("PREFLIGHT",preflight,flush=True)
    try:
        model,rate=voice_lab.load("vox","cpu")
        print("MODEL_READY",flush=True)
        for label,text in JOBS:
            v.guard(4096)
            random.seed(719); np.random.seed(719); torch.manual_seed(719)
            path=ROOT/(label+".wav")
            if path.exists(): raise FileExistsError(path)
            t=time.perf_counter()
            audio=model.generate(text=f"({v.STYLE}){text}",reference_wav_path=str(v.REF),cfg_value=2.0,inference_timesteps=20)
            agent_voice.save_audio(audio,rate,path)
            row={"label":label,"text":text,"generation_seconds":time.perf_counter()-t,**agent_voice.verify_cached(path)}
            report["results"].append(row)
            print("CANDIDATE",json.dumps(row,ensure_ascii=True),flush=True)
    finally:
        report["protected_count"]=len(protected)
        report["protected_unchanged"]=protected==lab.protected()
        report["v8_unchanged"]=lab.sha(V8)==V8_SHA
        (ROOT/"manifest.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        if not report["protected_unchanged"] or not report["v8_unchanged"]: raise RuntimeError("Protected baseline changed")

def rows():
    report=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
    if not report["protected_unchanged"] or not report["v8_unchanged"] or len(report["results"])!=len(JOBS): raise RuntimeError("Incomplete render")
    for row,(label,text) in zip(report["results"],JOBS):
        path=ROOT/(label+".wav")
        if row["label"]!=label or row["text"]!=text or lab.sha(path)!=row["sha256"]: raise RuntimeError("Manifest mismatch")
        yield row,path

def listen():
    import winsound
    stream=io.BytesIO()
    with wave.open(stream,"wb") as w:
        w.setparams((1,2,48000,0,"NONE","not compressed"))
        # Quiet lead-in and repeated first line as headphone warm-up.
        items=list(rows())
        for i,(row,path) in enumerate([items[0],*items]):
            if i: w.writeframes(bytes(48000))
            with wave.open(str(path),"rb") as f:
                if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,48000): raise ValueError("PCM format mismatch")
                w.writeframes(f.readframes(f.getnframes()))
            print("QUEUED",row["label"],flush=True)
    winsound.PlaySound(stream.getvalue(),winsound.SND_MEMORY)
    print("PLAYBACK_COMPLETE",flush=True)

def asr():
    import torch
    import soundfile as sf
    from transformers import pipeline
    from check_audition_asr import normalize,distance
    torch.set_num_threads(4)
    model=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    results=[]
    for row,path in rows():
        x,sr=sf.read(path,dtype="float32")
        transcript=model({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"polish","task":"transcribe"})["text"].strip()
        expected=normalize(row["text"])
        result={"label":row["label"],"sha256":row["sha256"],"transcript":transcript,"wer":distance(expected,normalize(transcript))/len(expected)}
        results.append(result)
        print("ASR_RESULT",json.dumps(result,ensure_ascii=True),flush=True)
    (ROOT/"asr.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","listen","asr"))
    a=p.parse_args()
    {"render":render,"listen":listen,"asr":asr}[a.command]()
