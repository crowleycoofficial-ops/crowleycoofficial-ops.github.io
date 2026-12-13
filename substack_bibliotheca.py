"""Bibliographic inventory: explicit identifiers, typed links, bounded verification.
No claim of peer review or scientific validity follows from identifier resolution.
"""
import concurrent.futures
import hashlib
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html import escape as h
from urllib.parse import quote, unquote, urlsplit

import substack_full
import substack_pages
import substack_index

DOI=re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+",re.I)
LIMIT=2*1024*1024
CHECK_HOSTS={"doi.org","dx.doi.org","zenodo.org","www.zenodo.org","arxiv.org","www.arxiv.org","ssrn.com","papers.ssrn.com","www.ssrn.com","openreview.net","aclanthology.org","pmc.ncbi.nlm.nih.gov","pubmed.ncbi.nlm.nih.gov"}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def identifier(url):
    p=urlsplit(url); host=(p.hostname or "").lower(); path=unquote(p.path)
    if host in {"doi.org","dx.doi.org"} and DOI.fullmatch(path.lstrip("/")):
        return "doi:"+path.lstrip("/").lower()
    if host in {"zenodo.org","www.zenodo.org"}:
        m=re.match(r"/(?:records?|api/records)/(\d+)(?:/|$)",path)
        if m:return "zenodo:"+m[1]
    if host in {"arxiv.org","www.arxiv.org","export.arxiv.org"}:
        m=re.fullmatch(r"/(?:abs|pdf|html)/((?:\d{4}\.\d{4,5}|[a-z.-]+/\d{7})(?:v\d+)?)(?:\.pdf)?/?",path,re.I)
        if m:return "arxiv:"+m[1]
    if host in {"ssrn.com","papers.ssrn.com","www.ssrn.com"}:
        m=re.search(r"(?:^|&)abstract_id=(\d+)(?:&|$)",p.query,re.I)
        if m:return "ssrn:"+m[1]
    return None
def node_id(url):
    return identifier(url) or "url:"+hashlib.sha256(url.encode()).hexdigest()[:24]
def inventory(rows):
    nodes={}; edges=[]
    for row in rows:
        article=row["id"]
        nodes[article]={"id":article,"kind":"article","title":row["title"],"url":row["url"],"route":row["route"]}
        if erratum:=row.get("erratum"):
            nodes[article]["erratum"]=erratum
        for ref in row["references"]:
            u=ref["url"]; ident=node_id(u)
            n=nodes.setdefault(ident,{"id":ident,"kind":ref["kind"],"urls":[]})
            if u not in n["urls"]:n["urls"].append(u)
            edges.append({"from":article,"to":ident,"relation":"links-to"})
        # Also capture bare DOI strings; never infer a citation from a topic alone.
        for m in DOI.finditer(row["text"]):
            doi=m.group().rstrip(".,;:)")
            if not DOI.fullmatch(doi):continue
            ident="doi:"+doi.lower()
            n=nodes.setdefault(ident,{"id":ident,"kind":"doi","urls":[]})
            u="https://doi.org/"+doi
            if u not in n["urls"]:n["urls"].append(u)
            edges.append({"from":article,"to":ident,"relation":"mentions-identifier"})
        for book in row["related_books"]:
            ident="book:"+book
            nodes.setdefault(ident,{"id":ident,"kind":"book","route":"books/"+book})
            edges.append({"from":article,"to":ident,"relation":"thematic-association"})
        for pub in row["matched_publications"]:
            ident="publication:"+pub
            nodes.setdefault(ident,{"id":ident,"kind":"publication","route":"research/publications","anchor":pub})
            edges.append({"from":article,"to":ident,"relation":"matched-identifier"})
    uniq={(e["from"],e["to"],e["relation"]):e for e in edges}
    return sorted(nodes.values(),key=lambda x:x["id"]),[uniq[k] for k in sorted(uniq)]
def request(url,method="GET"):
    req=urllib.request.Request(url,method=method,headers={"User-Agent":"LuxFeroxBibliotheca/1.0","Accept":"application/json, */*;q=0.1"})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=5) as r:
            raw=r.read(LIMIT+1) if method=="GET" else b""
            if len(raw)>LIMIT:raise ValueError("Oversized metadata")
            return r.status,raw
    except urllib.error.HTTPError as e:return e.code,b""
