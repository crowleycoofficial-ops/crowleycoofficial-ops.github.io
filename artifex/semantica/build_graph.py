"""SEMANTICA I: curated, evidence-linked conceptual graph over MEMORIA I.
No inferred causal relationships, arbitrary PDF ingestion, or generative assertions.
"""
import hashlib,json,sys
from pathlib import Path

CONCEPTS=[
 ("mean","Moyenne","Mean",["moyenne arithmétique"],["arithmetic mean"],["LF-NOT-043-02","LF-NOT-061-01","LF-NOT-062-02"]),
 ("median","Médiane","Median",["estimateur médian"],["median estimator"],["LF-NOT-043-02","LF-NOT-061-01"]),
 ("outlier","Valeur atypique","Outlier",["valeur extrême","observation atypique"],["extreme value","atypical observation"],["LF-NOT-043-02","LF-NOT-061-03"]),
 ("residual","Résidu","Residual",["écart de prédiction"],["prediction residual"],["LF-NOT-046-01","LF-NOT-055-02"]),
 ("mse","Erreur quadratique moyenne","Mean squared error",["eqm"],["mse"],["LF-NOT-046-02"]),
 ("validation","Validation indépendante","Independent validation",["généralisation","validation externe"],["generalization","external validation"],["LF-NOT-046-03","LF-NOT-055-03"]),
 ("scale","Échelle géométrique","Geometric scale",["pixels par millimètre","facteur d'échelle"],["pixel scale","scale factor"],["LF-NOT-047-02","LF-NOT-047-03"]),
 ("calibration","Calibration","Calibration",["étalonnage","relation affine"],["linear calibration","affine relation"],["LF-NOT-055-01","LF-NOT-055-03"]),
 ("uncertainty","Incertitude","Uncertainty",["budget d'incertitude"],["uncertainty budget"],["LF-NOT-048-02","LF-NOT-055-03","LF-NOT-062-03"]),
 ("missing","Donnée manquante","Missing data",["absence de mesure","valeur manquante"],["missing measurement","missing value"],["LF-NOT-056-02","LF-NOT-062-01","LF-NOT-062-02"]),
 ("zero","Zéro observé","Observed zero",["zéro","valeur nulle"],["zero","zero value"],["LF-NOT-062-01","LF-NOT-062-02"]),
 ("coverage","Couverture documentaire","Documentary coverage",["complétude","couverture bibliographique"],["completeness","bibliographic coverage"],["LF-NOT-059-01","LF-NOT-059-02","LF-NOT-051-03"]),
 ("chronology","Chronologie documentaire","Documentary chronology",["date de publication","série temporelle"],["publication date","time series"],["LF-NOT-051-01","LF-NOT-051-02"]),
 ("version","Version documentaire","Document version",["version","historique"],["version","revision history"],["LF-NOT-048-03","LF-NOT-064-02"]),
 ("integrity","Intégrité numérique","Digital integrity",["intégrité des octets","conservation numérique"],["byte integrity","digital preservation"],["LF-NOT-063-02"]),
 ("twin","Jumeau numérique","Digital twin",["modèle numérique"],["digital model"],["LF-NOT-048-01","LF-NOT-048-03"])
]
# Each assertion is manually scoped to its exact source card. The edge label
# is an editorial relation, not a quotation or automatically discovered law.
RELATIONS=[
 ("outlier","influences","mean","LF-NOT-043-02","Une valeur extrême modifie la moyenne de cet exemple.","An extreme value changes the mean in this example."),
 ("median","contrasted-with","mean","LF-NOT-061-01","La médiane et la moyenne réagissent différemment aux valeurs atypiques.","Median and mean respond differently to outliers."),
 ("mse","summarizes","residual","LF-NOT-046-02","L'EQM résume les écarts quadratiques dans le jeu fictif.","MSE summarizes squared deviations in the fictional dataset."),
 ("validation","qualifies","mse","LF-NOT-046-03","Une faible erreur sur les données d'ajustement ne garantit pas la généralisation.","Low fitting error does not guarantee generalization."),
 ("scale","requires-context","calibration","LF-NOT-047-03","La conversion dépend de la géométrie et du plan de référence.","Conversion depends on geometry and the reference plane."),
 ("calibration","requires-context","uncertainty","LF-NOT-055-03","Un étalonnage physique exige des références et une estimation d'incertitude.","Physical calibration requires references and an uncertainty estimate."),
 ("missing","distinct-from","zero","LF-NOT-062-01","L'absence de mesure n'est pas zéro.","A missing measurement is not zero."),
 ("missing","qualifies","mean","LF-NOT-062-03","La moyenne des valeurs disponibles peut être biaisée.","The available-value mean may be biased."),
 ("coverage","qualifies","chronology","LF-NOT-051-03","L'absence dans un registre n'est pas une absence mondiale de publications.","Absence from a database is not worldwide absence of publications."),
 ("twin","requires-context","version","LF-NOT-048-01","La conservation exige de documenter les versions et acquisitions.","Preservation requires documenting versions and acquisitions."),
 ("twin","requires-context","uncertainty","LF-NOT-048-02","Un écart numérique ne suffit pas à établir une évolution réelle.","A numerical deviation alone cannot establish real change.")
]
def build(memoria,out):
    out.mkdir(parents=True,exist_ok=True)
    raw=(memoria/"cards.json").read_bytes()
    manifest=json.loads((memoria/"manifest.json").read_text())
    assert hashlib.sha256(raw).hexdigest()==manifest["sha256"]
    cards={c["id"]:c for c in json.loads(raw)["cards"]}
    nodes=[{"id":i,"label":{"fr":fr,"en":en},"aliases":{"fr":af,"en":ae},"cards":e} for i,fr,en,af,ae,e in CONCEPTS]
    ids={n["id"] for n in nodes}
    assert len(ids)==len(nodes)==16
    assert all(n["cards"] and set(n["cards"])<=cards.keys() for n in nodes)
    edges=[]
    for a,r,b,c,fr,en in RELATIONS:
        assert a in ids and b in ids and a!=b and c in cards
        edges.append({"from":a,"type":r,"to":b,"evidence":c,"statement":{"fr":fr,"en":en},"status":"curated-interpretation"})
    assert len({(e["from"],e["type"],e["to"]) for e in edges})==len(edges)==11
    payload={"schema":"oculus.semantica.v1","scope":"Manually curated conceptual relations; not a causal model or neural semantic inference.","memoria_sha256":manifest["sha256"],"nodes":nodes,"edges":edges}
    body=(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    (out/"graph.json").write_bytes(body)
    (out/"manifest.json").write_text(json.dumps({"schema":"oculus.semantica.manifest.v1","sha256":hashlib.sha256(body).hexdigest(),"bytes":len(body),"concepts":len(nodes),"relations":len(edges),"memoria_sha256":manifest["sha256"]},sort_keys=True)+"\n")
    print("SEMANTICA_PASS 16 concepts, 11 curated relations, all evidence resolved.")
if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]))
