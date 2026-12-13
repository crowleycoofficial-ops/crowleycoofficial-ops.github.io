"""Cross-platform catalogue: preserve source records and edition boundaries."""
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from html import escape as h
import substack_bibliotheca as bib

def norm_title(value):
    return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",value).casefold()))
def doi_id(value):
    value=(value or "").strip()
    if value.lower().startswith("https://doi.org/"):return bib.identifier(value)
    return "doi:"+value.lower() if bib.DOI.fullmatch(value) else None

def build(rows,research,books,bibliotheca,pdf_index,passages):
    records={}; relations=set(); by_id=defaultdict(set); by_title=defaultdict(set)
    def add(key,kind,title,platform,route="",anchor="",source="",identifiers=(),coverage="metadata",version=None):
        ids=sorted({x for x in identifiers if x})
        if key in records:raise ValueError("Duplicate record "+key)
        records[key]=dict(id=key,kind=kind,title=title,platform=platform,route=route,anchor=anchor,source=source,identifiers=ids,coverage=coverage,version=version)
        for ident in ids:by_id[ident].add(key)
        titles=title.values() if isinstance(title,dict) else [title]
        for name in titles:
            text=norm_title(name)
            if len(text)>=35:by_title[text].add(key)
    def edge(a,b,kind,evidence):
        if a!=b:relations.add((a,b,kind,evidence))
    count=defaultdict(int)
    for p in passages:
        count[p["route"]]+=1
    for x in rows:
        add(x["id"],"article",x["title"],"substack",x["route"],source=x["url"],identifiers=["url:"+hashlib.sha256(x["url"].encode()).hexdigest()],coverage=x["coverage"])
        records[x["id"]]["oculus_passages"]=count[x["route"]]
        records[x["id"]]["topics"]=x["topics"]
        if erratum:=x.get("erratum"):
            records[x["id"]]["erratum"]=erratum
        records[x["id"]]["miners_exchange_id"]=x["id"]
    for p in research["publications"]:
        key="publication:"+p["id"]; ident=doi_id(p.get("doi")); loc=bib.identifier(p["source"])
        add(key,"publication",p["title"],"ssrn" if loc and loc.startswith("ssrn:") else "zenodo-index" if not ident else "research-catalogue",p.get("detail_route","research/publications"),"" if p.get("detail_route") else p["id"],p["source"],[ident,loc],version=p["version"])
    for book in books:
        key="book:"+book["slug"]
        add(key,"book",book["title"],"book-catalogue","books/"+book["slug"],coverage="catalogue")
        # ISBN/ASIN remain edition identifiers, not identifiers for the whole work.
        for locale,edition in sorted(book.get("editions",{}).items()):
            if not isinstance(edition,dict):continue
            ids=[]
            for field in ("isbn","asin"):
                val=edition.get(field)
                if isinstance(val,str) and val.strip():ids.append(field+":"+re.sub(r"[\s-]+","",val).upper())
            if not ids:continue
            ek=key+":"+locale
            add(ek,"book-edition",book["title"].get(locale,book["title"].get("en",book["title"].get("fr"))),"book-catalogue","books/"+book["slug"],identifiers=ids,coverage="catalogue")
            edge(ek,key,"edition-of","catalogue-edition")
    for p in pdf_index["entries"]:
        digest=p["sha256"]
        for i,m in enumerate(p["records"]):
            key="pdf:"+digest+":"+str(i+1)
            add(key,"approved-pdf",m["title"],"technical-library",source=m["provenance"],identifiers=["sha256:"+digest,bib.identifier(m["provenance"])],coverage="archived-pdf",version=m.get("version"))
            records[key]["asset"]="technical-library/"+digest+"/original.pdf"
            work=m.get("work_id")
            if work and "publication:"+work in records:edge(key,"publication:"+work,"declared-edition-of","approved-work-id")
    for n in bibliotheca["nodes"]:
        if n["id"] in records:continue
        if not n.get("urls"):continue
        ident=n["id"]; verification=n.get("verification",{})
        ids=[ident] if ident.startswith(("doi:","zenodo:","arxiv:","ssrn:")) else []
        # An API-confirmed DOI is a strong shared identifier, not a title guess.
        if verification.get("state")=="identifier-resolved":ids.append(doi_id(verification.get("doi")))
        add(ident,"reference",verification.get("title") or n["urls"][0],"reference",source=n["urls"][0],identifiers=ids)
        records[ident]["verification_state"]=verification.get("state","not-yet-checked")
    for e in bibliotheca["edges"]:
        if e["from"] in records and e["to"] in records:edge(e["from"],e["to"],e["relation"],"substack-bibliotheca")
    for ident,keys in sorted(by_id.items()):
        members=sorted(keys)
        for i,a in enumerate(members):
            for b in members[i+1:]:edge(a,b,"same-identifier",ident)
    # Exact title matches remain review candidates, never automatic identity merges.
    for title,keys in sorted(by_title.items()):
        members=sorted(keys)
        for i,a in enumerate(members):
            for b in members[i+1:]:
                if records[a]["platform"]!=records[b]["platform"] and not set(records[a]["identifiers"])&set(records[b]["identifiers"]):edge(a,b,"title-match-candidate","normalized-exact-title")
    # Group only strong shared identifiers. Never merge by title or a citation.
    groups=[dict(identifier=k,members=sorted(v)) for k,v in sorted(by_id.items()) if len(v)>1]
    result=dict(schema="lf.substack.convergentia.v1",scope="Editorial/bibliographic graph; source records and versions retained, no scientific validation or evidence promotion.",
                records=[records[k] for k in sorted(records)],identifier_groups=groups,relations=[dict(source=a,target=b,type=c,evidence=d) for a,b,c,d in sorted(relations)])
    result["counts"]=dict(records=len(records),relations=len(relations),shared_identifiers=len(groups),title_candidates=sum(e[2]=="title-match-candidate" for e in relations))
    return result

