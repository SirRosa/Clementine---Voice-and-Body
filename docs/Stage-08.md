# Stage 08 — Controlled separator and engine comparison
Status: technical PASS, listening evaluation pending.
- Owner rejected V3 for residual noise and synthetic timbre. No pitch, formant or tempo modification in this comparison.
- Initially blocked by two Unreal Editor instances and ~1.1 GiB available memory. Rechecked; ~20 GiB became available without terminating any user process.
- MDX-Net HQ3 instrumental model retrieved locally; SHA256 317554b07fe1ea5279a77f2b1520a41ea4b93432560c4ffd08792c30fddf9adc; model configuration matched UVR tail MD5 55657dd70583b0fedfba5f67df11d711 (FFT 6144, dim_f 3072, 256 frames, compensation 1.022). Isolated ONNX Runtime 1.23.2 CPU target. Actual 50-second inference completed, exit 0.
- MDX stem local/references/A/mdx-hq3-v1/mdx-vocals-0-50.wav, SHA256 52063eaa25451d45f339f1e3ec40f8a7a129016d0db06e0f6ca2b3e46fe7220c. Reference 8–18 s SHA256 0d4ee8a27aeafbd149c9158a69a08dded78f98bdee0f163e2a2e117c6983ce68.
- OmniVoice comparison used the exact prior Demucs/mild reference, same Polish text, and local Whisper-small Japanese automatic transcription (not manually validated). Inference exit 0; local/agents/omni/A/candidates/ref-08-18-demucs-omni-v1.wav, 5.08 s / 24 kHz, SHA256 5e8ad4fdb1ffd09ac443599fd1c0b5dd68fa32e4f7fc53c6ec06da7ab4ca7741.
- VoxCPM2 comparison used MDX reference from the same interval; inference exit 0; local/agents/vox/A/candidates/ref-08-18-mdx-vox-v1.wav, 5.28 s / 48 kHz, SHA256 6ef7ae181a5d875ad13026a643d92e79f100d3b7389eedf5318ccaf4e45a5535.
- Previous V3 baseline unchanged (36d7d224d9408524dbe2b98a019fc78c509ae490c1b9b587e0b72fc0c6b522f8).
- Existing suite 21 tests exit 0. Both new workflows tested with real inference, not just mocks. No fourth combination (MDX + OmniVoice) generated yet; the two new comparisons isolate the engine and separator changes against V3. No claim of cleaner sound, improved likeness, or transcription accuracy until listening.
- No audio uploaded to GitHub or external synthesis/ASR services. No original audition or event cache replaced, no system volume changes. Next action: owner listens to the two new candidates and selects direction.
