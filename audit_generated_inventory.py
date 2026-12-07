"""Audit generated site inventory; distinguish sitemap routes from actual HTML files."""
import json
import re
import sys
import urllib.parse
import urllib.robotparser
from pathlib import Path
from audit_public_inspectio import Page, sitemap_urls, noindex_token

BASE="https://crowleycoofficial-ops.github.io/"
REQUIRED_ROUTES=("", "fr/", "en/") + tuple(f"{lang}/{route}/" for lang in ("fr","en") for route in ("craft","books","library","research","technology","archives","about","books/daemon"))

def generated_base(root):
    p=Page()
    p.feed((Path(root)/"index.html").read_text(encoding="utf-8"))
    if len(p.canonicals)!=1:
        raise ValueError("gateway must declare exactly one canonical")
    base=p.canonicals[0]
    u=urllib.parse.urlsplit(base)
    if u.scheme!="https" or not u.netloc or u.username or u.password or u.query or u.fragment or not u.path.endswith("/"):
        raise ValueError("invalid gateway canonical")
    return base

def classify(root,base=None):
    root=Path(root)
    base=base or generated_base(root)
    sitemap=sitemap_urls((root/"sitemap.xml").read_bytes())
    listed=set(sitemap)
    records=[]
    for f in sorted(root.rglob("*.html")):
        path=f.relative_to(root).as_posix()
        route=path.removesuffix("index.html") if path.endswith("/index.html") or path=="index.html" else path
        url=urllib.parse.urljoin(base,route)
        p=Page()
        p.feed(f.read_text(encoding="utf-8"))
        canon=p.canonicals[0] if len(p.canonicals)==1 else None
        noindex=noindex_token([m["content"] for m in p.robots])
        if url in listed:
            reason="sitemap_member"
        elif re.fullmatch(r"google[0-9a-f]+[.]html",path) and f.read_text(encoding="utf-8").strip()=="google-site-verification: "+path:
            reason="search_console_verification_file"
        elif noindex:
            reason="explicit_noindex"
        elif canon and urllib.parse.urlsplit(canon).netloc!=urllib.parse.urlsplit(base).netloc:
            reason="external_canonical"
        elif canon and canon!=url:
            reason="different_internal_canonical"
        else:
            reason="unlisted_review_required"
        records.append(dict(path=path,url=url,canonical=canon,noindex=noindex,hreflang=p.alternates,jsonld_parse=p.schemas,classification=reason))
    pages={r["url"]:r for r in records}
    findings=[]
    # During the domain migration, an obsolete self-canonical must not be
    # mistaken for an intentionally syndicated external canonical.
    target_host=urllib.parse.urlsplit(base).hostname
    if target_host in ("luxferox.eu","www.luxferox.eu"):
        obsolete_hosts={"crowleycoofficial-ops.github.io","luxferox.eu","www.luxferox.eu"}-{target_host}
        for p in records:
            if p["canonical"] and urllib.parse.urlsplit(p["canonical"]).hostname in obsolete_hosts:
                findings.append(dict(kind="legacy_domain_canonical",url=p["url"],canonical=p["canonical"]))
            for alt in p["hreflang"]:
                if urllib.parse.urlsplit(alt["href"]).hostname in obsolete_hosts:
                    findings.append(dict(kind="legacy_domain_hreflang",url=p["url"],target=alt["href"]))
    robots=urllib.robotparser.RobotFileParser()
    robots.parse((root/"robots.txt").read_text(encoding="utf-8").splitlines())
    if robots.site_maps()!=[base+"sitemap.xml"]:
        findings.append(dict(kind="robots_sitemap_mismatch",actual=robots.site_maps()))
    for route in REQUIRED_ROUTES:
        u=base+route
        if u not in listed:
            findings.append(dict(kind="required_route_missing_from_sitemap",url=u))
    for p in records:
        if p["canonical"]==p["url"] and not p["noindex"] and p["url"] not in listed and p["path"].startswith(("fr/","en/")):
            findings.append(dict(kind="self_canonical_public_route_unlisted",url=p["url"]))
    for u in sorted(listed):
        if not robots.can_fetch("Googlebot",u):
            findings.append(dict(kind="robots_disallows_sitemap_url",url=u))
    if len(sitemap)!=len(listed):
        findings.append(dict(kind="duplicate_sitemap_url"))
    for u in sorted(listed):
        p=pages.get(u)
        if p is None:
            findings.append(dict(kind="sitemap_route_not_materialized",url=u))
            continue
        if p["canonical"]!=u or p["noindex"] or "invalid_json" in p["jsonld_parse"]:
            findings.append(dict(kind="sitemap_metadata_conflict",url=u))
        if not p["hreflang"]:
            findings.append(dict(kind="no_hreflang_review",url=u))
            continue
        group={a["lang"]:a["href"] for a in p["hreflang"]}
        if len(group)!=len(p["hreflang"]):
            findings.append(dict(kind="duplicate_hreflang_language",url=u))
        for alt in group.values():
            target=pages.get(alt)
            if not target or {a["lang"]:a["href"] for a in target["hreflang"]}!=group:
                findings.append(dict(kind="hreflang_group_mismatch",url=u,target=alt))
    for u in (base,base+"fr/",base+"en/"):
        if u not in pages or {a["lang"]:a["href"] for a in pages[u]["hreflang"]}!={"fr":base+"fr/","en":base+"en/","x-default":base}:
            findings.append(dict(kind="home_group_mismatch",url=u))
    counts={}
    for p in records:
        counts[p["classification"]]=counts.get(p["classification"],0)+1
    return dict(schema="lf.generated.inventory.v1",base=base,actual_html=len(records),sitemap_unique=len(listed),counts=counts,findings=findings,excluded=[p for p in records if p["classification"]!="sitemap_member"],scope="generated artifact, not proof of Google indexation")

if __name__=="__main__":
    report=classify(sys.argv[1])
    Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="excluded"},ensure_ascii=False,indent=2))
    print("UNLISTED_REVIEW",json.dumps([p["path"] for p in report["excluded"] if p["classification"]=="unlisted_review_required"],ensure_ascii=False))
    if report["findings"]:
        sys.exit(1)
