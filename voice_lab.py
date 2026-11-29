"""Local audition, voice lock and cached notifications for Clementine."""
import argparse
import json
import os
import random
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / "local"
SAMPLE = "Cześć, jestem Clementine. Wszystko gotowe. Możemy przejść do następnego zadania."
EVENTS = {
    "success": "Zakończyłam pracę. Oczekuję dalszych instrukcji.",
    "input": "Potrzebuję Twojej decyzji, aby kontynuować pracę.",
    "error": "Wystąpił błąd uniemożliwiający dalszą pracę.",
}
PROFILES = {
    "01": ("female, young adult, high pitch", "A young adult woman, soft, warm, slightly shy, light and airy, moderately high pitch, natural Polish.", 41),
    "02": ("female, young adult, moderate pitch", "A young adult woman, gentle, warm, clear, relaxed, modest and softly expressive, natural Polish.", 73),
    "03": ("female, young adult, high pitch", "A young adult woman, delicate bright voice, intimate and kind, slight smile, clear diction, natural Polish.", 103),
    "04": ("female, young adult, moderate pitch", "A young adult woman, calm and tender, lightly breathy but clear, smooth and melodic, natural Polish.", 151),
    "05": ("female, young adult, very high pitch", "A young adult woman, light animated-character voice, sweet and shy but not childish, clear Polish diction.", 211),
    "06": ("female, young adult, very high pitch", "A young adult woman, soft, youthful, airy and gentle, clear Polish diction, light melodic tone.", 307),
}

def inspect_wav(path):
    with wave.open(str(path), "rb") as f:
        assert f.getsampwidth() == 2 and f.getnchannels() == 1
        assert f.getnframes() > f.getframerate() / 4
        return {"seconds": round(f.getnframes() / f.getframerate(), 2), "rate": f.getframerate()}

def play(path):
    import winsound
    inspect_wav(path)
    winsound.PlaySound(str(path), winsound.SND_FILENAME)

def load(engine, device):
    import torch
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable in this environment")
    if device == "cpu":
        torch.set_num_threads(min(4, torch.get_num_threads()))
    if engine == "omni":
        from omnivoice import OmniVoice
        model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=device,
                                         dtype=torch.float16 if device == "cuda" else torch.float32)
        return model, 24000
    from voxcpm import VoxCPM
    # CPU float32 is opt-in: older AVX2 CPUs emulate bfloat16 slowly.
    # Scope the override to construction; never edit the installed package or model cache.
    dtype = os.environ.get("CLEMENTINE_VOX_CPU_DTYPE", "default")
    if dtype not in ("default", "float32"):
        raise ValueError("CLEMENTINE_VOX_CPU_DTYPE must be default or float32")
    if device == "cpu" and dtype == "float32":
        from unittest.mock import patch
        with patch("voxcpm.model.voxcpm2.pick_runtime_dtype", return_value="float32"):
            model = VoxCPM.from_pretrained("openbmb/VoxCPM2", device=device,
                                           optimize=False, load_denoiser=False)
    else:
        model = VoxCPM.from_pretrained("openbmb/VoxCPM2", device=device,
                                       optimize=False, load_denoiser=False)
    return model, model.tts_model.sample_rate

def synth(model, rate, engine, text, profile, path, reference=None):
    import numpy as np
    import soundfile as sf
    import torch
    omni, vox, seed = PROFILES[profile]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if engine == "omni":
        kwargs = {"ref_audio": str(reference), "ref_text": SAMPLE} if reference else {"instruct": omni}
        audio = model.generate(text=text, **kwargs)[0]
    else:
        kwargs = {"reference_wav_path": str(reference)} if reference else {}
        audio = model.generate(text=text if reference else f"({vox}){text}",
                               cfg_value=2.0, inference_timesteps=10, **kwargs)
    audio = np.asarray(audio, dtype=np.float32).reshape(-1)
    peak = float(np.max(np.abs(audio)))
    if not np.isfinite(audio).all() or peak < 0.001:
        raise RuntimeError("Invalid or silent generated audio")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.wav")
    sf.write(str(tmp), audio * (0.8 / peak), rate, subtype="PCM_16")
    info = inspect_wav(tmp)
    tmp.replace(path)
    print(json.dumps({"path": str(path), **info}), flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("audition", "render"):
        p = sub.add_parser(action)
        p.add_argument("--engine", choices=("omni", "vox"), default="omni")
        p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
        p.add_argument("--profile", choices=PROFILES, required=action == "render")
        if action == "audition":
            p.add_argument("--missing-only", action="store_true", help="Preserve existing auditions")
    p = sub.add_parser("play")
    p.add_argument("event", choices=EVENTS)
    p = sub.add_parser("listen")
    p.add_argument("--engine", choices=("omni", "vox"), default="omni")
    p.add_argument("--profile", choices=PROFILES, required=True)
    args = parser.parse_args()
    if args.action == "play":
        play(LOCAL / "events" / (args.event + ".wav"))
        return
    base = LOCAL / "auditions" / args.engine
    if args.action == "listen":
        play(base / (args.profile + ".wav"))
        return
    if args.action == "render":
        reference = base / (args.profile + ".wav")
        inspect_wav(reference)
    print(f"Loading {args.engine} on {args.device}", flush=True)
    model, rate = load(args.engine, args.device)
    if args.action == "audition":
        for profile in ([args.profile] if args.profile else PROFILES):
            path = base / (profile + ".wav")
            if args.missing_only and path.exists():
                inspect_wav(path)
                print(f"Preserved {profile}", flush=True)
                continue
            synth(model, rate, args.engine, SAMPLE, profile, path)
    else:
        for event, message in EVENTS.items():
            synth(model, rate, args.engine, message, args.profile,
                  LOCAL / "events" / (event + ".wav"), reference)
        (LOCAL / "events" / "voice.json").write_text(json.dumps({
            "engine": args.engine, "profile": args.profile, "events": EVENTS
        }, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