def check(node):
    ident=node["id"]; now=datetime.now(timezone.utc).isoformat()
    result={"id":ident,"checked_at":now,"state":"unverified"}
    try:
        if ident.startswith("doi:"):
            doi=ident[4:]; encoded=quote(doi,safe="/")
            code,raw=request("https://api.crossref.org/works/"+encoded)
            result.update(provider="crossref",http=code)
            if code==200:
                m=json.loads(raw)["message"]
                if m.get("DOI","").lower()!=doi:raise ValueError("DOI mismatch")
                result.update(state="identifier-resolved",title=(m.get("title") or [""])[0],type=m.get("type"),metadata_sha256=hashlib.sha256(raw).hexdigest())
                return result
            code,raw=request("https://api.datacite.org/dois/"+encoded)
            result.update(provider="datacite",http=code)
            if code==200:
                m=json.loads(raw)["data"]["attributes"]
                if m.get("doi","").lower()!=doi:raise ValueError("DOI mismatch")
                result.update(state="identifier-resolved",title=next((x.get("title","") for x in m.get("titles",[])),""),metadata_sha256=hashlib.sha256(raw).hexdigest())
                return result
            result["state"]="unresolved";return result
        if ident.startswith("zenodo:"):
            rid=ident.split(":",1)[1]
            code,raw=request("https://zenodo.org/api/records/"+rid)
            result.update(provider="zenodo",http=code)
            if code==200:
                m=json.loads(raw)
                if str(m.get("id"))!=rid:raise ValueError("Record mismatch")
                result.update(state="identifier-resolved",title=m.get("metadata",{}).get("title",""),doi=m.get("doi"),metadata_sha256=hashlib.sha256(raw).hexdigest())
                return result
            result["state"]="unresolved";return result
        if ident.startswith("ssrn:"):
            code,_=request("https://papers.ssrn.com/sol3/papers.cfm?abstract_id="+ident.split(":",1)[1],"HEAD")
            result.update(provider="ssrn",http=code,state="reachable" if 200<=code<300 else "redirect" if 300<=code<400 else "not-found" if code in (404,410) else "access-limited" if code in (401,403,405,429) else "unverified")
            return result
        u=node.get("urls",[""])[0];p=urlsplit(u)
        if p.scheme!="https" or p.netloc not in CHECK_HOSTS or p.query or p.fragment:
            result["state"]="not-probed";return result
        code,_=request(u,"HEAD")
        result.update(http=code,state="reachable" if 200<=code<300 else "redirect" if 300<=code<400 else "not-found" if code in (404,410) else "access-limited" if code in (401,403,405,429) else "unverified")
    except (OSError,ValueError,TypeError,KeyError) as error:result.update(state="check-failed",error=type(error).__name__)
    return result
def load_checks(root):
    p=root/".bibliotheca-cache"/"checks.json"
    if not p.exists():return {}
    v=json.loads(p.read_text(encoding="utf-8"))
    return {x["id"]:x for x in v if isinstance(x,dict) and isinstance(x.get("id"),str)}
