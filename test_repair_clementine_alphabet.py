import unittest
import repair_clementine_alphabet as repair

def chunks(words):
    return [{"text":word,"timestamp":(i*.4,(i+1)*.4)} for i,word in enumerate(words)]

class AlignmentTests(unittest.TestCase):
    def test_exact_context(self):
        result=repair.match_chunks(chunks(["Litera","A.","Litera","be.","Koniec."]),["A","B"])
        self.assertEqual([x[0] for x in result],["A","B"])

    def test_wrong_letter(self):
        self.assertIsNone(repair.match_chunks(chunks(["Litera","C.","Koniec."]),["B"]))

    def test_extra_words(self):
        self.assertIsNone(repair.match_chunks(chunks(["Litera","A","A.","Koniec."]),["A"]))

    def test_missing_anchor(self):
        self.assertIsNone(repair.match_chunks(chunks(["A.","Koniec."]),["A"]))

    def test_o_acute(self):
        self.assertEqual(repair.NAMES["Ó"],repair.NAMES["U"])
        self.assertNotIn("Ó",repair.KEYS)
        self.assertEqual(len(repair.NAMES),35)

if __name__=="__main__":
    unittest.main()
