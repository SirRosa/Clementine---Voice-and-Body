import unittest
from unittest.mock import patch, Mock
import tempfile
from pathlib import Path
import clementine_game_signals as game
import notify

class GameSignalTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(game.MESSAGES),6)
        self.assertEqual(len(set(game.MESSAGES.values())),6)
    def test_cached(self):
        with patch("notify.game.play_notification",return_value=True) as play, patch("notify.speak") as speak:
            self.assertEqual(notify.notify("decision",action="focus_client"),"clementine")
            play.assert_called_once_with("focus_client",None)
            speak.assert_not_called()
    def test_fallback_id(self):
        with patch("notify.game.play_notification",return_value=False), patch("notify.speak") as speak:
            self.assertEqual(notify.notify("decision",action="report_conductor",agent_id="GP-010-F2"),"system-tts")
            speak.assert_called_once_with("gie pe zero jeden zero ef dwa. Raport dla dyrygenta jest gotowy.")
    def test_update_silent(self):
        with patch("notify.game.play_notification") as play, patch("notify.speak") as speak:
            self.assertEqual(notify.notify("update",action="focus_client"),"silent")
            play.assert_not_called()
            speak.assert_not_called()
    def test_cached_playback(self):
        sound=Mock()
        with patch("clementine_game_signals.active",return_value={"messages":{"focus_game_left":{}}}),patch("clementine_game_signals.v2.active",return_value={}),patch("clementine_game_signals.v2.checked",return_value="greeting"),patch("clementine_game_signals.ids.combine",return_value=b"wave") as combine,patch.dict("sys.modules",{"winsound":sound}):
            self.assertTrue(game.play_notification("focus_game_left"))
            combine.assert_called_once_with([("greeting",0),(game.path("focus_game_left"),160)])
            sound.PlaySound.assert_called_once_with(b"wave",sound.SND_MEMORY)
    def test_pending_signal(self):
        with patch("clementine_game_signals.active",return_value={"messages":{"focus_game_left":{}}}),patch("clementine_game_signals.v2.active",return_value={}):
            self.assertFalse(game.play_notification("report_conductor"))

    def test_quarantine(self):
        with tempfile.TemporaryDirectory() as d,patch("clementine_game_signals.ids.BANK",Path(d)),patch("clementine_game_signals.active") as active:
            (Path(d)/"alphabet-rejected.json").touch()
            self.assertFalse(game.play_notification("focus_host","GP-010-F2"))
            active.assert_not_called()

if __name__=="__main__":unittest.main()
