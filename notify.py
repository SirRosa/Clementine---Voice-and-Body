"""Spoken local notifications without loading any AI model."""
import argparse
import base64
import subprocess
import agent_voice
import voice_lab
import clementine_voice
import clementine_greetings
import clementine_greetings_v2 as v2
import clementine_agent_ids as ids
import clementine_game_signals as game

MESSAGES = {
    "success": "Praca zakończona pomyślnie.",
    "decision": "Potrzebuję Twojej decyzji. Wróć do komputera.",
    "error": "Wystąpił błąd blokujący dalszą pracę.",
    "update": "Aktualizacja postępu. Nie potrzebuję Twojej interwencji.",
}
CACHE_EVENTS = {"success": "success", "decision": "input", "error": "error", "update": "update"}

def speak(message):
    # No interpolation of user text into PowerShell syntax. No system volume changes.
    payload = base64.b64encode(message.encode("utf-8")).decode("ascii")
    command = (
        "$ErrorActionPreference='Stop'; "
        "Add-Type -AssemblyName System.Speech; "
        "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "try { $s.SelectVoice('Microsoft Paulina Desktop'); $s.Volume=70; "
        "$s.Speak([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('"
        + payload + "'))) } finally { $s.Dispose() }; Write-Output 'NOTIFY_OK'"
    )
    encoded = base64.b64encode(command.encode("utf-16-le")).decode("ascii")
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded], check=True)

def notify(kind, agent=None, engine=None, message=None, action=None, agent_id=None):
    if kind == "update":
        return "silent"
    if agent_id is not None:
        ids.parse_id(agent_id)
        if message is not None or engine is not None:
            raise ValueError("Agent ID requires a cached Clementine action")
    # An explicit action selects a known phrase. Unknown custom text retains its
    # exact spoken content via the legacy fallback, rather than silently dropping it.
    if action is not None or (engine is None and message is None):
        selected = action or clementine_greetings.KIND_ACTION[kind]
        if selected in game.MESSAGES:
            if game.play_notification(selected, agent_id):
                print("NOTIFY_OK", flush=True)
                return "clementine"
            phrase = game.MESSAGES[selected]
            if agent_id is not None:
                words = " ".join(("u" if c=="Ó" else ids.DIGITS.get(c,ids.LETTERS.get(c))) for group in ids.parse_id(agent_id) for c in group)
                phrase = words + ". " + phrase
            speak(phrase)
            return "system-tts"
        if ids.play_notification(selected, agent_id):
            print("NOTIFY_OK", flush=True)
            return "clementine"
        if agent_id is not None:
            # Never silently discard an identifier when the extension is inactive.
            words = " ".join(("u" if c=="Ó" else ids.DIGITS.get(c,ids.LETTERS.get(c))) for group in ids.parse_id(agent_id) for c in group)
            speak(words + ". " + (ids.MESSAGES[selected] if selected in ids.MESSAGES else v2.MESSAGES[selected]))
            return "system-tts"
        if selected in v2.MESSAGES and v2.play_notification(selected):
            print("NOTIFY_OK", flush=True)
            return "clementine"
        if selected in clementine_greetings.MESSAGES and clementine_greetings.play_notification(selected):
            print("NOTIFY_OK", flush=True)
            return "clementine"
        # Preserve the old bank's default mapping when natural-v1 is inactive.
        selected = action or clementine_voice.KIND_ACTION[kind]
        path = clementine_voice.cached(selected) if selected in clementine_voice.PHRASES else None
        if path is not None:
            voice_lab.play(path)
            print("NOTIFY_OK", flush=True)
            return "clementine"
        if action is not None:
            speak(ids.MESSAGES[selected] if selected in ids.MESSAGES else v2.MESSAGES[selected])
            return "system-tts"
    engine = engine or "vox"
    if agent and message is None and kind in CACHE_EVENTS:
        path = agent_voice.event_path(engine, agent, CACHE_EVENTS[kind])
        if path.is_file():
            voice_lab.play(path)
            print("NOTIFY_OK", flush=True)
            return "cache"
    text = MESSAGES[kind] if message is None else message
    if agent:
        text = f"Tu {agent_voice.AGENTS[agent]['name']}. {text}"
    speak(text)
    return "system-tts"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=MESSAGES)
    parser.add_argument("--agent", choices=agent_voice.AGENTS)
    parser.add_argument("--engine", choices=("vox", "omni"), default=None)
    parser.add_argument("--message", help="Exact custom spoken text; legacy system TTS when no cached action is selected")
    parser.add_argument("--action", choices=tuple(v2.MESSAGES)+tuple(ids.MESSAGES)+tuple(game.MESSAGES), help="Cached Clementine action phrase")
    parser.add_argument("--agent-id", help="Spoken project/worker identifier, e.g. GP-010-F2")
    args = parser.parse_args()
    if args.action and args.message is not None:
        parser.error("Choose either --action or --message; custom text must not be discarded")
    notify(args.kind, args.agent, args.engine, args.message, args.action, args.agent_id)

if __name__ == "__main__":
    main()
