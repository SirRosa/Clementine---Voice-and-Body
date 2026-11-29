# Stage 29 — V8 requested phrases
Status: BLOCKED_BEFORE_RENDER (active Unreal Editor). Owner accepted V8 voice in Stage 28. No production routing change.

Requested Polish phrases (verbatim):
- Hej, hej Ty
- Możesz proszę ściszyć grę? przeszkadza mi w pracy
- Nie musisz go wołać, nie potrzebujemy jego tutaj

Script berthold_v8_phrases.py, commit fc9f14fbe5099e6accb2bca7dd9e980a3d2ffd31. Uses accepted V8 reference SHA256 b0d3f3177c3fd0f0e803c7d9a9764bcbdca3d6dcbbc49d6584a25b8c67d11b50, original V8 WAV SHA256 11cffc0a5cb23a5a99f02a16621c53cf882008790f8ce5d75c30b15ac9be19b0, same style, seed 719, 20 steps, CFG 2.0, offline VoxCPM2 CPU float32. New files planned in local/references/B/stage29-phrases; no overwriting, separate manifest with protected hashes, playback and ASR commands.
Actual local render PID 27348 exit 1 at resource preflight (16045 MiB available RAM or active Unreal Editor); independent process check PID 10168 exit 0 confirmed UnrealEditor PID 27584, working set 2559397888 bytes. No model loaded, no new WAV produced, no user process stopped or guard bypassed. Retry only after existing workload releases Unreal Editor and memory guard passes. No audio uploaded or volume modified.
