import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
import voice_lab

class VoiceLabTests(unittest.TestCase):
    def make_wav(self, path, seconds=1, channels=1):
        with wave.open(str(path), "wb") as w:
            w.setnchannels(channels)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(b"\x00\x01" * int(24000 * seconds * channels))

    def test_valid_pcm(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test.wav"
            self.make_wav(p)
            self.assertEqual(voice_lab.inspect_wav(p), {"seconds": 1.0, "rate": 24000})

    def test_invalid_stereo(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test.wav"
            self.make_wav(p, channels=2)
            with self.assertRaises(AssertionError):
                voice_lab.inspect_wav(p)

    def test_too_short(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test.wav"
            self.make_wav(p, seconds=0.1)
            with self.assertRaises(AssertionError):
                voice_lab.inspect_wav(p)

    def test_event_routes_to_cached_file(self):
        for event in voice_lab.EVENTS:
            with patch("sys.argv", ["voice_lab.py", "play", event]), patch("voice_lab.play") as play:
                voice_lab.main()
                play.assert_called_once_with(voice_lab.LOCAL / "events" / (event + ".wav"))

    def test_five_original_profiles(self):
        self.assertEqual(len(voice_lab.PROFILES), 5)
        self.assertEqual(len({v[2] for v in voice_lab.PROFILES.values()}), 5)

if __name__ == "__main__":
    unittest.main()
