# Stage 24 — Game-window and conductor signals

Six owner-specified phrases implemented in clementine_game_signals.py and routed via notify.py.
- focus_game_right: 2.56 s, seed 811, SHA256 79c93d748315c61dd44c232274c8e3cb83e1824b6aef64656062a66c530e8b1f.
- focus_game_left: 2.32 s, seed 719, SHA256 d1f8e7171295adae983ff6fe28cced66ddad84ac5373f0147ff4e0a73db9ef80.
- focus_client: 2.52 s, seed 719, SHA256 e18bc23f8b2454f63347f872aadcb4cb112bb28f84b2b79d7fd20276a2333518.
- focus_host: 2.52 s, seed 719, SHA256 f9e7989573b297966d9d449a8df4370bc919aa6e7d3ea87d796a6e6bfbe9bbc9.
- focus_game_hidden: 3.76 s, seed 719, SHA256 279d358a4500038b746e0d422961dcd2fa96641b28b08012dfd5d12e0239527d.
All five have exact contextual Whisper-small ASR transcriptions and were activated with matching hashes. Naturalness remains subject to owner listening. Initial right-window version was rejected and preserved in rejected/.
- report_conductor: current seed 811, 2.92 s, SHA256 fb27344aee2e406e7dd92aa368a433c277016147066c58abef8c0d135c8f442e; ASR "Raport dla dirigenta jest gotowy." Original and three additional alternatives (821, 913, 42) did not pass exact transcription; no automatic activation. Exact system TTS fallback until owner approves or synthesis improves. All candidates retained locally.
Actual CUDA render and CPU ASR processes exited 0; final unit suite 64/64 PASS; active status 5/6. All six current clips plus existing review prelude were played as one in-memory PCM stream (AUDITION_COMPLETE 7, PID 11260 exited 0). No global volume changes, no runtime AI model. Original identifier quarantine remains; agent-id notifications use exact system TTS fallback. No audio files committed.
