"""Local ONNX MDX-Net instrumental subtraction, using UVR HQ3 model parameters.

Model config: Anjok07/ultimatevocalremovergui, models/MDX_Net_Models/model_data/model_data.json
UVR tail MD5 55657dd70583b0fedfba5f67df11d711. No network or audio upload.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal
from prepare_reference import write_mono

MODEL_SHA256 = "317554b07fe1ea5279a77f2b1520a41ea4b93432560c4ffd08792c30fddf9adc"
RATE, FFT, HOP, FREQ, FRAMES = 44100, 6144, 1024, 3072, 256
COMPENSATE = 1.022

def encode(wave, torch):
    window = torch.hann_window(FFT)
    z = torch.stft(torch.from_numpy(np.ascontiguousarray(wave)), FFT, hop_length=HOP,
                   window=window, center=True, return_complex=True)
    spec = torch.view_as_real(z).permute(0,3,1,2).reshape(1,4,FFT//2+1,-1)
    return spec[:,:,:FREQ,:].contiguous()

def decode(spec, torch, length):
    z = torch.from_numpy(np.ascontiguousarray(spec)).reshape(2,2,FREQ,FRAMES)
    z = torch.nn.functional.pad(z,(0,0,0,FFT//2+1-FREQ))
    z = torch.complex(z[:,0],z[:,1])
    return torch.istft(z,FFT,hop_length=HOP,window=torch.hann_window(FFT),
                       center=True,length=length).numpy()

def separate(mix, session, torch):
    chunk = HOP*(FRAMES-1)
    step = chunk//2
    trim = FFT//2
    padding = chunk + trim
    padded = np.pad(mix,((0,0),(trim,padding)))
    result = np.zeros_like(padded)
    weights = np.zeros(padded.shape[-1],dtype=np.float32)
    window = np.hanning(chunk).astype(np.float32)
    input_name = session.get_inputs()[0].name
    for start in range(0,mix.shape[-1]+trim,step):
        block = padded[:,start:start+chunk]
        spec = encode(block,torch).numpy()
        spec[:,:,:3,:] = 0
        pred = session.run(None,{input_name:spec})[0]
        if pred.shape != spec.shape or not np.isfinite(pred).all():
            raise RuntimeError("Unexpected MDX output")
        y = decode(pred,torch,chunk)
        result[:,start:start+chunk] += y*window
        weights[start:start+chunk] += window
        print("MDX_CHUNK",start,flush=True)
    band = slice(trim,trim+mix.shape[-1])
    return mix-COMPENSATE*(result[:,band]/np.maximum(weights[band],1e-8))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("model",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    import onnxruntime as ort
    import torch
    torch.set_num_threads(2)
    if hashlib.sha256(args.model.read_bytes()).hexdigest()!=MODEL_SHA256:
        raise ValueError("Unexpected HQ3 model checksum")
    x,rate = sf.read(args.source,dtype="float32",always_2d=True)
    if rate!=RATE or x.shape[1]!=2 or len(x)<50*rate:
        raise ValueError("Expected 50+ seconds of 44.1 kHz stereo input")
    x = x[:50*rate].T.copy()
    peak = float(np.max(np.abs(x)))
    if not np.isfinite(x).all() or peak < 1e-6:
        raise ValueError("Invalid source")
    so = ort.SessionOptions()
    so.intra_op_num_threads = 2
    so.inter_op_num_threads = 1
    so.enable_cpu_mem_arena = False
    sess = ort.InferenceSession(str(args.model),sess_options=so,providers=["CPUExecutionProvider"])
    print("MDX_MODEL",sess.get_inputs()[0].shape,sess.get_providers(),flush=True)
    y = separate(x/peak,sess,torch)*peak
    mono = y.mean(0)
    args.output.mkdir(parents=True,exist_ok=True)
    full = write_mono(args.output/"mdx-vocals-0-50.wav",mono,RATE)
    clip = signal.resample_poly(mono[8*RATE:18*RATE],160,441)
    result = write_mono(args.output/"reference-08-18-mdx.wav",clip,16000)
    report = {"model_sha256":MODEL_SHA256,"full":full,"reference":result,"start":8,"end":18}
    (args.output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report),flush=True)

if __name__=="__main__":
    main()
