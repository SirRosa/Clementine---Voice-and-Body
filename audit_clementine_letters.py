"""Diagnostic only: ASR on isolated syllables is not proof of correct pronunciation."""
import json
import re
from pathlib import Path
import clementine_agent_ids as ids
import clementine_voice as cv

def main():
    import torch
    import soundfile as sf
    from transformers import pipeline
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    rows=[]
    for key,expected in ids.LETTERS.items():
        p=ids.file_for("letters",key)
        info=cv.verify(p)
        x,sr=sf.read(p,dtype="float32")
        text=asr({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"polish","task":"transcribe"})["text"].strip()
        tokens=re.findall(r"[^\W_]+",text.casefold(),flags=re.UNICODE)
        flags=[]
        if info["seconds"]>1.3: flags.append("long")
        if len(tokens)>len(expected.split()): flags.append("extra_words_or_repeat")
        if not tokens: flags.append("no_transcript")
        row={"letter":key,"expected":expected,"transcript":text,"flags":flags,**info}
        rows.append(row)
        print("LETTER_AUDIT",json.dumps(row,ensure_ascii=True),flush=True)
    path=ids.BANK/"alphabet-audit-v1.json"
    path.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    print("AUDIT_COMPLETE",len(rows),flush=True)

if __name__=="__main__":
    main()
