"""Locally separate a dialogue/vocal stem from a user-supplied stereo WAV."""
import argparse
import hashlib
import json
from pathlib import Path

def write_mono(path, audio, rate):
    import numpy as np
    import soundfile as sf
    audio = np.asarray(audio, dtype=np.float32)
    if audio.ndim != 1 or not np.isfinite(audio).all() or not audio.size:
        raise ValueError("Invalid mono audio")
    peak = float(np.max(np.abs(audio)))
    if peak < 0.0001:
        raise ValueError("Silent mono audio")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.wav")
    sf.write(str(tmp), audio * (0.9 / peak), rate, subtype="PCM_16")
    tmp.replace(path)
    return {"seconds": len(audio) / rate, "rate": rate,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--clip", nargs=2, type=float, action="append", required=True, metavar=("START", "END"))
    args = parser.parse_args()
    import numpy as np
    import soundfile as sf
    import torch
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    from torchaudio.functional import resample
    torch.set_num_threads(min(4, torch.get_num_threads()))
    torch.manual_seed(0)
    audio, rate = sf.read(str(args.source), dtype="float32", always_2d=True)
    if audio.shape[1] != 2 or not np.isfinite(audio).all():
        raise ValueError("Expected finite stereo audio")
    duration = len(audio) / rate
    for start, end in args.clip:
        if not (0 <= start < end <= duration and end - start >= 1):
            parser.error("Clip must be within source bounds and at least one second")
    model = get_model("htdemucs").eval()
    wave = torch.from_numpy(audio.T.copy())
    if rate != model.samplerate:
        wave = resample(wave, rate, model.samplerate)
    rate = model.samplerate
    mid = wave.mean(0)
    mean, std = mid.mean(), mid.std()
    if std < 1e-6:
        raise ValueError("Silent source")
    with torch.inference_mode():
        stems = apply_model(model, ((wave-mean)/std)[None], device="cpu",
                            shifts=0, split=True, overlap=0.25, progress=True)[0]
    stems = stems * std + mean
    vocal = stems[model.sources.index("vocals")].mean(0)
    other = stems[[i for i,n in enumerate(model.sources) if n != "vocals"]].sum(0).mean(0)
    out = args.output
    report = {"source_sha256": hashlib.sha256(args.source.read_bytes()).hexdigest(),
              "model": "htdemucs", "device": "cpu", "duration": duration,
              "full": write_mono(out / "vocals_full.wav", vocal.numpy(), rate), "clips": []}
    for start,end in args.clip:
        a,b = round(start*rate), round(end*rate)
        clip = vocal[a:b].clone()
        other_clip = other[a:b]
        ratio = float(10*torch.log10((clip.square().mean()+1e-10)/(other_clip.square().mean()+1e-10)))
        fade = min(round(rate*.02), len(clip)//2)
        clip[:fade] *= torch.linspace(0,1,fade)
        clip[-fade:] *= torch.linspace(1,0,fade)
        clip = resample(clip, rate, 16000)
        name = f"reference_{start:g}-{end:g}s.wav"
        result = write_mono(out / name, clip.numpy(), 16000)
        report["clips"].append({"file": name, "start": start, "end": end,
                               "estimated_vocal_to_other_db": ratio, **result})
    (out / "report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report),flush=True)

if __name__ == "__main__":
    main()
