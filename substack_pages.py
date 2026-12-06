"""Public Substack bibliographic ingestion. Never fetch authenticated content."""
import hashlib
import json
import pathlib
import re
import sys
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import escape as h
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit

SOURCE = "https://francoismathieu.substack.com"
FEED = SOURCE + "/feed"
PREVIOUS = "https://crowleycoofficial-ops.github.io/substack.json"
LIMIT = 8 * 1024 * 1024
SCHEMA = "lf.substack.v1"

class Plain(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        elif tag in ("p", "br", "div", "li"):
            self.parts.append(" ")
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.hidden:
            self.hidden -= 1
        elif tag in ("p", "div", "li"):
            self.parts.append(" ")
    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

def plain(value, limit):
    p = Plain()
    p.feed(value or "")
    text = " ".join("".join(p.parts).split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"

def canonical(value):
    p = urlsplit(value.strip())
    if p.scheme != "https" or p.netloc != "francoismathieu.substack.com" or not re.fullmatch(r"/p/[a-zA-Z0-9_-]+/?", p.path):
        raise ValueError("Unexpected article URL")
    return urlunsplit((p.scheme, p.netloc, p.path.rstrip("/"), "", ""))

def record(url, title, description, date, language="und", *, already_plain=False):
    url = canonical(url)
    # Archived fields are plain text. Re-parsing them as HTML corrupts literal
    # angle brackets and entity-like mathematical or source-code text.
    def normalized(value,limit):
        text=" ".join(value.split())
        return text if len(text)<=limit else text[:limit].rsplit(" ",1)[0]+"…"
    title = normalized(title,300) if already_plain else plain(title,300)
    description = normalized(description,600) if already_plain else plain(description,600)
    if not title:
        raise ValueError("Missing title")
    if date:
        datetime.fromisoformat(date)
    language = language if re.fullmatch(r"[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*", language or "") else "und"
    return dict(id="substack-"+hashlib.sha256(url.encode()).hexdigest()[:20],
                url=url, title=title, description=description, date=date,
                language=language, status="author-editorial-unreviewed")

def parse_feed(raw):
    if re.search(br"<!\s*(DOCTYPE|ENTITY)", raw, re.I):
        raise ValueError("DTD prohibited")
    root = ET.fromstring(raw)
    channel = root.find("channel")
    if channel is None:
        raise ValueError("Not an RSS channel")
    items = channel.findall("item")
    if not items:
        raise ValueError("No RSS entries")
    records = []
    for item in items:
        link = item.findtext("link", "")
        try:
            canonical(link)
        except ValueError:
            continue
        published = item.findtext("pubDate", "")
        date = ""
        if published:
            dt = parsedate_to_datetime(published)
            date = dt.date().isoformat()
        # RSS descriptions only: never copy content:encoded or fetch article bodies.
        records.append(record(link, item.findtext("title", ""),
                              item.findtext("description", ""), date,
                              item.get("{http://www.w3.org/XML/1998/namespace}lang", "und")))
    if not records:
        raise ValueError("No eligible article URLs")
    return records

def parse_archive(raw):
    payload = json.loads(raw)
    if payload.get("schema") != SCHEMA or payload.get("source") != SOURCE:
        raise ValueError("Unexpected archive schema")
    return [record(x["url"], x["title"], x["description"], x["date"], x.get("language", "und"), already_plain=True)
            for x in payload["articles"]]

def merge(*groups):
    records = {}
    for group in groups:
        for x in group:
            records[x["url"]] = x
    return sorted(records.values(), key=lambda x: (x["date"], x["url"]), reverse=True)

def payload(records):
    return dict(schema=SCHEMA, source=SOURCE, feed=FEED,
                scope="Public RSS metadata and excerpts; author editorial material, not independent evidence.",
                articles=records)

def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "LuxFeroxRSS/1.0", "Accept": "application/rss+xml, application/json, application/xml, text/xml"})
    with urllib.request.urlopen(request, timeout=30) as response:
        if urlsplit(response.geturl()).netloc != urlsplit(url).netloc:
            raise ValueError("Unexpected redirect")
        raw = response.read(LIMIT+1)
        if len(raw) > LIMIT:
            raise ValueError("Response exceeds size limit")
        return raw

