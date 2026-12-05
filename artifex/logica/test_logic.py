import unittest
from logic import check,kleene,variables,CASES

class LogicTests(unittest.TestCase):
    def test_examples(self):
        for i,fr,en,p,c,status in CASES:
            with self.subTest(case=i):
                self.assertEqual(check(p,c)["status"],status)
    def test_countermodel(self):
        r=check([["implies","P","Q"],"Q"],"P")
        self.assertEqual(r["countermodels"],[{"P":0,"Q":1}])
        self.assertFalse(r["usable_entailment"])
    def test_inconsistent(self):
        r=check(["P",["not","P"]],"Q")
        self.assertTrue(r["classical_entailment"])
        self.assertFalse(r["premises_satisfiable"])
        self.assertFalse(r["usable_entailment"])
    def test_tautology(self):
        self.assertTrue(check([],["or","P",["not","P"]])["usable_entailment"])
    def test_kleene_unknown(self):
        self.assertEqual(kleene(["not","P"],{"P":.5}),.5)
        self.assertEqual(kleene(["or","P",["not","P"]],{"P":.5}),.5)
    def test_kleene_dominance(self):
        self.assertEqual(kleene(["and","P","Q"],{"P":0,"Q":.5}),0)
        self.assertEqual(kleene(["or","P","Q"],{"P":1,"Q":.5}),1)
    def test_kleene_all_binary(self):
        for a in (0,.5,1):
            for b in (0,.5,1):
                x={"P":a,"Q":b}
                self.assertEqual(kleene(["implies","P","Q"],x),max(1-a,b))
                self.assertEqual(kleene(["iff","P","Q"],x),min(max(1-a,b),max(1-b,a)))
                self.assertEqual(kleene(["not",["and","P","Q"]],x),kleene(["or",["not","P"],["not","Q"]],x))
    def test_reject_invalid_formula(self):
        for f in ([],["eval","P"],["not","P","Q"],"lowercase",["and","P",1]):
            with self.assertRaises(ValueError):variables(f)
    def test_reject_invalid_assignment(self):
        for a in ({},{"P":True},{"P":.3},{"P":1,"Q":0}):
            with self.assertRaises(ValueError):kleene("P",a)
    def test_bound(self):
        with self.assertRaises(ValueError):check(list("ABCDEFGH"),"I")
        f="P"
        for _ in range(14):f=["not",f]
        with self.assertRaises(ValueError):variables(f)
    def test_distinct_variables(self):
        r=check([["implies","P","Q"],["implies","Q","R"],"P"],"R")
        self.assertEqual(len(r["rows"]),8)
        self.assertEqual(r["variables"],["P","Q","R"])
    def test_no_premises(self):
        self.assertEqual(check([],"P")["status"],"counterexample")
        self.assertEqual(check([],"P")["countermodels"],[{"P":0}])
if __name__=="__main__":unittest.main()
