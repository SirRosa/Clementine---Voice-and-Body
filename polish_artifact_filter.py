"""Experimental bounded artifact filter; preserve unvoiced consonants and timing.
Only attenuate inter-harmonic broadband energy in confidently periodic frames.
Not a general denoiser and not a guarantee of speech quality.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy import signal, ndimage
import soundfile as sf

def filter_audio(x, sr, max_db=3.0):
    if not 0 <= max_db <= 6:
        raise ValueError("max_db must be 0..6")
    if len(x)<sr//10 or sr<16000 or not np.isfinite(x).all():
        raise ValueError("Invalid signal")
    n=1024
    hop=256
    freqs, times, z=signal.stft(x,fs=sr,nperseg=n,noverlap=n-hop,boundary="zeros",padded=True)
    mask=np.ones(z.shape,dtype=np.float64)
    pad=np.pad(x,(n//2,n//2+n))
    processed=0
    for j in range(len(times)):
        frame=pad[j*hop:j*hop+n]
        frame=frame-frame.mean()
        if np.sqrt(np.mean(frame*frame))<.003:
            continue
        low=signal.sosfilt(signal.butter(3,1800,fs=sr,output="sos"),frame)
        ac=signal.correlate(low,low,mode="full",method="fft")[n-1:]
        lo=int(sr/420); hi=int(sr/130)
        lag=lo+int(np.argmax(ac[lo:hi+1]))
        corr=ac[lag]/max(ac[0],1e-10)
        if corr<.72:
            continue
        f0=sr/lag
        # Retain low frequencies and harmonic peaks; no processing above 4 kHz.
        distance=np.abs(freqs/f0-np.round(freqs/f0))*f0
        inter=np.clip((distance-sr/n)/(f0*.5-sr/n),0,1)
        band=np.clip((freqs-700)/500,0,1)*np.clip((4000-freqs)/800,0,1)
        amount=np.clip((corr-.72)/.18,0,1)
        mask[:,j]=10**(-max_db*inter*band*amount/20)
        processed+=1
    # Smooth gains without applying attenuation to initially untouched frames.
    smooth=ndimage.gaussian_filter1d(mask,sigma=.8,axis=1)
    mask=np.maximum(mask,smooth)
    _,y=signal.istft(z*mask,fs=sr,nperseg=n,noverlap=n-hop,boundary=True)
    y=y[:len(x)]
    return y,{"frames":len(times),"periodic_frames":processed,"min_gain_db":float(20*np.log10(mask.min()))}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--max-db",type=float,default=3)
    a=p.parse_args()
    if a.output.exists() or a.source.resolve()==a.output.resolve():
        raise FileExistsError(a.output)
    x,sr=sf.read(a.source,dtype="float64")
    if x.ndim!=1: raise ValueError("Mono required")
    y,stats=filter_audio(x,sr,a.max_db)
    if len(y)!=len(x) or not np.isfinite(y).all(): raise RuntimeError("Invalid output")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    sf.write(a.output,y,sr,subtype="PCM_16")
    print(json.dumps({**stats,"rate":sr,"seconds":len(y)/sr,
        "sha256":hashlib.sha256(a.output.read_bytes()).hexdigest()}),flush=True)

if __name__=="__main__":
    main()
