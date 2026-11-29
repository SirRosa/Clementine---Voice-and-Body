"""Stage 26: isolated, one-shot Berthold Polish auditions. No routing changes."""
import argparse
import hashlib
import json
import random
import shutil
import subprocess
import time
from pathlib import Path
import agent_voice
import clementine_voice as cv

SOURCE_SHA = "73e3657011246d45170873e52b8cc342add4fec3c242b959b0e01c44ee1a1176"
PHRASE = "Przełącz na prawe okno gry. Potrzebuję twojej decyzji, żeby rozpocząć następny etap."
WINDOWS = (("law-v1-raw-10-20", 10, 20), ("law-v2-raw-40-50", 40, 50))
SEED = 719
CFG = EXAGGERATION = 0.35

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def protected():
    paths = [p for p in cv.BANK.rglob("*") if p.is_file()]
    paths += [cv.REFERENCE, cv.AUDITION]
    return {str(p.relative_to(cv.ROOT)): sha(p) for p in paths}

def guard(min_free):
    import torch
    import ctypes
    from ctypes import wintypes
    if b"unrealeditor" in subprocess.check_output(["tasklist", "/FO", "CSV"]).lower():
        raise RuntimeError("Unreal Editor active; do not compete for GPU")
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [(n, ctypes.c_ulonglong) for n in ("total", "available", "page_total", "page_available", "virtual_total", "virtual_available", "extended")]
    mem = MEMORYSTATUSEX()
    mem.length = ctypes.sizeof(mem)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
        raise RuntimeError("RAM preflight failed")
    free, total = torch.cuda.mem_get_info()
    status = {"free_vram_mib": free // 2**20, "total_vram_mib": total // 2**20, "available_ram_mib": mem.available // 2**20}
    print("RESOURCE", json.dumps(status), flush=True)
    if free < min_free * 2**20 or mem.available < 8 * 2**30:
        raise RuntimeError("Insufficient resource headroom")
    return status

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    args = parser.parse_args()
    import numpy as np
    import soundfile as sf
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    if sha(args.source) != SOURCE_SHA:
        raise ValueError("Source differs from owner attachment")
    cv.verify(cv.REFERENCE, cv.REFERENCE_SHA)
    cv.verify(cv.AUDITION, cv.AUDITION_SHA)
    before = protected()
    root = cv.ROOT / "local" / "references" / "B" / "stage26-raw"
    if root.exists() or any(agent_voice.audition_path("chatterbox", "B", label).exists() for label, _, _ in WINDOWS):
        raise FileExistsError("Stage26 exists; never overwrite an audition")
    torch.set_num_threads(4)
    preflight = guard(5000)
    root.mkdir(parents=True)
    src = root / "source.wav"
    shutil.copyfile(args.source, src)
    if sha(src) != SOURCE_SHA:
        raise ValueError("Copy checksum mismatch")
    x, rate = sf.read(src, always_2d=True)
    model_start = time.perf_counter()
    model = ChatterboxMultilingualTTS.from_local(cv.MODEL, device="cuda", t3_model="v3")
    torch.cuda.synchronize()
    print("MODEL_READY", time.perf_counter()-model_start, flush=True)
    report = {"source_sha256": SOURCE_SHA, "source_rate": rate, "source_channels": x.shape[1], "model_snapshot": cv.MODEL.name, "seed": SEED, "cfg": CFG, "exaggeration": EXAGGERATION, "language": "pl", "text": PHRASE, "preflight": preflight, "candidates": [], "owner_listening": "PENDING"}
    try:
        for label, start, end in WINDOWS:
            resources = guard(512)
            clip = root / (label + "-reference.wav")
            segment = x[int(start*rate):int(end*rate)].mean(axis=1)
            sf.write(clip, segment, rate, subtype="PCM_16")
            model.prepare_conditionals(str(clip), exaggeration=EXAGGERATION)
            random.seed(SEED)
            np.random.seed(SEED)
            torch.manual_seed(SEED)
            torch.cuda.manual_seed_all(SEED)
            t = time.perf_counter()
            audio = model.generate(PHRASE, language_id="pl", cfg_weight=CFG, exaggeration=EXAGGERATION)
            torch.cuda.synchronize()
            out = agent_voice.audition_path("chatterbox", "B", label)
            agent_voice.save_audio(audio.detach().cpu().numpy(), model.sr, out)
            row = {"label": label, "interval_s": [start, end], "reference_sha256": sha(clip), "reference_clipped_fraction": float(np.mean(np.abs(segment) >= .999)), "output": str(out.relative_to(cv.ROOT)), "generation_seconds": time.perf_counter()-t, "resources": resources, **agent_voice.verify_cached(out)}
            report["candidates"].append(row)
            print("CANDIDATE", json.dumps(row), flush=True)
    finally:
        report["protected_file_count"] = len(before)
        report["protected_unchanged"] = before == protected()
        (root / "manifest.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        if not report["protected_unchanged"]:
            raise RuntimeError("Protected baseline changed")
    print("STAGE26_COMPLETE", flush=True)

if __name__ == "__main__":
    main()
