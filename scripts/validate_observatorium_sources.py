"""Offline FONTES v1 structural validator; no network calls."""
import datetime, json, re, sys
from pathlib import Path
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ["ai","science","intelligence","geopolitics","defense-industry","robotics","transhumanism","cybernetics","industry","energy-space","cognitive-warfare","economics"]
KINDS = ["bibliography","repository","institution","legal","research","standards","industry"]
ACCESS = ["manual","api","rss"]
FIELDS = ["id","name","kind","access","url","categories","description","document_status","connector_status","scope","checked_on"]
def require(ok, message):
    if not ok:
        raise ValueError(message)
def validate(d):
    require(set(d)=={"schema_version","campaign","updated","categories","sources"}, "root fields")
    require(d["schema_version"]=="1.0", "version")
    datetime.date.fromisoformat(d["updated"])
    require([c["id"] for c in d["categories"]]==CATEGORIES, "category ids")
    for c in d["categories"]:
        require(set(c)=={"id","fr","en"} and all(isinstance(c[k],str) and c[k].strip() for k in ("fr","en")), "category labels")
    ids=set(); urls=set(); covered=set()
    require(len(d["sources"])>=12, "minimum sources")
    for s in d["sources"]:
        require(set(s)==set(FIELDS), "source fields")
        i=s["id"]; require(isinstance(i,str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",i) and i not in ids, "source id")
        ids.add(i)
        u=urlsplit(s["url"])
        require(u.scheme=="https" and u.hostname and not u.username and not u.password and not u.fragment and s["url"] not in urls, "source url")
        urls.add(s["url"])
        require(s["kind"] in KINDS and s["access"] in ACCESS, "source type")
        require(isinstance(s["name"],str) and s["name"].strip(), "name")
        require(isinstance(s["categories"],list) and s["categories"] and len(set(s["categories"]))==len(s["categories"]) and set(s["categories"])<=set(CATEGORIES), "tags")
        covered.update(s["categories"])
        require(set(s["description"])=={"fr","en"} and all(isinstance(v,str) and v.strip() for v in s["description"].values()), "translations")
        require(s["scope"]=="public_documents" and s["connector_status"]=="not_tested", "scope or untested connector")
        require(s["document_status"] in {"catalogued","documentation_checked"}, "document status")
        if s["document_status"]=="documentation_checked":
            require(isinstance(s["checked_on"],str), "missing check date")
            require(datetime.date.fromisoformat(s["checked_on"])<=datetime.date.fromisoformat(d["updated"]), "check date in future")
        else:
            require(s["checked_on"] is None, "unverified date")
    require(covered==set(CATEGORIES), "coverage")
    return len(ids)
if __name__=="__main__":
    try:
        data=json.loads((ROOT/"data/observatorium/sources.json").read_text(encoding="utf-8"))
        count=validate(data)
        for lang in ("fr","en"):
            page=(ROOT/lang/"news/sources/index.html").read_text(encoding="utf-8")
            for s in data["sources"]:
                require(f'id="source-{s["id"]}"' in page, "missing source in "+lang)
        print(f"FONTES: {count} sources / {len(CATEGORIES)} categories validated; endpoints not tested")
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(f"FONTES: {exc}",file=sys.stderr);sys.exit(1)
