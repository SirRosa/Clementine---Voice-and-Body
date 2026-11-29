# Stage 07 — Aurora refined reference audition
Status: technical PASS; owner listening acceptance pending.
- Owner heard no noticeable difference in voice timbre between raw isolated stem and mild reduction; selected mild reference from 8–18 s.
- Input: local/references/A/first-half-v1/candidate-1-mild.wav, SHA256 40c36abefc9c4e13707b34a8897d413301080577a5d073ad9e7105d75f237708.
- Preflight 19,564,296 KiB free RAM; passed existing memory guard. VoxCPM2 offline CPU float32 synthesis exited 0 (PID 25024).
- Output: local/agents/vox/A/candidates/ref-08-18-mild-v1.wav; 4.64 seconds, mono PCM16, 48 kHz; SHA256 36d7d224d9408524dbe2b98a019fc78c509ae490c1b9b587e0b72fc0c6b522f8.
- Compared input hash against Stage 06 report and verified original audition remains unchanged (SHA256 20a13c7abe590707567c7234918367d26870fb8174b61c9853d23629c4038d49).
- 21/21 unit tests passed in Vox environment. No deliberate pitch, tempo, or formant manipulation; isolate reference change before further tuning. No claim of listening quality, verified similarity, or complete noise removal.
- Next: A/B listen against ref-42-55-v1; evaluate timbre, noise and Polish pronunciation. No selected production voice or event cache change. No source audio committed; no volume change.
- Playback: py -3.11 agent_voice.py listen --agent A --engine vox --candidate ref-08-18-mild-v1.
