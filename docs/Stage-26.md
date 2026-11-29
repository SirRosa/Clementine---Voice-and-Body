# Stage 26 — Berthold / Law, first auditions
Date: 2026-11-29. Status: TECHNICAL PASS, OWNER REJECTED BOTH. No production activation.

Read README, VOICE-WORKFLOW, HANDOFF-BERTHOLD, Stage-25. Original owner-supplied Japanese WAV: 56.262 s, stereo 44.1 kHz PCM16; SHA256 73e3657011246d45170873e52b8cc342add4fec3c242b959b0e01c44ee1a1176. Verified identical file in local Downloads. Preserved original privately in local/references/B/stage26-raw/source.wav. Stereo channels highly correlated; mono windows 10–20 and 40–50 s selected as initial lower-clipping comparison, not a guarantee of isolated clean speech. No separation or pitch alteration in this experiment.

Chatterbox multilingual V3, cached snapshot 5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18, CUDA, language pl, seed 719, CFG=.35, exaggeration=.35. Same text: "Przełącz na prawe okno gry. Potrzebuję twojej decyzji, żeby rozpocząć następny etap."
Actual initial guard 5118 MiB free VRAM, 18027 MiB available RAM, no UnrealEditor; per-clip guard passed at 2006 and 1370 MiB free VRAM. Model initialization 11.122 s. Render PID 27348 exit 0. No other process stopped. Audio remains local.

| Candidate | Reference interval | Output duration | Generation | Whisper WER |
|---|---|---|---|---|
| law-v1-raw-10-20 | 10–20 s | 6.08 s | 6.95 s | 8.33% |
| law-v2-raw-40-50 | 40–50 s | 6.20 s | 6.86 s | 33.33% |

V1 reference SHA256 88886fff8b8ef6cb8c6a25e68b9af0945ee16e4e2386856f24dcb2661720c946; output fbe97fd7970b92a5a5e82c2c02fedf9059a678b7b6efcdfe3de3099953884b78.
V2 reference SHA256 63e33150cc8d484dcd7518badee6cbfd1b056342abc5957e41fdd18e35ba0c88; output d28f8aeeb3a30f6e5614f79c6e61683633693291b0cfc6a0677ae14f187df4ad.
Both mono PCM16 24 kHz. Resampling overshoot warning (values outside normalized range) for both references; if audible artifacts warrant, compare mild gain reduction or separation as single-variable experiment. Cangjie mapping unavailable in offline cache; Polish inference completed. No guarantee of similarity, naturalness or clean voice.

Local Whisper ASR PID 21088 exit 0. V1 transcript differs only by "Potrzebuje" rather than "Potrzebuję". V2 recognized "Przełącz naprawę okno gry. Potrzebuje on twojej decyzji, żeby rozpocząć następny etap." ASR diagnostics are not owner quality approval. V1 preferable on transcription alone.
Playback initially failed because global Python lacked soundfile; moved ASR imports inside ASR branch (211e6d964c1f4a4ebdecc7f679928a9e15982212). Corrected cached playback PID 21628 exit 0, PLAYBACK_COMPLETE, single stream V1 warm-up, V1, V2, 350 ms gaps. Owner judgement pending. No global volume change.

Production protected: 226 hashes unchanged (bank, reference and accepted A audition); 64/64 existing tests passed PID 25272 exit 0. Game signals status validated before rendering. No changes to routing, bank or quarantine. Original Vox B audition preserved.
Manifest and ASR JSON in local/references/B/stage26-raw; outputs in local/agents/chatterbox/B/candidates. Synthesis commit a03c97e76f9fa23c7bea724f405ed8b873671138; verification initial f6b608d1ebe4b63f7d907bebab93a222954f8a92; playback fix as above. Next decision: owner compares V1 and V2 timbre, clarity and noise; no activation before approval. Replay: py -3.11 verify_berthold_auditions.py listen.

## Owner verdict (2026-11-29)
Both candidates rejected on fundamental vocal resemblance; owner could not identify a closer one. Do not select either as a baseline for timbre or tune their pronunciation as a priority. Preserve both as negative controls. Stage 27 will evaluate separated source windows and independent engines.
