# New chat — Berthold (B), Trafalgar Law inspired voice

You are responsible for developing a new Polish synthetic voice for Berthold, inspired by the Japanese vocal qualities of Trafalgar Law. You are not replacing Clementine. Work directly on the existing repository:
https://github.com/SirRosa/Clementine---Voice-and-Body

Read first:
- docs/VOICE-WORKFLOW.md (consolidated verified methods, resource guards, rejected experiments)
- docs/Stage-25.md (latest production checkpoint)
- README.md (mandatory action-only notification protocol)
- agent_voice.py, chatterbox_aurora.py, clementine_voice.py, prepare_consensus_reference.py and benchmark_clementine_cuda.py as needed.

Historical details: docs/Stage-01.md through Stage-24.md. Do not repeat the entire prior research; retrieve a report only when its evidence affects your next experiment.

## Task
- Check GitHub and current local checkout D:\Clementine-Voice\project on the paired Windows computer. Reuse existing environments and cached model. Verify available RAM/VRAM and Unreal processes before any inference.
- Target B / Berthold, not A / Aurora. The existing text-designed B audition is only a starting comparison, not a confirmed match. No accepted Law reference is recorded in prior stages. Inspect local B files; use a clean authorized reference supplied by the owner if available. If essential reference is absent, prepare the independent B pipeline and ask only for that recording.
- Start with the proven Chatterbox multilingual V3 method, Polish output, seed 719, CFG/exaggeration .35, fixed test sentence, unique B candidate name. Select a suitable calm source window. Use raw vs separated vs consensus references only as justified by source quality. No blind pitch shifting, no unnecessary engine reinstall, no repeated failed experiments.
- Evaluate actual synthesized audio, Polish articulation, timbre, naturalness and residual speech-correlated noise. Owner listening is the quality gate. Technical checks/Whisper are supplementary. Play auditions in one continuous PCM stream with a longer prelude so headphone volume ramp does not hide the first sample.
- Preserve existing Clementine V14, all banks and manifests. Do not switch default voice, change A–F mappings, remove alphabet quarantine, or activate B notifications without explicit approval.
- Keep audio and weights local; commit code and reports, verify the commit and real process results. Use the existing GitHub + ReMCP workflow. Do not stop Unreal or other agents, change global volume, or play progress announcements. Speech only when immediate owner action is required, except requested auditions.

## First milestone
One or a small number of comparable actual B audition WAVs, reproducible manifest with source interval/settings/hashes, real inference evidence and technical checks, followed by owner listening comparison. If blocked by source availability or hardware, report exact limitation and what was completed. Do not claim exact likeness or production readiness prematurely.
