"""EDITORIA: render explicitly reviewed bilingual scholarly dossiers into a NEW staging tree.
No network, no automatic translation, no push or live publication.
"""
import argparse, datetime as dt, json, os, re, shutil, sys, tempfile
from pathlib import Path
from html import escape
from email.utils import format_datetime
from urllib.parse import quote
from xml.etree import ElementTree as ET
from observatorium_analytica import build, nonempty, MAX_LEDGER, MAX_DRAFT
from observatorium_verificatio import digest, require

BASE="https://crowleycoofficial-ops.github.io"
LANGS=("fr","en")
MAX_BUNDLES=25
MAX_BUNDLE=70_000_000
LABELS={
"fr":{"limits":"Limites","condition":"Condition de test","references":"Références","history":"Historique des corrections","home":"Actualités","index":"Éditions documentaires","review":"Analyse revue éditorialement ; validation scientifique indépendante non établie.","original":"Classification proposée","rss":"Flux RSS"},
"en":{"limits":"Limitations","condition":"Test condition","references":"References","history":"Correction history","home":"News","index":"Documentary editions","review":"Editorially reviewed analysis; independent scientific validation not established.","original":"Proposed classification","rss":"RSS feed"}}
def h(v): return escape(str(v),quote=True)
def day(s):
    require(isinstance(s,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",s),"date format")
    return dt.date.fromisoformat(s)
def bilingual(obj,limit):
    return isinstance(obj,dict) and set(obj)==set(LANGS) and all(nonempty(v,limit) for v in obj.values())
def path_for(lang,slug=""):
    return f"/{lang}/news/editions/"+(slug+"/" if slug else "")
def ref_url(r):
    if r["doi"]: return "https://doi.org/"+quote(r["doi"],safe="/")
    if r["source"]=="zenodo":
        require(r["source_record_id"].isascii() and r["source_record_id"].isdigit(),"Zenodo id")
        return "https://zenodo.org/records/"+r["source_record_id"]
    require(r["source"]=="europe-pmc" and re.fullmatch(r"[A-Z]{2,12}:[A-Za-z0-9._-]+",r["source_record_id"]),"reference identity")
    return "https://europepmc.org/article/"+r["source_record_id"].replace(":","/")
def checked(bundle):
    require(set(bundle)=={"ledger","draft","dossier","article","review"},"bundle fields")
    ledger,draft,dossier,article,review=(bundle[k] for k in ("ledger","draft","dossier","article","review"))
    require(build(ledger,draft)==dossier,"dossier replay mismatch")
    require(set(article)=={"schema_version","slug","title","summary","claims","history","dossier_sha256"} and article["schema_version"]=="0.6","article contract")
    slug=article["slug"]
    require(isinstance(slug,str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug) and len(slug)<=80,"slug")
    require(article["dossier_sha256"]==dossier["dossier_sha256"],"dossier binding")
    require(bilingual(article["title"],200) and bilingual(article["summary"],600),"bilingual header")
    source={c["claim_id"]:c for c in dossier["claims"]}
    require(isinstance(article["claims"],list) and len(article["claims"])==len(source),"claim parity")
    seen=set()
    for c in article["claims"]:
        require(set(c)=={"claim_id","statement","limitations","test_condition"},"translation fields")
        cid=c["claim_id"]; require(cid in source and cid not in seen,"claim parity")
        seen.add(cid)
        require(bilingual(c["statement"],4000) and bilingual(c["limitations"],4000),"bilingual claim")
        original=source[cid]["test_condition"]
        require((original is None and c["test_condition"] is None) or (original is not None and bilingual(c["test_condition"],4000)),"condition parity")
    history=article["history"]
    require(isinstance(history,list) and 1<=len(history)<=100,"history")
    dates=[]
    for i,rev in enumerate(history,1):
        require(set(rev)=={"version","date","note"} and type(rev["version"]) is int and rev["version"]==i and bilingual(rev["note"],1000),"revision")
        dates.append(day(rev["date"]))
    require(dates==sorted(dates),"revision chronology")
    require(set(review)=={"article_sha256","dossier_sha256","decision","reviewed_on","acknowledged_flags","checks"},"review fields")
    require(review["article_sha256"]==digest(article) and review["dossier_sha256"]==dossier["dossier_sha256"],"review binding")
    require(review["decision"]=="approved_for_staging" and day(review["reviewed_on"])>=dates[-1],"review decision/date")
    checks={"source_content_reviewed","translation_reviewed","limitations_preserved","publication_rights_checked"}
    require(isinstance(review["checks"],dict) and set(review["checks"])==checks and all(v is True for v in review["checks"].values()),"review checks")
    flags={f for c in dossier["claims"] for f in c["flags"]}
    require(isinstance(review["acknowledged_flags"],list) and len(review["acknowledged_flags"])==len(flags) and set(review["acknowledged_flags"])==flags,"review flags")
    require("identity_conflict" not in flags,"identity conflict must be resolved upstream")
    return article,dossier,ledger
def page(lang,slug,title,summary,body,schema=None):
    url=BASE+path_for(lang,slug);other="en" if lang=="fr" else "fr";labels=LABELS[lang]
    structured="" if schema is None else '<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")+"</script>"
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)} | Lux Ferox</title><meta name="description" content="{h(summary)}"><link rel="canonical" href="{url}"><link rel="alternate" hreflang="fr" href="{BASE+path_for("fr",slug)}"><link rel="alternate" hreflang="en" href="{BASE+path_for("en",slug)}"><link rel="alternate" type="application/rss+xml" href="{path_for(lang)}feed.xml"><link rel="stylesheet" href="/style.css">{structured}</head><body><a class="skip" href="#content">{"Aller au contenu" if lang=="fr" else "Skip to content"}</a><header><a class="brand" href="/{lang}/"><span class="mark">✶</span>LUX FEROX</a><nav aria-label="Navigation"><a href="/{lang}/news/">{labels["home"]}</a><a href="{path_for(lang)}">{labels["index"]}</a></nav><a class="lang" href="{path_for(other,slug)}" lang="{other}">{other.upper()}</a></header><main id="content"><section class="intro"><span class="kicker">OBSERVATORIUM / EDITORIA</span><h1>{h(title)}</h1><p>{h(summary)}</p></section>{body}</main><footer><strong>LUX FEROX OBSERVATORY</strong></footer></body></html>'
def article_page(lang,a,d,l):
    labels=LABELS[lang]; originals={c["claim_id"]:c for c in d["claims"]}
    observations={(doc["document_id"],o["observation_id"]):o["record"] for doc in l["documents"] for o in doc["observations"]}
    body=f'<section class="section"><p>{h(labels["review"])}</p>'
    for c in sorted(a["claims"],key=lambda x:x["claim_id"]):
        o=originals[c["claim_id"]]
        body+=f'<article id="{h(c["claim_id"])}"><h2>{h(labels["original"])} : {h(o["class"])}</h2><p>{h(c["statement"][lang])}</p><p><strong>{labels["limits"]} :</strong> {h(c["limitations"][lang])}</p>'
        if c["test_condition"]: body+=f'<p><strong>{labels["condition"]} :</strong> {h(c["test_condition"][lang])}</p>'
        body+=f'<p><strong>{labels["references"]}</strong></p><ol>'
        for r in o["references"]:
            rec=observations[(r["document_id"],r["observation_id"])]
            body+=f'<li><a href="{h(ref_url(rec))}">{h(rec["title"])}</a> · {h(r["role"])} · {h(r["locator"])} · {h(r["notice_status"])}</li>'
        body+='</ol><p>'+h(", ".join(o["flags"]))+"</p></article>"
    body+=f'<h2>{labels["history"]}</h2><ol>'
    for rev in a["history"]: body+=f'<li><time datetime="{rev["date"]}">{rev["date"]}</time> · v{rev["version"]} · {h(rev["note"][lang])}</li>'
    body+='</ol><p>SHA-256: <code>'+d["dossier_sha256"]+"</code></p></section>"
    schema={"@context":"https://schema.org","@type":"Article","headline":a["title"][lang],"description":a["summary"][lang],"datePublished":a["history"][0]["date"],"dateModified":a["history"][-1]["date"],"inLanguage":lang,"mainEntityOfPage":BASE+path_for(lang,a["slug"]),"publisher":{"@type":"Organization","name":"Lux Ferox"}}
    return page(lang,a["slug"],a["title"][lang],a["summary"][lang],body,schema)
