"""Site-specific semantic contract, not universal Schema.org certification."""
import hashlib,json,re,sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
from audit_generated_inventory import generated_base

BASE="https://crowleycoofficial-ops.github.io/"
BAD="0009-0004-1848-870X"

class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.collect=None
        self.docs=[]
    def handle_starttag(self,tag,attrs):
        if tag=="script" and dict(attrs).get("type")=="application/ld+json":self.collect=[]
    def handle_data(self,data):
        if self.collect is not None:self.collect.append(data)
    def handle_endtag(self,tag):
        if tag=="script" and self.collect is not None:
            self.docs.append(json.loads("".join(self.collect)))
            self.collect=None

def walk(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from walk(v)
    elif isinstance(x,list):
        for v in x:yield from walk(v)

def private_audit_path(path):
    parts=path.lower().split("/")
    return any(re.search(r"(?:^|[-_.])conservatio(?:$|[-_.])",p) or p.startswith("auctoritas-i-ix-dossier") or p=="candidate-files.json" or p in ("conservation-register.json","conservation-register.csv") for p in parts)

def selftest():
    assert private_audit_path("AUCTORITAS-VI-B-CONSERVATIO-PRIVE.zip")
    assert private_audit_path("conservatio/originals/document.pdf")
    assert private_audit_path("conservation-register.json")
    assert not private_audit_path("fr/notes/conservation-integrite-numerique/index.html")
    assert not private_audit_path("en/craft/living-heritage/conservation-patrimoine-scientifique/index.html")
    assert not private_audit_path("fr/notes/conservation-cuirs/index.html")

def audit(root):
    selftest()
    root=Path(root)
    base=generated_base(root)
    failures=[]
    checked=0
    author_ids=set()
    # Full generated-tree scan for the known incorrect ORCID in structured data.
    for f in root.rglob("*.html"):
        markup=f.read_text(encoding="utf-8")
        historical=f.relative_to(root).as_posix() in {l+"/notes/substack/substack-e6a5a63c376ff510e4d4/index.html" for l in ("fr","en")}
        if BAD.lower() in markup.lower() and not (historical and 'data-identity-correction="orcid-conflict"' in markup):
            failures.append([str(f),"known_conflicting_orcid_in_markup"])
        p=Parser();p.feed(markup)
        for d in p.docs:
            for n in walk(d):
                if n.get("@type")=="Person" and n.get("name")=="François Mathieu":
                    if n.get("@id"):author_ids.add(n["@id"])
                if BAD.lower() in json.dumps(n.get("sameAs",[])).lower():
                    failures.append([str(f),"known_conflicting_orcid"])
    selected=["index.html"]+[f"{l}/{r}index.html" for l in ("fr","en") for r in ("","about/","library/","research/publications/","research/civilizational-cognitive-war/","ai/assistant/","books/daemon/","books/rocket-beast-complex/","books/agency-wars/","books/blood-to-spectacle/")]
    for rel in selected:
        f=root/rel;p=Parser();p.feed(f.read_text(encoding="utf-8"))
        docs=[d for d in p.docs if d.get("@context")=="https://schema.org"]
        if not docs:failures.append([rel,"missing_context"]);continue
        nodes=[n for d in docs for n in d.get("@graph",[]) if isinstance(n,dict)]
        persons=[n for n in nodes if n.get("@type")=="Person" and n.get("name")=="François Mathieu"]
        if len(persons)!=1 or persons[0].get("@id")!=base+"#author" or not persons[0].get("url"):
            failures.append([rel,"canonical_author_missing_or_duplicate"])
        if persons and set(persons[0].get("sameAs", [])) != {"https://orcid.org/0009-0008-9301-9793", "https://github.com/crowleycoofficial-ops"}:
            failures.append([rel,"personal_identity_equivalence_contract"])
        orgs=[n for n in nodes if n.get("@type")=="Organization" and n.get("@id")==base+"#organization"]
        sites=[n for n in nodes if n.get("@type")=="WebSite"]
        if len(orgs)!=1 or orgs[0].get("name")!="Lux Ferox" or orgs[0].get("url")!=base or orgs[0].get("founder")!={"@id":base+"#author"} or orgs[0].get("sameAs")!=["https://www.facebook.com/LuxFerox/"]:
            failures.append([rel,"organization_identity_contract"])
        if len(sites)!=1 or sites[0].get("@id")!=base+"#website" or sites[0].get("publisher")!={"@id":base+"#organization"}:
            failures.append([rel,"website_publisher_contract"])
        if persons and (persons[0].get("mainEntityOfPage")!={"@id":base+"fr/about/#page"} or not persons[0].get("description")):
            failures.append([rel,"identitas_author_profile_reference"])
        if orgs and not orgs[0].get("description"):
            failures.append([rel,"identitas_organization_description"])
        if rel.endswith("/about/index.html"):
            page_url=base+rel.removesuffix("index.html")
            profiles=[n for n in nodes if n.get("@type")=="ProfilePage"]
            if len(profiles)!=1 or profiles[0].get("@id")!=page_url+"#page" or profiles[0].get("url")!=page_url or profiles[0].get("mainEntity")!={"@id":base+"#author"}:
                failures.append([rel,"identitas_profile_page_contract"])
            if 'id="identitas"' not in f.read_text(encoding="utf-8"):
                failures.append([rel,"identitas_visible_identity_section_missing"])
            expected={base+"#lux-ferox-brand":"Lux Ferox",base+"#craft-identity":"Atelier Lux Ferox",base+"#research-label-1":"Lux Ferox Independent Research",base+"#research-label-2":"Lux Ferox Research Collective"}
            actual={n.get("@id"):n.get("name") for n in nodes if n.get("@id") in expected}
            if actual!=expected:
                failures.append([rel,"identitas_label_contract"])
        if rel.endswith("/library/index.html"):
            entries=json.loads((root/"technical-library/index.json").read_text(encoding="utf-8"))["entries"]
            expected={base+"technical-library/"+e["sha256"]+"/original.pdf#document" for e in entries}
            actual=[n for n in nodes if n.get("@type")=="DigitalDocument"]
            if {n.get("@id") for n in actual}!=expected or len(actual)!=len(expected):
                failures.append([rel,"library_document_identity_contract"])
            if any(not (root/"technical-library"/e["sha256"]/"original.pdf").is_file() for e in entries):
                failures.append([rel,"library_document_file_missing"])
            collections=[n for n in nodes if n.get("@type")=="CollectionPage"]
            if len(collections)!=1 or {x.get("item",{}).get("@id") for x in collections[0].get("mainEntity",{}).get("itemListElement",[])}!=expected:
                failures.append([rel,"library_collection_contract"])
        if "/books/" in rel:
            editions=[n for d in docs for n in walk(d) if n.get("exampleOfWork")]
            if not editions:failures.append([rel,"missing_editions"])
            for n in editions:
                if n.get("sameAs"):failures.append([rel,"unverified_edition_sameAs"])
                for key in ("@id","name","inLanguage","author","url"):
                    if not n.get(key):failures.append([rel,"edition_missing_"+key])
        if "research/publications/" in rel:
            works=[n for n in nodes if n.get("@type") in ("CreativeWork","ScholarlyArticle")]
            if len(works)!=17:failures.append([rel,"research_count",len(works)])
            if len({n.get("@id") for n in works})!=len(works):failures.append([rel,"research_id_collision"])
            for n in works:
                if not n.get("name") or not n.get("url") or not n.get("version"):failures.append([rel,"research_fields"])
                if "identifier" in n and n.get("@type")!="ScholarlyArticle":failures.append([rel,"candidate_identifier_promoted"])
        if "/ai/assistant/" in rel and not any(n.get("@type")=="SoftwareApplication" and n.get("@id")==base+"#oculus" for n in nodes):failures.append([rel,"oculus_missing"])
        checked+=1
    if author_ids!={base+"#author"}:failures.append(["site","author_ids",sorted(author_ids)])
    # Existing archive admission is authoritative for PDFs; this checks audit-package leakage.
    private_paths=[f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file() and private_audit_path(f.relative_to(root).as_posix())]
    if private_paths:failures.append(["site","private_audit_paths",private_paths])
    # Exact digests of the two unapproved recovered candidate PDFs. The SSRN file
    # is governed separately by technical-library admission; do not ban it by guess.
    forbidden={"73954d7075d0878699cdb34d6c0c37a50f9d13b6808f0e8ca6630c82bc18bce9","4f2a43c0aa2255717dc1c4f8d5f7b0d44c0af2aba0787ccf3b19209eb82cef26"}
    # Scan all published files of the exact candidate sizes, regardless of extension.
    for path in root.rglob("*"):
        if path.is_file() and path.stat().st_size in (337801,299193):
            if hashlib.sha256(path.read_bytes()).hexdigest() in forbidden:
                failures.append([str(path),"unapproved_candidate_bytes"])
    return {"scope":"site-specific generated structured-data checks; not full Schema.org validation","selected_pages":checked,"author_ids":sorted(author_ids),"private_audit_paths":private_paths,"failures":failures}

if __name__=="__main__":
    report=audit(sys.argv[1])
    print("PUBLIC_SEMANTICS",json.dumps(report,ensure_ascii=False))
    if report["failures"]:sys.exit(1)
