"""INDEXATIO II: bounded read-only public HTTP certification; no indexing claims."""
import concurrent.futures
import datetime
import hashlib
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse as u
import urllib.request as req
import urllib.robotparser
from pathlib import Path
from audit_public_inspectio import Page, sitemap_urls, noindex_token

BASE = "https://www.luxferox.eu/"
HOSTS = {"www.luxferox.eu", "luxferox.eu", "crowleycoofficial-ops.github.io"}
ORIGINS = [scheme + "://" + host + "/" for scheme in ("http", "https")
           for host in sorted(HOSTS) if scheme + "://" + host + "/" != BASE]
SECTIONS = ("about", "archives", "legal", "ai", "craft/profile", "craft/works",
            "craft/living-heritage", "craft/metalwork", "craft/whipmaking",
            "craft/leatherwork", "craft/jewellery", "craft/engraving", "craft/sculpture")
CRITICAL = [lang + "/" + s + "/" for lang in ("fr", "en") for s in SECTIONS]
AGENTS = {
    "browser": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36",
    "Googlebot": "Googlebot",
    "bingbot": "bingbot",
    "OAI-SearchBot": "OAI-SearchBot",
}
LIMIT = 16 * 1024 * 1024
MAX_URLS = 2000
LOCK = threading.Lock()
NEXT = 0.0

