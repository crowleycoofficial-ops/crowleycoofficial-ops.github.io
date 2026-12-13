"""PERFECTIO: assert cross-artifact consistency, report actual coverage and limits."""
import hashlib
import json
from collections import Counter,defaultdict
from pathlib import Path
import substack_index
import substack_pages

def digest(raw):return hashlib.sha256(raw).hexdigest()
def load(out,name):return json.loads((out/name).read_text(encoding="utf-8"))
def unique(rows,key):
    result={x[key]:x for x in rows}
    if len(result)!=len(rows):raise ValueError("Duplicate "+key)
    return result
def validate_graph(nodes,edges,left,right):
    ids=set(unique(nodes,"id"))
    if any(e[left] not in ids or e[right] not in ids for e in edges):raise ValueError("Dangling graph edge")
def audit(root,out,bodies):
    catalogue=unique(load(out,"substack.json")["articles"],"id")
    corpus=unique(load(out,"substack-corpus.json")["articles"],"id")
    exchange=unique(load(out,"substack-miners.json")["records"],"id")
    assert set(catalogue)==set(corpus)==set(exchange)
    seed=unique(substack_pages.parse_archive((root/"data"/"substack-archive.json").read_bytes()),"id")
    assert set(seed)<=set(bodies)<=set(corpus),"Historical full text missing"
    passages=load(out,"assistant-corpus.json")["passages"]
    by_route=defaultdict(list)
    for p in passages:
        if p["kind"]=="substack":by_route[p["route"]].append(p)
    for ident,row in corpus.items():
        x=exchange[ident]; c=catalogue[ident]
        assert row["url"]==x["source"]==c["url"]
        assert row["title"]==x["title"]==c["title"]
        assert row["coverage"]==x["coverage"]
        assert x["evidence_scope"]=="editorial-only"
        assert x["status"]=="author-editorial-unreviewed"
        assert x["reference_count"]==len(row["references"])
        parts=by_route[row["route"]]
        erratum=row.get("erratum")
        expected=[] if erratum else substack_index.chunks(row["text"])
        if erratum:
            assert row["assistant_scope"]=="correction-only"
            correction=next(p for p in passages if p["id"]==ident)
            assert correction["text"]==erratum["text"] and correction["sources"]==erratum["sources"]
            assert correction["anchor"]=="erratum-"+erratum["id"]
        assert [p["text"]["fr"] for p in parts]==expected
        assert [p["text"]["en"] for p in parts]==expected
        assert all(p["sources"]==[{"title":"Substack — original","url":row["url"]}] for p in parts)
        if ident in bodies:
            assert row["coverage"]=="full-text"
            assert row["text"]==substack_index.extract(bodies[ident])[0]
            assert x["text_sha256"]==digest(row["text"].encode())
        else:
            assert row["coverage"]=="metadata" and not row["text"] and x["text_sha256"] is None
        for l in ("fr","en"):
            html=(out/l/row["route"]/"index.html").read_text(encoding="utf-8")
            assert ('class="substack-article"' in html)==(ident in bodies)
            if erratum:
                assert 'id="erratum-'+erratum["id"]+'"' in html
    bib=load(out,"substack-bibliotheca.json")
    validate_graph(bib["nodes"],bib["edges"],"from","to")
    graph=load(out,"substack-convergentia.json")
    validate_graph(graph["records"],graph["relations"],"source","target")
    media=load(out,"substack-media.json")
    assert set(unique(media["images"],"source"))=={url for x in corpus.values() for url in x["images"]}
    local_bytes=0; local_count=0
    for m in media["images"]:
        if m["status"]=="archived":
            path=out/m["path"]; assert path.resolve().is_relative_to((out/"substack-media").resolve())
            raw=path.read_bytes();assert len(raw)==m["bytes"] and digest(raw)==m["sha256"]
            local_bytes+=len(raw);local_count+=1
        else:assert m["status"]=="external-reference"
    assert local_bytes==media["total_bytes"]
    pdfs={}
    for n in bib["nodes"]:
        for p in n.get("archived_documents",[]):
            path=out/p["path"];assert path.resolve().is_relative_to((out/"technical-library").resolve())
            raw=path.read_bytes();assert digest(raw)==p["sha256"] and len(raw)==p["bytes"]
            pdfs[p["sha256"]]=p["bytes"]
    propagation=load(out,"substack-propagatio.json")
    assert propagation["feed_records"]==len(corpus)
    report={"schema":"lf.substack.perfectio.v1","scope":"Build integrity; no guarantee of search indexing, external reachability or scientific validation.",
            "checks":"passed","historical_articles":len(seed),"records":len(corpus),"full_text":len(bodies),"metadata_only":len(corpus)-len(bodies),
            "oculus_substack_passages":sum(map(len,by_route.values())),"oculus_total_passages":len(passages),
            "miners_exchange_records":len(exchange),"miners_remote_ingestion":"not-verified-by-site-build",
            "bibliotheca_nodes":len(bib["nodes"]),"bibliotheca_edges":len(bib["edges"]),
            "reference_verification":dict(Counter(n.get("verification",{}).get("state","not-applicable") for n in bib["nodes"] if n.get("urls"))),
            "convergence":graph["counts"],"images_referenced":len(media["images"]),"images_archived":local_count,"image_bytes":local_bytes,
            "approved_pdf_matches":len(pdfs),"topic_pages":propagation["topic_pages"],"mirror_pages":propagation["mirror_pages"],
            "external_document_download":"not-configured","social_posting":"not-configured"}
    (out/"substack-perfectio.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("SUBSTACK PERFECTIO:",json.dumps(report,ensure_ascii=False))
    return report
