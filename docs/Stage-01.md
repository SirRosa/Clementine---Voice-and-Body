# Stage 01 — Windows local proof
Date: 2026-11-29. Code tested: ea810241ff2adea2b446dd2ad4f1a024e4db2781.
Hardware: RTX 3060 Laptop 6 GiB VRAM, ~27.9 GiB system RAM, Python 3.11.
Local checkout: D:\Clementine-Voice\project; isolated CPU environment: D:\Clementine-Voice\.venv-omni.
Installed torch 2.8.0+cpu, torchaudio 2.8.0+cpu, omnivoice 0.2.1, soundfile 0.14.0. pip check exit 0. Unit tests 5/5 PASS.
Actual inference: `voice_lab.py audition --engine omni --device cpu --profile 01` exited 0; generated local/auditions/omni/01.wav (5.2 sec, 24000 Hz, mono PCM16). Actual cached playback via `py -3.11 voice_lab.py listen --engine omni --profile 01` exited 0. Audible quality requires owner's feedback; no subjective claim made.
VoxCPM2 backend code exists but not installed or tested. Profiles 02–05 and the final three same-voice notifications are not rendered yet. No actor audio used. No system volume changes. FFmpeg warning did not block the first synthetic audio; evaluate separately if reference mode needs it.
Next: owner evaluates 01, compare remaining profiles and VoxCPM2 if required, select an original voice reference, render three notifications, verify cached playback and voice consistency. No audio files or model weights committed.
