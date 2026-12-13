"""Documentary indexing of public author-approved articles; no evidence promotion."""
import hashlib
import editorial_language
import json
import re
import unicodedata
from html import escape as h
from html.parser import HTMLParser
from urllib.parse import urlsplit

TOPICS={
 "ai":("Intelligence artificielle","Artificial intelligence",r"\b(agi|artificial intelligence|intelligence artificielle|algorithm\w*|algorith\w*|neural|neuronal\w*)\b"),
 "uap":("Phénomènes aérospatiaux","Aerospace phenomena",r"\b(uap|uaps|ovni|osni|uso|aaro|aerospatial\w*|aerospace)\b"),
 "history":("Histoire et anthropologie","History and anthropology",r"\b(histoire|history|anthropolog\w*|mytholog\w*|antiquit\w*|archaeolog\w*|archeolog\w*)\b"),
 "craft":("Artisanat et patrimoine","Craft and heritage",r"\b(fouet\w*|whip\w*|forge\w*|blacksmith\w*|craft\w*|artisan\w*|coutel\w*|bladesmith\w*)\b"),
 "science":("Sciences et ingénierie","Science and engineering",r"\b(physic\w*|physiqu\w*|quantum|quantiqu\w*|thermodynam\w*|mathemat\w*|engineering|ingenierie)\b"),
 "society":("Institutions et société","Institutions and society",r"\b(institution\w*|governance|gouvernance|politic\w*|politiqu\w*|geopolit\w*|societ\w*|cognitive warfare|guerre cognitive)\b"),
 "publishing":("Publications et édition","Publishing",r"\b(zenodo|ssrn|preprints?|prepublication\w*|livres?|books?|bibliograph\w*)\b"),
 "other":("Autres publications","Other publications",r"$^")
}
BOOKS={"craft":["blood-to-spectacle"],"uap":["agency-wars"],"society":["rocket-beast-complex"],"ai":["daemon"]}
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c))
class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text=[]; self.images=[]; self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ("p","br","div","li","h1","h2","h3","h4","h5","tr","blockquote","pre","figcaption"): self.text.append("\n")
        if tag=="img" and a.get("src"): self.images.append(a["src"])
        if tag=="a" and a.get("href","").startswith("https://"): self.links.append(a["href"])
    def handle_endtag(self,tag):
        if tag in ("p","div","li","h1","h2","h3","h4","h5","tr","blockquote","pre","figcaption"): self.text.append("\n")
    def handle_data(self,data): self.text.append(data)
def extract(markup):
    p=Extract();p.feed(markup);p.close()
    return "\n".join(" ".join(line.split()) for line in "".join(p.text).splitlines() if line.strip()), sorted(set(p.images)), sorted(set(p.links))
def chunks(text,size=1800):
    # Preserve every character except normalized whitespace, avoiding arbitrary token splits.
    words=text.split(); result=[]; current=[]; n=0
    for word in words:
        if current and n+len(word)+1>size:
            result.append(" ".join(current));current=[];n=0
        current.append(word);n+=len(word)+1
    if current: result.append(" ".join(current))
    return result
def topics(title,description,text):
    head=norm(title+" "+description); body=norm(text)
    scores={k:4*len(re.findall(p,head))+min(8,len(re.findall(p,body))) for k,(_,_,p) in TOPICS.items() if k!="other"}
    return sorted((k for k,v in scores.items() if v>=4),key=lambda k:(-scores[k],k))[:4] or ["other"]
def reference(url):
    p=urlsplit(url); host=(p.hostname or "").lower(); path=p.path.lower()
    if host in ("doi.org","dx.doi.org"):kind="doi"
    elif host=="zenodo.org" or host.endswith(".zenodo.org"):kind="zenodo"
    elif host=="ssrn.com" or host.endswith(".ssrn.com"):kind="ssrn"
    elif host=="arxiv.org" or host.endswith(".arxiv.org"):kind="arxiv"
    elif path.endswith((".pdf",".zip",".docx",".xlsx",".pptx",".epub",".csv")) or "/pdf/" in path:kind="document-link"
    else:kind="external-link"
    return dict(url=url,kind=kind,status="referenced-not-verified")
