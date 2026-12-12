"""Static bilingual conversion paths. No tracking script, storage or checkout."""
from html import escape as h
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, urlencode
import json

def tr(l,fr,en):
    return fr if l=="fr" else en

def offers(l,b):
    e=b["editions"].get(l,{})
    result=[]
    for row in [e,*e.get("additional_formats",[])]:
        u=row.get("amazon")
        if not u:
            continue
        p=urlsplit(u)
        assert p.scheme=="https" and p.netloc in ("www.amazon.fr","www.amazon.com","www.amazon.co.uk") and p.path=="/dp/"+row["asin"],u
        fmt=row.get("format","edition")
        assert fmt in ("edition","paperback","kindle"),fmt
        result.append((fmt,u))
    return result

def purchase_link(l, b, placement, fmt, url, label, button_class, *, describe_book=False):
    name = f' aria-label="{h(label)} · {h(b["title"][l])}"' if describe_book else ''
    return (
        f'<a class="{h(button_class)}" href="{h(url)}" data-conversio="amazon_outbound" data-book="{h(b["slug"])}"'
        f' data-format="{h(fmt)}" data-edition-language="{h(l)}" data-placement="{h(placement)}"{name}>'
        f'{h(label)} <span aria-hidden="true">↗</span></a>'
    )

def purchase(l,b,placement,*,limit=None):
    links=[]
    for fmt,u in offers(l,b)[:limit]:
        label={"paperback":tr(l,"Broché sur Amazon","Paperback on Amazon"),"kindle":tr(l,"Kindle sur Amazon","Kindle on Amazon"),"edition":tr(l,"Voir sur Amazon","View on Amazon")}[fmt]
        links.append(purchase_link(l, b, placement, fmt, u, label, "button ghost", describe_book=placement in ("home", "catalogue")))
    return '<div class="actions" data-conversio-links>'+"".join(links)+'</div>' if links else ""

def related_book(l,b,d,local,placement):
    route=local(d,l+"/books/"+b["slug"])
    label=tr(l,"Découvrir l’ouvrage associé","Explore the related book")
    return f'<section class="section" data-conversio-context="{h(placement)}"><h2>{h(label)}</h2><p><strong><a href="{h(route)}">{h(b["title"][l])}</a></strong> · {h(tr(l,"François Mathieu — Lux Ferox","François Mathieu — Lux Ferox"))}</p><p>{h(b["description"][l])}</p>'+purchase(l,b,placement)+f'<p><a href="{h(route)}">{h(tr(l,"Présentation et éditions","Overview and editions"))}</a></p></section>'

def follow(l,author,*,compact=False):
    u=next(x["url"] for x in author["links"] if x["id"]=="substack-publication")
    link = '<a class="button" href="'+h(u)+'" data-conversio="substack_outbound" data-placement="follow">'+h(tr(l,"Suivre Lux Ferox sur Substack","Follow Lux Ferox on Substack"))+' ↗</a>'
    if compact:
        return link
    return '<section class="section" data-conversio-context="follow"><h2>'+h(tr(l,"Suivre les nouvelles publications","Follow new publications"))+'</h2><p>'+h(tr(l,"Retrouvez les articles et analyses de François Mathieu sur Substack. Au moment de vous abonner, les conditions sont affichées sur Substack.","Read François Mathieu’s articles and analysis on Substack. Substack displays its subscription terms when you subscribe."))+'</p>'+link+'</section>'

class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.actions=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="a" and a.get("data-conversio"):
            self.actions.append(a)

def audit(out,base,books,notes,heritage):
    by_slug={b["slug"]:b for b in books}
    pages=0
    links=0
    def check(l,route,expected,placement,*,limit=None):
        nonlocal pages,links
        p=Audit()
        p.feed((out/l/route/"index.html").read_text(encoding="utf-8"))
        actual=[a for a in p.actions if a.get("data-conversio")=="amazon_outbound" and a.get("data-placement")==placement]
        languages = ("fr", "en") if placement == "book" else (l,)
        wanted={(b["slug"],lang,fmt,u) for b in expected for lang in languages for fmt,u in offers(lang,b)[:limit]}
        found={(a.get("data-book"),a.get("data-edition-language"),a.get("data-format"),a.get("href")) for a in actual}
        assert found==wanted and len(actual)==len(wanted),(l,route,placement,found,wanted)
        pages+=1
        links+=len(actual)
    for l in ("fr","en"):
        check(l,"",books,"home",limit=1)
        check(l,"books",books,"catalogue",limit=1)
        for b in books:
            check(l,"books/"+b["slug"],[b],"book")
        for n in notes["notes"]:
            check(l,"notes/"+n["slug"],[by_slug[n["book"]]],"editorial-note")
        b=by_slug["blood-to-spectacle"]
        check(l,"craft/gallery/whipmaking",[b],"related-gallery")
        for r in heritage["records"]:
            if r["category"]=="whipmaking":
                check(l,r["route"],[b],"related-photo")
        for route in ("","notes/substack"):
            p=Audit()
            p.feed((out/l/route/"index.html").read_text(encoding="utf-8"))
            assert len([a for a in p.actions if a.get("data-conversio")=="substack_outbound"])==1,(l,route)
    campaigns=[]
    for l in ("fr","en"):
        for b in books:
            for source,medium in (("facebook","social"),("instagram","social"),("substack","newsletter")):
                u=base+l+"/books/"+b["slug"]+"/"
                campaigns.append({"book":b["slug"],"language":l,"source":source,"url":u+"?"+urlencode({"utm_source":source,"utm_medium":medium,"utm_campaign":"lux_ferox_books","utm_content":b["slug"]+"_"+l})})
    report={"scope":"Static link inventory and campaign URLs; no clicks, purchases or revenue measured","book_count":len(books),"edition_destinations":sum(len(offers(l,b)) for l in ("fr","en") for b in books),"checked_pages":pages,"checked_purchase_links":links,"campaigns":campaigns}
    (out/"conversio-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("CONVERSIO_PASS",json.dumps({k:v for k,v in report.items() if k!="campaigns"},ensure_ascii=False))
