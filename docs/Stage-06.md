# Stage 06 — Aurora first-half reference refinement
Status: reference preparation PASS; synthesis deferred due to concurrent Unreal memory pressure. Tested source 1340ad085ad9697a25a2569804c2b622530ec88c.
- Owner rejects second half (>50 s) due to audible artifacts and high, unstable voice. Prior V1 (42–55 s) sounded closer than V2 (89–102 s), but both had audible background noise. New references strictly bounded to 0–50 s.
- rank_reference.py analyzes 10-second windows using approximate autocorrelation F0, voiced fraction and boundary energy. Not a speaker identification or emotion detector.
- Selected windows: 8–18 s (median estimated F0 242.4 Hz, rank 0.926), 36–46 s (340.4 Hz, 0.799), 25–35 s (355.6 Hz, 0.418). Each has raw isolated-stem and mild stationary spectral attenuation versions, PCM16 mono 16 kHz. Attenuation capped at 6 dB per frequency bin; no deliberate pitch shift or time stretch. Original and previous candidates preserved.
- Local path: local/references/A/first-half-v1/candidate-1-raw.wav and candidate-1-mild.wav; report.json records all six hashes. Processing exit 0.
- Unit tests in Vox environment 21/21 PASS including two synthetic-signal tests of ranking and duration/pitch preservation. Real reference subjective quality not yet verified.
- Preflight 9,031,820 KiB available RAM; UnrealEditor working set ~8.7 GB. Prior successful VoxCPM2 float32 used a 15 GiB free-memory guard. Do not start heavy synthesis with current concurrent workload. No Unreal process stopped, no new Aurora synthetic candidate generated, no system volume changes.
- Next: owner compares raw and mild versions of candidate 1 (8–18 s); then regenerate Aurora when memory guard passes. Action-only notification policy remains mandatory.
