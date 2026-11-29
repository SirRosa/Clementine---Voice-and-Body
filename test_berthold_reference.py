"""Regression checks for the Law-specific low-register reference diagnostics."""
import unittest
import numpy as np
from prepare_berthold_consensus import metrics
from prepare_consensus_reference import RATE, consensus

class TestBertholdReference(unittest.TestCase):
    def test_low_register(self):
        for hz in (78,110,145):
            t=np.arange(16000*2)/16000
            x=.6*np.sin(2*np.pi*hz*t)+.2*np.sin(4*np.pi*hz*t)
            m=metrics(x)
            self.assertIsNotNone(m)
            self.assertAlmostEqual(m["median_f0_hz"],hz,delta=4)
    def test_consensus_alignment(self):
        rng=np.random.default_rng(719)
        a=rng.normal(size=RATE*2)*.1
        b=np.pad(a,(21,0))[:len(a)]*.8
        y,info=consensus(a,b)
        self.assertEqual(info["lag_samples"],-21)
        self.assertGreater(info["correlation"],.99)
        self.assertEqual(len(y),len(a))
    def test_silence_rejected(self):
        self.assertIsNone(metrics(np.zeros(16000*2)))

if __name__=="__main__": unittest.main()
