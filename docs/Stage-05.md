# Stage 05 — Aurora reference auditions
Status: technical PASS, owner listening evaluation pending. Tested source 8cc4748f18bd482019c1ac414516fc98b272ff52.
- User-supplied stereo WAV 44.1 kHz, duration 102.423 s, SHA256 ded8c08151a2f6d6638be19cf7e1025d0206e79bd2ddb4469f3aa3f2305806e2. Matched the local copy byte-for-byte; source remained untouched.
- Demucs 4.0.1 htdemucs installed into an isolated local target directory (existing Torch CPU environment not replaced). Model weights downloaded, model load and full-file inference exit 0. No uploaded audio was sent to any external service or GitHub.
- Full vocal stem and four 16 kHz PCM16 mono reference clips under local/references/A/demucs-v1. Estimated stem vocal-to-other ratios: 39–52 s 12.98 dB; 42–55 s 17.86 dB; 68–81 s 8.47 dB; 89–102 s 28.83 dB. Stem ratios are a selection heuristic, not verified speech purity or speaker identity.
- Two VoxCPM2 offline CPU float32 reference-conditioned audition runs exited 0:
  - local/agents/vox/A/candidates/ref-42-55-v1.wav, 4.96 s at 48 kHz, SHA256 cb264d9e1cf5ea67f61d3dca73b28de71e253fddce244d4b27d3b46d41b4e96a.
  - local/agents/vox/A/candidates/ref-89-102-v1.wav, 4.64 s at 48 kHz, SHA256 e9031fac398538b4c5ec8e6013a1fb02150e46fe43d72662f49b191a2dcd823c.
- Previous text-designed audition preserved, SHA256 20a13c7abe590707567c7234918367d26870fb8174b61c9853d23629c4038d49. No changes to other agents, no event cache activation, no volume changes.
- Unit tests 19/19 PASS, including isolated candidate routing and path validation. An auxiliary inline file-list command failed because of shell quoting; subsequent real synthesis and hash checks succeeded.
- Owner must judge voice similarity, residual background, Polish pronunciation and preference before selecting any candidate. No subjective listening claim or verification of third-party rights.
- Playback from checkout: py -3.11 agent_voice.py listen --agent A --engine vox --candidate ref-42-55-v1 (or ref-89-102-v1).
- Action-only spoken notification rule remains in force. No spoken progress updates.
