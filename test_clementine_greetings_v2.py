import unittest
from unittest.mock import patch, Mock
import numpy as np
import clementine_greetings_v2 as v2

class V2Tests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(v2.GREETINGS),7)
        self.assertEqual(len(v2.MESSAGES),7)
        self.assertEqual(set(v2.EXPRESSIONS),{"thanks","please","end"})
        self.assertEqual(v2.PROMPTS["hai"],"Haj!")
        self.assertEqual(v2.GREETINGS["hai"],"Hai!")

    def test_trim_preserves_speech(self):
        sr=24000
        voice=np.sin(np.arange(sr//3)*.1).astype(np.float32)*.5
        raw=np.r_[np.zeros(sr//2),voice,np.zeros(sr//2)].astype(np.float32)
        y=v2.trim_edges(raw,sr)
        self.assertLess(len(y),len(raw))
        self.assertGreaterEqual(len(y),len(voice))
        start=int(np.flatnonzero(np.abs(y)>.01)[0])
        base=int(np.flatnonzero(np.abs(voice)>.01)[0])
        np.testing.assert_array_equal(y[start-base:start-base+len(voice)],voice)

    def test_release_greeting(self):
        data={"greetings":{"helol":{"sha256":"a"}},"messages":{"release":{"sha256":"b"}}}
        sound=Mock()
        with patch("clementine_greetings_v2.active",return_value=data), patch("clementine_greetings_v2.random.choice",return_value="helol") as choice, patch("clementine_greetings_v2.cv.verify"), patch("clementine_greetings_v2.v1.combine",return_value=b"wave") as combine, patch.dict("sys.modules",{"winsound":sound}):
            self.assertTrue(v2.play_notification("release"))
            choice.assert_called_once_with(tuple(v2.GREETINGS))
            combine.assert_called_once_with(v2.file_for("greetings","helol"),v2.file_for("messages","release"))
            sound.PlaySound.assert_called_once_with(b"wave",sound.SND_MEMORY)

    def test_expression_without_greeting(self):
        data={"expressions":{"thanks":{"sha256":"x"}}}
        with patch("clementine_greetings_v2.active",return_value=data), patch("clementine_greetings_v2.cv.verify"), patch("clementine_greetings_v2.voice_lab.play") as play, patch("clementine_greetings_v2.random.choice") as choice:
            v2.play_expression("thanks")
            play.assert_called_once_with(v2.file_for("expressions","thanks"))
            choice.assert_not_called()

if __name__=="__main__":
    unittest.main()
