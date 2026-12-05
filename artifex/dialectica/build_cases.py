"""DIALECTICA I: fixed educational comparisons, explicit scope and exact arithmetic.
No automated adjudication of external scientific claims."""
import hashlib,json,sys,statistics,math
from pathlib import Path
from fractions import Fraction as Q
from html import escape as h
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import lab_cases

def bilingual(fr,en):return {"fr":fr,"en":en}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read_verified(directory,name):
    b=(directory/name).read_bytes();m=json.loads((directory/"manifest.json").read_text())
    need(sha(b)==m["sha256"] and len(b)==m["bytes"],"integrity")
    return json.loads(b),m

def compare(a,b,observed=None):
    if observed is None:return "underdetermined" if a==b else "discriminating-observation-missing"
    return "both-compatible" if a==b==observed else "a-compatible" if a==observed else "b-compatible" if b==observed else "neither-compatible"

def experiments():
    r=lab_cases.run()
    need(r["passed"]==r["total"]==24,"lab")
    by={c["id"]:c for c in r["cases"]}
    cases=[]
    def add(i,title,source,a,b,metric,pa,pb,obs,outcome,conclusion,test,limit):
        lab=by[source]
        cases.append({"id":i,"title":title,"lab":source,"document":lab["note"],"evidence":[lab["note"]+"-02",lab["note"]+"-03"],
          "input":lab["inputs"],"lab_observed":lab["observed"],"hypotheses":[{"id":"A","statement":a,"prediction":pa},{"id":"B","statement":b,"prediction":pb}],
          "metric":metric,"comparison_observation":obs,"outcome":outcome,"conclusion":conclusion,"discriminating_test":test,"limit":limit,"scope":"synthetic-educational"})
    c=by["LF-LAB-021"];s,t=c["inputs"]
    da=statistics.mean(t)-statistics.mean(s);db=statistics.median(t)-statistics.median(s)
    need([da,db]==[9,0],"mean median")
    add("D01",bilingual("Différence de métriques","Different metrics"),c["id"],
      bilingual("La moyenne augmente de 9.","The mean increases by 9."),bilingual("La médiane ne change pas.","The median does not change."),
      bilingual("Variation de deux estimateurs différents","Change in two different estimators"),da,db,[da,db],"compatible-different-metrics",
      bilingual("Les deux énoncés sont compatibles : ils ne mesurent pas la même chose.","Both statements are compatible: they measure different quantities."),
      bilingual("Recalculer séparément les deux estimateurs sur les mêmes séries.","Recompute each estimator separately on the same series."),
      bilingual("Ne démontre ni erreur de mesure ni valeur atypique réelle.","Does not establish a measurement error or a real outlier."))
    c=by["LF-LAB-022"];s=c["inputs"];valid=[x for x in s if x is not None]
    a=str(Q(sum(valid),len(valid)));b=str(Q(sum(valid),len(s)))
    need(a=="2" and b=="3/2","missing")
    add("D02",bilingual("Absence ou zéro","Missing or zero"),c["id"],
      bilingual("La moyenne des valeurs observées exclut uniquement null.","The mean of observed values excludes only null."),
      bilingual("Remplacer null par zéro puis calculer la moyenne.","Replace null with zero and calculate the mean."),
      bilingual("Moyenne des valeurs numériques présentes","Mean of present numeric values"),a,b,a,compare(a,b,a),
      bilingual("A respecte la définition fixée. B calcule une autre quantité après imputation.","A matches the defined quantity. B computes a different quantity after imputation."),
      bilingual("Contrôler le masque de disponibilité et le dénominateur.","Check the availability mask and denominator."),
      bilingual("La moyenne vraie de la population reste inconnue.","The true population mean remains unknown."))
    c=by["LF-LAB-006"];s=c["inputs"];o=s["observed"]
    scores=[str(Q(sum((x-y)**2 for x,y in zip(o,p)),len(o))) for p in s["predictions"]]
    need(scores==["1/3","1"],"mse")
    add("D03",bilingual("Ajustement et généralisation","Fit and generalization"),c["id"],
      bilingual("Le modèle A prédit [2,3,6].","Model A predicts [2,3,6]."),
      bilingual("Le modèle B prédit [1,3,5].","Model B predicts [1,3,5]."),
      bilingual("Erreur quadratique moyenne sur trois points","Mean squared error on three points"),scores[0],scores[1],scores,"a-lower-in-sample-error",
      bilingual("A a la plus faible erreur sur ce jeu. Aucun verdict hors échantillon.","A has lower error on this dataset. No out-of-sample verdict."),
      bilingual("Fixer des prédictions sur un jeu indépendant avant de connaître ses résultats.","Fix predictions on an independent dataset before observing its outcomes."),
      bilingual("Aucun jeu indépendant n'est disponible ici.","No independent dataset is available here."))
    c=by["LF-LAB-015"];xs=c["inputs"]["x"];ys=c["inputs"]["y"]
    def f(x):return 3*x+2
    def g(x):return f(x)+Q(1,120)*math.prod(x-i for i in xs)
    need([f(x) for x in xs]==[g(x) for x in xs]==ys,"fit")
    pa,pb=str(f(5)),str(g(5))
    need([pa,pb]==["17","18"],"discriminating point")
    add("D04",bilingual("Sous-détermination du modèle","Model underdetermination"),c["id"],
      bilingual("Extension affine : f(x)=3x+2.","Affine extension: f(x)=3x+2."),
      bilingual("Extension alternative : g(x)=f(x)+x(x−1)(x−2)(x−3)(x−4)/120.","Alternative extension: g(x)=f(x)+x(x−1)(x−2)(x−3)(x−4)/120."),
      bilingual("Prédiction nouvelle à x=5","New prediction at x=5"),pa,pb,None,compare(pa,pb),
      bilingual("Les deux fonctions ajustent exactement les cinq points. L'observation discriminante manque.","Both functions fit all five points exactly. The discriminating observation is missing."),
      bilingual("Une nouvelle observation à x=5 distinguerait les prédictions exactes 17 et 18 ; aucune n'est fournie.","A new observation at x=5 would distinguish the exact predictions 17 and 18; none is provided."),
      bilingual("Contre-exemple mathématique original, pas une calibration physique ni une mesure supplémentaire.","Original mathematical counterexample, not a physical calibration or additional measurement."))
    return cases,r["source_sha256"]

