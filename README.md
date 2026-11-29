# Clementine — Voice and Body

Local Windows voice assistant foundation. Stage 1: original Polish synthetic voice, inspired by gentle animated-character vocal traits rather than reproducing an actor's identity.

## Architecture
- Voice design: OmniVoice (lightweight first test), VoxCPM2 (richer alternative, CPU on 6 GB VRAM hardware).
- Generate audition WAVs once; select a synthetic reference for a consistent voice.
- Event playback uses local PCM WAV files, no model load during Unreal work.
- No network service, startup task, global Python installation or audio-level changes.

## Local setup
Windows, Python 3.11, isolated environments under D:\Clementine-Voice. Model weights and generated audio stay local.
```powershell
Set-Location D:\Clementine-Voice
# Clone into project if not already present.
git clone https://github.com/SirRosa/Clementine---Voice-and-Body.git project
py -3.11 -m venv .venv-omni
$env:PIP_CACHE_DIR = 'D:\Clementine-Voice\cache\pip'
$env:HF_HOME = 'D:\Clementine-Voice\cache\hf'
.\.venv-omni\Scripts\python.exe -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv-omni\Scripts\python.exe -m pip install omnivoice soundfile
.\.venv-omni\Scripts\python.exe project\voice_lab.py audition --engine omni --device cpu
```
VoxCPM2: create a separate environment and install CPU PyTorch plus voxcpm and soundfile. Run `voice_lab.py audition --engine vox --device cpu`.

Select a voice by listening to samples. From the project directory, `py -3.11 voice_lab.py listen --engine omni --profile 01` plays an audition; run `voice_lab.py render --engine omni --device cpu --profile 01` in the matching AI environment to render all three legacy prompts. Use `py -3.11 voice_lab.py play success`, `play input`, or `play error` for cached playback. Never play error as a real event unless a blocker actually exists.

## Acceptance
- Audible, intelligible Polish audition samples, evaluated by the owner.
- Consistent voice across all three notifications.
- Cached playback works without loading PyTorch or the model.
- No GPU contention with Unreal Editor in the normal notification path.

Upstream: https://github.com/k2-fsa/OmniVoice and https://github.com/OpenBMB/VoxCPM. Model-specific licenses apply. No external actor recordings or weights committed.

## Worker agents (stage 3)
A Aurora (Hinata Hyuga, Japanese); B Berthold (Trafalgar Law, Japanese); C Clementine (Gwen Tennyson, Polish); D Dyrgil (Itachi Uchiha, Japanese); E Esteban (Gustave, English); F Felicia (Power, Japanese). All output speech is Polish. The initial synthetic auditions are original vocal designs, not verified reproductions of the referenced actors. No source recordings were supplied. Accept each audition before rendering the four stable notifications. Conductors remain out of scope.

From `D:\Clementine-Voice\project`:
```powershell
$env:HF_HOME = 'D:\Clementine-Voice\cache\hf'
..\.venv-vox\Scripts\python.exe agent_voice.py design --agent all --engine vox --device cpu --missing-only
py -3.11 agent_voice.py listen --agent A --engine vox
..\.venv-vox\Scripts\python.exe agent_voice.py render --agent A --engine vox --device cpu
py -3.11 agent_voice.py play --agent A --engine vox success
py -3.11 agent_voice.py status --agent all --engine vox
```
Separate audition and event directories: `local/agents/<engine>/<agent>/`. Existing numbered auditions remain unchanged. The optional OmniVoice backend uses limited age/pitch tags, not freeform acting instructions.

For a recording the owner is authorized to use, add `--reference D:\path\reference.wav` to `design --agent A --engine vox`. A local PCM mono WAV is required; archive any existing audition first. OmniVoice reference mode also requires `--reference-text` with the exact source-language transcript. Do not commit or distribute source recordings. The synthetic design stage requires no external recordings.

