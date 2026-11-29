"""Compare OmniVoice using the same Polish text and reference interval as VoxCPM2."""
import argparse
import gc
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from agent_voice import sample, audition_path, save_audio, verify_cached, AGENTS
import voice_lab

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--candidate", required=True)
    p.add_argument("--asr", default="openai/whisper-small")
    args=p.parse_args()
    import torch
    import random
    from transformers import pipeline
    path=audition_path("omni","A",args.candidate)
    if path.exists():
        raise FileExistsError(path)
    verify_cached(args.reference)
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model=args.asr,device="cpu",dtype=torch.float32)
    audio, rate=sf.read(args.reference,dtype="float32")
    transcript=asr({"raw": audio, "sampling_rate": rate},
                   generate_kwargs={"language":"japanese","task":"transcribe"})["text"].strip()
    if not transcript:
        raise RuntimeError("Reference transcription was empty")
    print("ASR_OK", json.dumps(transcript,ensure_ascii=True),flush=True)
    del asr
    gc.collect()
    model, rate=voice_lab.load("omni","cpu")
    seed=AGENTS["A"]["seed"]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    audio=model.generate(text=sample("A"),language="pl",ref_audio=str(args.reference),ref_text=transcript)[0]
    save_audio(audio,rate,path)
    print("OMNI_OK",json.dumps(verify_cached(path)),flush=True)

if __name__=="__main__":
    main()
