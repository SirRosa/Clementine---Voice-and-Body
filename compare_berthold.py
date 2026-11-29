"""Stage 27 isolated engine comparisons on same ranked consensus reference."""
import argparse
import ctypes
import json
import random
import time
from pathlib import Path
import agent_voice
import berthold_auditions as lab
import clementine_voice as cv
import voice_lab

ROOT=agent_voice.ROOT/"local"/"references"/"B"/"stage27-consensus"
def available_ram():
    class M(ctypes.Structure):
        _fields_=[("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(str(i),ctypes.c_ulonglong) for i in range(7)]
    m=M();m.length=ctypes.sizeof(m)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)): raise RuntimeError("RAM check failed")
    return getattr(m,"1")//2**20

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("engine",choices=("chatterbox","omni","vox"))
    args=p.parse_args()
    import numpy as np
    import torch
    import soundfile as sf
    torch.set_num_threads(4)
    before=lab.protected()
    refs=json.loads((ROOT/"report.json").read_text(encoding="utf-8"))["selected"]
    jobs=[("law-v3-consensus",1),("law-v4-consensus",2)] if args.engine=="chatterbox" else [(("law-v5-omni" if args.engine=="omni" else "law-v6-vox"),1)]
    for label,i in jobs:
        path=agent_voice.audition_path(args.engine,"B",label)
        if path.exists(): raise FileExistsError(path)
    resources={"available_ram_mib":available_ram()}
    if args.engine=="chatterbox":
        resources=lab.guard(5000)
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device="cuda",t3_model="v3")
        rate=model.sr
    else:
        if resources["available_ram_mib"] < (15360 if args.engine=="vox" else 12288): raise RuntimeError("CPU memory guard")
        if args.engine=="omni":
            from transformers import pipeline
            ref=ROOT/"window-1-consensus.wav"
            x,sr=sf.read(ref,dtype="float32")
            asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
            transcript=asr({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"japanese","task":"transcribe"})["text"].strip()
            if not transcript: raise RuntimeError("No reference transcript")
            del asr
            import gc
            gc.collect()
            print("JAPANESE_ASR",json.dumps(transcript,ensure_ascii=True),flush=True)
        model,rate=voice_lab.load(args.engine,"cpu")
    print("MODEL_READY",args.engine,flush=True)
    results=[]
    try:
        for label,i in jobs:
            ref=ROOT/f"window-{i}-consensus.wav"
            if lab.sha(ref)!=refs[i-1]["consensus"]["sha256"]: raise ValueError("Reference hash mismatch")
            if args.engine=="chatterbox":
                lab.guard(512)
                model.prepare_conditionals(str(ref),exaggeration=.35)
            random.seed(719);np.random.seed(719);torch.manual_seed(719)
            if args.engine=="chatterbox": torch.cuda.manual_seed_all(719)
            t=time.perf_counter()
            if args.engine=="chatterbox":
                audio=model.generate(lab.PHRASE,language_id="pl",cfg_weight=.35,exaggeration=.35).detach().cpu().numpy()
            elif args.engine=="omni":
                audio=model.generate(text=lab.PHRASE,language="pl",ref_audio=str(ref),ref_text=transcript)[0]
            else:
                audio=model.generate(text=lab.PHRASE,reference_wav_path=str(ref),cfg_value=2.0,inference_timesteps=10)
            out=agent_voice.audition_path(args.engine,"B",label)
            agent_voice.save_audio(audio,rate,out)
            row={"label":label,"engine":args.engine,"reference_sha256":lab.sha(ref),"interval_s":[refs[i-1]["start"],refs[i-1]["end"]],"seconds_generation":time.perf_counter()-t,"path":str(out.relative_to(agent_voice.ROOT)),**agent_voice.verify_cached(out)}
            if args.engine=="omni": row["reference_transcript_asr_unverified"]=transcript
            results.append(row)
            print("CANDIDATE",json.dumps(row,ensure_ascii=True),flush=True)
    finally:
        report={"engine":args.engine,"seed":719,"text":lab.PHRASE,"resources":resources,"results":results,"protected_count":len(before),"protected_unchanged":before==lab.protected(),"owner_review":"PENDING"}
        (ROOT/f"render-{args.engine}.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        if not report["protected_unchanged"]: raise RuntimeError("Protected baseline changed")
    print("ENGINE_COMPLETE",args.engine,flush=True)
if __name__=="__main__": main()