## Mandatory action-only spoken notification protocol
Owner instruction, 2026-11-29. Supersedes all previous spoken progress rules.
- Default: complete silence. Never speak about ordinary progress, milestones, successful tests, recoverable errors, or updates that do not require the owner to return to the computer.
- Speak only when an actual owner action is required now: review or verify results, make a decision, perform a manual operation, transfer a report, or send a continuation instruction after a turn ends.
- State the exact action required, once. Never say that the owner does not need to return. No repeated reminders or status chatter.
- This applies to every worker and conductor; explicitly requested audio auditions are exempt.
- Use the local notification command only for an action-required event, e.g.:
```powershell
py -3.11 notify.py decision --action review
```
- The four event types remain available for compatibility, but routine updates must never be played. Do not trigger a success or error notification unless it requires an owner action.
- No changes to system volume.

VoxCPM2 CPU tuning on Ryzen 7 5800H: set `$env:CLEMENTINE_VOX_CPU_DTYPE='float32'` before inference. This opts into an in-process runtime override, leaving upstream packages and model files untouched. Verify RAM headroom before synthesis; cached notifications require no GPU or AI model.

## Default Clementine notification voice (V14)
Owner selected the consensus-reference Chatterbox Multilingual V3 voice, seed 719, CFG 0.35, exaggeration 0.35. This is the shared default notification voice named Clementine, independent of the legacy A–F audition names. No worker mapping is modified.

From the project directory (or use an absolute path to the script):
```powershell
py -3.11 notify.py decision --action decision
py -3.11 notify.py decision --action review
py -3.11 notify.py decision --action controls
py -3.11 notify.py success --action continue
py -3.11 notify.py decision --action transfer
py -3.11 notify.py error --action error
```
Only play these when the owner actually needs to act. A standard decision/success/error without --action uses the matching shared Clementine phrase when activated; routine update is silent. Explicit legacy --engine overrides remain available. Arbitrary --message still uses the previous system TTS to preserve exact instructions; use --action for one of the six cached phrases instead. Do not combine --action and --message. No dynamic inference during normal playback. Use `py -3.11 clementine_voice.py status` to validate the active bank, `listen --action review` for an explicitly requested audition, and `deactivate` to revert without deleting any WAVs. Model and references remain local. Render via the isolated .venv-chatterbox only when sufficient RAM is available, then activate after validating all six outputs.

Future similarity work (deferred): obtain cleaner authorized reference recordings with consistent calm delivery, measure pitch range/contour, rhythm and spectral envelope against V14, then perform controlled single-variable reference comparisons with Polish consonant and noise checks. Preserve V14 as the baseline rather than chaining voice conversions.

## Natural Clementine notifications (stage 17)
The owner selected cached playback, not live inference. The natural-v1 bank under local/notifications/clementine-v14 contains six independent greetings (Hej, Hejj, Hejka, Hejo, Hai!, Halo?) and six independent user-specified messages, with no spoken self-introduction. Each action randomly selects one greeting, joins it with the requested message using 160 ms of silence, and plays the combined PCM synchronously from memory. All 36 greeting/message combinations are possible without rendering 36 files. No runtime model, VRAM, API or network. Default success maps to review; default decision/error retain their meanings. Existing --action commands remain valid. Action-only notification protocol remains mandatory; update remains silent. Exact arbitrary --message still uses legacy system TTS, not dynamic Clementine synthesis; select a cached action instead where appropriate.

```powershell
py -3.11 clementine_greetings.py status
py -3.11 notify.py decision --action controls
# Explicit audition (fixed greeting for comparison):
py -3.11 clementine_greetings.py listen --action decision --greeting hejka
# Rollback to original V14 bank, without deleting audio:
py -3.11 clementine_greetings.py deactivate
```
The natural bank is activated only after all twelve WAVs validate. Original V14 audition, original bank and GPU benchmark are preserved. Rendering is a one-time offline operation, not a notification-time dependency.

## Natural-v2 extension (stage 18)
Adds Heloł! as a seventh random greeting; seven notification messages including `release` for handing mouse/keyboard control back after tests; three standalone expressions (Dzięki, Proszę!, To koniec). Existing six message WAVs are copied with verified hashes. Greeting synthesis uses alternate deterministic seeds, Polish phonetic Haj! for Hai!, and conservative quiet-edge trimming without changing speech speed. Owner listening is required before judging naturalness. V2 only takes precedence after all seventeen WAVs verify and its manifest is activated. Otherwise v1 remains active. Release is the explicit owner-requested exception to the action-only protocol, only when previously requested control is actually relinquished. Standalone expressions are not automatic status notifications.

