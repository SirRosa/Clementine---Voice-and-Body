import unittest
import repair_alphabet_full as full
import repair_alphabet_pilot as pilot

class FullAlphabetTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(full.NAMES),35)
        self.assertEqual(len(full.KEYS),34)
        self.assertEqual(full.NAMES["Ó"],"u")
        self.assertNotIn("Ó",full.KEYS)
        self.assertEqual(len({full.file(k,"candidates") for k in full.NAMES}),35)

    def test_varied_contexts(self):
        for key in full.KEYS:
            phrases=[full.parts(key,i) for i in range(3)]
            self.assertEqual(len(set(phrases)),3)
            self.assertTrue(all(p[1]==full.NAMES[key] for p in phrases))

    def test_match(self):
        prefix,name,suffix=full.parts("B",0)
        words=prefix.split()+[name]+suffix.split()
        chunks=[{"text":w,"timestamp":(i*.4,(i+1)*.4)} for i,w in enumerate(words)]
        self.assertIsNotNone(full.match("B",0,chunks))
        self.assertIn("G",pilot.PHRASES)
        chunks[len(prefix.split())]["text"]="wrong"
        self.assertIsNone(full.match("B",0,chunks))

if __name__=="__main__":unittest.main()
