import io
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch, Mock
import clementine_agent_ids as ids

class AgentIdTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p=patch("clementine_agent_ids.BANK",Path(d.name))
        p.start()
        self.addCleanup(p.stop)

    def test_inventory(self):
        self.assertEqual(len(ids.DIGITS),10)
        self.assertEqual(len(ids.LETTERS),35)
        self.assertEqual(len(ids.MESSAGES),3)
        self.assertEqual(len(set(ids.file_for("letters",k) for k in ids.LETTERS)),35)

    def test_identifier_groups(self):
        self.assertEqual(ids.parse_id("gp-010-f2"),["GP","010","F2"])
        self.assertEqual(ids.parse_id("GP 010 F2"),["GP","010","F2"])
        self.assertEqual(ids.parse_id("Ą1"),["Ą1"])
        for bad in ("","../GP","GP/010","A"*33):
            with self.assertRaises(ValueError): ids.parse_id(bad)

    def test_segments(self):
        with patch("clementine_agent_ids.checked",side_effect=lambda d,g,k:(g,k)):
            segments=ids.identifier_segments({},"GP 010 F2")
            self.assertEqual(segments,[(("letters","G"),220),(("letters","P"),85),(("digits","0"),220),(("digits","1"),85),(("digits","0"),85),(("letters","F"),220),(("digits","2"),85)])

    def test_pcm(self):
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/f"{i}.wav" for i in range(3)]
            for i,p in enumerate(paths):
                with wave.open(str(p),"wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(24000)
                    w.writeframes(bytes([i+1,0])*100)
            result=ids.combine([(paths[0],0),(paths[1],85),(paths[2],220)])
            with wave.open(io.BytesIO(result),"rb") as w:
                self.assertEqual(w.readframes(w.getnframes()),b"\x01\x00"*100+b"\x00\x00"*2040+b"\x02\x00"*100+b"\x00\x00"*5280+b"\x03\x00"*100)

    def test_play(self):
        sound=Mock()
        with patch("clementine_agent_ids.active",return_value={}), patch("clementine_agent_ids.v2.active",return_value={}), patch("clementine_agent_ids.random.choice",return_value="hej"), patch("clementine_agent_ids.v2.checked",return_value="greeting"), patch("clementine_agent_ids.checked",return_value="message"), patch("clementine_agent_ids.identifier_segments",return_value=[("id",220)]) as ident, patch("clementine_agent_ids.combine",return_value=b"wave") as combine, patch.dict("sys.modules",{"winsound":sound}):
            self.assertTrue(ids.play_notification("focus_unreal","GP-010-F2"))
            ident.assert_called_once_with({},"GP-010-F2")
            combine.assert_called_once_with([("greeting",0),("id",220),("message",220)])
            sound.PlaySound.assert_called_once_with(b"wave",sound.SND_MEMORY)

    def test_partial_messages(self):
        sound=Mock()
        with patch("clementine_agent_ids.active",return_value=None), patch("clementine_agent_ids.v2.active",return_value={}), patch("clementine_agent_ids.messages_active",return_value={}), patch("clementine_agent_ids.random.choice",return_value="hej"), patch("clementine_agent_ids.v2.checked",return_value="greeting"), patch("clementine_agent_ids.checked",return_value="message"), patch("clementine_agent_ids.combine",return_value=b"wave") as combine, patch.dict("sys.modules",{"winsound":sound}):
            self.assertTrue(ids.play_notification("focus_unreal"))
            combine.assert_called_once_with([("greeting",0),("message",160)])
            self.assertFalse(ids.play_notification("focus_unreal","GP-010-F2"))
            self.assertFalse(ids.play_notification("review"))
            sound.PlaySound.assert_called_once_with(b"wave",sound.SND_MEMORY)

    def test_quarantined_alphabet(self):
        (ids.BANK/"alphabet-rejected.json").touch()
        with patch("clementine_agent_ids.active") as active:
            self.assertFalse(ids.play_notification("focus_unreal","GP-010-F2"))
            active.assert_not_called()

    def test_pronunciation_override(self):
        with patch("clementine_agent_ids.cv.verify"), patch("clementine_agent_ids.pronunciation.override",return_value=Path("corrected.wav")):
            self.assertEqual(ids.checked({"letters":{"Ó":{"sha256":"old"}}},"letters","Ó"),Path("corrected.wav"))

if __name__=="__main__":
    unittest.main()
