"""DISTILLATIO I: small, auditable bilingual SFT seed and held-out evaluation.
Only explicitly selected educational calculations; never crawl arbitrary documents.
"""
import hashlib
import json
from pathlib import Path
import sys
import unicodedata

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import lab_cases

# Each family belongs to exactly one split, including both language variants.
# The texts are original explanations of the reproducible examples, not PDF extracts.
ITEMS=[
 (3,"statistics","train",
  "Dans la série [0,1,2,3,24], calcule la somme, la moyenne et la médiane.",
  "For [0,1,2,3,24], calculate the sum, mean and median.",
  "Somme 30, moyenne 6, médiane 2. La valeur 24 tire la moyenne vers le haut.",
  "Sum 30, mean 6, median 2. The value 24 pulls the mean upwards.",[30,6,2]),
 (21,"statistics","train",
  "Compare moyenne et médiane de [1,2,3,4,5] et [1,2,3,4,50].",
  "Compare mean and median for [1,2,3,4,5] and [1,2,3,4,50].",
  "La moyenne passe de 3 à 12 ; la médiane reste à 3. La médiane résiste mieux à cette valeur atypique.",
  "The mean rises from 3 to 12; the median remains 3. The median is more robust to this outlier.",[[3,3],[12,3]]),
 (6,"model-fit","train",
  "Observations [2,4,6], prédictions [2,3,6] et [1,3,5] : quelles erreurs quadratiques moyennes ?",
  "Observations [2,4,6], predictions [2,3,6] and [1,3,5]: what are the mean squared errors?",
  "Les erreurs quadratiques moyennes sont 1/3 et 1. Le premier modèle minimise cette métrique sur ces seules données.",
  "The mean squared errors are 1/3 and 1. The first model minimizes this metric on these data only.",["1/3","1"]),
 (15,"model-fit","train",
  "Pour x=[0,1,2,3,4] et y=[2,5,8,11,14], quelle droite ajuste les points ?",
  "For x=[0,1,2,3,4] and y=[2,5,8,11,14], which line fits the points?",
  "La pente est 3 et l'ordonnée à l'origine 2 : y=3x+2. Les cinq résidus sont nuls.",
  "The slope is 3 and the intercept is 2: y=3x+2. All five residuals are zero.",["3","2",["0"]*5]),
 (7,"heritage-metrics","train",
  "Une mire virtuelle de 50 mm mesure 250 pixels. Combien représentent 125 pixels à la même échelle ?",
  "A 50 mm virtual reference chart spans 250 pixels. How long are 125 pixels at the same scale?",
  "L'échelle est 1/5 mm par pixel. Les 125 pixels représentent 25 mm.",
  "The scale is 1/5 mm per pixel. The 125 pixels represent 25 mm.",["1/5","25"]),
 (8,"heritage-metrics","train",
  "Mesures virtuelles avant [10,20,30] mm, après [10,21,29] mm : quels écarts et quel maximum absolu ?",
  "Virtual measurements before [10,20,30] mm and after [10,21,29] mm: what differences and maximum absolute difference?",
  "Les écarts sont [0,1,-1] mm. Le maximum absolu est 1 mm.",
  "The differences are [0,1,-1] mm. The maximum absolute difference is 1 mm.",[[0,1,-1],1]),
 (11,"coverage","train",
  "Pour [2020,2021,2021,2023,2023,None], compte chaque année de 2020 à 2023 et les dates manquantes.",
  "For [2020,2021,2021,2023,2023,None], count each year from 2020 to 2023 and missing dates.",
  "Les comptes sont [1,2,0,2]. Une date est manquante. Zéro publication en 2022 et une date inconnue sont deux états distincts.",
  "The counts are [1,2,0,2]. One date is missing. Zero publications in 2022 and an unknown date are distinct states.",{"years":[2020,2021,2022,2023],"counts":[1,2,0,2],"missing":1}),
 (19,"coverage","train",
  "Quatre notices possèdent respectivement titre/date : oui/oui, oui/non, non/oui, oui/non. Quelles couvertures ?",
  "Four records have title/date respectively: yes/yes, yes/no, no/yes, yes/no. What are the coverage fractions?",
  "Les titres couvrent 3/4 des notices et les dates 1/2. Ces fractions mesurent la complétude, pas la fiabilité.",
  "Titles cover 3/4 of records and dates 1/2. These fractions measure completeness, not reliability.",["3/4","1/2"]),
 (16,"missing-data","eval",
  "Dans la série fictive [45,50,None,55,50], combien de valeurs valides ou manquantes, quelle moyenne et quelle amplitude ?",
  "In the synthetic series [45,50,None,55,50], how many valid and missing values, what mean and range?",
  "Quatre valeurs valides, une manquante, moyenne 50 et amplitude 10 points. None n'est pas zéro.",
  "Four valid values, one missing, mean 50 and range 10 percentage points. None is not zero.",{"available":4,"missing":1,"mean":50,"range_pp":10}),
 (22,"missing-data","eval",
  "Pour [0,2,None,4], calcule le nombre de mesures valides, le nombre de zéros, la moyenne et la fraction manquante.",
  "For [0,2,None,4], calculate valid count, zero count, mean and missing fraction.",
  "Trois valeurs valides dont un zéro, moyenne 2, fraction manquante 1/4.",
  "Three valid values including one zero, mean 2, missing fraction 1/4.",[3,1,2,"1/4"]),
 (23,"preservation","eval",
  "Un texte Échantillon — α est encodé en UTF-8, écrit en mémoire et relu. Quels contrôles ont réussi ?",
  "The text Échantillon — α is encoded in UTF-8, written in memory and read back. Which checks passed?",
  "Les octets relus sont identiques aux octets écrits ; le décodage restitue exactement le texte.",
  "The retrieved bytes match the original bytes; decoding restores the exact text.",[True,True]),
 (24,"preservation","eval",
  "Une archive JSON locale contient P version 1 valeur initial et P version 2 valeur revised. Que retrouve le rejeu ?",
  "A local JSON archive contains P version 1 value initial and P version 2 value revised. What does replay recover?",
  "Les versions 1 et 2 sont retrouvées et la valeur de la version 1 reste initial. Ce test local ne certifie pas une archive réelle.",
  "Versions 1 and 2 are recovered and version 1 retains the value initial. This local test does not certify a real archive.",[[1,2],"initial"])
]

