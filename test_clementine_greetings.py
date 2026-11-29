import io
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch, Mock
import clementine_greetings as cg

class GreetingTests(unittest.TestCase):
    def test_six_by_six(self):
        self.assertEqual(len(cg.GREETINGS),6)
        self.assertEqual(len(cg.MESSAGES),6)
        self.assertTrue(all("Clementine" not in t for t in cg.MESSAGES.values()))

    def test_join(self):
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/x for x in ("a.wav","b.wav")]
            samples=[b"\x01\x00"*6000,b"\x02\x00"*9000]
            for p,s in zip(paths,samples):
                with wave.open(str(p),"wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(24000)
                    w.writeframes(s)
            with wave.open(io.BytesIO(cg.combine(*paths)),"rb") as w:
                self.assertEqual(w.readframes(w.getnframes()),samples[0]+b"\x00\x00"*(24000*cg.GAP_MS//1000)+samples[1])

    def test_random_before_message(self):
        data={"greetings":{"hejka":{"sha256":"a"}},"messages":{"controls":{"sha256":"b"}}}
        sound=Mock()
        with patch("clementine_greetings.active",return_value=data), patch("clementine_greetings.random.choice",return_value="hejka") as choice, patch("clementine_greetings.cv.verify") as verify, patch("clementine_greetings.combine",return_value=b"wave") as combine, patch.dict("sys.modules",{"winsound":sound}):
            self.assertTrue(cg.play_notification("controls"))
            choice.assert_called_once_with(tuple(cg.GREETINGS))
            combine.assert_called_once_with(cg.file_for("greetings","hejka"),cg.file_for("messages","controls"))
            self.assertEqual(verify.call_count,2)
            sound.PlaySound.assert_called_once_with(b"wave",sound.SND_MEMORY)

if __name__=="__main__":
    unittest.main()
