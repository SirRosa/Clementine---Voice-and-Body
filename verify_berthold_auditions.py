"""Validate or audition the Stage 26 candidates without touching production routing."""
import argparse
import json
import winsound
from pathlib import Path
import agent_voice
import berthold_auditions as lab
import clementine_agent_ids as ids

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("asr", "listen"))
    args = parser.parse_args()
    root = agent_voice.ROOT / "local" / "references" / "B" / "stage26-raw"
    report = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if not report["protected_unchanged"] or len(report["candidates"]) != len(lab.WINDOWS):
        raise RuntimeError("Incomplete audition run")
    paths = []
    for row in report["candidates"]:
        path = agent_voice.ROOT / row["output"]
        if agent_voice.verify_cached(path)["sha256"] != row["sha256"]:
            raise RuntimeError("Audition hash mismatch")
        paths.append(path)
    if args.command == "listen":
        # First complete sentence is a warm-up for headphone ramp.
        winsound.PlaySound(ids.combine([(paths[0], 0), *[(p, 350) for p in paths]]), winsound.SND_MEMORY)
        print("PLAYBACK_COMPLETE", flush=True)
        return
    from check_audition_asr import normalize, distance
    import soundfile as sf
    import torch
    from transformers import pipeline
    torch.set_num_threads(4)
    asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu", dtype=torch.float32)
    expected = normalize(lab.PHRASE)
    results = []
    for path in paths:
        x, sr = sf.read(path, dtype="float32")
        transcript = asr({"raw": x, "sampling_rate": sr}, generate_kwargs={"language": "polish", "task": "transcribe"})["text"].strip()
        result = {"file": path.name, "transcript": transcript, "wer": distance(expected, normalize(transcript))/len(expected), **agent_voice.verify_cached(path)}
        results.append(result)
        print("ASR_RESULT", json.dumps(result, ensure_ascii=True), flush=True)
    (root / "asr.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    main()
