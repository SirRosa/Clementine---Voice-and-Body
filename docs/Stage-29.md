# Stage 29 — V8 requested phrases
Status: TECHNICAL PASS, THREE WAVS RENDERED AND PLAYED. Owner accepted V8 voice in Stage 28. No production routing change.

Requested Polish phrases (verbatim):
- Hej, hej Ty
- Możesz proszę ściszyć grę? przeszkadza mi w pracy
- Nie musisz go wołać, nie potrzebujemy jego tutaj

Script berthold_v8_phrases.py, commit fc9f14fbe5099e6accb2bca7dd9e980a3d2ffd31. Uses accepted V8 reference SHA256 b0d3f3177c3fd0f0e803c7d9a9764bcbdca3d6dcbbc49d6584a25b8c67d11b50, original V8 WAV SHA256 11cffc0a5cb23a5a99f02a16621c53cf882008790f8ce5d75c30b15ac9be19b0, same style, seed 719, 20 steps, CFG 2.0, offline VoxCPM2 CPU float32. New files planned in local/references/B/stage29-phrases; no overwriting, separate manifest with protected hashes, playback and ASR commands.
Actual local render PID 27348 exit 1 at resource preflight (16045 MiB available RAM or active Unreal Editor); independent process check PID 10168 exit 0 confirmed UnrealEditor PID 27584, working set 2559397888 bytes. No model loaded, no new WAV produced, no user process stopped or guard bypassed. Retry only after existing workload releases Unreal Editor and memory guard passes. No audio uploaded or volume modified.

## Successful retry
Owner requested retry after the previous blocked attempt. Preflight 18514 MiB RAM, no active Unreal Editor; render PID 3128 exit 0. All files mono PCM16 48 kHz, locally saved. Same V8 recipe, no processing changes.
| WAV | Duration | Generation | SHA256 | Whisper WER |
|---|---:|---:|---|---:|
| v8-hej.wav | 1.92 s | 55.20 s | 53af41775fd85310eeb00b4b21da0d1ab2a10847d48aa85d64b992643ecdb69b | 66.67% |
| v8-scisz-gre.wav | 4.32 s | 101.16 s | b530e7b6087e14e494d72be61522fd145806a1f16c52578d57f9010587833b8e | 0% |
| v8-nie-wolaj.wav | 3.52 s | 81.77 s | e3acf561561ad812fe1fc052548d78784cbae8dff0aad7faca5fc020310b9bfd | 0% |
Playback PID 23548 exit 0 PLAYBACK_COMPLETE, first line repeated as headphone warmup, then three requested lines in order. Manifest/hash checks passed before playback: protected Clementine files and approved V8 unchanged. Local Whisper ASR PID 4192 exit 0; first line recognized as "Hej, hejti!" (word joining and vowel ambiguity), latter two match after normalization. First line may need further articulation review; this is not an authoritative listening verdict. No automatic replay, production changes, global volume changes, or audio upload. Replay from local checkout: py -3.11 berthold_v8_phrases.py listen. Files and manifest in local/references/B/stage29-phrases.
