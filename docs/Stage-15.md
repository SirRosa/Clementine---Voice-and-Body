# Stage 15 — Clementine default notification voice
Owner requested stopping similarity experiments for now and making V14 the default voice named Clementine. Original V14 audition and consensus reference remain unchanged; A–F mappings remain unchanged.
- Bank: local/notifications/clementine-v14, six PCM16 mono WAVs at 24 kHz. Same V14 consensus reference SHA256 7b0706c37f68672cab72040fdb8cff6c0ab91ee680a0333f32f5fbf8606cbd84, Chatterbox V3 snapshot 5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18, seed 719, CFG/exaggeration 0.35. Render exit 0.
- decision 3.96 s SHA256 e16be70fe5533f77d98dfb224510cac1025bfcdbacd38744b13ffb6feecc2d68
- review 5.20 s SHA256 fad1cad2dca6fbaf9cad05a1340716bb4050073c4f0ad059845eba6de3ecc265
- controls 4.40 s SHA256 11ec87cf55e13c8dbd7d73a784d85c6fda47f0c0a320566f0d546213f882a529
- continue 4.56 s SHA256 a7ab97044b85ef35bbbe48b42ca7b2c0e878e5761025c439c3a96f52a312f230
- transfer 5.08 s SHA256 e15f352bc7a7b4840056dc30e7c8eeff4770ecd484bec1cebe92087b6a5e38ca
- error 4.96 s SHA256 e3233e79484fb0a70ce4b6a42a948efa7bf1c20017100f17b01c3b9affda7af1
- Activation and status verified exit 0 with all six hashes. 27/27 unit tests PASS. Default decision, review and controls tested with real notify.py playback (NOTIFY_OK for all three).
- Standard actionable notifications use cached Clementine without loading models. Explicit legacy engine overrides remain; arbitrary custom --message retains legacy system TTS to preserve exact text. Use --action for one of the six Clementine phrases. Routine update is silent.
- No changes to Windows global notification settings, system volume, or other agents' projects. No external audio upload. Owner listening evaluation of new phrases still pending. Rollback: py -3.11 clementine_voice.py deactivate.
- Future similarity work deferred; README records focused reference/prosody comparison plan rather than more blind CFG tuning.
