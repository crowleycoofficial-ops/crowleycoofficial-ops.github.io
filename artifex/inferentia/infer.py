"""INFERENTIA I — fixed educational examples, exact arithmetic, no real-world inference."""
import hashlib,json,sys
from fractions import Fraction as Q
from pathlib import Path
from html import escape as h

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def bi(fr,en):return {"fr":fr,"en":en}
def examples():
    # Synthetic urns, equally likely selection; one red draw.
    prior=Q(1,2);la=Q(3,4);lb=Q(1,4)
    posterior=prior*la/(prior*la+(1-prior)*lb)
    # Second red draw under two distinct explicitly fixed sampling models.
    replace=posterior*la/(posterior*la+(1-posterior)*lb)
    no_replace=posterior*Q(2,3)/(posterior*Q(2,3)+(1-posterior)*0)
    # Exact intervals for sum; no statistical confidence interpretation.
    bounds=[Q(9,10)+Q(18,10),Q(11,10)+Q(22,10)]
    need((posterior,replace,no_replace)==(Q(3,4),Q(9,10),Q(1)),"urn")
    need(bounds==[Q(27,10),Q(33,10)],"interval")
    return [
     {"id":"I01","kind":"deduction","title":bi("Déduction formelle","Formal deduction"),"result":"L01","explanation":bi("Le modus ponens est valide dans LOGICA ; la validité ne prouve pas les prémisses.","Modus ponens is valid in LOGICA; validity does not establish its premises.")},
     {"id":"I02","kind":"induction","title":bi("Induction et contre-exemple","Induction and counterexample"),"result":[2,4,6,9],"explanation":bi("Les trois premiers entiers de cette suite fictive sont pairs ; le quatrième invalide la généralisation.","The first three integers of this synthetic sequence are even; the fourth invalidates the generalization.")},
     {"id":"I03","kind":"abduction","title":bi("Explications concurrentes","Competing explanations"),"result":{"A":"compatible","B":"compatible"},"explanation":bi("Une bille rouge peut provenir de deux urnes qui contiennent chacune des billes rouges. Cette seule observation ne détermine pas l'origine.","A red ball could come from either of two urns containing red balls. This observation alone does not determine its origin.")},
     {"id":"I04","kind":"bayes","title":bi("Mise à jour bayésienne","Bayesian update"),"result":{"prior_A":str(prior),"likelihood_A":str(la),"likelihood_B":str(lb),"posterior_A":str(posterior)},"explanation":bi("Urne A : 3 rouges et 1 bleue ; B : 1 rouge et 3 bleues. Choix équiprobable, puis une bille rouge observée. Probabilité conditionnelle de A : 3/4.","Urn A: 3 red and 1 blue; B: 1 red and 3 blue. Equal prior selection, then one red draw. Conditional probability of A: 3/4.")},
     {"id":"I05","kind":"assumptions","title":bi("Sensibilité aux hypothèses","Sensitivity to assumptions"),"result":{"with_replacement":str(replace),"without_replacement":str(no_replace)},"explanation":bi("Deux tirages rouges de la même urne donnent 9/10 avec remise, 1 sans remise. Le résultat dépend du modèle de tirage fixé.","Two red draws from the same urn yield 9/10 with replacement and 1 without replacement. The result depends on the specified sampling model.")},
     {"id":"I06","kind":"interval","title":bi("Propagation d'intervalles","Interval propagation"),"result":[str(x) for x in bounds],"explanation":bi("Addition de [0,9 ; 1,1] et [1,8 ; 2,2] : [2,7 ; 3,3]. Bornes arithmétiques, pas intervalle de confiance.","Adding [0.9,1.1] and [1.8,2.2] gives [2.7,3.3]. Arithmetic bounds, not a confidence interval.")},
     {"id":"I07","kind":"revision","title":bi("Révision d'une conclusion provisoire","Revision of a provisional conclusion"),"result":{"initial":"even-so-far","after":"generalization-refuted"},"explanation":bi("La conclusion provisoire sur les trois premiers nombres est conservée ; le quatrième réfute la généralisation, sans changer les trois observations.","The provisional conclusion about the first three numbers remains; the fourth refutes the generalization without changing the first three observations.")}
    ]
def build(logica,out):
    raw=(logica/"report.json").read_bytes();m=json.loads((logica/"manifest.json").read_text())
    need(sha(raw)==m["sha256"] and len(raw)==m["bytes"],"integrity")
    l=json.loads(raw);need(l["schema"]=="oculus.logica.v1" and l["promotion"]=="none","scope")
    need(next(c for c in l["cases"] if c["id"]=="L01")["result"]["usable_entailment"],"deduction")
    cases=examples()
    report={"schema":"oculus.inferentia.v1","scope":"Fixed abstract and synthetic educational examples only. No external factual inference.","logica_sha256":m["sha256"],"cases":cases,"promotion":"none"}
    out.mkdir(parents=True,exist_ok=True)
    data=canonical(report);(out/"report.json").write_bytes(data)
    (out/"manifest.json").write_bytes(canonical({"schema":"oculus.inferentia.manifest.v1","sha256":sha(data),"bytes":len(data),"logica_sha256":m["sha256"]}))
    for lang in ("fr","en"):
        other="en" if lang=="fr" else "fr"
        sections="".join(f'<article><h2>{c["id"]} · {h(c["title"][lang])}</h2><p>{h(c["explanation"][lang])}</p><pre>{h(json.dumps(c["result"],ensure_ascii=False,indent=2))}</pre></article>' for c in cases)
        page=f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>OCULUS XXVI / INFERENTIA</title><link rel="stylesheet" href="../cognitio/style.css"></head><body><main><p class="kicker">LUX FEROX / OCULUS XXVI</p><h1>INFERENTIA<span>.</span></h1><p><a href="{other}.html">{other.upper()}</a> · <a href="../logica/{lang}.html">LOGICA</a> · <a href="report.json">JSON</a></p>{sections}</main></body></html>'
        (out/(lang+".html")).write_text(page,encoding="utf-8")
    print("INFERENTIA_PASS",json.dumps({"cases":len(cases),"posterior":"3/4","replacement":"9/10","without_replacement":"1"}))
if __name__=="__main__":build(*map(Path,sys.argv[1:]))
