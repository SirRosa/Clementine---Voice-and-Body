"""Measure acoustic diagnostics, not identity or perceptual likeness."""
import argparse
import json
import numpy as np
from scipy import signal
from prepare_berthold_consensus import metrics
from prepare_consensus_reference import mono
import agent_voice
ROOT=agent_voice.ROOT/"local"/"references"/"B"
def describe(path):
    x=signal.resample_poly(mono(path),2,3)
    result=metrics(x)
    f,p=signal.welch(x,16000,nperseg=1024)
    if result is None: raise ValueError(f"No voiced frames: {path.name}")
    result["low_band_fraction_80_400_hz"]=float(np.sum(p[(f>=80)&(f<=400)])/np.sum(p))
    result["spectral_centroid_hz"]=float(np.dot(f,p)/np.sum(p))
    return {"file":path.name,**result}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engines",nargs="+",default=["chatterbox","omni","vox"])
    a=p.parse_args()
    base=ROOT/"stage27-consensus"
    paths=[base/"window-1-consensus.wav",base/"window-2-consensus.wav"]
    for engine in a.engines:
        report=json.loads((base/f"render-{engine}.json").read_text(encoding="utf-8"))
        paths.extend(agent_voice.ROOT/r["path"] for r in report["results"])
    output=[describe(path) for path in paths]
    print("ACOUSTICS",json.dumps(output),flush=True)
    (base/("acoustics-"+"-".join(a.engines)+".json")).write_text(json.dumps(output,indent=2),encoding="utf-8")
if __name__=="__main__": main()
