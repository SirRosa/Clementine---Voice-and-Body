"""Spoken local notifications without loading any AI model."""
import argparse
import base64
import subprocess
from pathlib import Path
import agent_voice
import voice_lab

MESSAGES = {
    "success": "Praca zakończona pomyślnie.",
    "decision": "Potrzebuję Twojej decyzji. Wróć do komputera.",
    "error": "Wystąpił błąd blokujący dalszą pracę.",
    "update": "Aktualizacja postępu. Nie potrzebuję Twojej interwencji.",
}
CACHE_EVENTS = {"success": "success", "decision": "input", "error": "error"}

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

def notify(kind, agent=None, engine="vox", message=None):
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
    parser.add_argument("--engine", choices=("vox", "omni"), default="vox")
    parser.add_argument("--message", help="Custom spoken text; uses system TTS until dynamic generation is explicitly enabled")
    args = parser.parse_args()
    notify(args.kind, args.agent, args.engine, args.message)

if __name__ == "__main__":
    main()
