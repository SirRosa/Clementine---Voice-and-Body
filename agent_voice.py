"""Independent local voice profiles for worker agents A–F."""
import argparse
import hashlib
import json
import random
import re
from pathlib import Path
import voice_lab

ROOT = voice_lab.ROOT
LOCAL = ROOT / "local" / "agents"
# Reference names and languages document the requested artistic direction.
# Voice design itself uses only original, descriptive vocal traits.
AGENTS = {
    "A": {"name": "Aurora", "reference": "Hinata Hyuga", "source_language": "ja", "gender": "female", "seed": 719, "omni": "female, young adult, high pitch", "style": "Young adult woman, gentle and shy, soft airy head voice, youthful light timbre, restrained warmth, delicate rising intonation, clear natural Polish, no elderly rasp."},
    "B": {"name": "Berthold", "reference": "Trafalgar Law", "source_language": "ja", "gender": "male", "seed": 823, "omni": "male, young adult, low pitch", "style": "Young adult man, low resonant baritone, dry and slightly rough, controlled and confident, concise measured delivery, understated intensity, clear natural Polish."},
    "C": {"name": "Clementine", "reference": "Gwen Tennyson", "source_language": "pl", "gender": "female", "seed": 947, "omni": "female, young adult, high pitch", "style": "Youthful feminine voice, bright clear mid-high register, quick articulate diction, intelligent and assertive, friendly conversational Polish, subtle playful emphasis, no breathy elderly timbre."},
    "D": {"name": "Dyrgil", "reference": "Itachi Uchiha", "source_language": "ja", "gender": "male", "seed": 1051, "omni": "male, young adult, very low pitch", "style": "Young adult man with a deep smooth dark voice, calm restrained solemn delivery, soft volume, slow deliberate articulation, thoughtful and composed, natural Polish."},
    "E": {"name": "Esteban", "reference": "Gustave", "source_language": "en", "gender": "male", "seed": 1171, "omni": "male, middle-aged, moderate pitch", "style": "Adult man, warm expressive mid-low baritone, subtly grainy and human, intimate conversational delivery, reflective and compassionate, emotionally grounded, clear natural Polish."},
    "F": {"name": "Felicia", "reference": "Power", "source_language": "ja", "gender": "female", "seed": 1291, "omni": "female, young adult, very high pitch", "style": "Young adult woman, bright high register, energetic bold lively delivery, cheeky confident theatrical inflection, slightly sharp edge, fast but intelligible natural Polish, not screaming."},
}
EVENTS = ("success", "input", "error", "update")

def sample(agent):
    return f"Cześć, tu {AGENTS[agent]['name']}. Wszystko gotowe. Możemy przejść do następnego zadania."

def event_text(agent, event):
    name = AGENTS[agent]["name"]
    finished = "Zakończyłam" if AGENTS[agent]["gender"] == "female" else "Zakończyłem"
    messages = {
        "success": f"{finished} pracę. Oczekuję dalszych instrukcji.",
        "input": "Potrzebuję Twojej decyzji, aby kontynuować pracę.",
        "error": "Wystąpił błąd uniemożliwiający dalszą pracę.",
        "update": "Aktualizacja postępu. Nie potrzebuję Twojej interwencji.",
    }
    return f"Tu {name}. {messages[event]}"

def folder(engine, agent):
    return LOCAL / engine / agent

def audition_path(engine, agent, candidate=None):
    if candidate is None:
        return folder(engine, agent) / "audition.wav"
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", candidate):
        raise ValueError("Invalid candidate name")
    return folder(engine, agent) / "candidates" / (candidate + ".wav")

def event_path(engine, agent, event):
    return folder(engine, agent) / "events" / (event + ".wav")

def save_audio(audio, rate, path):
    import numpy as np
    import soundfile as sf
    audio = np.asarray(audio, dtype=np.float32).reshape(-1)
    if not audio.size or not np.isfinite(audio).all():
        raise RuntimeError("Invalid generated audio")
    peak = float(np.max(np.abs(audio)))
    if peak < 0.001:
        raise RuntimeError("Silent generated audio")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.wav")
    sf.write(str(tmp), audio * (0.8 / peak), rate, subtype="PCM_16")
    info = voice_lab.inspect_wav(tmp)
    tmp.replace(path)
    print(json.dumps({"path": str(path), **info}), flush=True)