class NoRedirect(req.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def allowed(url):
    p = u.urlsplit(url)
    return p.scheme in ("http", "https") and p.netloc in HOSTS and not p.fragment

def throttle():
    global NEXT
    with LOCK:
        now = time.monotonic()
        wait = max(0, NEXT - now)
        NEXT = max(NEXT, now) + 0.25
    if wait:
        time.sleep(wait)

def fetch(url, agent="browser"):
    row = {"url": url, "agent": agent, "chain": []}
    current = url
    try:
        for _ in range(6):
            if not allowed(current):
                raise ValueError("outside allowed origins")
            throttle()
            request = req.Request(current, headers={"User-Agent": AGENTS[agent]})
            opener = req.build_opener(NoRedirect())
            try:
                response = opener.open(request, timeout=12)
            except urllib.error.HTTPError as error:
                response = error
            with response as res:
                code = res.code
                row["chain"].append({"url": current, "status": code})
                location = res.headers.get("Location")
                if code in (301, 302, 303, 307, 308) and location:
                    nxt = u.urljoin(current, location)
                    row["chain"][-1]["location"] = nxt
                    if u.urlsplit(current).scheme == "https" and u.urlsplit(nxt).scheme != "https":
                        raise ValueError("HTTPS downgrade")
                    current = nxt
                    continue
                row.update(status=code, final_url=current, mime=res.headers.get_content_type(),
                           x_robots=res.headers.get_all("X-Robots-Tag", []))
                if code == 200:
                    raw = res.read(LIMIT+1)
                    if len(raw) > LIMIT:
                        raise ValueError("body exceeds limit")
                    row.update(body=raw, sha256=hashlib.sha256(raw).hexdigest())
                return row
        raise ValueError("redirect limit exceeded")
    except (OSError, ValueError, urllib.error.URLError) as exc:
        row["error"] = str(exc)
        return row

def direct(row, expected, mime):
    return (not row.get("error") and row.get("status") == 200
            and row.get("final_url") == expected and len(row["chain"]) == 1
            and row.get("mime") in mime)

def permanent(row, expected):
    return (not row.get("error") and row.get("status") == 200
            and row.get("final_url") == expected and len(row["chain"]) >= 2
            and all(h["status"] in (301, 308) for h in row["chain"][:-1]))

def parse_page(row):
    body = row.pop("body", None)
    if body is not None and row.get("mime") == "text/html":
        p = Page()
        p.feed(body.decode("utf-8", errors="replace"))
        row.update(canonical=p.canonicals, hreflang=p.alternates, meta_robots=p.robots,
                   jsonld=p.schemas, lang=p.lang)
    return row

def page_issues(row):
    url = row["url"]
    issues = []
    if not direct(row, url, {"text/html"}):
        return ["not_direct_html_200"]
    if row.get("canonical") != [url]:
        issues.append("canonical_mismatch")
    if noindex_token(row.get("x_robots", []) + [m["content"] for m in row.get("meta_robots", [])]):
        issues.append("noindex")
    if any(re.search(r"(?<![\w-])none(?![\w-])", s or "", re.I)
           for s in row.get("x_robots", []) + [m["content"] for m in row.get("meta_robots", [])]):
        issues.append("robots_none")
    if "invalid_json" in row.get("jsonld", []):
        issues.append("invalid_jsonld")
    group = row.get("hreflang", [])
    langs = {a["lang"]: a["href"] for a in group}
    if not group or len(group) != len(langs) or url not in langs.values():
        issues.append("invalid_hreflang_group")
    if any(not (a["href"] or "").startswith(BASE) for a in group):
        issues.append("hreflang_wrong_origin")
    return issues

def run(output):
    report = {"schema": "lf.indexatio.public.v2", "base": BASE,
              "captured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "scope": "HTTP observations only; simulated user agents; not verified search bots or Search Console",
              "resources": {}, "pages": [], "redirects": [], "agent_probes": [], "findings": []}
    def issue(kind, url, **detail):
        report["findings"].append({"kind": kind, "url": url, **detail})
    def save():
        Path(output).write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    urls = []
    robots = None
    initial = None
    for route, mime in (("site-release.json", {"application/json"}),
                        ("robots.txt", {"text/plain"}),
                        ("sitemap.xml", {"application/xml", "text/xml"})):
        row = fetch(BASE + route)
        body = row.pop("body", None)
        report["resources"][route] = row
        if not direct(row, BASE + route, mime) or body is None:
            issue("resource_unverified", BASE + route)
            continue
        if noindex_token(row["x_robots"]) and route == "sitemap.xml":
            issue("sitemap_x_robots_noindex_review", BASE + route)
        try:
            if route == "site-release.json":
                initial = row["sha256"]
                report["revision"] = json.loads(body)["commit"]
            elif route == "sitemap.xml":
                urls = sitemap_urls(body)
            else:
                robots = urllib.robotparser.RobotFileParser()
                robots.parse(body.decode("utf-8").splitlines())
                if robots.site_maps() != [BASE+"sitemap.xml"]:
                    issue("robots_sitemap_mismatch", BASE + route, actual=robots.site_maps())
        except (ValueError, KeyError, TypeError, SyntaxError) as e:
            issue("resource_parse_error", BASE+route, detail=str(e))
    report["sitemap_count"] = len(urls)
    report["sitemap_unique"] = len(set(urls))
    if not urls or len(urls) != len(set(urls)) or len(urls) > MAX_URLS:
        issue("invalid_sitemap_size_or_duplicates", BASE+"sitemap.xml")
    if any(not x.startswith(BASE) or not allowed(x) or u.urlsplit(x).query
           or x == BASE+"sitemap.xml" for x in urls):
        issue("sitemap_invalid_origin_or_self_reference", BASE+"sitemap.xml")
    if len(urls) > MAX_URLS:
        save()
        return 2
    targets = sorted({x for x in urls if x.startswith(BASE) and allowed(x)}
                     | {BASE+x for x in CRITICAL})
    for route in CRITICAL:
        if BASE+route not in urls:
            issue("critical_route_missing_from_sitemap", BASE+route)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        report["pages"] = list(pool.map(lambda x: parse_page(fetch(x)), targets))
        report["redirects"] = list(pool.map(
            lambda x: {k:v for k,v in fetch(x).items() if k != "body"},
            [origin+route for origin in ORIGINS for route in ("", "fr/", "en/", "sitemap.xml", "robots.txt", *CRITICAL)]))
        report["agent_probes"] = list(pool.map(lambda pair: parse_page(fetch(*pair)),
            [(BASE+route, agent) for agent in AGENTS if agent != "browser"
             for route in ("", "fr/", "en/", *CRITICAL, "robots.txt", "sitemap.xml")]))
    pages = {p["url"]:p for p in report["pages"]}
    for page in report["pages"]:
        for kind in page_issues(page):
            issue(kind, page["url"])
        if robots:
            for agent in ("Googlebot", "bingbot", "OAI-SearchBot"):
                if not robots.can_fetch(agent, page["url"]):
                    issue("robots_disallows_url", page["url"], agent=agent)
        group = {a["lang"]:a["href"] for a in page.get("hreflang", [])}
        for target in group.values():
            other = pages.get(target)
            if not other or {a["lang"]:a["href"] for a in other.get("hreflang", [])} != group:
                issue("hreflang_not_reciprocal", page["url"], target=target)
    for row in report["redirects"]:
        expected = BASE + u.urlsplit(row["url"]).path.lstrip("/")
        if not permanent(row, expected):
            issue("permanent_redirect_unverified", row["url"], expected=expected)
    for row in report["agent_probes"]:
        path = u.urlsplit(row["url"]).path
        if path in ("/robots.txt", "/sitemap.xml"):
            resource = report["resources"][path.lstrip("/")]
            if not direct(row, row["url"], {resource.get("mime")}) or row.get("sha256") != resource.get("sha256"):
                issue("agent_resource_difference", row["url"], agent=row["agent"])
        else:
            reference = pages.get(row["url"], {})
            for kind in page_issues(row):
                issue("agent_"+kind, row["url"], agent=row["agent"])
            for key in ("canonical", "hreflang", "meta_robots"):
                if row.get(key) != reference.get(key):
                    issue("agent_metadata_difference", row["url"], agent=row["agent"], field=key)
    end = fetch(BASE+"site-release.json")
    report["release_stable"] = initial is not None and end.get("sha256") == initial
    if not report["release_stable"]:
        issue("release_changed_or_unverified", BASE+"site-release.json")
    report["search_console_validated"] = False
    report["authentic_bot_access_validated"] = False
    report["robots_parser_note"] = "Python stdlib approximation; not engine-specific proof"
    report["summary"] = {"pages_checked":len(report["pages"]), "redirects_checked":len(report["redirects"]),
                         "agent_probes":len(report["agent_probes"]), "findings":len(report["findings"])}
    save()
    print("INDEXATIO_II", json.dumps(report["summary"]))
    return 1 if report["findings"] else 0

def self_test():
    assert not allowed("https://www.luxferox.eu.example.org/")
    assert not allowed("https://www.luxferox.eu@other.org/")
    url = BASE+"fr/"
    row = {"url":url,"final_url":url,"status":200,"mime":"text/html","chain":[{"status":200}],
           "body":('<html lang="fr"><link rel="canonical" href="'+url+'"><link rel="alternate" hreflang="fr" href="'+url+'">').encode()}
    assert not page_issues(parse_page(row))
    row["x_robots"] = ["googlebot: noindex"]
    assert "noindex" in page_issues(row)
    redirect = {"status":200,"final_url":url,"chain":[{"status":301},{"status":200}]}
    assert permanent(redirect,url)
    redirect["chain"][0]["status"] = 302
    assert not permanent(redirect,url)
    assert not direct(redirect,url,{"text/html"})
    assert len(CRITICAL) == 26 and len(set(CRITICAL)) == 26
    print("INDEXATIO_II_SELF_TEST_PASS")

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        sys.exit(run(sys.argv[1] if len(sys.argv)>1 else "indexatio-public.json"))
