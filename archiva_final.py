"""Final public archive consistency audit; no acquisition or evidence inference."""
import json
from archiva_publica import validate as validate_sources
from archiva_provenance import load
from archiva_acquisition import inspect
from archiva_catalogue import build
from archiva_exchange import project

def require(ok,message):
    if not ok:raise ValueError(message)
def read(out,name):
    return json.loads((out/name).read_text(encoding="utf-8"))
def audit(root,out):
    sources=validate_sources(read(out,"archiva-publica-sources.json"))
    require(sources==validate_sources(read(root/"data","archiva-publica-sources.json")),"Source registry mismatch")
    registry=load(root);acquisition,states=inspect(root)
    require(read(out,"archiva-publica-acquisition.json")==acquisition,"Acquisition mismatch")
    provenance=read(out,"archiva-publica-provenance.json")
    expected={k:sum(r["decision"]==k for r in registry.values()) for k in ("approved","reference-only","revoked")}
    require(provenance["counts"]==expected,"Provenance counts mismatch")
    catalogue=read(out,"archiva-publica-catalogue.json")
    require(catalogue==build(root,out,sources),"Catalogue mismatch")
    exchange=read(out,"archiva-publica-exchange.json")
    require(exchange==project(catalogue),"Exchange mismatch")
    for lang in ("fr","en"):
        html=(out/lang/"archives"/"publica"/"index.html").read_text(encoding="utf-8")
        require(html.count("data-archive-record ")==len(catalogue["records"]),"Catalogue page count mismatch")
        require("data-archive-catalogue" in html and "archiva-catalogue.js" in html,"Missing catalogue interface")
    return dict(schema="lf.archiva-publica.final-audit.v1",checks="passed",institutional_sources=len(sources["sources"]),
                registry_records=len(registry),public_notices=len(catalogue["records"]),
                preserved_originals=acquisition["counts"]["preserved-exact"],preserved_bytes=acquisition["preserved_bytes"],
                exchange_records=len(exchange["records"]),exchange_scope="metadata-only",pages=2,
                acquisition_status="originals-present" if acquisition["counts"]["preserved-exact"] else "no-originals-preserved",
                scope="Build consistency only; no proof of legal rights, document authenticity, remote import or live deployment.")
def publish(root,out):
    r=audit(root,out)
    (out/"archiva-publica-final.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("ARCHIVA_FINAL_PASS",r["public_notices"],r["preserved_originals"],r["exchange_records"])
    return r
