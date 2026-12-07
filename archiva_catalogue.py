"""Bilingual archival reference catalogue; no network or new text extraction."""
import json,re
from collections import Counter
from html import escape
from pathlib import Path
from archiva_provenance import load
from archiva_acquisition import inspect
from technical_library import sha, ASSET

ROUTE="archives/publica"
SCHEMA="lf.archiva-publica.catalogue.v1"
LABELS={
    "reference-only":("Notice uniquement","Reference only"),
    "approved-missing":("Original absent","Original missing"),
    "approved-mismatch":("Original en quarantaine","Original quarantined"),
    "preserved-exact":("Original conservé","Original preserved"),
}
RELEASES={"official-publication":("Publication officielle","Official publication"),
          "public-foia-release":("Divulgation FOIA","FOIA release"),
          "public-declassified-release":("Déclassification publique","Public declassification")}

def build(root,out,sources):
    records=load(root);report,states=inspect(root)
    # Unadmitted originals never enter the generated library. Keep valid notices.
    src={x["id"]:x for x in sources["sources"]}
    index=json.loads((out/ASSET/"index.json").read_text(encoding="utf-8"))
    official={}
    for entry in index["entries"]:
        for m in entry["records"]:
            if m.get("rights_class")!="official-public-record":continue
            key=m.get("archive_record_id")
            if key in official or states.get(key)!="preserved-exact":
                raise ValueError("Unexpected official PDF in generated library")
            record=records[key];digest=entry["sha256"]
            if digest!=record["sha256"] or entry["bytes"]!=record["bytes"] or not re.fullmatch(r"[a-f0-9]{64}",digest):
                raise ValueError("Generated original metadata mismatch")
            rel=ASSET+"/"+digest+"/original.pdf";p=out/rel
            if not p.is_file() or p.is_symlink() or p.stat().st_size!=record["bytes"] or sha(p)!=digest:
                raise ValueError("Generated original integrity mismatch")
            official[key]={"path":rel,"sha256":digest,"bytes":record["bytes"]}
    if set(official)!={k for k,v in states.items() if v=="preserved-exact"}:
        raise ValueError("Preserved and published originals disagree")
    rows=[]
    for key,x in sorted(records.items()):
        status=states[key]
        if status=="revoked":continue
        if status not in LABELS:raise ValueError("Unexpected catalogue state")
        s=src[x["source_id"]]
        # Public allowlist: no internal review notes, evidence contents, names,
        # private locators, full text or unpublished digests.
        rows.append(dict(id=key,title=x["title"],institution=s["institution"],country=s["country"],
                         accession=x["accession"],edition=x["edition"],release=x["release"],
                         release_date=x["release_date"],source_url=x["document_url"],status=status,
                         original=official.get(key)))
    return dict(schema=SCHEMA,scope="Public administrative references and exact admitted originals only; not scientific or legal validation.",
                counts={k:sum(x["status"]==k for x in rows) for k in LABELS},records=rows)