def publish(out,rows,research,books,bibliotheca,passages):
    pdf=json.loads((out/"technical-library"/"index.json").read_text(encoding="utf-8"))
    data=build(rows,research,books,bibliotheca,pdf,passages)
    (out/"substack-convergentia.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("SUBSTACK CONVERGENTIA:",data["counts"])
    return data

def render(l,data,d,local):
    import editorial_language
    fr=l=="fr"; tr=lambda a,b:a if fr else b
    c=data["counts"]; rec={r["id"]:r for r in data["records"]}
    parts=[f'<p class="scope-note">{tr("Les identifiants communs rapprochent des notices sans fusionner les éditions. Les titres identiques sont des candidats à contrôler.","Shared identifiers connect records without merging editions. Identical titles are review candidates.")}</p>',
           f'<p>{c["records"]} {tr("notices","records")} · {c["relations"]} {tr("relations","relations")} · {c["shared_identifiers"]} {tr("identifiants partagés","shared identifiers")}</p>',
           f'<p><a href="{h(local(d,"substack-convergentia.json"))}">JSON</a> · <a href="{h(local(d,l+"/ai/assistant"))}">OCULUS</a> · <a href="{h(local(d,l+"/miners"))}">MINERS</a> · <a href="{h(local(d,l+"/library"))}">{tr("Bibliothèque","Library")}</a></p>']
    def item(key):
        x=rec[key]; title=x["title"]
        if isinstance(title,dict):title=title.get(l) or title.get("en") or title.get("fr")
        if x["route"]:href=local(d,l+"/"+x["route"])+("#"+x["anchor"] if x["anchor"] else "")
        elif x.get("asset"):href=local(d,x["asset"])
        else:href=x["source"]
        if x["platform"] == "substack":
            return f'<a href="{h(href)}">{editorial_language.title_markup(x)}</a> · {editorial_language.label(l,x)}' if href else h(title)
        return f'<a href="{h(href)}">{h(title)}</a> · {h(x["platform"])}' if href else h(title)
    parts.append(f'<section class="section"><h2>{tr("Identifiants partagés","Shared identifiers")}</h2>')
    for group in data["identifier_groups"]:
        parts.append(f'<article class="card"><h3>{h(group["identifier"])}</h3><ul>'+''.join('<li>'+item(k)+'</li>' for k in group["members"])+'</ul></article>')
    parts.append(f'<h2>{tr("Titres à rapprocher manuellement","Titles for manual review")}</h2><ul>')
    for e in data["relations"]:
        if e["type"]=="title-match-candidate":parts.append('<li>'+item(e["source"])+' ↔ '+item(e["target"])+'</li>')
    return ''.join(parts)+'</ul></section>'