def refresh(root):
    records=substack_pages.load(root);bodies=substack_full.load(root,records)
    rows=substack_index.build(records,bodies,{"publications":[]},[])
    nodes,_=inventory(rows); checks=load_checks(root)
    candidates=[x for x in nodes if x["id"].startswith(("doi:","zenodo:","arxiv:","ssrn:")) or any(urlsplit(u).netloc in CHECK_HOSTS for u in x.get("urls",[]))]
    # Round-robin oldest checks first; bounded network budget, no arbitrary external fetches.
    candidates.sort(key=lambda x:(checks.get(x["id"],{}).get("checked_at",""),0 if x["id"].startswith(("doi:","zenodo:","ssrn:")) else 1,x["id"]))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for x in pool.map(check,candidates[:32]):checks[x["id"]]=x
    p=root/".bibliotheca-cache"/"checks.json";p.parent.mkdir(exist_ok=True)
    tmp=p.with_suffix(".tmp");tmp.write_text(json.dumps(list(checks.values()),ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(p)
def approved_pdf_links(out):
    """Reuse only existing, explicitly approved editions with exact source identifiers."""
    path=out/"technical-library"/"index.json"
    if not path.exists():return {}
    result={}
    for entry in json.loads(path.read_text(encoding="utf-8"))["entries"]:
        digest=entry["sha256"]
        if not re.fullmatch(r"[a-f0-9]{64}",digest):continue
        rel="technical-library/"+digest+"/original.pdf"
        p=out/rel
        if not p.is_file():continue
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError("Approved PDF digest mismatch")
        for record in entry["records"]:
            if record.get("publication_status")!="approved" or record.get("approved_sha256")!=digest:continue
            u=record.get("provenance","")
            if not u.startswith("https://"):continue
            ident=node_id(u)
            result.setdefault(ident,[]).append({"path":rel,"sha256":digest,"bytes":len(raw),"title":record["title"],"license":record["license"],"source":u})
    return result
def publish(root,out,rows):
    nodes,edges=inventory(rows); checks=load_checks(root); archives=approved_pdf_links(out)
    for n in nodes:
        if n.get("urls"):
            n["verification"]=checks.get(n["id"],{"state":"not-yet-checked"})
            n["archived_documents"]=archives.get(n["id"],[])
    result={"schema":"lf.bibliotheca.v1","scope":"References and typed links; identifier resolution is not scientific validation.","nodes":nodes,"edges":edges}
    (out/"substack-bibliotheca.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("BIBLIOTHECA:",len(nodes),"nodes;",len(edges),"typed edges")
    return result
def render(l,data,d,local):
    import editorial_language
    fr=l=="fr"; nodes={n["id"]:n for n in data["nodes"]}; inbound={}
    for e in data["edges"]:inbound.setdefault(e["to"],set()).add(e["from"])
    refs=[n for n in nodes.values() if n.get("urls")]
    intro=("Les liens et identifiants sont inventoriés sans préjuger de la qualité des publications. Un lien non contrôlé ou inaccessible n’est pas déclaré mort." if fr else "Links and identifiers are inventoried without assessing scientific quality. Unchecked or inaccessible links are not declared dead.")
    parts=[f'<p class="scope-note">{h(intro)}</p><p><a href="{h(local(d,"substack-bibliotheca.json"))}">JSON · {len(nodes)} / {len(data["edges"])}</a> · <a href="{h(local(d,l+"/library"))}">{"Bibliothèque des PDF autorisés" if fr else "Approved PDF library"}</a></p>']
    labels={"identifier-resolved":("Identifiant résolu","Identifier resolved"),"reachable":("Accessible","Reachable"),"redirect":("Redirection","Redirect"),"not-found":("HTTP 404/410","HTTP 404/410"),"access-limited":("Accès limité","Access limited"),"unresolved":("Non résolu","Unresolved"),"not-probed":("Non interrogé","Not probed"),"not-yet-checked":("Non contrôlé","Not checked"),"check-failed":("Échec du contrôle","Check failed"),"unverified":("Non vérifié","Unverified")}
    parts.append('<section class="section"><label for="filter">'+("Filtrer les références" if fr else "Filter references")+'</label><input id="filter" type="search" data-filter><div class="grid">')
    for n in refs:
        v=n["verification"]; state=v["state"]; title=v.get("title") or n["id"] if not n["id"].startswith("url:") else v.get("title") or n["urls"][0]
        back=" · ".join(f'<a href="{h(local(d,l+"/"+nodes[a]["route"]))}">{editorial_language.title_markup(nodes[a])}</a> · {editorial_language.label(l,nodes[a])}' for a in sorted(inbound.get(n["id"],[])) if nodes[a]["kind"]=="article")
        copies="".join(f'<p><a href="{h(local(d,a["path"]))}">{"PDF archivé" if fr else "Archived PDF"} · {h(a["title"])}</a></p>' for a in n.get("archived_documents",[]))
        parts.append(f'<article class="card"><span class="kicker">{h(n["kind"])} · {h(labels.get(state,(state,state))[0 if fr else 1])}</span><h2><a href="{h(n["urls"][0])}">{h(title)}</a></h2>{copies}<p>{back}</p></article>')
    return "".join(parts)+"</div></section>"

if __name__=="__main__":
    if sys.argv[1:]!=["--refresh"]:raise SystemExit("Usage: substack_bibliotheca.py --refresh")
    refresh(pathlib.Path(__file__).parent)