```powershell
py -3.11 notify.py decision --action release
py -3.11 clementine_greetings_v2.py expressions --expression thanks
py -3.11 clementine_greetings_v2.py expressions --expression please
py -3.11 clementine_greetings_v2.py expressions --expression end
py -3.11 clementine_greetings_v2.py greetings
py -3.11 clementine_greetings_v2.py deactivate
```
The v2 commands require successful render and activation; before then release falls back to system TTS. Use the existing isolated CPU or CUDA environment for one-time rendering with memory checks. No runtime inference.

## Agent identification and test-control extension (stage 19)
Optional spoken identifier with `--agent-id "GP-010-F2"`. Playback order: random greeting, identifier spelled letter by letter and digit by digit (leading zeros preserved), requested message. 26 Latin letters A–Z plus nine Polish diacritics, ten digits, three new messages. Use Polish letter names. Group separators may be spaces, hyphens or underscores; ASCII/Polish letters only, max 32 symbols. No AI model at playback. Extension activation requires all 48 clips and the v2 bank.

```powershell
py -3.11 notify.py decision --action focus_unreal --agent-id GP-010-F2
py -3.11 notify.py decision --action tests_wait --agent-id GP-010-F2
py -3.11 notify.py decision --action controls_wait --agent-id GP-010-F2
py -3.11 clementine_agent_ids.py status
```
The waiting messages are for actual requested computer-control coordination only, not routine progress or unsolicited reminders. Explicit `update` remains silent. If extension inactive, an identifier is preserved in legacy TTS fallback rather than silently discarded. Existing greeting/message bank and standalone expressions remain unchanged. Rollback: `py -3.11 clementine_agent_ids.py deactivate`.

## Alphabet quality gate (stage 20)
Owner rejected the isolated letter recordings after listening: technical PCM validity is not pronunciation quality. An alphabet-rejected.json marker blocks cached spoken identifiers; ordinary cached notifications continue, and an explicitly requested identifier falls back to system TTS. Audition remains possible; do not remove the marker until a replacement alphabet passes listening review. The separate pronunciation-v1 override uses the same U waveform for Ó and joins a Polish sentence prefix to an English-language Unreal Engine phrase, keeping original assets. Rollback overrides with `py -3.11 clementine_pronunciation.py deactivate`. Automated ASR on isolated syllables is diagnostic only; it may itself hallucinate words/repetitions.

## Game-window and conductor signals (stage 24)
Six exact action phrases: `focus_game_right`, `focus_game_left`, `focus_client`, `focus_host`, `report_conductor`, `focus_game_hidden`. Call with `py -3.11 notify.py decision --action <action>` only when owner action is actually needed. The report signal is for an owner-required report transfer, not automatic completion chatter. Cached playback uses the existing greeting bank and no AI model. The six recordings are stored locally under game-signals-v1; the active manifest includes only audio passing the contextual ASR audit with matching SHA-256. Unapproved signals fall back to exact system TTS. The previous identifier quarantine is unchanged, so explicit --agent-id continues to use system TTS when quarantined. No system volume changes. Audition all six in one continuous stream using `py -3.11 clementine_game_signals.py listen`; the leading sentence helps headphones that ramp up audio from silence.

## Current checkpoint and new voice development (stage 25)
All six game-window/conductor signals accepted by owner and active. 64/64 technical tests passed. The report_conductor exception is tied to the exact approved recording hash. Alphabet remains incomplete (30/35, missing Q, Ą, Ć, Ę, Ź) and quarantined; no change to fallback. See [Stage-25](docs/Stage-25.md).
**New chats:** read [VOICE-WORKFLOW](docs/VOICE-WORKFLOW.md) before any voice experiments. It consolidates stages 01–24, reproducible environment, reference preparation, proven methods, failed approaches, quality gates and operational constraints. For the next Berthold / Trafalgar Law inspired voice, use [HANDOFF-BERTHOLD](docs/HANDOFF-BERTHOLD.md). Preserve Clementine production baseline.
