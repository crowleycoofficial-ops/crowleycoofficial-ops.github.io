"""Check internal consistency of external review; never certify account ownership."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).parent

class ExternalIdentityReview(unittest.TestCase):
    def test_registry_references(self):
        catalogue=json.loads((ROOT/"catalogue.json").read_text())
        review=json.loads((ROOT/"docs/identitas/external-review.json").read_text())
        links={x["id"]:x for x in catalogue["author"]["links"]}
        profiles={x["id"]:x for x in review["profiles"]}
        self.assertEqual(set(links),set(profiles))
        for key,row in profiles.items():
            self.assertEqual(row["url"],links[key]["url"])
            self.assertEqual(row["existing_same_as"],links[key].get("sameAs") is True)
        self.assertEqual({key for key,v in profiles.items() if v["existing_same_as"]},{"facebook"})
        self.assertEqual(links["instagram"]["url"],"https://www.instagram.com/luxferoxfounder/")
        self.assertEqual(links["instagram"]["label"],"Instagram — François Mathieu | Whipmaker")
        self.assertEqual(links["instagram"]["identity_verification"],"founder_confirmed")
        self.assertEqual(links["fetlife"]["url"],"https://fetlife.com/LuxFerox")
        self.assertEqual(links["fetlife"]["group"],"specialized-context")
        self.assertFalse(links["fetlife"]["sameAs"])
        self.assertNotIn("whipsfromchaos",json.dumps(catalogue["author"]).lower())
        self.assertEqual(review["goodreads"]["status"],"correction_reported_done_by_founder")
        rows={(x["work"],x["lang"]):x for x in review["goodreads"]["editions"]}
        expected={(b["slug"],lang):e for b in catalogue["books"] for lang,e in b["editions"].items()}
        self.assertEqual(set(rows),set(expected))
        for key,e in expected.items():
            for field in ("isbn","asin","amazon"):
                self.assertEqual(rows[key][field],e[field])
            self.assertEqual(rows[key]["goodreads"],e.get("goodreads",[]))

if __name__=="__main__":
    unittest.main()
