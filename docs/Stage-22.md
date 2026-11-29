# Stage 22 — Varied carrier pilot
Preflight UE_COUNT=0, 5751 MiB free VRAM, 17930156 KiB free RAM.
Five varied one-letter carrier sentences rendered on CUDA, render exit 0. Local Whisper-small word timestamp extraction completed exit 0. Total run 153.813 s.
- G accepted: "Wybierz teraz G i zatwierdź." Crop 0.70–1.36 s, SHA256 bd99dedd31a1a1c42e7bca6d3c271866af54a0e0aa7a8c0766efb9f1b0c2998e.
- P accepted: "Na końcu wpisz P i zapisz wynik." Crop 1.26–1.78 s, SHA256 9cef59973ba14f12901f22acb77df367a700713c88e3dc885e4eb9eca007f36b.
- F accepted: "Moim zdaniem, F, będzie najlepszym wyborem." Crop 1.22–2.18 s, SHA256 47d99c9044f4d538672fd09282d7494f7d85db903b906e9e6cd035b770763b26.
- U rejected: joined word "uzamiast", no reliable boundary.
- Z rejected: garbled surrounding words. No crop.
3/5 candidates passed contextual ASR gate; this is not owner approval or proof of exact acoustic boundaries. Candidate bank remains separate, original alphabet quarantined. No production activation. Sources, candidates and report under local/notifications/clementine-v14/agent-id-v1/alphabet-pilot-v2. Audition order G, P, F. Owner listening is required to decide whether to scale this method to the full alphabet.
