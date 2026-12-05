"""ORCHESTRATIO I: static navigation and release integrity of educational modules.
No autonomous agent, collector dispatch, model training, or private repository access.
"""
import json,hashlib,sys
from pathlib import Path
from html import escape as h

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()

SPECS=[
 ("memory","memoria/cards.json","oculus.memoria.v1","oculus.memoria.manifest.v1"),
 ("graph","semantica/graph.json","oculus.semantica.v1","oculus.semantica.manifest.v1"),
 ("expanded-memory","expansio/memory/cards.json","oculus.memoria.v2","oculus.memoria.manifest.v2"),
 ("expanded-graph","expansio/graph/graph.json","oculus.semantica.v1","oculus.semantica.manifest.v1"),
 ("exchange","convergentia/exchange.json","oculus.convergentia.v1","oculus.convergentia.manifest.v1"),
 ("critica","critica/report.json","oculus.critica.v1","oculus.critica.manifest.v1"),
 ("dialectica","dialectica/report.json","oculus.dialectica.v1","oculus.dialectica.manifest.v1"),
 ("episteme","episteme/ledger.json","oculus.episteme.v1","oculus.episteme.manifest.v1"),
 ("logica","logica/report.json","oculus.logica.v1","oculus.logica.manifest.v1"),
 ("inferentia","inferentia/report.json","oculus.inferentia.v1","oculus.inferentia.manifest.v1")
]
ROUTES=[
 ("COGNITIO","cognitio/#{lang}","Laboratoire neuronal facultatif","Optional neural laboratory","Téléchargement explicite ; modèle original.","Explicit download; original model."),
 ("MEMORIA","memoria/#{lang}","Recherche documentaire","Document search","36 passages bilingues de référence.","36 baseline bilingual excerpts."),
 ("SEMANTICA","semantica/#{lang}","Exploration des concepts","Concept explorer","16 concepts et 11 relations éditoriales.","16 concepts and 11 curated relations."),
 ("SYNTHESIS","synthesis/#{lang}","Consultation sourcée","Source-based reading","Classement neuronal expérimental et facultatif.","Optional experimental neural ranking."),
 ("EXPANSIO","expansio/#{lang}","Corpus augmenté","Expanded corpus","54 passages ; observatoire daté MINERS.","54 excerpts; dated MINERS observatory."),
 ("CONVERGENTIA","convergentia/exchange.json","Échange public JSON","Public JSON exchange","Compteurs agrégés ; aucune synchronisation automatique.","Aggregate counters; no automatic synchronization."),
 ("CRITICA","critica/#{lang}","Qualification des sources","Source qualification","Statuts distincts, sans note de vérité.","Separate statuses, no truth score."),
 ("DIALECTICA","dialectica/{lang}.html","Hypothèses concurrentes","Competing hypotheses","Quatre comparaisons pédagogiques.","Four educational comparisons."),
 ("EPISTEME","episteme/{lang}.html","Historique des révisions","Revision history","Cinq affirmations, dix étapes logiques.","Five claims, ten logical steps."),
 ("LOGICA","logica/{lang}.html","Calcul propositionnel","Propositional calculus","Tables finies et contre-modèles.","Finite tables and countermodels."),
 ("INFERENTIA","inferentia/{lang}.html","Exercices d'inférence","Inference exercises","Sept exemples déterministes.","Seven deterministic examples.")
]
def load(root,spec):
    key,route,schema,manifest_schema=spec
    path=root/route;raw=path.read_bytes()
    m=json.loads((path.parent/"manifest.json").read_text())
    need(m["schema"]==manifest_schema and m["bytes"]==len(raw) and m["sha256"]==sha(raw),"manifest: "+key)
    d=json.loads(raw);need(d["schema"]==schema,"schema: "+key)
    return d,{"id":key,"path":route,"schema":schema,"bytes":len(raw),"sha256":sha(raw)}
