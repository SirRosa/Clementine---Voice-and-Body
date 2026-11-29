# Stage 23 — Full contextual alphabet (partial quality pass)
Owner instructed scaling the successful Stage 22 pilot to the whole alphabet.
- Preserved G/P/F pilot candidates byte-identically. Generated 31 first-pass carriers, then 17, 9 and 7 targeted retry carriers. Each of four render/extraction runs exited 0; no Unreal contention occurred. 64 new source recordings in total.
- Candidate totals after each pass: 18/35, 26/35, 28/35, 29/35. Ó is an exact copy of the new U, not a spoken spelling description.
- Missing E, Q, Ą, Ć, Ę, Ź. Four attempts per missing symbol, with individually selected contexts on the final pass. Full context ASR gate rejected all remaining alternatives. This does not prove that every rejected waveform is intrinsically defective: ASR can confuse isolated or unusual phonemes, but there is insufficient evidence to approve them. No relaxation of quality gate, no automatic production activation.
- All source recordings, per-attempt transcripts and timestamps, accepted candidates and review.json stored locally under agent-id-v1/alphabet-context-v3.
- Full unit suite 57/57 PASS, actual review status 29/35, production identifier quarantine true, pronunciation correction true. Ordinary cached notifications unaffected.
- Candidate playback order A B C D F G H I J K L M N O P R S T U V W X Y Z Ł Ń Ó Ś Ż. Listening approval still needed. Do not equate exact context ASR match with accurate acoustic crop or pronunciation.
