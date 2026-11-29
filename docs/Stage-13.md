# Stage 13 — Same-language diagnostic control
Owner reports no audible difference between V11 and V12. Neither accepted; V9 remains the pronunciation baseline. Do not iterate CFG and postfilter blindly.
- V13 diagnostic control: same Chatterbox Multilingual V3, target Polish text, seed 719, CFG 0.35 and exaggeration 0.35 as V9, but uses the original synthetic Polish Aurora audition as the reference instead of Japanese MDX. Original reference SHA256 20a13c7abe590707567c7234918367d26870fb8174b61c9853d23629c4038d49.
- Actual generated output local/agents/chatterbox/A/candidates/v3-clean-polish-control-v1.wav; 5.52 s, 24 kHz, SHA256 de1955b164ba751cdd15c0662e614abb70055cffa5fea394bfe161075a85409a.
- Memory preflight 17812708 KiB, 15 GiB guard passed. No source overwrite, no new dependencies, no audio upload, no UE process terminated.
- Compare original Polish VoxCPM2 audition, V13 same-language control, and V9 Japanese-reference Chatterbox. V13 is not a candidate for Hinata likeness. A clean V13 would implicate the reference or cross-language transfer; a distorted V13 would implicate synthesis/conditioning as well. This is diagnostic, not definitive isolation: reference speaker, language, recording quality, and reference length differ; synthetic source contains the same sentence as target.
- Await listening before further modification.
