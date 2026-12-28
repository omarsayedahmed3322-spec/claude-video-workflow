"""Split a video or audio file into voice / everything else (Demucs, local, free).
Run with the Demucs environment, not the system Python:
  D:/AI/_tools/demucs/Scripts/python -I split_voice.py FILE [FILE ...] --out DIR [--full]
Writes <name>_voice.wav and <name>_rest.wav (music + SFX). --full also writes drums/bass/other.
"""
import argparse, os, subprocess, sys, time
import numpy as np, soundfile as sf, torch
from demucs.pretrained import get_model
from demucs.apply import apply_model

p = argparse.ArgumentParser()
p.add_argument("files", nargs="+"); p.add_argument("--out", required=True)
p.add_argument("--model", default="htdemucs"); p.add_argument("--full", action="store_true")
a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
torch.set_num_threads(max(2, (os.cpu_count() or 4) // 2))
m = get_model(a.model); m.eval(); sr = m.samplerate
for f in a.files:
    t = time.time()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = torch.from_numpy(np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy())
    if x.shape[1] == 0: sys.exit(f"no audio in {f}")
    ref = x.mean(0); mu, sd = ref.mean(), ref.std() + 1e-8
    with torch.no_grad():
        s = apply_model(m, ((x - mu) / sd)[None], split=True, overlap=0.25, shifts=1)[0] * sd + mu
    d = dict(zip(m.sources, s)); b = os.path.join(a.out, os.path.splitext(os.path.basename(f))[0])
    w = lambda n, v: sf.write(f"{b}_{n}.wav", v.T.numpy(), sr, subtype="FLOAT")
    w("voice", d["vocals"]); w("rest", x - d["vocals"])
    if a.full: [w(k, v) for k, v in d.items() if k != "vocals"]
    print(f"{f}: {x.shape[1]/sr:.1f}s in {time.time()-t:.0f}s -> {b}_voice.wav / _rest.wav", flush=True)
