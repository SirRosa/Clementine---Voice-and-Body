import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import notify

class NotificationTests(unittest.TestCase):
    def setUp(self):
        p = patch("clementine_greetings.active", return_value=None)
        p.start()
        self.addCleanup(p.stop)
        q = patch("notify.v2.active", return_value=None)
        q.start()
        self.addCleanup(q.stop)
        z = patch("notify.ids.active", return_value=None)
        z.start()
        self.addCleanup(z.stop)
        m = patch("notify.ids.messages_active", return_value=None)
        m.start()
        self.addCleanup(m.stop)

    def test_four_kinds(self):
        self.assertEqual(set(notify.MESSAGES), {"success", "decision", "error", "update"})
        self.assertEqual(notify.CACHE_EVENTS["decision"], "input")

    def test_cached_agent_notification(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "success.wav"
            p.touch()
            with patch("clementine_voice.cached", return_value=None), patch("agent_voice.event_path", return_value=p), patch("voice_lab.play") as play, patch("notify.speak") as speak:
                self.assertEqual(notify.notify("success", "A"), "cache")
                play.assert_called_once_with(p)
                speak.assert_not_called()

    def test_missing_cache_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "input.wav"
            with patch("clementine_voice.cached", return_value=None), patch("agent_voice.event_path", return_value=p), patch("notify.speak") as speak:
                self.assertEqual(notify.notify("decision", "B"), "system-tts")
                speak.assert_called_once_with("Tu Berthold. " + notify.MESSAGES["decision"])

    def test_custom_update_does_not_load_model(self):
        with patch("notify.speak") as speak, patch("voice_lab.load") as load:
            notify.notify("update", "C", message="Test postępu.")
            speak.assert_not_called()
            load.assert_not_called()

    def test_default_clementine(self):
        p = Path("decision.wav")
        with patch("clementine_voice.cached", return_value=p) as cached, patch("voice_lab.play") as play, patch("notify.speak") as speak:
            self.assertEqual(notify.notify("decision", "A"), "clementine")
            cached.assert_called_once_with("decision")
            play.assert_called_once_with(p)
            speak.assert_not_called()

    def test_explicit_clementine_action(self):
        p = Path("controls.wav")
        with patch("clementine_voice.cached", return_value=p) as cached, patch("voice_lab.play") as play:
            self.assertEqual(notify.notify("decision", action="controls"), "clementine")
            cached.assert_called_once_with("controls")
            play.assert_called_once_with(p)

    def test_custom_message_exact_fallback(self):
        with patch("notify.speak") as speak, patch("clementine_voice.cached") as cached:
            self.assertEqual(notify.notify("decision", message="Sprawdź konkretne okno."), "system-tts")
            speak.assert_called_once_with("Sprawdź konkretne okno.")
            cached.assert_not_called()

    def test_natural_default_success(self):
        with patch("clementine_greetings.play_notification", return_value=True) as play, patch("clementine_voice.cached") as legacy, patch("notify.speak") as speak:
            self.assertEqual(notify.notify("success"), "clementine")
            play.assert_called_once_with("review")
            legacy.assert_not_called()
            speak.assert_not_called()

    def test_natural_explicit_action(self):
        with patch("clementine_greetings.play_notification", return_value=True) as play:
            self.assertEqual(notify.notify("decision", action="transfer"), "clementine")
            play.assert_called_once_with("transfer")

    def test_release_v2(self):
        with patch("notify.v2.play_notification", return_value=True) as play:
            self.assertEqual(notify.notify("decision", action="release"), "clementine")
            play.assert_called_once_with("release")

    def test_release_fallback(self):
        with patch("notify.speak") as speak:
            self.assertEqual(notify.notify("decision", action="release"), "system-tts")
            speak.assert_called_once_with(notify.v2.MESSAGES["release"])

    def test_agent_identifier_route(self):
        with patch("notify.ids.play_notification", return_value=True) as play:
            self.assertEqual(notify.notify("decision", action="focus_unreal", agent_id="GP-010-F2"), "clementine")
            play.assert_called_once_with("focus_unreal", "GP-010-F2")

    def test_identifier_fallback_retains_zeros(self):
        with patch("notify.speak") as speak:
            self.assertEqual(notify.notify("decision", action="focus_unreal", agent_id="GP-010-F2"), "system-tts")
            speak.assert_called_once_with("gie pe zero jeden zero ef dwa. " + notify.ids.MESSAGES["focus_unreal"])

    def test_update_still_silent(self):
        with patch("notify.ids.play_notification") as play:
            self.assertEqual(notify.notify("update", action="tests_wait", agent_id="GP-010-F2"), "silent")
            play.assert_not_called()

if __name__ == "__main__":
    unittest.main()
