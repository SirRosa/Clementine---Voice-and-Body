"""Experimental local Chatterbox Multilingual V3 audition."""
import argparse
import json
import random
from pathlib import Path
import numpy as np
from agent_voice import sample, audition_path, save_audio, verify_cached, AGENTS

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--candidate", required=True)
    p.add_argument("--model-dir", type=Path)
    p.add_argument("--exaggeration", type=float, default=.35)
    p.add_argument("--cfg", type=float, default=.35)
    args = p.parse_args()
    if not (0 <= args.exaggeration <= 1 and 0 <= args.cfg <= 1):
        p.error("Controls must be between zero and one")
    verify_cached(args.reference)
    path = audition_path("chatterbox", "A", args.candidate)
    if path.exists():
        raise FileExistsError(path)
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    seed = AGENTS["A"]["seed"]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(4)
    if args.model_dir:
        model = ChatterboxMultilingualTTS.from_local(args.model_dir,device="cpu",t3_model="v3")
    else:
        model = ChatterboxMultilingualTTS.from_pretrained(device="cpu",t3_model="v3")
    print("CHATTERBOX_LOADED", flush=True)
    audio = model.generate(sample("A"), language_id="pl",
                           audio_prompt_path=str(args.reference),
                           exaggeration=args.exaggeration, cfg_weight=args.cfg)
    # Keep the official model's generated watermark; only PCM conversion/peak normalization.
    save_audio(audio.detach().cpu().numpy(),model.sr,path)
    print("CHATTERBOX_OK", json.dumps(verify_cached(path)), flush=True)

if __name__ == "__main__":
    main()
