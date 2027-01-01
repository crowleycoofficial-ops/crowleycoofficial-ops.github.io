"""Public Substack bibliographic ingestion. Never fetch authenticated content."""
import argparse
import hashlib
import editorial_language
import substack_errata
import json
import pathlib
import re
import sys
import tempfile
import unicodedata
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

def own_feed_author(item):
    # A publication host is not evidence that its author wrote every item.
    # Accept only explicitly attributed single-author entries. Names are
    # publisher declarations, not authenticated authorship.
    names = []
    for child in item:
        if child.tag in ("author", "{http://purl.org/dc/elements/1.1/}creator"):
            value = unicodedata.normalize("NFC", " ".join((child.text or "").split())).casefold()
            names.append(value)
    return bool(names) and all(x == "françois mathieu" for x in names)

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
        if not own_feed_author(item):
            continue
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
        # Title/date/link only: descriptions may reproduce guest or quoted text.
        records.append(record(link, item.findtext("title", ""),
                              "", date,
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

def reviewed_links(records):
    """Public links only. Once archived, the local edition takes precedence."""
    path = pathlib.Path(__file__).parent / "data" / "substack-links.json"
    links = json.loads(path.read_text(encoding="utf-8"))
    known = {x["url"] for x in records}
    return merge([record(x["url"], x["title"], "", x["date"], x["language"], already_plain=True)
                  for x in links if canonical(x["url"]) not in known])


def load(root):
    seed = root/"data"/"substack-archive.json"
    # The committed, author-provided archive is the only persistent input.
    # A cache or previous public response does not constitute author approval.
    records = merge(parse_archive(seed.read_bytes())) if seed.exists() else []
    # Fresh feed metadata is optional. Only the local, committed author
    # archive is eligible for full text. No automatic third-party additions.
    return records

def write_cache(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temp = pathlib.Path(handle.name)
        try:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def refresh(root, feed_file=None):
    records = load(root)
    source = "operator_capture" if feed_file is not None else "upstream"
    status = {"source": source, "feed": FEED, "archive_records": len(records), "candidates": []}
    try:
        if feed_file is None:
            raw = fetch(FEED)
        else:
            with feed_file.open("rb") as handle:
                raw = handle.read(LIMIT + 1)
            if len(raw) > LIMIT:
                raise ValueError("Response exceeds size limit")
        status.update(state="collected", feed_sha256=hashlib.sha256(raw).hexdigest(),
                      candidates=merge(parse_feed(raw)))
        print("Attributed feed candidates (not automatically admitted):", len(status["candidates"]))
    except (OSError, ValueError, ET.ParseError, TypeError) as error:
        status.update(state="unavailable", error=type(error).__name__)
        if isinstance(error, urllib.error.HTTPError):
            status["http_status"] = error.code
        print("RSS unavailable; preserving last archive:", error, file=sys.stderr)
    if status["state"] == "collected":
        known = {x["url"] for x in records + reviewed_links(records)}
        pending = [x for x in status["candidates"] if x["url"] not in known]
        if pending:
            print(f"::warning::{len(pending)} new Substack link(s) to review for data/substack-links.json")
            for item in pending:
                print(item["url"])
    else:
        print("::warning::Substack RSS unavailable. Check the public archive for missing links.")
    cache = root/".substack-cache"
    write_cache(cache/"substack-rss-status.json", status)
    if status["state"] != "collected" and not records:
        raise ValueError("RSS unavailable and no committed archive")
    write_cache(cache/"substack.json", payload(records))
    print("Substack archive:", len(records), "public records")
    return status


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
        text += f'<article class="card"><span class="kicker">SUBSTACK · {h(x["date"])}</span><h2><a href="{h(local(d,l+"/"+route(x)))}">{editorial_language.title_markup(x)}</a></h2><p>{editorial_language.label(l,x)}</p><p>{h(x["description"])}</p></article>'
    return text+'</div></section>'

def render_article(l, article, d, local, full=None, row=None):
    fr = l == "fr"
    language, _ = editorial_language.body_language(row or article)
    attr = f' lang="{language}"' if language != "und" else ''
    body = (f'<div class="substack-article"{attr}>'+full+'</div>') if full is not None else f'<p>{h(article["description"])}</p>'
    scope = ("Article intégral issu de l’export public de l’auteur." if fr else "Full article from the author’s public export.") if full is not None else ("Notice éditoriale ; extrait dans sa langue originale." if fr else "Editorial record; excerpt in its original language.")
    correction=substack_errata.render(l,article.get("erratum"))
    if article["id"]=="substack-e6a5a63c376ff510e4d4":
        note=("Rectification d’identité : le texte historique cite par erreur l’ORCID 0009-0004-1848-870X, qui ne doit pas être attribué à François Mathieu. Son ORCID personnel est 0009-0008-9301-9793. Le texte original est conservé." if fr else "Identity correction: the historical text mistakenly cites ORCID 0009-0004-1848-870X, which must not be attributed to François Mathieu. His personal ORCID is 0009-0008-9301-9793. The original text is preserved.")
        correction=f'<p class="scope-note" data-identity-correction="orcid-conflict">{h(note)}</p>'
    return (f'<article class="section"><p class="kicker">SUBSTACK · {h(article["date"])}</p>{correction}'
            f'<p class="scope-note">{h(scope)} {"Non évalué indépendamment." if fr else "Not independently reviewed."}</p>'
            f'{body}<p><a class="button" href="{h(article["url"])}">{"Lire la publication originale" if fr else "Read the original publication"} ↗</a></p>'
            f'<p><a href="{h(local(d,l+"/notes/substack"))}">{"Toutes les publications Substack" if fr else "All Substack publications"}</a></p></article>')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", required=True)
    parser.add_argument("--feed-file", type=pathlib.Path, help="Local copy of the publisher's public RSS")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if no candidates are collected")
    args = parser.parse_args()
    status = refresh(pathlib.Path(__file__).parent, args.feed_file)
    if (args.strict or args.feed_file is not None) and status["state"] != "collected":
        raise SystemExit(1)