OUTCOMES={
 "compatible-different-metrics":bilingual("Compatibles : métriques distinctes","Compatible: different metrics"),
 "a-compatible":bilingual("A conforme à la définition","A compatible with the definition"),
 "a-lower-in-sample-error":bilingual("A préférable selon la métrique locale","A preferred by the local metric"),
 "discriminating-observation-missing":bilingual("Indéterminé : observation manquante","Undetermined: observation missing")
}
def render(lang,report,cards):
    fr=lang=="fr";tr=lambda a,b:a if fr else b
    dump=lambda v:h(json.dumps(v,ensure_ascii=False))
    text=lambda v:h(v[lang])
    items=[]
    for c in report["cases"]:
        pieces=[f'<article><h2>{h(c["id"])} · {text(c["title"])}</h2>',f'<p><strong>{text(OUTCOMES[c["outcome"]])}</strong></p>',
          f'<p>{tr("Entrées fictives","Synthetic inputs")} : <code>{dump(c["input"])}</code></p>',
          f'<p>{tr("Résultat du laboratoire","Lab result")} : <code>{dump(c["lab_observed"])}</code></p>',
          f'<p>{tr("Métrique","Metric")} : {text(c["metric"])}</p>']
        for hyp in c["hypotheses"]:
            pieces.append(f'<h3>{hyp["id"]}</h3><p>{text(hyp["statement"])} <code>{dump(hyp["prediction"])}</code></p>')
        pieces.extend([f'<p>{tr("Observation discriminante","Discriminating observation")} : {dump(c["comparison_observation"])}</p>',
          f'<p>{text(c["conclusion"])}</p><p><strong>{tr("Contrôle","Check")} :</strong> {text(c["discriminating_test"])}</p>',
          f'<p><strong>{tr("Limite","Limit")} :</strong> {text(c["limit"])}</p>'])
        for cid in c["evidence"]:
            card=cards[cid]
            pieces.append(f'<details><summary>{h(cid)} · {text(card["heading"])}</summary><blockquote>{text(card["text"])}</blockquote><p>{text(card["limits"])}</p><a href="../{lang}/{h(card["path"])}">{tr("Note source","Source note")}</a></details>')
        items.append("".join(pieces)+"</article>")
    other="en" if fr else "fr"
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>OCULUS XXIII / DIALECTICA</title><link rel="stylesheet" href="../cognitio/style.css"></head><body><main><p class="kicker">LUX FEROX / OCULUS XXIII</p><h1>DIALECTICA<span>.</span></h1><p>{tr("Quatre comparaisons pédagogiques ; aucune conclusion sur un événement réel.","Four educational comparisons; no conclusion about a real event.")}</p><p><a href="{other}.html">{other.upper()}</a> · <a href="../critica/#{lang}">CRITICA</a> · <a href="report.json">JSON</a></p>{"".join(items)}</main></body></html>'

def build(memory,critica,out):
    mem,mm=read_verified(memory,"cards.json");crit,cm=read_verified(critica,"report.json")
    need(mem["schema"]=="oculus.memoria.v2" and crit["schema"]=="oculus.critica.v1" and crit["inputs"]["memory_sha256"]==mm["sha256"],"version")
    cards={c["id"]:c for c in mem["cards"]};docs={d["id"]:d for d in crit["documents"]}
    cases,lab_sha=experiments()
    for c in cases:
        need(docs[c["document"]]["disposition"]=="educational-reference","qualification")
        need(all(cid in cards and cards[cid]["document"]==c["document"] for cid in c["evidence"]),"evidence")
    report={"schema":"oculus.dialectica.v1","scope":"Fixed synthetic educational comparisons; no evaluation of real-world hypotheses.","inputs":{"memory_sha256":mm["sha256"],"critica_sha256":cm["sha256"],"lab_source_sha256":lab_sha},"cases":cases,"promotion":"none"}
    out.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(report,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    (out/"report.json").write_bytes(raw)
    (out/"manifest.json").write_text(json.dumps({"schema":"oculus.dialectica.manifest.v1","sha256":sha(raw),"bytes":len(raw),"inputs":report["inputs"]},sort_keys=True)+"\n")
    for lang in ("fr","en"):(out/(lang+".html")).write_text(render(lang,report,cards),encoding="utf-8")
    print("DIALECTICA_PASS 4 educational comparisons, 8 hypotheses, 8 source links, 1 unresolved discriminating observation.")
    return report

if __name__=="__main__":build(*map(Path,sys.argv[1:]))
