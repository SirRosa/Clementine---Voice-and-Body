import unittest
from unittest.mock import patch
import agent_voice as a

class AgentVoiceTests(unittest.TestCase):
    def test_roster(self):
        self.assertEqual(list(a.AGENTS), list("ABCDEF"))
        self.assertEqual([p["name"] for p in a.AGENTS.values()], ["Aurora", "Berthold", "Clementine", "Dyrgil", "Esteban", "Felicia"])
        self.assertEqual([p["source_language"] for p in a.AGENTS.values()], ["ja", "ja", "pl", "ja", "en", "ja"])
        self.assertEqual(len({p["seed"] for p in a.AGENTS.values()}), 6)

    def test_event_paths_are_distinct(self):
        paths = {a.event_path(engine, agent, event) for engine in ("vox", "omni") for agent in a.AGENTS for event in a.EVENTS}
        self.assertEqual(len(paths), 48)

    def test_gender_and_identity(self):
        for agent, profile in a.AGENTS.items():
            success = a.event_text(agent, "success")
            self.assertIn(profile["name"], success)
            self.assertIn("Zakończyłam" if profile["gender"] == "female" else "Zakończyłem", success)

    def test_play_uses_cached_file(self):
        with patch("sys.argv", ["agent_voice.py", "play", "--agent", "E", "input"]), patch("voice_lab.play") as play, patch("voice_lab.load") as load:
            a.main()
            play.assert_called_once_with(a.event_path("vox", "E", "input"))
            load.assert_not_called()

    def test_audition_does_not_replace_legacy_files(self):
        self.assertNotEqual(a.audition_path("omni", "C").parent, a.voice_lab.LOCAL / "auditions" / "omni")

    def test_reference_needs_single_agent(self):
        with patch("sys.argv", ["agent_voice.py", "design", "--agent", "all", "--reference", "sample.wav"]), patch("voice_lab.load") as load:
            with self.assertRaises(SystemExit):
                a.main()
            load.assert_not_called()

    def test_omni_reference_needs_transcript(self):
        with patch("sys.argv", ["agent_voice.py", "design", "--engine", "omni", "--agent", "A", "--reference", "sample.wav"]), patch("voice_lab.load") as load:
            with self.assertRaises(SystemExit):
                a.main()
            load.assert_not_called()

    def test_candidate_path_isolated(self):
        path = a.audition_path("vox", "A", "ref-v1")
        self.assertNotEqual(path, a.audition_path("vox", "A"))
        self.assertEqual(path.parent.name, "candidates")
        self.assertNotEqual(path, a.audition_path("vox", "B", "ref-v1"))
        with self.assertRaises(ValueError):
            a.audition_path("vox", "A", "../escape")

    def test_candidate_listen_uses_separate_path(self):
        with patch("sys.argv", ["agent_voice.py", "listen", "--agent", "A", "--candidate", "ref-v1"]), patch("voice_lab.play") as play:
            a.main()
            play.assert_called_once_with(a.audition_path("vox", "A", "ref-v1"))

if __name__ == "__main__":
    unittest.main()
