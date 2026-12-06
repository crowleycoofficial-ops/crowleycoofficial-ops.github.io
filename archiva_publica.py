"""Public archival source directory. No requests, document copying or extraction."""
import json,re
from datetime import date
from html import escape
from pathlib import Path
from archive_policy import official_url
from urllib.parse import urlsplit

HOSTS={"FR":{"www.archives-nationales.culture.gouv.fr"},
       "US":{"www.archives.gov","www.foia.gov"},
       "GB":{"discovery.nationalarchives.gov.uk"}}
KINDS={"catalogue","access-guidance","reuse-guidance"}
# Exact institutional communication pointer only; not a new document host.
COMMUNICATION_ONLY={"us-pursue-announcement":"https://www.war.gov/serve-from-netstorage/News/Releases/Release/Article/4480582/department-of-war-releases-unidentified-anomalous-phenomena-files-in-historic-t/index.html"}

def validate(data):
    if set(data)!={"schema","scope","sources"} or data["schema"]!="lf.archiva-publica.sources.v1" or not isinstance(data["sources"],list) or len(data["sources"])>100:
        raise ValueError("Invalid source registry")
    seen=set();urls=set()
    for x in data["sources"]:
        if set(x)!={"id","institution","country","kind","url","label","status","rights","checked_on"}:
            raise ValueError("Unexpected source fields")
        u=urlsplit(x["url"])
        if not re.fullmatch(r"[a-z0-9-]{1,60}",x["id"]) or x["id"] in seen or x["url"] in urls:
            raise ValueError("Duplicate or invalid source")
        if x["id"] in COMMUNICATION_ONLY:
            if x["url"]!=COMMUNICATION_ONLY[x["id"]] or x["country"]!="US" or x["kind"]!="access-guidance":
                raise ValueError("Institutional communication pointer only")
        elif u.hostname not in HOSTS.get(x["country"],set()) or not official_url(x["url"]) and x["url"]!="https://www.foia.gov/":
            raise ValueError("Unapproved institutional URL")
        if u.query or u.fragment or x["kind"] not in KINDS or x["status"]!="reference-only" or x["rights"]!="not-assessed":
            raise ValueError("Sources are references only")
        if not isinstance(x["institution"],str) or not x["institution"].strip() or set(x["label"])!={"fr","en"} or not all(isinstance(v,str) and v.strip() for v in x["label"].values()):
            raise ValueError("Missing label")
        date.fromisoformat(x["checked_on"])
        seen.add(x["id"]);urls.add(x["url"])
    return data
def publish(root,out):
    data=validate(json.loads((root/"data"/"archiva-publica-sources.json").read_text(encoding="utf-8")))
    (out/"archiva-publica-sources.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("ARCHIVA_PUBLICA:",len(data["sources"]),"reference-only sources")
    return data
def render(lang,data,d,local):
    h=lambda s:escape(str(s),quote=True)
    fr=lang=="fr"
    items="".join('<li><a rel="noopener noreferrer" href="'+h(x["url"])+'">'+h(x["institution"])+' — '+h(x["label"][lang])+'</a></li>' for x in data["sources"])
    return '<section class="section"><h2>ARCHIVA PUBLICA</h2><p>'+("Répertoire de sources institutionnelles. Aucun document n’est automatiquement importé ; les droits doivent être vérifiés individuellement." if fr else "Institutional source directory. No documents are imported automatically; rights require individual review.")+'</p><ul>'+items+'</ul><p><a href="'+h(local(d,"archiva-publica-sources.json"))+'">JSON</a></p></section>'
