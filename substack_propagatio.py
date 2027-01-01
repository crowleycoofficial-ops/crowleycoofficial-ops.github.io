"""PROPAGATIO: crawlable topic hubs, syndication feeds and reciprocal discovery.
Dates are calendar dates from the source; no publication timestamp is invented.
"""
import json
import re
import xml.etree.ElementTree as ET
from html import escape as h
from datetime import date
import substack_index
import editorial_language
import substack_pages

ROOT="notes/substack"
DC="http://purl.org/dc/elements/1.1/"
ATOM="http://www.w3.org/2005/Atom"
MIN_TOPIC=3
def recent(rows):
    return sorted(rows,key=lambda x:(x["date"],x["id"]),reverse=True)
def topics(rows):
    return {k:[x for x in recent(rows) if k in x["topics"]] for k in substack_index.TOPICS if k!="other" and sum(k in x["topics"] for x in rows)>=MIN_TOPIC}
def route(k):
    if k not in substack_index.TOPICS:raise ValueError("Unknown topic")
    return ROOT+"/themes/"+k
def article_url(base,l,x):
    return base+l+"/"+x["route"]+"/"
def publish(out,base,rows):
    """Public metadata-only feed; one entry per source, independent of UI locale."""
    items=recent(rows)
    assert len({x["id"] for x in items})==len(items)
    assert len({x["url"] for x in items})==len(items)
    ET.register_namespace("atom",ATOM); ET.register_namespace("dc",DC)
    rss=ET.Element("rss",version="2.0"); channel=ET.SubElement(rss,"channel")
    for k,v in (("title","Lux Ferox — François Mathieu"),("link",base+"fr/"+ROOT+"/"),("description","Public editorial catalogue, original-language records and source links.")):
        ET.SubElement(channel,k).text=v
    ET.SubElement(channel,"{"+ATOM+"}link",href=base+"substack-rss.xml",rel="self",type="application/rss+xml")
    feed={"version":"https://jsonfeed.org/version/1.1","title":"Lux Ferox — François Mathieu","home_page_url":base+"fr/"+ROOT+"/","feed_url":base+"substack-feed.json","description":"Public editorial catalogue in original languages.","items":[]}
    for x in items:
        original=substack_pages.canonical(x["url"])
        if x["date"]:date.fromisoformat(x["date"])
        item=ET.SubElement(channel,"item")
        # Use the original URL as stable identifier, with a portal link for navigation.
        link=article_url(base,"fr",x)
        ET.SubElement(item,"title").text=x["title"]
        ET.SubElement(item,"link").text=link
        ET.SubElement(item,"guid",isPermaLink="true").text=original
        erratum=x.get("erratum")
        description=erratum["text"]["fr"] if erratum else x["description"] or x["title"]
        ET.SubElement(item,"description").text=description
        if x["date"]:ET.SubElement(item,"{"+DC+"}date").text=x["date"]
        for k in x["topics"]:ET.SubElement(item,"category").text=substack_index.TOPICS[k][1]
        entry=dict(id=original,url=link,external_url=original,title=x["title"],content_text=x["description"] or x["title"],tags=[substack_index.TOPICS[k][1] for k in x["topics"]],_lux_ferox={"publication_date":x["date"],"date_precision":"day" if x["date"] else "unknown","coverage":x["coverage"],"en_url":article_url(base,"en",x)})
        if x.get("language") not in (None,"","und"):entry["language"]=x["language"]
        if erratum:
            entry["_lux_ferox"]["erratum"]=erratum
            entry["content_text"]=erratum["text"]["en"] if x.get("language")=="en" else description
        feed["items"].append(entry)
    ET.ElementTree(rss).write(out/"substack-rss.xml",encoding="utf-8",xml_declaration=True)
    (out/"substack-feed.json").write_text(json.dumps(feed,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return topics(rows)
def topic_links(l,groups,d,local):
    fr=l=="fr"
    links=[]
    for k,rows in groups.items():
        name=substack_index.TOPICS[k][0 if fr else 1]
        links.append(f'<li><a href="{h(local(d,l+"/"+route(k)))}">{h(name)}</a> · {len(rows)}</li>')
    return f'<section class="section"><h2>{"Explorer par thème" if fr else "Browse by topic"}</h2><ul>{"".join(links)}</ul></section>' if links else ""
def feed_links(l,d,local):
    return f'<p><a href="{h(local(d,"substack-rss.xml"))}">RSS</a> · <a href="{h(local(d,"substack-feed.json"))}">JSON Feed</a> · <a href="{h(substack_pages.SOURCE)}">{"Publication originale" if l=="fr" else "Original publication"}</a></p>'
def cards(l,rows,d,local,limit=None):
    rows=recent(rows)
    if limit is not None:rows=rows[:limit]
    return '<ul>'+''.join(f'<li><a href="{h(local(d,l+"/"+x["route"]))}">{editorial_language.title_markup(x)}</a> <span class="muted">{h(x["date"])}</span> · {editorial_language.label(l,x)}<p>{h(x["description"])}</p></li>' for x in rows)+'</ul>'
# Editorial fiction stays available in Substack's complete archive and feed.
HOME_FICTION = {'substack-4d283ef1a22281c1db99'}  # Thanquol et la Malepierre miraculeuse


def external_link(x):
    return f'<a href="{h(x["url"])}" lang="{h(x["language"])}">{h(x["title"])} ↗</a>'


def new_links(l, rows):
    links = substack_pages.reviewed_links(rows)
    if not links:
        return ""
    heading = "À lire sur Substack" if l == "fr" else "Read on Substack"
    items = "".join(f'<li>{external_link(x)} <time datetime="{x["date"]}">{x["date"]}</time></li>'
                    for x in links)
    return f'<section class="section"><h2>{heading}</h2><ul class="home-article-list">{items}</ul></section>'


def latest(l,rows,d,local,follow_link):
    combined = rows + substack_pages.reviewed_links(rows)
    local_rows = [x for x in recent(combined)
                  if x['id'] not in HOME_FICTION and editorial_language.body_language(x)[0] == l][:3]
    items = []
    for x in local_rows:
        link = (f'<a href="{h(local(d,l+"/"+x["route"]))}">{editorial_language.title_markup(x)}</a>'
                if "route" in x else external_link(x))
        day = h(x['date'])
        published = f'<time datetime="{day}">{day}</time>' if day else ''
        items.append(f'<li>{link}{published}</li>')
    heading = "Derniers articles et abonnement" if l=="fr" else "Latest articles and subscription"
    intro = ("Sur Substack, je publie mes nouveaux essais sur le patrimoine, le renseignement et les technologies." if l=="fr" else
             "I publish new essays on heritage, intelligence and technology on Substack.")
    listing = f'<ul class="home-article-list">{"".join(items)}</ul>' if items else ""
    archive = "Tous les articles" if l=="fr" else "All articles"
    return (f'<section class="section home-section" aria-labelledby="home-articles-title">'
            f'<h2 id="home-articles-title">{heading}</h2><p>{intro}</p>{listing}'
            f'<div class="actions"><a class="button ghost" href="{h(local(d,l+"/"+ROOT))}">{archive}</a>'
            f'{follow_link}</div></section>')

def reciprocal(l,rows,d,local,slug):
    matched=[x for x in rows if slug in x["related_books"]]
    if not matched:return ""
    return f'<section class="section"><h2>{"Articles thématiquement associés" if l=="fr" else "Thematically related articles"}</h2><p class="scope-note">{"Rapprochements par thème, non citations." if l=="fr" else "Topic associations, not citations."}</p>'+cards(l,matched,d,local,6)+f'<p><a href="{h(local(d,l+"/"+ROOT))}">Substack</a></p></section>'
def research_links(l,rows,d,local):
    matched=[x for x in rows if x["matched_publications"]]
    intro=f'<section class="section"><h2>{"Articles et références documentaires" if l=="fr" else "Articles and documentary references"}</h2><p><a href="{h(local(d,l+"/"+ROOT))}">Substack</a> · <a href="{h(local(d,l+"/"+ROOT+"/bibliotheca"))}">BIBLIOTHECA</a> · <a href="{h(local(d,l+"/"+ROOT+"/convergentia"))}">CONVERGENTIA</a></p>'
    return intro+(cards(l,matched,d,local,6) if matched else "")+'</section>'
def article_topics(l,x,groups,d,local):
    return '<p>'+ ' · '.join(f'<a href="{h(local(d,l+"/"+route(k)))}">{h(substack_index.TOPICS[k][0 if l=="fr" else 1])}</a>' for k in x["topics"] if k in groups)+'</p>'
def render_topic(l,k,rows,d,local):
    fr=l=="fr"
    return f'<p class="scope-note">{"Sélection automatique par mots-clés ; textes dans leur langue originale." if fr else "Automatic keyword-based selection; original-language texts."}</p><p><a href="{h(local(d,l+"/"+ROOT))}">{"Toutes les publications" if fr else "All publications"}</a></p>'+cards(l,rows,d,local)+feed_links(l,d,local)
def audit(out,base,rows,groups):
    rss=ET.parse(out/"substack-rss.xml").getroot()
    feed=json.loads((out/"substack-feed.json").read_text(encoding="utf-8"))
    assert [i.findtext("guid") for i in rss.findall("./channel/item")]==[x["url"] for x in recent(rows)]
    assert [i["id"] for i in feed["items"]]==[x["url"] for x in recent(rows)]
    for l in ("fr","en"):
        for k in groups:
            p=out/l/route(k)/"index.html"
            html=p.read_text(encoding="utf-8")
            assert f'<link rel="canonical" href="{base+l+"/"+route(k)+"/"}">' in html
        for x in rows:
            html=(out/l/x["route"]/"index.html").read_text(encoding="utf-8")
            assert f'<link rel="canonical" href="{h(x["url"])}">' in html
            assert not re.search(r'<link rel="alternate" hreflang=',html)
    result={"schema":"lf.substack.propagatio.v1","feed_records":len(rows),"topic_pages":2*len(groups),"mirror_pages":2*len(rows),"canonical_policy":"original-substack","topic_selection":"automatic-keywords","validation":"generated-artifact-only","social_posting":"not-configured"}
    (out/"substack-propagatio.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return result
def audit_sitemap(path,base,groups):
    ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs=[x.text for x in ET.parse(path).findall("./s:url/s:loc",ns)]
    assert len(locs)==len(set(locs)),"Duplicate sitemap loc"
    for l in ("fr","en"):
        for k in groups:assert base+l+"/"+route(k)+"/" in locs
    assert not any("/notes/substack/substack-" in u for u in locs)
