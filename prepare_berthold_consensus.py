"""Stage 27: rank separated Law reference windows and prepare matched controls."""
import json
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf
from prepare_consensus_reference import mono, consensus, write, RATE
import berthold_auditions as baseline
import agent_voice

def metrics(x):
    # Low male register requires a lower pitch floor than Aurora's 100 Hz.
    rate=16000
    frame,hop=960,320
    blocks=np.lib.stride_tricks.sliding_window_view(x,frame)[::hop]
    rms=np.sqrt(np.mean(blocks**2,axis=1))
    floor=max(float(np.max(rms))*.055,1e-5)
    pitches=[]
    for b,level in zip(blocks,rms):
        if level<floor: continue
        b=(b-b.mean())*np.hanning(frame)
        corr=signal.correlate(b,b,mode="full",method="fft")[frame-1:]
        if corr[0]<=1e-10: continue
        corr/=corr[0]
        lo,hi=rate//400,rate//60
        peaks=signal.find_peaks(corr[lo:hi+1])[0]+lo
        if not len(peaks): continue
        good=peaks[corr[peaks]>=max(.35,.85*max(corr[peaks]))]
        if len(good): pitches.append(rate/good[0])
    if len(pitches)<20: return None
    p=np.asarray(pitches)
    return {"median_f0_hz":float(np.median(p)),"spread_semitones":float(12*np.log2(np.percentile(p,90)/np.percentile(p,10))),"voiced_fraction":len(p)/len(blocks),"active_fraction":float(np.mean(rms>=floor)),"edge_ratio":float(np.mean(np.r_[rms[:5],rms[-5:]])/(np.percentile(rms,90)+1e-8))}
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
