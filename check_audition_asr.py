"""Check intelligibility with local Whisper; not a naturalness or similarity metric."""
import argparse
import json
import re
from pathlib import Path
import soundfile as sf
from agent_voice import sample, verify_cached

def normalize(text):
    return re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)

def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        next_row=[i]
        for j,y in enumerate(b,1):
            next_row.append(min(row[j]+1,next_row[-1]+1,row[j-1]+(x!=y)))
        row=next_row
    return row[-1]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="+",type=Path)
    args=p.parse_args()
    import torch
    from transformers import pipeline
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    expected=normalize(sample("A"))
    for path in args.files:
        info=verify_cached(path)
        x,sr=sf.read(path,dtype="float32")
        text=asr({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"polish","task":"transcribe"})["text"].strip()
        print("ASR_RESULT",json.dumps({"file":str(path),"transcript":text,"word_error_rate":distance(expected,normalize(text))/len(expected),**info},ensure_ascii=True),flush=True)

if __name__=="__main__":
    main()
