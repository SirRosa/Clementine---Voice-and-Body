# Clementine — Voice and Body

Local Windows voice assistant foundation. Stage 1: original Polish synthetic voice, inspired by gentle animated-character vocal traits rather than reproducing an actor's identity.

## Architecture
- Voice design: OmniVoice (lightweight first test), VoxCPM2 (richer alternative, CPU on 6 GB VRAM hardware).
- Generate audition WAVs once; select a synthetic reference for a consistent voice.
- Event playback uses local PCM WAV files, no model load during Unreal work.
- No network service, startup task, global Python installation or audio-level changes.

## Local setup
Windows, Python 3.11, isolated environments under D:\Clementine-Voice. Model weights and generated audio stay local.
```powershell
py -3.11 -m venv .venv-omni
.\.venv-omni\Scripts\python.exe -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv-omni\Scripts\python.exe -m pip install omnivoice soundfile
.\.venv-omni\Scripts\python.exe voice_lab.py audition --engine omni --device cpu
```
VoxCPM2: create a separate environment and install CPU PyTorch plus voxcpm and soundfile. Run `voice_lab.py audition --engine vox --device cpu`.

Select a voice by listening to samples. Then render the three event prompts using the selected synthetic recording as the voice reference and run `voice_lab.py play success`, `play input`, or `play error`. Never play error as a real event unless a blocker actually exists.

## Acceptance
- Audible, intelligible Polish audition samples, evaluated by the owner.
- Consistent voice across all three notifications.
- Cached playback works without loading PyTorch or the model.
- No GPU contention with Unreal Editor in the normal notification path.

Upstream: https://github.com/k2-fsa/OmniVoice and https://github.com/OpenBMB/VoxCPM. Model-specific licenses apply. No external actor recordings or weights committed.