def load(root):
    records = []
    for path in (root/"data"/"substack-archive.json", root/".substack-cache"/"substack.json"):
        if path.exists():
            records = merge(records, parse_archive(path.read_bytes()))
    return records

def refresh(root):
    old = load(root)
    try:
        old = merge(parse_archive(fetch(PREVIOUS)), old)
    except urllib.error.HTTPError as error:
        if error.code != 404:
            if not old:
                raise
            print("Previous publication unavailable; using cached archive", file=sys.stderr)
    except (OSError, ValueError, TypeError, KeyError) as error:
        if not old:
            raise
        print("Previous publication unavailable; using cached archive", file=sys.stderr)
    try:
        records = merge(old, parse_feed(fetch(FEED)))
    except (OSError, ValueError, ET.ParseError, TypeError) as error:
        if not old:
            raise
        print("RSS unavailable; preserving last archive:", error, file=sys.stderr)
        records = old
    path = root/".substack-cache"/"substack.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload(records), ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    temp.replace(path)
    print("Substack archive:", len(records), "public records")

def publish(out, records):
    (out/"substack.json").write_text(json.dumps(payload(records), ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def route(article):
    return "notes/substack/"+article["id"]

def bilingual(text):
    return {"fr": text, "en": text}

def description(article):
    return article["description"] or article["title"]

def render_index(l, records, d, local):
    fr = l == "fr"
    msg = ("Notices et extraits publics de François Mathieu, conservés dans leur langue originale. Articles éditoriaux, sans validation indépendante revendiquée."
           if fr else "Public records and excerpts by François Mathieu, preserved in their original language. Editorial articles, with no claim of independent validation.")
    text = f'<p class="scope-note">{h(msg)}</p><p><a class="button" href="{SOURCE}">{"Lire et s’abonner sur Substack" if fr else "Read and subscribe on Substack"} ↗</a></p>'
    if not records:
        return text + f'<p>{"Aucune notice synchronisée pour le moment." if fr else "No synchronized records yet."}</p>'
    text += '<section class="section"><div class="grid">'
    for x in records:
        text += f'<article class="card"><span class="kicker">SUBSTACK · {h(x["date"])}</span><h2><a href="{h(local(d,l+"/"+route(x)))}">{h(x["title"])}</a></h2><p>{h(x["description"])}</p></article>'
    return text+'</div></section>'

def render_article(l, article, d, local, full=None):
    fr = l == "fr"
    body = ('<div class="substack-article">'+full+'</div>') if full is not None else f'<p>{h(article["description"])}</p>'
    scope = ("Article intégral issu de l’export public de l’auteur." if fr else "Full article from the author’s public export.") if full is not None else ("Notice éditoriale ; extrait dans sa langue originale." if fr else "Editorial record; excerpt in its original language.")
    return (f'<article class="section"><p class="kicker">SUBSTACK · {h(article["date"])}</p>'
            f'<p class="scope-note">{h(scope)} {"Non évalué indépendamment." if fr else "Not independently reviewed."}</p>'
            f'{body}<p><a class="button" href="{h(article["url"])}">{"Lire la publication originale" if fr else "Read the original publication"} ↗</a></p>'
            f'<p><a href="{h(local(d,l+"/notes/substack"))}">{"Toutes les publications Substack" if fr else "All Substack publications"}</a></p></article>')

if __name__ == "__main__":
    if sys.argv[1:] != ["--refresh"]:
        raise SystemExit("Usage: python3 substack_pages.py --refresh")
    refresh(pathlib.Path(__file__).parent)
