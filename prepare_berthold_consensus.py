"""Stage 27: rank separated Law reference windows and prepare matched controls."""
import json
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf
from prepare_consensus_reference import mono, consensus, write, RATE
from rank_reference import metrics
import berthold_auditions as baseline
import agent_voice

ROOT=agent_voice.ROOT/"local"/"references"/"B"
def main():
    source=ROOT/"stage26-raw"/"source.wav"
    if baseline.sha(source)!=baseline.SOURCE_SHA:
        raise ValueError("Source hash mismatch")
    raw=mono(source)
    mdx=mono(ROOT/"stage27-mdx"/"mdx-vocals-0-50.wav")
    demucs=mono(ROOT/"stage27-demucs"/"vocals_full.wav")
    length=min(len(raw),len(mdx),len(demucs))
    windows=[]
    for start in range(int(length/RATE)-9):
        end=start+10
        sl=slice(start*RATE,end*RATE)
        a,b,c=raw[sl],mdx[sl],demucs[sl]
        y,stats=consensus(b,c)
        m=metrics(signal.resample_poly(y,2,3))
        if m is None: continue
        residual=a/(np.linalg.norm(a)+1e-12)-y/(np.linalg.norm(y)+1e-12)
        # Reward lower estimated pitch, high voiced coverage and separator agreement,
        # not the original Aurora high-register target. No pitch modification.
        score=m["voiced_fraction"]*2.5+.5*m["active_fraction"]-.05*m["spread_semitones"]-.7*np.log2(m["median_f0_hz"]/120)-.5*m["edge_ratio"]+.6*stats["correlation"]
        windows.append({"start":start,"end":end,"score":float(score),**{k:v for k,v in m.items() if k!="score"},**stats,"normalized_residual_rms":float(np.sqrt(np.mean(residual**2)))})
    windows.sort(key=lambda x:x["score"],reverse=True)
    selected=[]
    for w in windows:
        if all(w["end"]<=v["start"] or w["start"]>=v["end"] for v in selected):
            selected.append(w)
        if len(selected)==2: break
    if len(selected)<2: raise RuntimeError("Not enough separated reference windows")
    out=ROOT/"stage27-consensus"
    out.mkdir(exist_ok=False)
    for i,w in enumerate(selected,1):
        sl=slice(w["start"]*RATE,w["end"]*RATE)
        y,_=consensus(mdx[sl],demucs[sl])
        for name,x in (("consensus",y),("raw",raw[sl]),("mdx",mdx[sl]),("demucs",demucs[sl])):
            w[name]=write(out/f"window-{i}-{name}.wav",x)
    report={"selection":"low F0, stable contour, voiced coverage, separator agreement; heuristic not speaker identity or clean-speech proof","selected":selected,"all_windows":windows}
    (out/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("REFERENCE_SELECTED",json.dumps(selected),flush=True)
if __name__=="__main__": main()
