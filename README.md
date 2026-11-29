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
Set-Location D:\Clementine-Voice
# Clone into project if not already present.
git clone https://github.com/SirRosa/Clementine---Voice-and-Body.git project
py -3.11 -m venv .venv-omni
$env:PIP_CACHE_DIR = 'D:\Clementine-Voice\cache\pip'
$env:HF_HOME = 'D:\Clementine-Voice\cache\hf'
.\.venv-omni\Scripts\python.exe -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv-omni\Scripts\python.exe -m pip install omnivoice soundfile
.\.venv-omni\Scripts\python.exe project\voice_lab.py audition --engine omni --device cpu
```
VoxCPM2: create a separate environment and install CPU PyTorch plus voxcpm and soundfile. Run `voice_lab.py audition --engine vox --device cpu`.

Select a voice by listening to samples. From the project directory, `py -3.11 voice_lab.py listen --engine omni --profile 01` plays an audition; run `voice_lab.py render --engine omni --device cpu --profile 01` in the matching AI environment to render all three legacy prompts. Use `py -3.11 voice_lab.py play success`, `play input`, or `play error` for cached playback. Never play error as a real event unless a blocker actually exists.

## Acceptance
- Audible, intelligible Polish audition samples, evaluated by the owner.
- Consistent voice across all three notifications.
- Cached playback works without loading PyTorch or the model.
- No GPU contention with Unreal Editor in the normal notification path.

Upstream: https://github.com/k2-fsa/OmniVoice and https://github.com/OpenBMB/VoxCPM. Model-specific licenses apply. No external actor recordings or weights committed.

## Worker agents (stage 3)
A Aurora (Hinata Hyuga, Japanese); B Berthold (Trafalgar Law, Japanese); C Clementine (Gwen Tennyson, Polish); D Dyrgil (Itachi Uchiha, Japanese); E Esteban (Gustave, English); F Felicia (Power, Japanese). All output speech is Polish. The initial synthetic auditions are original vocal designs, not verified reproductions of the referenced actors. No source recordings were supplied. Accept each audition before rendering the four stable notifications. Conductors remain out of scope.

From `D:\Clementine-Voice\project`:
```powershell
$env:HF_HOME = 'D:\Clementine-Voice\cache\hf'
..\.venv-vox\Scripts\python.exe agent_voice.py design --agent all --engine vox --device cpu --missing-only
py -3.11 agent_voice.py listen --agent A --engine vox
..\.venv-vox\Scripts\python.exe agent_voice.py render --agent A --engine vox --device cpu
py -3.11 agent_voice.py play --agent A --engine vox success
py -3.11 agent_voice.py status --agent all --engine vox
```
Separate audition and event directories: `local/agents/<engine>/<agent>/`. Existing numbered auditions remain unchanged. The optional OmniVoice backend uses limited age/pitch tags, not freeform acting instructions.

For a recording the owner is authorized to use, add `--reference D:\path\reference.wav` to `design --agent A --engine vox`. A local PCM mono WAV is required; archive any existing audition first. OmniVoice reference mode also requires `--reference-text` with the exact source-language transcript. Do not commit or distribute source recordings. The synthetic design stage requires no external recordings.

## Mandatory action-only spoken notification protocol
Owner instruction, 2026-11-29. Supersedes all previous spoken progress rules.
- Default: complete silence. Never speak about ordinary progress, milestones, successful tests, recoverable errors, or updates that do not require the owner to return to the computer.
- Speak only when an actual owner action is required now: review or verify results, make a decision, perform a manual operation, transfer a report, or send a continuation instruction after a turn ends.
- State the exact action required, once. Never say that the owner does not need to return. No repeated reminders or status chatter.
- This applies to every worker and conductor; explicitly requested audio auditions are exempt.
- Use the local notification command only for an action-required event, e.g.:
```powershell
py -3.11 notify.py decision --agent A --message "Wróć do komputera i oceń próbki głosu."
```
- The four event types remain available for compatibility, but routine updates must never be played. Do not trigger a success or error notification unless it requires an owner action.
- No changes to system volume.

VoxCPM2 CPU tuning on Ryzen 7 5800H: set `$env:CLEMENTINE_VOX_CPU_DTYPE='float32'` before inference. This opts into an in-process runtime override, leaving upstream packages and model files untouched. Verify RAM headroom before synthesis; cached notifications require no GPU or AI model.
