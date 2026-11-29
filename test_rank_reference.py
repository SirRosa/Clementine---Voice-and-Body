import unittest
try:
    import numpy as np
    from rank_reference import RATE, metrics, denoise
except ImportError:
    np = None

@unittest.skipIf(np is None, "Audio analysis dependencies not installed")
class ReferenceRankingTests(unittest.TestCase):
    def tone(self, hz):
        t = np.arange(RATE*3)/RATE
        return (.3*np.sin(2*np.pi*hz*t)).astype(np.float32)

    def test_lower_pitch_preferred(self):
        low, high = metrics(self.tone(240)), metrics(self.tone(340))
        self.assertAlmostEqual(low["median_f0_hz"], 240, delta=8)
        self.assertAlmostEqual(high["median_f0_hz"], 340, delta=12)
        self.assertGreater(low["score"], high["score"])

    def test_mild_filter_preserves_duration_and_pitch(self):
        x = self.tone(240)
        y = denoise(x)
        self.assertEqual(len(y),len(x))
        self.assertTrue(np.isfinite(y).all())
        self.assertAlmostEqual(metrics(y)["median_f0_hz"],metrics(x)["median_f0_hz"],delta=5)

if __name__=="__main__":
    unittest.main()
