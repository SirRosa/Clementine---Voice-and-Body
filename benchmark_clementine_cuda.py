"""One-shot GPU test; does not change the default notification route or leave a server running."""
import argparse
import json
import random
import time
from pathlib import Path
import clementine_voice as cv
import agent_voice

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device",choices=("cpu","cuda"),default="cuda")
    parser.add_argument("--label",required=True)
    parser.add_argument("texts",nargs="+")
    args=parser.parse_args()
    import re
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",args.label):
        parser.error("Invalid label")
    if len(args.texts)>4 or any(not t.strip() or len(t)>160 for t in args.texts):
        parser.error("Use 1–4 short nonempty messages, up to 160 characters")
    cv.verify(cv.REFERENCE,cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION,cv.AUDITION_SHA)
    out=cv.BANK/"benchmarks"/args.label
    if out.exists():
        raise FileExistsError(out)
    import numpy as np
    import torch
    torch.set_num_threads(4)
    if args.device=="cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable")
        free,total=torch.cuda.mem_get_info()
        print("GPU_PREFLIGHT",json.dumps({"free_mib":free//2**20,"total_mib":total//2**20}),flush=True)
        if free<4800*2**20:
            raise RuntimeError("GPU memory guard: need 4800 MiB free")
        torch.cuda.reset_peak_memory_stats()
    def sync():
        if args.device=="cuda":
            torch.cuda.synchronize()
    start=time.perf_counter()
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model=ChatterboxMultilingualTTS.from_local(cv.MODEL,device=args.device,t3_model="v3")
    model.prepare_conditionals(str(cv.REFERENCE),exaggeration=.35)
    sync()
    loaded=time.perf_counter()-start
    print("MODEL_READY",json.dumps({"seconds":loaded}),flush=True)
    out.mkdir(parents=True,exist_ok=False)
    results=[]
    for i,phrase in enumerate(args.texts,1):
        random.seed(719)
        np.random.seed(719)
        torch.manual_seed(719)
        if args.device=="cuda":
            torch.cuda.manual_seed_all(719)
        start=time.perf_counter()
        audio=model.generate(phrase,language_id="pl",cfg_weight=.35,exaggeration=.35)
        sync()
        path=out/f"{i:02d}.wav"
        agent_voice.save_audio(audio.detach().cpu().numpy(),model.sr,path)
        elapsed=time.perf_counter()-start
        row={"text":phrase,"file":path.name,"generation_seconds":elapsed,**cv.verify(path)}
        if args.device=="cuda":
            row.update(peak_allocated_mib=torch.cuda.max_memory_allocated()//2**20,peak_reserved_mib=torch.cuda.max_memory_reserved()//2**20)
        results.append(row)
        print("BENCH_RESULT",json.dumps(row,ensure_ascii=True),flush=True)
    report={"device":args.device,"load_seconds":loaded,"results":results}
    (out/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print("BENCH_COMPLETE",flush=True)

if __name__=="__main__":
    main()