def publish(root,out,sources):
    data=build(root,out,sources)
    (out/"archiva-publica-catalogue.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("BIBLIOTHECA:",len(data["records"]),"public records;",data["counts"]["preserved-exact"],"originals")
    return data
def h(s):return escape(str(s),quote=True)
def nav(lang,d,local):
    return '<p><a class="button ghost" href="'+h(local(d,lang+"/"+ROUTE))+'">'+("Catalogue des archives publiques" if lang=="fr" else "Public archives catalogue")+' ↗</a></p>'
def render(lang,data,d,local):
    fr=lang=="fr";i=0 if fr else 1
    def tr(a,b):return a if fr else b
    rows=data["records"]
    def select(key,label,options):
        return '<label>'+h(label)+'<select data-archive-'+key+'><option value="">'+tr("Tout","All")+'</option>'+''.join('<option value="'+h(k)+'">'+h(v)+'</option>' for k,v in options)+'</select></label>'
    controls=select("institution",tr("Institution","Institution"),[(v,v) for v in sorted({x["institution"] for x in rows})])
    controls+=select("edition",tr("Période ou édition","Period or edition"),[(v,v) for v in sorted({x["edition"] for x in rows})])
    controls+=select("release",tr("Divulgation","Release type"),[(k,v[i]) for k,v in RELEASES.items()])
    controls+=select("status",tr("Conservation","Preservation"),[(k,v[i]) for k,v in LABELS.items()])
    cards=[]
    for x in rows:
        attrs=" ".join('data-archive-'+k+'="'+h(x[k])+'"' for k in ("institution","edition","release","status"))
        original=x["original"]
        local_link=('<p><a class="button ghost" href="'+h(local(d,original["path"]))+'">'+tr("PDF conservé","Preserved PDF")+'</a></p><p class="muted">SHA-256: <code>'+h(original["sha256"])+'</code></p>') if original else ""
        when=x["release_date"] or tr("Date de divulgation inconnue","Release date unknown")
        cards.append('<article class="card" data-archive-record '+attrs+'><span class="kicker">'+h(LABELS[x["status"]][i])+'</span><h2>'+h(x["title"])+'</h2><p>'+h(x["institution"])+' · '+h(x["country"])+' · '+h(x["edition"])+'</p><p>'+h(x["accession"])+' · '+h(RELEASES[x["release"]][i])+' · '+h(when)+'</p><p><a rel="noopener noreferrer" href="'+h(x["source_url"])+'">'+tr("Consulter la source officielle","View official source")+' ↗</a></p>'+local_link+'</article>')
    # Official download links are not local preservation or index admission.
    euspa_url="https://www.euspa.europa.eu/sites/default/files/documents/EUSPA%20Final%20Annual%20Accounts%202023.pdf"
    downloads='<section class="section"><h2>'+tr("PDF disponibles — téléchargement direct","Available PDFs — direct download")+'</h2><p>'+tr("Les liens suivants ouvrent les PDF sur les serveurs des institutions. Ils ne constituent pas une publication locale ni une indexation intégrale.","The following links open PDFs on institutional servers. They are not local publications or full-text indexes.")+'</p><div class="grid"><article class="card"><span class="kicker">'+tr("PDF officiel · 61 pages","Official PDF · 61 pages")+'</span><h2>EUSPA — Annual Accounts 2023</h2><p>'+tr("Exercice financier 2023 · publié le 13 août 2024. Copie acquise dans le dépôt, non admise à la bibliothèque.","Financial year 2023 · published 13 August 2024. Repository copy acquired, not admitted to the library.")+'</p><p><a class="button" rel="noopener noreferrer" href="'+h(euspa_url)+'">'+tr("Ouvrir / télécharger le PDF","Open / download PDF")+'</a></p></article>'
    for x in rows:
        if x["id"] in {"nara-foia-fy2023-q2","nara-foia-fy2024-q1"} and not x["original"]:
            downloads+='<article class="card"><span class="kicker">'+tr("PDF officiel · 1 page","Official PDF · 1 page")+'</span><h2>'+h(x["title"])+'</h2><p>'+tr("Document externe, non conservé localement.","External document, not locally preserved.")+'</p><p><a class="button" rel="noopener noreferrer" href="'+h(x["source_url"])+'">'+tr("Ouvrir / télécharger le PDF","Open / download PDF")+'</a></p></article>'
    anthropen_url="https://revues.ulaval.ca/ojs/index.php/anthropen/fr_CA/article/download/52101/856/92616"
    downloads+='<article class="card"><span class="kicker">'+tr("PDF académique externe","External academic PDF")+'</span><h2>Rites de passage — Luce Des Aulniers</h2><p>Anthropen · 2023-10-10 · DOI 10.47854/anthropen.v1i1.52101 · CC BY-NC-ND 4.0</p><p>'+tr("Original chez l’éditeur ; pas de copie locale ni d’indexation.","Publisher original; no local copy or indexing.")+'</p><p><a class="button" rel="noopener noreferrer" href="'+h(anthropen_url)+'">'+tr("Ouvrir / télécharger le PDF","Open / download PDF")+'</a></p></article>'
    downloads+='<article class="card"><span class="kicker">'+tr("Lien officiel externe · 36 pages","Official external link · 36 pages")+'</span><h2>NASA — UAP Independent Study Team Final Report (2023)</h2><p>'+tr("Original acquis et vérifié par SHA-256 ; redistribution intégrale non validée. Télécharger depuis la NASA.","Original acquired and SHA-256 verified; full redistribution not cleared. Download from NASA.")+'</p><p><a class="button" rel="noopener noreferrer" href="https://www.nasa.gov/wp-content/uploads/2023/09/uap-independent-study-team-final-report-0.pdf">'+tr("Ouvrir / télécharger le PDF","Open / download PDF")+'</a></p></article>'
    downloads+='</div></section>'
    return downloads+'<section class="section" data-archive-catalogue><p>'+tr("Les références sont distinctes des originaux conservés. Une notice n’autorise pas la reproduction. Aucun article tiers ni document privé n’est importé.","References are distinct from preserved originals. A record does not authorize reproduction. No third-party articles or private documents are imported.")+'</p><div class="discovery-controls"><label>'+tr("Recherche","Search")+'<input type="search" data-archive-query></label>'+controls+'<button type="button" class="button ghost" data-archive-reset>'+tr("Réinitialiser","Reset")+'</button></div><p data-archive-count aria-live="polite">'+str(len(rows))+' '+tr("résultats","results")+'</p><div class="grid">'+''.join(cards)+'</div><p><a href="'+h(local(d,"archiva-publica-catalogue.json"))+'">JSON</a></p><script defer src="'+h(local(d,"archiva-catalogue.js"))+'"></script></section>'
