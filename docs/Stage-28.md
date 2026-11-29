# Stage 28 — VoxCPM2 refinement
Status: TECHNICAL PASS, OWNER ACCEPTS V8 AS VOICE SAMPLE. No production activation.
Owner verdict on Stage27: V5 and V6 relatively closest; V6 closer but strongly synthetic; neither sufficiently similar. V6 remains diagnostic baseline only.
Reference 7–17 s consensus SHA256 b0d3f3177c3fd0f0e803c7d9a9764bcbdca3d6dcbbc49d6584a25b8c67d11b50, unchanged. Model VoxCPM2 snapshot 7936080b41163874f38610f46f438e2c0757f9fd, CPU float32, seed 719, CFG 2.0. Same Polish sentence. V7 changes only steps 10->20. V8 additionally uses supported style control: low resonant adult male baritone, dry and slightly gravelly, calm controlled conversational delivery, understated authority, natural breathing and Polish articulation, not theatrical. Upstream documentation https://voxcpm.readthedocs.io/en/latest/usage_guide.html and https://openbmb.cn/docs/en/guides/voxcpm/voxcpm-2. No pitch shifting, no new model installation.
Actual preflight 18666 MiB free RAM, no UnrealEditor; per-candidate 8241/7695 MiB. Render PID 13944 exit 0.
| Candidate | Steps | Duration | Generation | ASR WER | F0 Hz | 80–400 Hz fraction | Spectral centroid Hz |
|---|---:|---:|---:|---:|---:|---:|---:|
| V6 | 10 | 6.40 s | 109.47 s | 8.33% | 124.03 | .5579 | 722.38 |
| V7 | 20 | 7.04 s | 159.71 s | 0% | 119.40 | .6067 | 676.21 |
| V8 | 20 + style | 6.40 s | 134.69 s | 8.33% | 126.98 | .6048 | 677.44 |
V6 SHA256 3d1fe829043e5270f343ba5114214246abab2c4d76394fa52eef8420ff797369; V7 17ce42ed9ec78395d3fedcc7415f59ee5e9922cb617be9e8dc1befe4bc01a43f; V8 11cffc0a5cb23a5a99f02a16621c53cf882008790f8ce5d75c30b15ac9be19b0. All PCM16 mono 48 kHz. V7 Whisper exact target; V8 and V6 Potrzebuje vs Potrzebuję. No style instruction in recognized text.
Voice-feature diagnostic using existing Chatterbox VoiceEncoder weights on CPU: reference1/reference2 cosine V5 .9083/.8935, V6 .8913/.8828, V7 .9161/.8883, V8 .8870/.8606; reference-reference .9308. Diagnostic ranks rejected V2 above owner-preferred V6 on some measures, so cannot reliably predict subjective resemblance and must not be used as approval or percentage likeness. V7 improves several acoustic diagnostics relative to V6, but actual naturalness and resemblance pending.
ASR+features PID 21152 exit 0. Continuous playback PID 27344 exit 0, order V6 warmup, V6, V7, V8, 450ms gap; no volume change. Renderer and playback verified V6 unchanged and 226 protected Clementine hashes unchanged. Regression suite PID 26092 exit 0, 67/67 tests. No routing changes, no audio committed.
Code commits 64fc8fafe6d61c8e614c53ec15ed206d38cde670, 076c85c34341981a5d636e343c61c3af2aa6367a, 2bbaaec994ab36e94ee958d6dd342465cc6e4596. Local manifest, ASR and feature JSON in local/references/B/stage28-vox. Replay py -3.11 refine_berthold_vox.py listen. Next gate: user evaluates naturalness, residual synthetic coloration and resemblance relative to V6.

## Owner verdict
After replay of V7 and V8 only, owner accepts V8 ('v8 jest gites') and requests three new Polish phrases using that voice. Preserve V8 recipe and WAV; this is voice approval, not authorization to change production routing.
