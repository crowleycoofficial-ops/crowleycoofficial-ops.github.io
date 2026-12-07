"""Read-only public HTTP inspection. No Search Console or indexing claims."""
import concurrent.futures
import datetime
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://crowleycoofficial-ops.github.io/"
HOST = urllib.parse.urlsplit(BASE).netloc
LIMIT = 16 * 1024 * 1024
PILLARS = ["", "fr/", "en/", "fr/about/", "en/about/",
           "fr/library/", "en/library/", "fr/research/", "en/research/",
           "fr/books/", "en/books/"]
RESOURCES = ["robots.txt", "sitemap.xml", "llms.txt", "site-release.json"]
AGENTS = ["Googlebot", "bingbot", "OAI-SearchBot"]

def local_url(url):
    p = urllib.parse.urlsplit(url)
    return p.scheme == "https" and p.netloc == HOST and not p.username and not p.password

class LocalRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not local_url(newurl):
            raise ValueError("cross-origin redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(path):
    url = urllib.parse.urljoin(BASE, path)
    result = {"requested": url}
    if not local_url(url):
        return result | {"state": "outside_scope"}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Lux-Ferox-public-audit/1.0", "Cache-Control": "no-cache"})
        with urllib.request.build_opener(LocalRedirect()).open(req, timeout=20) as r:
            body = r.read(LIMIT+1)
            result.update(status=r.status, final_url=r.geturl(),
                          content_type=r.headers.get("Content-Type"),
                          x_robots_tag=r.headers.get_all("X-Robots-Tag", []))
            if len(body) > LIMIT:
                return result | {"state": "size_limit"}
            return result | {"state": "retrieved", "bytes": len(body),
                             "sha256": hashlib.sha256(body).hexdigest(),
                             "body": body}
    except urllib.error.HTTPError as e:
        return result | {"state": "http_error", "status": e.code}
    except Exception as e:
        return result | {"state": "transport_error", "detail": str(e)}

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonicals, self.alternates, self.robots, self.schemas = [], [], [], []
        self.lang, self._ld = None, None
        self.links = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "link":
            rel = (a.get("rel") or "").lower().split()
            if "canonical" in rel:
                self.canonicals.append(a.get("href"))
            if "alternate" in rel and a.get("hreflang"):
                self.alternates.append({"lang": a["hreflang"], "href": a.get("href")})
        if tag == "meta" and (a.get("name") or "").lower() in ["robots", "googlebot", "bingbot", "oai-searchbot"]:
            self.robots.append({"name": a["name"], "content": a.get("content")})
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._ld = []
    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
    def handle_endtag(self, tag):
        if tag == "script" and self._ld is not None:
            try:
                json.loads("".join(self._ld))
                self.schemas.append("parsed")
            except ValueError:
                self.schemas.append("invalid_json")
            self._ld = None

def inspect_html(row):
    body = row.pop("body", None)
    if body is None:
        return row
    if "text/html" not in (row.get("content_type") or "").lower():
        return row | {"html_state": "unexpected_content_type"}
    p = Page()
    p.feed(body.decode("utf-8", errors="replace"))
    return row | {"html_state": "parsed", "lang": p.lang, "canonical": p.canonicals,
                  "hreflang": p.alternates, "meta_robots": p.robots,
                  "jsonld_parse": p.schemas, "links": p.links}

def sitemap_urls(body):
    root = ET.fromstring(body)
    if root.tag.split("}")[-1] != "urlset":
        raise ValueError("not a sitemap URL set; nested indexes not traversed")
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [e.text.strip() for e in root.findall("s:url/s:loc", ns) if e.text]

def noindex_token(values):
    return any(re.search(r"(?<![\w-])noindex(?![\w-])", s or "", re.I) for s in values)

def main():
    report = {"schema": "lf.public.inspectio.v1", "captured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "base": BASE, "scope": "public HTTP; all unique same-origin sitemap URLs plus pillars; no search-engine index or CWV measurement",
              "resources": {}, "pages": [], "findings": []}
    robots = None
    urls = None
    for resource in RESOURCES:
        row = fetch(resource)
        body = row.pop("body", None)
        if body is not None:
            try:
                if resource == "sitemap.xml":
                    urls = sitemap_urls(body)
                    row["url_count"] = len(urls)
                    row["unique_url_count"] = len(set(urls))
                    row["outside_origin_count"] = sum(not local_url(u) for u in urls)
                elif resource == "robots.txt":
                    robots = urllib.robotparser.RobotFileParser()
                    robots.parse(body.decode("utf-8", errors="replace").splitlines())
                    row["parser_note"] = "stdlib robots approximation; not engine-specific proof"
                elif resource == "site-release.json":
                    release = json.loads(body)
                    row["reported_commit"] = release.get("commit")
                elif resource == "llms.txt":
                    row["nonempty"] = bool(body.strip())
            except (ValueError, ET.ParseError, AttributeError) as e:
                row["parse_error"] = str(e)
        report["resources"][resource] = row
    targets = sorted(set((urls or []) + [urllib.parse.urljoin(BASE,p) for p in PILLARS]))
    report["sitemap_target_count"] = len(set(urls or []))
    if len(targets) > 2000:
        raise ValueError("sitemap scope exceeds 2000 URLs; split audit explicitly")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        report["pages"] = list(pool.map(lambda p: inspect_html(fetch(p)), targets))
    pages = {p["requested"]: p for p in report["pages"]}
    for p in report["pages"]:
        u = p["requested"]
        if p.get("html_state") != "parsed":
            report["findings"].append({"url": u, "kind": "page_unverified"})
            continue
        p["sitemap_member"] = u in urls if urls is not None else None
        p["robots_approximate"] = {a: robots.can_fetch(a, u) for a in AGENTS} if robots else None
        if noindex_token(p.get("x_robots_tag", []) + [m["content"] for m in p["meta_robots"]]):
            report["findings"].append({"url": u, "kind": "noindex_observed_review_scope"})
        if len(p["canonical"]) != 1 or p["canonical"][0] != p["final_url"]:
            report["findings"].append({"url": u, "kind": "canonical_review"})
        if "invalid_json" in p["jsonld_parse"]:
            report["findings"].append({"url": u, "kind": "invalid_jsonld"})
        if p["sitemap_member"] is False:
            report["findings"].append({"url": u, "kind": "not_in_sitemap_review"})
        for alt in p["hreflang"]:
            target = pages.get(alt["href"])
            if target and target.get("html_state") == "parsed":
                if not any(a["href"] == u for a in target["hreflang"]):
                    report["findings"].append({"url": u, "target": alt["href"], "kind": "hreflang_reciprocity_review"})
    linked_outside = set()
    known_links = 0
    for p in report["pages"]:
        if p.get("html_state") != "parsed":
            continue
        for href in p.pop("links", []):
            dest=urllib.parse.urldefrag(urllib.parse.urljoin(p["final_url"],href))[0]
            if not local_url(dest):
                continue
            if dest in pages:
                known_links+=1
                if pages[dest].get("html_state")!="parsed":
                    report["findings"].append({"url":p["requested"],"target":dest,"kind":"internal_target_unverified"})
            else:
                linked_outside.add(dest)
    report["internal_link_occurrences_in_sample"]=known_links
    report["internal_link_targets_not_fetched"]=sorted(linked_outside)
    # Check status of non-sitemap links without downloading potentially large PDFs/models.
    def probe(u):
        try:
            req=urllib.request.Request(u,method="HEAD",headers={"User-Agent":"Lux-Ferox-public-audit/1.0"})
            with urllib.request.build_opener(LocalRedirect()).open(req,timeout=20) as r:
                return {"url":u,"status":r.status,"final_url":r.geturl(),"method":"HEAD"}
        except urllib.error.HTTPError as e:
            return {"url":u,"status":e.code,"method":"HEAD","state":"http_error"}
        except Exception as e:
            return {"url":u,"method":"HEAD","state":"transport_error","detail":str(e)}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        report["outside_sitemap_probes"]=list(pool.map(probe,sorted(linked_outside)))
    report["outside_sitemap_http_status_counts"]={str(k):sum(x.get("status")==k for x in report["outside_sitemap_probes"]) for k in set(x.get("status") for x in report["outside_sitemap_probes"])}
    report["outside_sitemap_non_2xx"]=[x for x in report["outside_sitemap_probes"] if not 200<=x.get("status",0)<300]
    report["retrieved_html"] = sum(p.get("html_state") == "parsed" for p in report["pages"])
    report["expected_html"] = len(targets)
    end=fetch("site-release.json")
    report["release_stable_during_capture"]=end.get("sha256") is not None and end.get("sha256")==report["resources"]["site-release.json"].get("sha256")
    report["indexation_verified"] = False
    report["schema_vocabulary_validated"] = False
    report["findings_are_review_items"] = True
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "inspectio-report.json")
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("captured_at","resources","retrieved_html","expected_html","sitemap_target_count","release_stable_during_capture","internal_link_occurrences_in_sample","outside_sitemap_http_status_counts","outside_sitemap_non_2xx","findings")}, ensure_ascii=False, indent=2))
    print("OUTSIDE_SITEMAP_HEAD_PROBES",len(linked_outside))
    if not report["release_stable_during_capture"] or report["retrieved_html"] != len(targets) or any(r["state"] != "retrieved" or r.get("parse_error") for r in report["resources"].values()):
        return 2
    return 0

def self_test():
    assert local_url(BASE)
    assert not local_url("https://crowleycoofficial-ops.github.io.example.com/")
    assert not local_url("https://user@crowleycoofficial-ops.github.io/")
    assert noindex_token(["googlebot: noindex, follow"])
    assert not noindex_token(["index, follow"])
    p = Page()
    p.feed('<html lang="fr"><link rel="canonical" href="'+BASE+'fr/"><script type="application/ld+json">{"@type":"WebPage"}</script>')
    assert p.lang == "fr" and p.canonicals == [BASE+"fr/"] and p.schemas == ["parsed"]
    p.feed('<script type="application/ld+json">invalid</script>')
    assert p.schemas[-1] == "invalid_json"
    assert sitemap_urls(b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.org/</loc></url></urlset>') == ["https://example.org/"]
    print("INSPECTIO_SELF_TEST_PASS")

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        sys.exit(main())