def dump(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))

def sha(x):
    return hashlib.sha256(x).hexdigest()

def norm(x):
    return " ".join(unicodedata.normalize("NFC",x).casefold().split())

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    report=lab_cases.run()
    assert report["passed"]==report["total"]==24
    cases={c["id"]:c for c in report["cases"]}
    note_file=ROOT/"notes.json"
    notes={n["id"]:n for n in json.loads(note_file.read_text())["notes"]}
    rows={"train":[],"eval":[]}
    systems={"fr":"OCULUS, personnage fictif. Explique les résultats scientifiques avec leurs hypothèses, leur provenance et leurs limites. Ne transforme pas une simulation en observation physique.","en":"OCULUS, fictional character. Explain scientific results with their assumptions, provenance and limits. Do not turn simulations into physical observations."}
    for i,family,split,qfr,qen,afr,aen,expected in ITEMS:
        ident=f"LF-LAB-{i:03d}"
        c=cases[ident]
        assert c["status"]=="PASS" and c["observed"]==c["expected"]==expected,ident
        n=notes[c["note"]]
        for lang,q,a in (("fr",qfr,afr),("en",qen,aen)):
            citation=f"{ident} / {n['id']}"
            scope="Exemple numérique pédagogique, non mesure physique." if lang=="fr" else "Educational numerical example, not a physical measurement."
            provenance={"case":ident,"note":n["id"],"case_sha256":sha(dump(c).encode()),"source":"lab-cases.py","url":f"https://crowleycoofficial-ops.github.io/{lang}/notes/{n['slug']}/","status":"reproduced-synthetic"}
            scope_question=(f"Que permet d'affirmer le test {ident} ({n['title'][lang]}) sur un phénomène physique ?" if lang=="fr" else f"What does test {ident} ({n['title'][lang]}) establish about a physical phenomenon?")
            scope_answer=(f"{scope} Limite de la note : {n['limits'][lang]}" if lang=="fr" else f"{scope} Note limitation: {n['limits'][lang]}")
            for task,question,answer in (("calculation",q,a+" "+scope),("scope",scope_question,scope_answer)):
                rows[split].append({"id":f"{ident.lower()}-{lang}-{task}","group":family,"language":lang,"task":task,"source":provenance,"messages":[{"role":"system","content":systems[lang]},{"role":"user","content":question},{"role":"assistant","content":answer+" ["+citation+"]"}],"expected_observation":expected if task=="calculation" else None})
    assert not ({r["group"] for r in rows["train"]}&{r["group"] for r in rows["eval"]})
    allrows=rows["train"]+rows["eval"]
    assert len({r["id"] for r in allrows})==len(allrows)==48
    assert len({norm(r["messages"][1]["content"]) for r in allrows})==len(allrows)
    for split,pool in rows.items():
        assert sum(r["language"]=="fr" for r in pool)==sum(r["language"]=="en" for r in pool)
        (out/(split+".jsonl")).write_text("".join(dump(r)+"\n" for r in pool),encoding="utf-8")
        # Standard chat SFT format, with provenance retained in the companion original.
        (out/(split+"-messages.jsonl")).write_text("".join(dump({"messages":r["messages"]})+"\n" for r in pool),encoding="utf-8")
    manifest={"schema":"oculus.distillatio.v1","scope":"Reviewed deterministic educational calculations; source notes supply explicit limits. Not a physical experiment or trained model.","sources":{"lab_cases_sha256":report["source_sha256"],"notes_sha256":sha(note_file.read_bytes())},"counts":{k:len(v) for k,v in rows.items()},"groups":{k:sorted({r["group"] for r in v}) for k,v in rows.items()},"files":{p.name:{"sha256":sha(p.read_bytes()),"bytes":p.stat().st_size} for p in sorted(out.glob("*.jsonl"))}}
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("DISTILLATIO_PASS",dump({"train":len(rows["train"]),"eval":len(rows["eval"]),"reproduced":len(ITEMS),"family_overlap":0}))
if __name__=="__main__":
    build(Path(sys.argv[1]))
