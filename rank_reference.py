"""Rank bounded dialogue windows and prepare conservative noise-reduced references."""
import argparse
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal
from prepare_reference import write_mono

RATE = 16000

def metrics(x):
    # Pitch estimate is a ranking heuristic, not a speaker/emotion classifier.
    frame, hop = 640, 320
    blocks = np.lib.stride_tricks.sliding_window_view(x, frame)[::hop]
    rms = np.sqrt(np.mean(blocks**2, axis=1))
    floor = max(float(np.max(rms)) * .055, 1e-5)
    pitches = []
    for b, level in zip(blocks, rms):
        if level < floor:
            continue
        b = (b-b.mean()) * np.hanning(frame)
        corr = signal.correlate(b,b,mode="full",method="fft")[frame-1:]
        if corr[0] <= 1e-10:
            continue
        corr /= corr[0]
        lo, hi = RATE//500, RATE//100
        peaks,_ = signal.find_peaks(corr[lo:hi+1])
        peaks = peaks + lo
        if not len(peaks):
            continue
        good = peaks[corr[peaks] >= max(.35,.85*max(corr[peaks]))]
        if len(good):
            pitches.append(RATE/good[0])
    if len(pitches) < 20:
        return None
    p = np.array(pitches)
    med = float(np.median(p))
    spread = float(12*np.log2(np.percentile(p,90)/np.percentile(p,10)))
    voiced = len(p)/len(blocks)
    active = float(np.mean(rms >= floor))
    edge = float(np.mean(np.r_[rms[:5],rms[-5:]])/(np.percentile(rms,90)+1e-8))
    # Prefer sustained, lower, less variable voiced material with quiet boundaries.
    score = 2.5*voiced + .5*active - .035*spread - .5*np.log2(med/220) - .3*edge
    return dict(score=float(score), median_f0_hz=med, spread_semitones=spread,
                voiced_fraction=voiced, active_fraction=active, edge_ratio=edge)

def denoise(x):
    # Mild stationary spectral attenuation, never more than 6 dB per bin.
    f,t,z = signal.stft(x, RATE, nperseg=512, noverlap=384)
    mag = abs(z)
    energy = np.mean(mag**2,axis=0)
    quiet = energy <= np.percentile(energy,15)
    noise = np.median(mag[:,quiet]**2,axis=1,keepdims=True)
    gain = np.clip(np.sqrt(np.maximum(0,1-.75*noise/(mag**2+1e-12))), .5,1)
    _, y = signal.istft(z*gain,RATE,nperseg=512,noverlap=384)
    return y[:len(x)].astype(np.float32)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--limit",type=float,default=50)
    args=p.parse_args()
    x,rate=sf.read(args.source,dtype="float32")
    if x.ndim!=1 or not np.isfinite(x).all():
        raise ValueError("Expected finite mono vocal stem")
    x=x[:round(args.limit*rate)]
    from math import gcd
    g=gcd(rate,RATE)
    x=signal.resample_poly(x,RATE//g,rate//g)
    ranked=[]
    length=10
    for start in range(0,int(len(x)/RATE)-length+1,1):
        m=metrics(x[start*RATE:(start+length)*RATE])
        if m:
            ranked.append(dict(start=start,end=start+length,**m))
    selected=[]
    for item in sorted(ranked,key=lambda r:r["score"],reverse=True):
        if all(item["end"]<=r["start"] or item["start"]>=r["end"] for r in selected):
            selected.append(item)
        if len(selected)==3:
            break
    if not selected:
        raise RuntimeError("No voiced windows found")
    args.output.mkdir(parents=True,exist_ok=True)
    for i,r in enumerate(selected,1):
        clip=x[r["start"]*RATE:r["end"]*RATE].copy()
        for name,y in (("raw",clip),("mild",denoise(clip))):
            y=y.copy()
            n=RATE//50
            y[:n]*=np.linspace(0,1,n)
            y[-n:]*=np.linspace(1,0,n)
            path=args.output/f"candidate-{i}-{name}.wav"
            r[name]=dict(file=path.name,**write_mono(path,y,RATE))
    report=dict(limit_seconds=args.limit,method="pitch-and-voicing heuristic; mild spectral attenuation only",selected=selected)
    (args.output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report),flush=True)

if __name__=="__main__":
    main()