def synth(model, rate, engine, agent, text, path, reference=None, ref_text=None):
    import numpy as np
    import torch
    p = AGENTS[agent]
    seed = p["seed"]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if engine == "vox":
        kwargs = {"reference_wav_path": str(reference)} if reference else {}
        audio = model.generate(text=text if reference else f"({p['style']}){text}",
                               cfg_value=2.0, inference_timesteps=10, **kwargs)
    else:
        kwargs = {"ref_audio": str(reference), "ref_text": ref_text} if reference else {"instruct": p["omni"]}
        audio = model.generate(text=text, **kwargs)[0]
    save_audio(audio, rate, path)

def verify_cached(path):
    info = voice_lab.inspect_wav(path)
    return {**info, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("design", "render", "listen", "play", "status"):
        p = sub.add_parser(action)
        p.add_argument("--engine", choices=("vox", "omni"), default="vox")
        p.add_argument("--agent", choices=tuple(AGENTS) + ("all",), required=True)
        if action in ("design", "render"):
            p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
            p.add_argument("--missing-only", action="store_true")
        if action in ("design", "listen"):
            p.add_argument("--candidate", help="Named audition variant; preserves the existing audition")
        if action == "design":
            p.add_argument("--reference", type=Path, help="Local authorized voice reference WAV")
            p.add_argument("--reference-text", help="Exact spoken transcript; required for OmniVoice reference mode")
        if action == "play":
            p.add_argument("event", choices=EVENTS)
    args = parser.parse_args()
    agents = list(AGENTS) if args.agent == "all" else [args.agent]
    candidate = getattr(args, "candidate", None)
    if candidate:
        if args.agent == "all":
            parser.error("A named candidate requires a single agent")
        try:
            audition_path(args.engine, args.agent, candidate)
        except ValueError as exc:
            parser.error(str(exc))
    if args.action == "status":
        for agent in agents:
            files = {"audition": audition_path(args.engine, agent)}
            files.update({e: event_path(args.engine, agent, e) for e in EVENTS})
            print(json.dumps({"agent": agent, "name": AGENTS[agent]["name"],
                              "files": {k: verify_cached(v) if v.exists() else None for k, v in files.items()}}))
        return
    if args.action in ("listen", "play"):
        for agent in agents:
            path = audition_path(args.engine, agent, candidate) if args.action == "listen" else event_path(args.engine, agent, args.event)
            print(f"Playing {agent}: {AGENTS[agent]['name']}", flush=True)
            voice_lab.play(path)
        return
    if args.action == "design" and args.reference:
        if args.agent == "all":
            parser.error("A reference recording must be assigned to exactly one agent")
        if args.engine == "omni" and not args.reference_text:
            parser.error("OmniVoice requires the reference transcript")
        if args.missing_only:
            parser.error("Explicit reference design cannot be combined with --missing-only")
        verify_cached(args.reference)
        if audition_path(args.engine, args.agent, candidate).exists():
            parser.error("Audition already exists; preserve it before replacing the selected voice")
    if args.action == "render":
        for agent in agents:
            verify_cached(audition_path(args.engine, agent))
    print(f"Loading {args.engine} on {args.device}", flush=True)
    model, rate = voice_lab.load(args.engine, args.device)
    for agent in agents:
        print(f"Agent {agent}: {AGENTS[agent]['name']}", flush=True)
        if args.action == "design":
            path = audition_path(args.engine, agent, candidate)
            if args.missing_only and path.exists():
                verify_cached(path)
                continue
            synth(model, rate, args.engine, agent, sample(agent), path,
                  reference=args.reference, ref_text=args.reference_text)
        else:
            reference = audition_path(args.engine, agent)
            for event in EVENTS:
                path = event_path(args.engine, agent, event)
                if args.missing_only and path.exists():
                    verify_cached(path)
                    continue
                synth(model, rate, args.engine, agent, event_text(agent, event), path,
                      reference=reference, ref_text=sample(agent))

if __name__ == "__main__":
    main()
