import unittest
from infer import examples
class InferenceTests(unittest.TestCase):
    def setUp(self):self.rows={c["id"]:c for c in examples()}
    def test_count(self):self.assertEqual(len(self.rows),7)
    def test_bayes(self):self.assertEqual(self.rows["I04"]["result"]["posterior_A"],"3/4")
    def test_sampling(self):self.assertEqual(self.rows["I05"]["result"],{"with_replacement":"9/10","without_replacement":"1"})
    def test_interval(self):self.assertEqual(self.rows["I06"]["result"],["27/10","33/10"])
    def test_counterexample(self):self.assertEqual(self.rows["I02"]["result"][-1]%2,1)
    def test_abduction(self):self.assertEqual(set(self.rows["I03"]["result"].values()),{"compatible"})
    def test_replay(self):self.assertEqual(examples(),examples())
