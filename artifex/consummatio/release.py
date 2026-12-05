"""CONSUMMATIO — version inventory of existing educational modules.
Build-time integrity is distinct from release approval and public deployment.
"""
import hashlib,json,sys
from pathlib import Path
from html import escape as h
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"orchestratio"))
from dashboard import SPECS,verify_links,load

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def build(root,out):
    base=root/"orchestratio"
    raw=(base/"release.json").read_bytes()
    m=json.loads((base/"manifest.json").read_text())
    need(m["schema"]=="oculus.orchestratio.manifest.v1" and m["sha256"]==sha(raw) and m["bytes"]==len(raw),"directory integrity")
    directory=json.loads(raw)
    need(directory["schema"]=="oculus.orchestratio.v1" and directory["promotion"]=="none","directory scope")
    records=[];data={}
    for spec in SPECS:
        d,r=load(root,spec);records.append(r);data[r["id"]]=d
    links=verify_links(data,{r["id"]:r["sha256"] for r in records})
    need(directory["reports"]==records and directory["dependencies"]==links,"directory mismatch")
    need(directory["counts"]=={"reports":10,"dependencies":10,"destinations":11},"directory counts")
    counts={
        "reference_passages":len(data["memory"]["cards"]),
        "expanded_passages":len(data["expanded-memory"]["cards"]),
        "expanded_concepts":len(data["expanded-graph"]["nodes"]),
        "expanded_relations":len(data["expanded-graph"]["edges"]),
        "dialectica_cases":len(data["dialectica"]["cases"]),
        "episteme_claims":len(data["episteme"]["claims"]),
        "episteme_events":len(data["episteme"]["events"]),
        "logica_cases":len(data["logica"]["cases"]),
        "inferentia_cases":len(data["inferentia"]["cases"]),
        "metadata_count":data["exchange"]["total"]
    }
    inventory={"schema":"oculus.consummatio.v1","version":"1.0.0","campaign":"XXX","edition":"2026-12-05",
      "status":"build-inventory-only","scope":"Existing public educational and documentary interfaces; no autonomous execution.",
      "directory_sha256":sha(raw),"reports":records+[{"id":"orchestratio","path":"orchestratio/release.json","schema":directory["schema"],"bytes":len(raw),"sha256":sha(raw)}],
      "dependencies":links,"counts":counts,
      "limitations":["No general-purpose factual reasoning engine.","No external publication review or live collection by OCULUS.","Neural ranking is optional and experimental; the adapted model is not promoted.","No energy, device-specific performance or visual/audio quality certification.","Integrity digests are not signatures or scientific validation.","Build inventory does not certify CI success or public deployment."],
      "promotion":"none"}
    out.mkdir(parents=True,exist_ok=True)
    b=canonical(inventory);(out/"release.json").write_bytes(b)
    (out/"manifest.json").write_bytes(canonical({"schema":"oculus.consummatio.manifest.v1","version":"1.0.0","sha256":sha(b),"bytes":len(b)}))
    rows=[
      ("Passages de référence / augmentés","Reference / expanded excerpts",f'{counts["reference_passages"]} / {counts["expanded_passages"]}'),
      ("Concepts / relations augmentés","Expanded concepts / relations",f'{counts["expanded_concepts"]} / {counts["expanded_relations"]}'),
      ("Comparaisons DIALECTICA","DIALECTICA comparisons",counts["dialectica_cases"]),
      ("Affirmations / révisions EPISTEME","EPISTEME claims / revisions",f'{counts["episteme_claims"]} / {counts["episteme_events"]}'),
      ("Exercices LOGICA / INFERENTIA","LOGICA / INFERENTIA exercises",f'{counts["logica_cases"]} / {counts["inferentia_cases"]}'),
      ("Notices MINERS non expertisées (instantané)","MINERS unreviewed records (snapshot)",counts["metadata_count"])]
    for lang in ("fr","en"):
        fr=lang=="fr";tr=lambda a,b:a if fr else b
        other="en" if fr else "fr"
        items="".join(f'<li>{h(tr(f,e))} : {h(str(n))}</li>' for f,e,n in rows)
        page=f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>OCULUS v1.0 / CONSUMMATIO</title><link rel="stylesheet" href="../cognitio/style.css"></head><body><main><p class="kicker">LUX FEROX / OCULUS XXX</p><h1>CONSUMMATIO<span>.</span></h1><h2>OCULUS v1.0.0</h2><p>{tr("Inventaire de la première génération, construit à partir des rapports existants. La disponibilité publique et la validation finale dépendent des workflows GitHub.","First-generation inventory built from existing reports. Public availability and final validation depend on GitHub workflows.")}</p><p><a href="{other}.html">{other.upper()}</a> · <a href="../orchestratio/{lang}.html">ORCHESTRATIO</a> · <a href="release.json">JSON</a> · <a href="manifest.json">SHA-256</a></p><section><h2>{tr("Périmètre de l’édition","Edition scope")}</h2><ul>{items}</ul></section><p>{tr("Onze destinations documentaires ; onze rapports contrôlés, dont l’inventaire ORCHESTRATIO. Aucun moteur autonome, aucune nouvelle collecte, aucun modèle adapté promu. Les démonstrations mathématiques sont pédagogiques.","Eleven documentary destinations; eleven checked reports including ORCHESTRATIO. No autonomous engine, new collection or promoted adapted model. Mathematical demonstrations are educational.")}</p><footer>{tr("Ce manifeste vérifie les octets et les dépendances à la construction, non la vérité scientifique ni la réussite de la publication.","This manifest verifies build-time bytes and dependencies, not scientific truth or successful publication.")}</footer></main></body></html>'
        (out/(lang+".html")).write_text(page,encoding="utf-8")
    print("CONSUMMATIO_PASS",json.dumps({"version":"1.0.0","reports":len(inventory["reports"]),"dependencies":len(links),"counts":counts}))
if __name__=="__main__":build(*map(Path,sys.argv[1:]))
