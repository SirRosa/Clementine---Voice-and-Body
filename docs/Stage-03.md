# Stage 03 — Worker voices A–F
Date: 2026-11-29. Status: PARTIAL.
Code tested: a2fc0cdee850eb83c4da63a1b1ee22c6f2ee795a.

## Completed
- Six isolated agent profiles with agreed source-language references: A Aurora ja, B Berthold ja, C Clementine pl, D Dyrgil ja, E Esteban en, F Felicia ja. All synthesized output is Polish.
- Three event routes per agent, 18 independent cached event paths per engine. Existing numbered auditions preserved.
- Original descriptive design and optional single-agent local authorized reference WAV input. No actual reference recordings supplied; no claim of imitation fidelity.
- Local checkout updated, 12/12 standard-library tests PASS, including old tests and new agent isolation, event routing and reference argument tests.
- Separate CPU venv D:\Clementine-Voice\.venv-vox: torch/torchaudio 2.8.0+cpu, voxcpm 2.0.3. pip check exit 0.
- VoxCPM2 model snapshot 7936080b41163874f38610f46f438e2c0757f9fd downloaded (9/9 files), loaded offline on Windows.

## Actual inference and blocker
- First Aurora attempt failed because installed VoxCPM 2.0.3 does not accept a seed keyword (main branch docs describe newer API). Fixed in a2fc0cd; unit tests rerun PASS.
- Second attempt successfully loaded model and entered generation on CPU bfloat16. Observed approximately 7 seconds per autoregressive step, progress 2/472 maximum before deliberate cancellation; that maximum is not a prediction of actual audio duration.
- AMD Ryzen 7 5800H, RTX 3060 Laptop 6 GiB VRAM; ~5.3 GiB GPU free during preflight. Concurrent Unreal Editor and GP-010-C2 test detected. No GPU or FP32 stress test was run because of concurrent work and memory pressure.
- ReMCP terminal cancellation left child Python processes. Verified command lines, stopped only Clementine's own PIDs 20988 and 23968. Cleanup command exit 0; no matching agent_voice.py process remained; free RAM recovered to ~17 GiB. Unreal Editor not stopped.
- No new A–F audition or event WAV generated or heard; old OmniVoice samples remain available. No volume changes.

## Next acceptance gate
Use a dedicated hardware slot or a verified lighter/accelerated backend. Test one original synthetic voice before batch generation; confirm Polish naturalness. For actual voice matching, owner supplies authorized reference recordings. Generate and audition each agent, accept voice, then render three cached notifications. Do not claim final completion until all six are heard and 18 caches validated.
