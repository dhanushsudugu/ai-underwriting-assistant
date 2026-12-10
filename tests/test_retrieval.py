import unittest
from app import retrieve, ask, Question

class RetrievalTests(unittest.TestCase):
    def test_flood(self):
        self.assertEqual(retrieve("Is flood damage covered?")[0]["id"], "P01")
    def test_unknown(self):
        self.assertEqual(retrieve("quantum astronomy"), [])
    def test_abstention(self):
        self.assertEqual(ask(Question(question="quantum astronomy"))["sources"], [])

if __name__ == "__main__":
    unittest.main()
