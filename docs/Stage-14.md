# Stage 14 — Reference quality diagnostic
Owner reports original Polish VoxCPM2 and Chatterbox V13 control both natural, clean, but not reminiscent of Hinata. V9 closer to desired character but has speech-correlated noise. This implicates reference-dependent conditioning, not necessarily separation alone; cross-language transfer remains confounded.
- Reopened original 8–18 s clip and both full independent vocal stems. Resampled to 24 kHz mono. Relative stem lag 0 samples, amplitude fit 1.1782, correlation 0.996829. New coherence-based bounded spectral mask retains MDX phase and attenuates disputed energy (median amplitude gain 0.8921, min 0.25). Agreement does not establish clean speech.
- Consensus reference local/references/A/consensus-v1/consensus-08-18.wav, 10 s, SHA256 7b0706c37f68672cab72040fdb8cff6c0ab91ee680a0333f32f5fbf8606cbd84.
- Raw reference local/references/A/consensus-v1/raw-08-18.wav, 10 s, SHA256 2a4c98d3b2efbd27a7aac25d038e34959fb292448bb4dcbc62111553c2fab560. Only resampling, mono downmix, edge fade and peak normalization; no source separation.
- V14 consensus reference, Chatterbox V3 same seed 719, CFG 0.35, exaggeration 0.35, Polish sentence. Actual output 5.64 s / 24 kHz, local/agents/chatterbox/A/candidates/v3-consensus-08-18-v1.wav, SHA256 f5370d0a16babb67ea9c53acb4fe069c2534fe1bf0353d037455aed1f1009760.
- V15 raw reference, otherwise same settings, actual output 6.28 s / 24 kHz, local/agents/chatterbox/A/candidates/v3-unseparated-08-18-v1.wav, SHA256 d2c190bdf1943ac9b397b48b1d70d8b1d3d39dd8e8cc5f4b8aaba8fb757a009a.
- Reference preparation and sequential synthesis exited 0; memory guard passed for both. V14/V15 not activated. No external audio upload or new dependencies. Listening is required; raw clip may contain background and consensus may retain shared noise. No claim of cleaner output.

## Owner listening verdict
- V14: no audible noise; best result so far. Preserve this exact WAV and consensus reference as the current quality checkpoint. This is a relative preference, not final production acceptance.
- V15: no audible noise, but unacceptable hollow/resonant, enclosed-space coloration. Rejected after repeated listening.
- Future auditions must preserve V14's cleanliness and improve character resemblance without reintroducing speech-correlated noise or pronunciation defects. Do not replace this checkpoint or activate it without final acceptance.
