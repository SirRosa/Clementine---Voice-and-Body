"""Experimental local voice conversion. Preserve original source and reference WAVs."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd
from agent_voice import save_audio, verify_cached

CHECKPOINT_SHA256 = "9652c27e92b6b2a91632590ac9962ef7ae2b712e5c5b7f4c34ec55ee2b37ab9e"
CONFIG_SHA256 = "9dfff60350b8c63f2c664efd92a61b2516efb22671466960f0e5dfebd881fa47"

def waveform(path, rate):
    y,sr=sf.read(path,dtype="float32",always_2d=True)
    y=y.mean(1)
    if not np.isfinite(y).all() or len(y)<sr/4 or np.max(abs(y))<1e-4:
        raise ValueError("Invalid source or reference")
    g=gcd(rate,sr)
    return resample_poly(y,rate//g,sr//g).astype(np.float32)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--model-dir",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    if args.output.exists() or args.output.resolve() in (args.source.resolve(),args.reference.resolve()):
        raise FileExistsError(args.output)
    import torch
    from openvoice.models import SynthesizerTrn
    from openvoice.mel_processing import spectrogram_torch
    torch.set_num_threads(2)
    torch.manual_seed(719)
    config=args.model_dir/"config.json"
    weights=args.model_dir/"checkpoint.pth"
    for path,expected in ((config,CONFIG_SHA256),(weights,CHECKPOINT_SHA256)):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError("Unexpected checkpoint/config hash")
    c=json.loads(config.read_text(encoding="utf-8"))
    d=c["data"]
    rate=d["sampling_rate"]
    model=SynthesizerTrn(len(c.get("symbols",[])),d["filter_length"]//2+1,n_speakers=d["n_speakers"],**c["model"]).eval()
    ckpt=torch.load(weights,map_location="cpu",weights_only=True)
    model.load_state_dict(ckpt["model"],strict=True)
    del ckpt
    print("CONVERTER_LOADED",flush=True)
    def spec(path):
        y=torch.from_numpy(waveform(path,rate))[None]
        return spectrogram_torch(y,d["filter_length"],rate,d["hop_length"],d["win_length"],center=False)
    with torch.inference_mode():
        src=spec(args.source)
        tgt=spec(args.reference)
        src_se=model.ref_enc(src.transpose(1,2)).unsqueeze(-1)
        tgt_se=model.ref_enc(tgt.transpose(1,2)).unsqueeze(-1)
        audio=model.voice_conversion(src,torch.LongTensor([src.size(-1)]),sid_src=src_se,sid_tgt=tgt_se,tau=.3)[0][0,0].cpu().float().numpy()
    save_audio(audio,rate,args.output)
    print("CONVERSION_OK",json.dumps(verify_cached(args.output)),flush=True)
if __name__=="__main__":
    main()
