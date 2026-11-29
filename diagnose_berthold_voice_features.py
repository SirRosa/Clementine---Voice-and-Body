"""Local voice-feature similarity diagnostic; not speaker verification or acceptance."""
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd
import torch
from chatterbox.models.voice_encoder import VoiceEncoder
import agent_voice
import clementine_voice as cv
import refine_berthold_vox as v

def main():
    torch.set_num_threads(2)
    ve=VoiceEncoder()
    weights=cv.MODEL/"ve.pt"
    ve.load_state_dict(torch.load(weights,map_location="cpu",weights_only=True))
    ve.eval()
    root=v.ROOT
    refs=[root/"stage27-consensus"/f"window-{i}-consensus.wav" for i in (1,2)]
    paths=refs+sorted((agent_voice.folder("chatterbox","B")/"candidates").glob("law-v*.wav"))+sorted((agent_voice.folder("omni","B")/"candidates").glob("law-v*.wav"))+sorted((agent_voice.folder("vox","B")/"candidates").glob("law-v*.wav"))
    wavs=[]
    sr=ve.hp.sample_rate
    for p in paths:
        x,r=sf.read(p,dtype="float32")
        if x.ndim!=1: raise ValueError("Expected mono")
        g=gcd(sr,r)
        wavs.append(resample_poly(x,sr//g,r//g).astype(np.float32))
    embs=ve.embeds_from_wavs(wavs,sample_rate=sr,batch_size=8)
    rows=[{"file":p.name,"reference1_cosine":float(e@embs[0]),"reference2_cosine":float(e@embs[1])} for p,e in zip(paths,embs)]
    report={"method":"cached Chatterbox VoiceEncoder cosine; cross-language and engine bias not calibrated; not a perceptual score or identity determination","rows":rows}
    print("VOICE_FEATURES",json.dumps(report),flush=True)
    (root/"stage28-vox"/"voice-feature-similarity.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
if __name__=="__main__": main()
