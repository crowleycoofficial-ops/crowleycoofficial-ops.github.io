"""EXPANSIO I: separate reviewed snapshot, preserving MEMORIA/SEMANTICA I."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import lab_cases

SELECT={
4:("scientométrie identifiants doublons déduplication","scientometrics identifiers duplicates deduplication"),
9:("profilage comptage opérations additions","profiling operation counting additions"),
10:("complexité empirique boucles imbriquées visites","empirical complexity nested loops visits"),
17:("validation croisée régression contrôles indépendants","cross-check regression independent checks"),
18:("traçabilité artefacts empreintes intégrité","traceability artifacts digests integrity"),
20:("provenance relations documentaires versions références","provenance documentary relations versions references")
}
CONCEPTS=[
 ("identifier","Identifiant documentaire","Document identifier",["identifiant stable"],["stable identifier"],["LF-NOT-044-01","LF-NOT-044-03"]),
 ("deduplication","Déduplication","Deduplication",["doublons"],["duplicates"],["LF-NOT-044-02","LF-NOT-060-02"]),
 ("operation-count","Comptage des opérations","Operation count",["nombre d'additions"],["addition count"],["LF-NOT-049-01","LF-NOT-049-02","LF-NOT-049-03"]),
 ("complexity","Complexité empirique","Empirical complexity",["boucles imbriquées"],["nested loops"],["LF-NOT-050-01","LF-NOT-050-02","LF-NOT-050-03"]),
 ("regression","Tests de régression","Regression tests",["contrôles indépendants"],["independent checks"],["LF-NOT-057-01","LF-NOT-057-03"]),
 ("provenance","Provenance documentaire","Documentary provenance",["traçabilité computationnelle"],["computational traceability"],["LF-NOT-058-01","LF-NOT-060-01","LF-NOT-060-03"])
]
RELATIONS=[
 ("deduplication","requires-context","identifier","LF-NOT-044-01","Un identifiant stable permet de distinguer les occurrences d'une même notice.","A stable identifier helps distinguish repeated occurrences of one record."),
 ("identifier","qualifies","version","LF-NOT-044-01","Un identifiant de notice ne démontre pas l'équivalence de versions différentes.","A record identifier does not establish equivalence across versions."),
 ("operation-count","qualifies","complexity","LF-NOT-050-03","Quelques tailles de données ne démontrent pas à elles seules une loi asymptotique.","A few input sizes do not establish an asymptotic law on their own."),
 ("regression","requires-context","validation","LF-NOT-057-01","Une seconde méthode peut contrôler un calcul, sans exclure une erreur commune.","A second method can check a calculation without ruling out a shared error."),
 ("integrity","qualifies","provenance","LF-NOT-058-01","Une empreinte permet de comparer des octets, sans établir l'identité de l'auteur.","A digest permits byte comparison without establishing authorship."),
 ("provenance","requires-context","version","LF-NOT-060-03","Préserver les métadonnées antérieures permet de retrouver la version précédemment citée.","Preserving earlier metadata helps retrieve the previously cited version.")
]
def sha(b):return hashlib.sha256(b).hexdigest()
def load(directory,file):
    raw=(directory/file).read_bytes()
    m=json.loads((directory/"manifest.json").read_text())
    assert sha(raw)==m["sha256"] and len(raw)==m["bytes"]
    return json.loads(raw),m
def write(directory,file,payload,manifest):
    directory.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    (directory/file).write_bytes(raw)
    manifest.update(sha256=sha(raw),bytes=len(raw))
    (directory/"manifest.json").write_text(json.dumps(manifest,sort_keys=True)+"\n")
    return manifest
def build(memory,concepts,out):
    base,m=load(memory,"cards.json"); graph,g=load(concepts,"graph.json")
    assert base["schema"]=="oculus.memoria.v1" and graph["memoria_sha256"]==m["sha256"]
    assert len(base["cards"])==36 and len(graph["nodes"])==16 and len(graph["edges"])==11
    raw=(ROOT/"notes.json").read_bytes()
    notes={n["id"]:n for n in json.loads(raw)["notes"]}
    report=lab_cases.run()
    assert report["passed"]==report["total"]==24
    cards=list(base["cards"])
    for number,keywords in SELECT.items():
        c=report["cases"][number-1];assert c["id"]==f"LF-LAB-{number:03d}" and c["status"]=="PASS"
        note=notes[c["note"]];assert len(note["sections"])==3
        for i,s in enumerate(note["sections"],1):
            cards.append({"id":f"{note['id']}-{i:02d}","document":note["id"],"case":c["id"],
             "title":note["title"],"heading":s["title"],"text":s["text"],"limits":note["limits"],
             "keywords":dict(zip(("fr","en"),keywords)),"path":f"notes/{note['slug']}/#part-{i}",
             "version":note["version"],"date":note["date"],"status":"editorial-synthesis",
             "references":[note["sources"][r-1] for r in s["refs"]],
             "source_sha256":sha(json.dumps(s,ensure_ascii=False,sort_keys=True).encode()),
             "calculation_status":"reproduced-synthetic"})
    ids={c["id"] for c in cards}
    assert len(ids)==len(cards)==54 and cards[:36]==base["cards"]
    mem=write(out/"memory","cards.json",{"schema":"oculus.memoria.v2","scope":"Reviewed public educational notes; 18 additional excerpts, no external full-text ingestion.","cards":cards},
      {"schema":"oculus.memoria.manifest.v2","documents":18,"cards":54,"baseline_sha256":m["sha256"],"notes_sha256":sha(raw),"lab_source_sha256":report["source_sha256"]})
    nodes=list(graph["nodes"])+[{"id":i,"label":{"fr":fr,"en":en},"aliases":{"fr":af,"en":ae},"cards":e} for i,fr,en,af,ae,e in CONCEPTS]
    edges=list(graph["edges"])+[{"from":a,"type":r,"to":b,"evidence":c,"statement":{"fr":fr,"en":en},"status":"curated-interpretation"} for a,r,b,c,fr,en in RELATIONS]
    nids={n["id"] for n in nodes}
    assert len(nids)==len(nodes)==22 and len(edges)==17
    assert all(set(n["cards"])<=ids for n in nodes)
    assert all(e["evidence"] in ids and e["from"] in nids and e["to"] in nids for e in edges)
    write(out/"graph","graph.json",{"schema":"oculus.semantica.v1","scope":"Expanded reviewed conceptual relations; not a causal model.","memoria_sha256":mem["sha256"],"nodes":nodes,"edges":edges},
      {"schema":"oculus.semantica.manifest.v1","concepts":22,"relations":17,"memoria_sha256":mem["sha256"],"baseline_sha256":g["sha256"]})
    # Public collection counts only, kept separate from evidence and training.
    snapshot=json.loads((Path(__file__).parent/"miners_snapshot.json").read_text())
    assert sum(s["total"] for s in snapshot["sources"])==snapshot["total"]
    (out/"miners.json").write_text(json.dumps(snapshot,ensure_ascii=False,sort_keys=True)+"\n")
    print("EXPANSIO_PASS 18 documents, 54 bilingual cards, 22 concepts, 17 relations; original snapshots preserved.")
if __name__=="__main__":
    build(*map(Path,sys.argv[1:]))
