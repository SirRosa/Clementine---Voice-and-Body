import unittest
import numpy as np
from polish_artifact_filter import filter_audio

class ArtifactFilterTests(unittest.TestCase):
    def setUp(self):
        self.sr=24000
        self.t=np.arange(self.sr,dtype=np.float64)/self.sr

    def test_zero_db_identity(self):
        x=.2*np.sin(2*np.pi*240*self.t)+.03*np.sin(2*np.pi*1100*self.t)
        y,info=filter_audio(x,self.sr,0)
        np.testing.assert_allclose(x,y,atol=1e-10)
        self.assertEqual(len(y),len(x))

    def test_unvoiced_noise(self):
        x=np.random.default_rng(42).normal(0,.05,self.sr)
        y,info=filter_audio(x,self.sr,3)
        self.assertEqual(info["periodic_frames"],0)
        np.testing.assert_allclose(x,y,atol=1e-10)

    def test_gain_bound(self):
        x=.3*np.sin(2*np.pi*240*self.t)+.03*np.sin(2*np.pi*1320*self.t)
        y,info=filter_audio(x,self.sr,3)
        self.assertGreater(info["periodic_frames"],0)
        self.assertGreaterEqual(info["min_gain_db"],-3.00001)
        self.assertLess(info["min_gain_db"],0)
        self.assertTrue(np.isfinite(y).all())

if __name__=="__main__":
    unittest.main()
