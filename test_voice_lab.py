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

    def test_six_original_profiles(self):
        self.assertEqual(len(voice_lab.PROFILES), 6)
        self.assertEqual(len({v[2] for v in voice_lab.PROFILES.values()}), 6)

    def test_cpu_dtype_override_is_opt_in(self):
        import os
        import types
        fake_torch = types.SimpleNamespace(set_num_threads=lambda n: None, get_num_threads=lambda: 4)
        fake_model = types.SimpleNamespace(tts_model=types.SimpleNamespace(sample_rate=48000))
        fake_vox = types.SimpleNamespace(VoxCPM=types.SimpleNamespace(from_pretrained=lambda *a, **k: fake_model))
        with patch.dict("sys.modules", {"torch": fake_torch, "voxcpm": fake_vox}), patch.dict(os.environ, {"CLEMENTINE_VOX_CPU_DTYPE": "default"}):
            self.assertEqual(voice_lab.load("vox", "cpu"), (fake_model, 48000))
        with patch.dict("sys.modules", {"torch": fake_torch, "voxcpm": fake_vox}), patch.dict(os.environ, {"CLEMENTINE_VOX_CPU_DTYPE": "invalid"}):
            with self.assertRaises(ValueError):
                voice_lab.load("vox", "cpu")

if __name__ == "__main__":
    unittest.main()
