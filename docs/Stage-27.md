# Stage 27 — Berthold reference and engine comparison
Status: TECHNICAL PASS, OWNER PARTIAL PREFERENCE / ALL NOT ACCEPTED. No activation. Stage 26 V1/V2 explicitly rejected by owner on character resemblance; neither selected.

## Source and separation
Original source SHA256 73e3657011246d45170873e52b8cc342add4fec3c242b959b0e01c44ee1a1176 unchanged. CPU Demucs htdemucs full 56.262 s, PID 17752 exit 0, stem SHA256 5af224a1673cd87393fef10ed98ea527b4470a331d9b67e23bba4d485e1835cc. Earlier PID 23192 exit 1 due to missing omegaconf in OmniVoice; reuse Vox environment with tools/demucs target, no reinstall. Estimated vocal-to-other ratio 36.32 and 36.39 dB in previous intervals. MDX HQ3 existing model SHA256 317554b07fe1ea5279a77f2b1520a41ea4b93432560c4ffd08792c30fddf9adc; CPU first 50 s stem SHA256 210c73b563e116d2389a7f8611f4a58564fdd43d9d99128fd3a5755cdf92a491. MDX+rank PID 22788 exit 0. No external audio transfer.

Rank 41 windows on 0–50s, 10 s each, lower pitch floor 60 Hz. Heuristic uses voiced fraction, pitch variability, low median F0, edges and separator agreement. Selected 7–17 s (109.59 Hz, 63.05% voiced, lag 0, correlation .9998167), 17–27 s (123.08 Hz, 67.47% voiced, lag 0, correlation .9998669). Median consensus gain .99792 and .99877: very little additional attenuation; source already relatively clean. Agreement cannot establish absence of artifacts. Reference hashes b0d3f3177c3fd0f0e803c7d9a9764bcbdca3d6dcbbc49d6584a25b8c67d11b50 and 359cc796c8b3540982c398e68232f8359f41e0990d09000b600c17a3ee8982b0. All raw, individual stems and consensus clips preserved locally.

## Candidates
Same Polish phrase and seed 719; Chatterbox V3 CUDA cfg/exaggeration .35, OmniVoice CPU with Japanese Whisper transcript (not manually validated), VoxCPM2 CPU float32 cfg 2, 10 inference steps. Comparison of engine-specific pipelines, not strict same architecture parameters.
| Candidate | Engine | Reference | Duration | Output SHA256 |
|---|---|---|---|---|
| V3 | Chatterbox | 7–17 | 5.20 s | 8c9cf320f6ef9991425c9c0019eb3ca1da273aed616b9723e1850e1e78ee2fe3 |
| V4 | Chatterbox | 17–27 | 6.08 s | 3016665171240bdaf29c82526cc03a72d9645588bd2219bdd4f00aa67b709d6f |
| V5 | OmniVoice | 7–17 | 6.06 s | cb62840d24f81fb5dfe42a286b4e28f0e4e261feefa8f355ef4b1ada7977535e |
| V6 | VoxCPM2 | 7–17 | 6.40 s | 3d1fe829043e5270f343ba5114214246abab2c4d76394fa52eef8420ff797369 |

PID 27524 Chatterbox exit 0, generation 6.16/6.61 s, preflight 5118 MiB free VRAM and 17908 MiB RAM. PID 11560 OmniVoice child exit 0, generation 161.31 s. Vox child completed sequentially, VOX_EXIT=0; parent PID 11560 exit 0. Same Chatterbox seed and model checkpoint as Stage26. All completed renders protected 226 baseline hashes. No production changes.

Acoustic diagnostics (F0 median / 80–400 Hz energy fraction / centroid Hz): refs 109.59/.6306/489.0 and 123.08/.5444/591.5; V3 101.27/.5112/591.8, V4 119.40/.4716/611.5, V5 115.94/.5784/668.5. V1 123.08/.5042/661.1; V2 103.23/.6846/573.5. These metrics do not measure perceived resemblance or identity. No blind pitch/EQ modification. Full diagnostic JSON local.
67/67 tests passed PID 6244 exit 0, including three new low-register and alignment tests. Owner review pending. No claim of subjective improvement.

## Completed comparison
V6 CPU float32 generation 109.47 s, PCM16 mono 48 kHz, Vox model snapshot 7936080b41163874f38610f46f438e2c0757f9fd. V6 diagnostics F0 124.03 Hz, low-band .5579, centroid 722.38 Hz. All three render reports verified unchanged protected hashes (checked again by listening loader). Playback and acoustic diagnostics PID 3120 exit 0, PLAYBACK_COMPLETE, order V3 warm-up, V3, V4, V5, V6; 350 ms gaps; V6 resampled in memory only. Local Whisper Polish ASR PID 5892 exit 0. V3 WER 16.67% (plawę, Potrzebuje); V4 16.67% (naprawę replacing na prawe); V5 and V6 8.33% (Potrzebuje). ASR is supplementary; no candidate accepted. Playback uses Python 3.11 audioop (deprecation warning, no failure). All model work offline, no audio committed. Replay: py -3.11 verify_berthold_comparison.py listen. No production activation; owner listening verdict is outstanding.

## Owner verdict
V5 and V6 relatively closest; V6 closest, but strongly synthetic. Similarity still far below target. V3/V4 rejected; V5/V6 are diagnostic directions only, not production selections. Prioritize V6 naturalness and improved resemblance, not ASR alone. Preserve exact waveforms.
