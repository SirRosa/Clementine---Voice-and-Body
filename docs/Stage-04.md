# Stage 04 — Six audition voices and spoken notifications
Status: PASS for offline synthesis; awaiting owner audition and voice acceptance. Tested source: da2f75e4b52836dee3b76270e813b27b0fad6f8a.
- Opt-in CPU float32 override via CLEMENTINE_VOX_CPU_DTYPE; no upstream package or checkpoint modified. Ryzen 7 5800H observed ~2.0 s per autoregressive step versus ~7 s in the previous bfloat16 trial. This is a practical comparison, not a controlled benchmark.
- Aurora single run exit 0. Remaining B-F batch exit 0 (379.681 s including model loading and start notification); A preserved.
- All six audition WAVs verified PCM16 mono 48 kHz. A 5.12 s, B 4.64 s, C 5.12 s, D 6.08 s, E 5.60 s, F 4.64 s. Distinct SHA256 hashes. Stored under local/agents/vox/<agent>/audition.wav.
- 17/17 unit tests PASS. notify.py provides success, decision, error and update; system TTS fallback tested on Windows, NOTIFY_OK and exit 0. Progress spoken alerts verified during the run. Generic cached events use the corresponding agent's voice when available; custom messages use Paulina. No system volume changes.
- Four event paths per agent, 24 total per backend. No event WAVs generated yet; wait for voice acceptance. No source recordings supplied, so auditions are original descriptive designs, not verified character replicas. No listening-quality claims yet.
- Playback after owner returns: py -3.11 agent_voice.py listen --agent all --engine vox.