def build(records,bodies,research,books):
    rows=[]
    for x in records:
        text,images,links=extract(bodies.get(x["id"],""))
        tags=topics(x["title"],x["description"],text)
        direct=[]
        for p in research["publications"]:
            # Do not equate a common repository index with a specific publication.
            doi=p.get("doi")
            if doi and (any(doi.lower() in u.lower() for u in links) or doi.lower() in text.lower()):
                direct.append(p["id"])
            elif p["source"].startswith("https://papers.ssrn.com/") and p["source"] in links:
                direct.append(p["id"])
        related=sorted({b for t in tags for b in BOOKS.get(t,[]) if any(x["slug"]==b for x in books)})
        rows.append(dict(id=x["id"],url=x["url"],title=x["title"],description=x["description"],date=x["date"],
                         language=x["language"],topics=tags,route="notes/substack/"+x["id"],
                         status="author-editorial-unreviewed",coverage="full-text" if x["id"] in bodies else "metadata",
                         text=text,images=images,references=[reference(u) for u in links],
                         related_books=related,matched_publications=sorted(set(direct))))
        if erratum:=x.get("erratum"):
            rows[-1].update(erratum=erratum,text_scope="historical-original",assistant_scope="correction-only")
    return rows
def publish(out,rows):
    base=dict(schema="lf.substack.corpus.v1",source="https://francoismathieu.substack.com",scope="Author editorial documents; not independently verified evidence.",topics={k:{"fr":v[0],"en":v[1]} for k,v in TOPICS.items()})
    (out/"substack-corpus.json").write_text(json.dumps(dict(base,articles=rows),ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    # MINERS exchange contains bibliographic metadata, provenance and content hashes, not promoted evidence.
    records=[dict(id=x["id"],source=x["url"],title=x["title"],date=x["date"],topics=x["topics"],coverage=x["coverage"],text_sha256=hashlib.sha256(x["text"].encode()).hexdigest() if x["coverage"]=="full-text" else None,reference_count=len(x["references"]),status=x["status"],evidence_scope="editorial-only") for x in rows]
    for row, record in zip(rows,records):
        if erratum:=row.get("erratum"):
            record["erratum"]=erratum
            record["text_scope"]=row["text_scope"]
    (out/"substack-miners.json").write_text(json.dumps(dict(schema="lf.miners.editorial.v1",source=base["source"],records=records),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def render_index(l,rows,d,local):
    fr=l=="fr"
    options='<option value="">'+("Tous les thèmes" if fr else "All topics")+'</option>'+''.join(f'<option value="{k}">{h(v[0 if fr else 1])}</option>' for k,v in TOPICS.items())
    cards=[]
    for x in rows:
        labels=" · ".join(TOPICS[k][0 if fr else 1] for k in x["topics"])
        desc=x["erratum"]["text"][l] if x.get("erratum") else x["description"]
        cards.append(f'<article class="card" data-editorial-id="{x["id"]}" data-topics="{h(" ".join(x["topics"]))}"><span class="kicker">{h(x["date"])} · {h(labels)}</span><h2><a href="{h(local(d,l+"/"+x["route"]))}">{editorial_language.title_markup(x)}</a></h2><p>{editorial_language.label(l,x)}</p><p>{h(desc)}</p><p class="muted">{("Texte intégral" if fr else "Full text") if x["coverage"]=="full-text" else ("Notice" if fr else "Record")}</p></article>')
    return f'<section class="section" data-editorial-search data-index="{h(local(d,"substack-corpus.json"))}"><label for="editorial-q">{"Recherche plein texte" if fr else "Full-text search"}</label><input id="editorial-q" type="search" data-editorial-query><label for="editorial-topic">{"Thème" if fr else "Topic"}</label><select id="editorial-topic" data-editorial-topic>{options}</select><p role="status" data-editorial-status>{len(rows)} {"articles" if fr else "articles"}</p><div class="grid">{"".join(cards)}</div></section><script defer src="{h(local(d,"substack-search.js"))}"></script>'
def related(l,x,d,local,research,books):
    fr=l=="fr"; parts=[]
    if x["related_books"]:
        parts.append(f'<h2>{"Ouvrages thématiquement associés" if fr else "Thematically related books"}</h2><ul>'+''.join(f'<li><a href="{h(local(d,l+"/books/"+b["slug"]))}">{h(b["title"][l])}</a></li>' for b in books if b["slug"] in x["related_books"])+'</ul>')
    if x["matched_publications"]:
        parts.append(f'<h2>{"Publications identifiées par lien ou DOI" if fr else "Publications matched by link or DOI"}</h2><ul>'+''.join(f'<li><a href="{h(local(d,l+"/research/publications"))}#{h(p["id"])}">{h(p["title"])}</a></li>' for p in research["publications"] if p["id"] in x["matched_publications"])+'</ul>')
    refs=[a for a in x["references"] if a["kind"]!="external-link"]
    if refs:
        parts.append(f'<details><summary>{"Références et documents externes (non vérifiés)" if fr else "External references and documents (not verified)"} · {len(refs)}</summary><ul>'+''.join(f'<li><a href="{h(a["url"])}">{h(a["url"])}</a> · {h(a["kind"])}</li>' for a in refs)+'</ul></details>')
    return '<section class="section">'+''.join(parts)+'</section>' if parts else ""
