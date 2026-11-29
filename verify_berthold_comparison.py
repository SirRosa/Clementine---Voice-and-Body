"""Stage 27 continuous cached comparison; optional CPU ASR for diagnostics."""
import argparse
import io
import json
import wave
import winsound
import audioop
import agent_voice
import berthold_auditions as lab
ROOT=agent_voice.ROOT/"local"/"references"/"B"/"stage27-consensus"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("listen","asr"))
    p.add_argument("--engines",nargs="+",choices=("chatterbox","omni","vox"),default=["chatterbox","omni","vox"])
    a=p.parse_args()
    rows=[]
    for engine in a.engines:
        report=json.loads((ROOT/f"render-{engine}.json").read_text(encoding="utf-8"))
        if not report["protected_unchanged"] or not report["results"]:
            raise ValueError(f"Unverified render {engine}")
        for row in report["results"]:
            path=agent_voice.ROOT/row["path"]
            if agent_voice.verify_cached(path)["sha256"]!=row["sha256"]: raise ValueError("Hash mismatch")
            rows.append((row,path))
    if a.command=="listen":
        # Reuse cached files. Only convert sample rates in memory for the 48 kHz Vox audition.
        out=io.BytesIO()
        with wave.open(out,"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000)
            for i,(row,path) in enumerate([rows[0],*rows]):
                if i: w.writeframes(b"\x00\x00"*(24000*350//1000))
                with wave.open(str(path),"rb") as f:
                    data=f.readframes(f.getnframes())
                    if f.getframerate()!=24000:
                        data=audioop.ratecv(data,2,1,f.getframerate(),24000,None)[0]
                    w.writeframes(data)
                print("QUEUED",row["label"],flush=True)
        winsound.PlaySound(out.getvalue(),winsound.SND_MEMORY)
        print("PLAYBACK_COMPLETE",flush=True)
        return
    import soundfile as sf
    import torch
    from transformers import pipeline
    from check_audition_asr import normalize,distance
    torch.set_num_threads(4)
    asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
    expected=normalize(lab.PHRASE)
    results=[]
    for row,path in rows:
        x,sr=sf.read(path,dtype="float32")
        transcript=asr({"raw":x,"sampling_rate":sr},generate_kwargs={"language":"polish","task":"transcribe"})["text"].strip()
        result={"label":row["label"],"sha256":row["sha256"],"transcript":transcript,"wer":distance(expected,normalize(transcript))/len(expected)}
        results.append(result);print("ASR_RESULT",json.dumps(result,ensure_ascii=True),flush=True)
    (ROOT/("asr-"+"-".join(a.engines)+".json")).write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
if __name__=="__main__": main()
