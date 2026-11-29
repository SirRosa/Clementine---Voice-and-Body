"""Create a conservative consensus reference from independently separated stems.
Agreement is a proxy for shared speech, not a proof of absence of artifacts.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal, ndimage
from math import gcd

RATE=24000

def mono(path):
    x,sr=sf.read(path,dtype="float64",always_2d=True)
    x=x.mean(axis=1)
    g=gcd(sr,RATE)
    return signal.resample_poly(x,RATE//g,sr//g)

def consensus(a,b):
    if len(a)!=len(b) or len(a)<RATE:
        raise ValueError("Equal-length stems required")
    # Estimate bounded time shift over the entire interval, then align.
    lag=int(np.argmax(signal.correlate(a,b,mode="full",method="fft"))-(len(b)-1))
    if abs(lag)>RATE//20:
        raise ValueError(f"Unexpected alignment shift {lag}")
    if lag>0: b=np.pad(b,(lag,0))[:len(a)]
    elif lag<0: b=np.pad(b[-lag:],(0,-lag))
    gain=np.dot(a,b)/(np.dot(b,b)+1e-12)
    if gain<=0: raise ValueError("Uncorrelated stems")
    b=b*gain
    correlation=float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-12))
    n=1024
    hop=256
    _,_,za=signal.stft(a,RATE,nperseg=n,noverlap=n-hop)
    _,_,zb=signal.stft(b,RATE,nperseg=n,noverlap=n-hop)
    # Retain MDX phase and reduce bins where the two stems disagree.
    # Smooth complex coherence to avoid musical noise from isolated bins.
    cross=ndimage.gaussian_filter(np.real(za*np.conj(zb)),(1,1))
    pa=ndimage.gaussian_filter(abs(za)**2,(1,1))
    pb=ndimage.gaussian_filter(abs(zb)**2,(1,1))
    coherence=np.clip(cross/(np.sqrt(pa*pb)+1e-12),0,1)
    ratio=np.clip(np.sqrt(pb/(pa+1e-12)),0,1)
    mask=np.clip(.25+.75*np.sqrt(coherence*ratio),.25,1)
    mask=ndimage.gaussian_filter(mask,(.7,.7))
    _,y=signal.istft(za*mask,RATE,nperseg=n,noverlap=n-hop)
    return y[:len(a)],{"lag_samples":lag,"gain_demucs_to_mdx":float(gain),
        "correlation":correlation,"median_mask":float(np.median(mask)),
        "min_mask":float(mask.min())}

def write(path,x):
    if path.exists(): raise FileExistsError(path)
    if not np.isfinite(x).all() or np.max(abs(x))<1e-5: raise ValueError("Invalid signal")
    y=x.copy()
    n=RATE//50
    y[:n]*=np.linspace(0,1,n)
    y[-n:]*=np.linspace(1,0,n)
    y*=.8/np.max(abs(y))
    sf.write(path,y,RATE,subtype="PCM_16")
    return {"file":str(path),"seconds":len(y)/RATE,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("mdx",type=Path)
    p.add_argument("demucs",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    clip=slice(8*RATE,18*RATE)
    raw,mdx,demucs=[mono(x)[clip] for x in (a.original,a.mdx,a.demucs)]
    if not all(len(x)==10*RATE for x in (raw,mdx,demucs)): raise ValueError("Missing selected interval")
    y,stats=consensus(mdx,demucs)
    a.output.mkdir(parents=True,exist_ok=True)
    report={**stats,"raw":write(a.output/"raw-08-18.wav",raw),
            "consensus":write(a.output/"consensus-08-18.wav",y)}
    print(json.dumps(report),flush=True)

if __name__=="__main__":
    main()