def xmlstr(root): return ET.tostring(root,encoding="unicode",xml_declaration=True)
def render(bundles):
    require(1<=len(bundles)<=MAX_BUNDLES,"bundle count")
    items=[checked(b) for b in bundles]
    require(len({a["slug"] for a,_,_ in items})==len(items),"duplicate slug")
    items.sort(key=lambda i:(i[0]["history"][0]["date"],i[0]["slug"]),reverse=True)
    files={}; sitemap=ET.Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    def sitemap_url(path): ET.SubElement(ET.SubElement(sitemap,"url"),"loc").text=BASE+path
    for lang in LANGS:
        labels=LABELS[lang];root=path_for(lang);sitemap_url(root)
        rss=ET.Element("rss",version="2.0");channel=ET.SubElement(rss,"channel")
        for k,v in (("title","Lux Ferox — "+labels["index"]),("link",BASE+root),("description",labels["review"]),("language",lang)):ET.SubElement(channel,k).text=v
        cards=[]
        for a,d,l in items:
            p=path_for(lang,a["slug"]);sitemap_url(p)
            files[p.lstrip("/")+"index.html"]=article_page(lang,a,d,l)
            cards.append(f'<article class="card"><h2><a href="{p}">{h(a["title"][lang])}</a></h2><p>{h(a["summary"][lang])}</p><time datetime="{a["history"][0]["date"]}">{a["history"][0]["date"]}</time></article>')
            node=ET.SubElement(channel,"item")
            for k,v in (("title",a["title"][lang]),("link",BASE+p),("description",a["summary"][lang]),("pubDate",format_datetime(dt.datetime.combine(day(a["history"][0]["date"]),dt.time(),tzinfo=dt.timezone.utc),usegmt=True))):ET.SubElement(node,k).text=v
            ET.SubElement(node,"guid",isPermaLink="true").text=BASE+p
        files[root.lstrip("/")+"index.html"]=page(lang,"",labels["index"],labels["review"],f'<section class="section"><a href="{root}feed.xml">{labels["rss"]}</a><div class="grid">'+ "".join(cards)+"</div></section>")
        files[root.lstrip("/")+"feed.xml"]=xmlstr(rss)
    files["observatorium-editions-sitemap.xml"]=xmlstr(sitemap)
    manifest={"schema_version":"0.6","articles":[{"slug":a["slug"],"article_sha256":digest(a),"dossier_sha256":d["dossier_sha256"],"history":a["history"]} for a,d,_ in items],"files":{p:digest(c) for p,c in sorted(files.items())},"publication_state":"staged_not_published"}
    files["observatorium-editions-manifest.json"]=json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
    return files
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle",type=Path,action="append",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(); temp=None
    try:
        require(not a.output.exists() and not a.output.is_symlink(),"output must be a new staging directory")
        require(len(a.bundle)<=MAX_BUNDLES,"bundle count")
        batches=[]
        for b in a.bundle:
            require(b.stat().st_size<=MAX_BUNDLE,"bundle size")
            batches.append(json.loads(b.read_text(encoding="utf-8")))
        files=render(batches)
        a.output.parent.mkdir(parents=True,exist_ok=True)
        temp=Path(tempfile.mkdtemp(prefix=".editoria-",dir=a.output.parent))
        for name,content in files.items():
            f=temp/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(content,encoding="utf-8")
        require(not a.output.exists(),"output appeared during rendering")
        temp.rename(a.output);temp=None
        print(json.dumps({"files":len(files),"publication_state":"staged_not_published"}));return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("EDITORIA: "+str(e),file=sys.stderr);return 1
    finally:
        if temp is not None:shutil.rmtree(temp)
if __name__=="__main__":sys.exit(main())
