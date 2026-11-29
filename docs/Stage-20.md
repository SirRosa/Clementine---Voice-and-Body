# Stage 20 — Alphabet quality rejection
Owner listened to the complete alphabet again and reported extraneous speech/gibberish; requested English pronunciation of Unreal Engine and identical U/Ó pronunciation.

## Actual audit
Local Whisper-small Polish ASR checked all 35 original letter WAVs; process exited 0 (239.517 s). Full diagnostic with per-file hashes is local/notifications/clementine-v14/agent-id-v1/alphabet-audit-v1.json. Ten clips were flagged by duration >1.3 s and/or extra recognized tokens: A, B, F, H, I, O, P, T, Y, Z. Illustrative raw ASR hypotheses: A "A. A.", B "Be. Te.", C "Cześć.", F "F. F.", O "O, naktam do samonana.", P "Te. Te.", T "De. De.", Y "Y, Y fot po pali.", Z "Z. Z twój aterem innym pebyn." I produced a very long repeated ASR hypothesis, which cannot literally fit its 1.27 s waveform. ASR on isolated syllables is unreliable and may hallucinate; the owner's actual listening rejection is decisive. Duration/hash tests do not establish linguistic correctness. Remaining unflagged clips are NOT approved.
- Quality status: FAIL, entire original alphabet quarantined. Identifier playback falls back to system TTS, existing cached messages without IDs remain active. No deletion of old audio.
- Repair approach: generate longer Polish carrier phrases, use alignment to isolate intended letter, reject repeated/extra content and audition all resulting letters before enabling identifiers. Do not simply rerender isolated short prompts or infer quality from hashes.

## Corrections
Mixed-language cached focus_unreal generated with Polish prefix (2.487 s), English Unreal Engine (1.087 s), joined with 65 ms silence; final 3.64 s, SHA256 41b35133bc80e35b02d51b4fae2557e091888c24365babea43de6181f2c2cb02. Render exited 0. Override active; audible pronunciation and join naturalness still require owner review.
Ó uses a byte-identical copy of U (SHA256 58d4378f32d50b4c8a68ce5bd5607789c2077f696a329f2fea6293ad1d71f833), not "u kreskowane". U itself was recognized as "O." by ASR; neither letter is approved for production identifiers.
49/49 unit tests PASS; status verified identifier_quarantined=true, pronunciation_corrected=true. No change to global audio or runtime inference. All audio retained locally.
