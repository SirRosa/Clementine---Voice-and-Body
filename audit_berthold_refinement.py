"""Local Stage 28 acoustic and ASR diagnostics; no voice routing."""
import argparse
import json
from pathlib import Path
import agent_voice
import refine_berthold_vox as v
from berthold_auditions import PHRASE
from measure_berthold_acoustics import describe

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--asr",action="store_true")
    args=p.parse_args()
    root=v.ROOT/"stage28-vox"
    report=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    if not report["protected_unchanged"] or not report["v6_unchanged"] or len(report["results"])!=len(v.JOBS): raise RuntimeError("Incomplete render")
    rows=[(v.BASE,v.BASE_SHA),*[(agent_voice.ROOT/r["path"],r["sha256"]) for r in report["results"]]]
    output=[]
    if args.asr:
        import torch
        import soundfile as sf
        from transformers import pipeline
        from check_audition_asr import normalize,distance
        torch.set_num_threads(4)
        asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
        expected=normalize(PHRASE)
    for path,sha in rows:
        if agent_voice.verify_cached(path)["sha256"]!=sha: raise ValueError("Hash mismatch")
        row={"sha256":sha,**describe(path)}
        if args.asr:
            x,sr=sf.read(path,dtype="float32")
            text=asr({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"polish","task":"transcribe"})["text"].strip()
            row.update(transcript=text,wer=distance(expected,normalize(text))/len(expected))
        output.append(row)
        print("DIAGNOSTIC",json.dumps(row,ensure_ascii=True),flush=True)
    (root/("audit-asr.json" if args.asr else "acoustics.json")).write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf-8")
if __name__=="__main__": main()