def verify_links(data,digests):
    links=[
      ("graph",data["graph"]["memoria_sha256"],"memory"),
      ("expanded-graph",data["expanded-graph"]["memoria_sha256"],"expanded-memory"),
      ("critica",data["critica"]["inputs"]["memory_sha256"],"expanded-memory"),
      ("critica",data["critica"]["inputs"]["exchange_sha256"],"exchange"),
      ("dialectica",data["dialectica"]["inputs"]["memory_sha256"],"expanded-memory"),
      ("dialectica",data["dialectica"]["inputs"]["critica_sha256"],"critica"),
      ("episteme",data["episteme"]["inputs"]["memory_sha256"],"expanded-memory"),
      ("episteme",data["episteme"]["inputs"]["dialectica_sha256"],"dialectica"),
      ("logica",data["logica"]["episteme_sha256"],"episteme"),
      ("inferentia",data["inferentia"]["logica_sha256"],"logica")]
    for consumer,actual,producer in links:need(actual==digests[producer],"dependency mismatch: "+consumer+" -> "+producer)
    return [{"consumer":c,"producer":p,"sha256":d} for c,d,p in links]
def render(lang,report):
    fr=lang=="fr";tr=lambda a,b:a if fr else b
    other="en" if fr else "fr"
    items=[]
    for name,route,f,e,lf,le in ROUTES:
        items.append(f'<article><h2><a href="../{h(route.format(lang=lang))}">{h(name)}</a></h2><p>{h(tr(f,e))}</p><p>{h(tr(lf,le))}</p></article>')
    stats=report["counts"]
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="Content-Security-Policy" content="default-src \'self\'; style-src \'self\'; script-src \'none\'; object-src \'none\'; base-uri \'none\'"><title>OCULUS XXVII / ORCHESTRATIO</title><link rel="stylesheet" href="../cognitio/style.css"></head><body><main><p class="kicker">LUX FEROX / OCULUS XXVII</p><h1>ORCHESTRATIO<span>.</span></h1><p>{tr("Centre de consultation des modules scientifiques et pédagogiques. Aucun modèle chargé automatiquement.","Scientific and educational module directory. No model loads automatically.")}</p><p>{stats["reports"]} {tr("rapports contrôlés à la construction","reports checked at build time")} · {stats["dependencies"]} {tr("dépendances vérifiées","verified dependencies")}</p><p><a href="{other}.html">{other.upper()}</a> · <a href="../{lang}/">OCULUS</a> · <a href="release.json">{tr("Inventaire JSON","JSON inventory")}</a></p><section>{"".join(items)}</section><footer>{tr("Intégrité de construction, pas disponibilité en temps réel ni certification scientifique. Les modules restent indépendants ; aucune exécution autonome.","Build integrity, not live availability or scientific certification. Modules remain independent; no autonomous execution.")}</footer></main></body></html>'
def build(root,out):
    data={};records=[]
    for spec in SPECS:
        d,r=load(root,spec);data[r["id"]]=d;records.append(r)
    links=verify_links(data,{r["id"]:r["sha256"] for r in records})
    for lang in ("fr","en"):
        for _,route,*_ in ROUTES:need((root/route.format(lang=lang).split("#",1)[0]).exists(),"route missing: "+route)
    report={"schema":"oculus.orchestratio.v1","scope":"Static educational module directory and build-time integrity; no autonomous execution.","reports":records,"dependencies":links,"counts":{"reports":len(records),"dependencies":len(links),"destinations":len(ROUTES)},"promotion":"none"}
    out.mkdir(parents=True,exist_ok=True)
    raw=canonical(report);(out/"release.json").write_bytes(raw)
    (out/"manifest.json").write_bytes(canonical({"schema":"oculus.orchestratio.manifest.v1","sha256":sha(raw),"bytes":len(raw)}))
    for l in ("fr","en"):(out/(l+".html")).write_text(render(l,report),encoding="utf-8")
    print("ORCHESTRATIO_PASS",json.dumps(report["counts"]))
    return report
if __name__=="__main__":build(*map(Path,sys.argv[1:]))
