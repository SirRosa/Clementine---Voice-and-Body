import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import notify

class NotificationTests(unittest.TestCase):
    def test_four_kinds(self):
        self.assertEqual(set(notify.MESSAGES), {"success", "decision", "error", "update"})
        self.assertEqual(notify.CACHE_EVENTS["decision"], "input")

    def test_cached_agent_notification(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "success.wav"
            p.touch()
            with patch("agent_voice.event_path", return_value=p), patch("voice_lab.play") as play, patch("notify.speak") as speak:
                self.assertEqual(notify.notify("success", "A"), "cache")
                play.assert_called_once_with(p)
                speak.assert_not_called()

    def test_missing_cache_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "input.wav"
            with patch("agent_voice.event_path", return_value=p), patch("notify.speak") as speak:
                self.assertEqual(notify.notify("decision", "B"), "system-tts")
                speak.assert_called_once_with("Tu Berthold. " + notify.MESSAGES["decision"])

    def test_custom_update_does_not_load_model(self):
        with patch("notify.speak") as speak, patch("voice_lab.load") as load:
            notify.notify("update", "C", message="Test postępu.")
            speak.assert_called_once_with("Tu Clementine. Test postępu.")
            load.assert_not_called()

if __name__ == "__main__":
    unittest.main()
