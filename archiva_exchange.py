"""Metadata-only archive exchange. No document text, acquisition or evidence promotion."""
import json
from archiva_catalogue import SCHEMA
from archiva_publica import HOSTS, ODNI_2023_PDF, ODNI_2024_PDF
from archiva_provenance import link
from urllib.parse import urlsplit
import re
FIELDS=("id","title","institution","country","accession","edition","release","release_date","source_url","status")
def project(catalogue):
    if catalogue["schema"]!=SCHEMA:raise ValueError("Unexpected catalogue")
    rows=[];seen=set()
    for x in catalogue["records"]:
        if set(x)!=set(FIELDS)|{"original"}:raise ValueError("Unexpected catalogue fields")
        if not re.fullmatch(r"[a-z0-9-]{1,60}",x["id"]) or x["id"] in seen:raise ValueError("Invalid archive ID")
        exact_odni=(x["country"]=="US" and (x["id"],x["source_url"]) in {("odni-fy2023",ODNI_2023_PDF),("odni-fy2024",ODNI_2024_PDF)})
        if not exact_odni and (urlsplit(x["source_url"]).hostname not in HOSTS.get(x["country"],set()) or not link(x["source_url"],urlsplit(x["source_url"]).hostname)):raise ValueError("Invalid institutional URL")
        if x["status"] not in {"reference-only","approved-missing","approved-mismatch","preserved-exact"}:raise ValueError("Unexpected preservation state")
        seen.add(x["id"])
        row={k:x[k] for k in FIELDS}
        row["coverage"]="metadata-only";row["evidence_scope"]="bibliographic-only"
        rows.append(row)
    return dict(schema="lf.archiva-publica.exchange.v1",scope="Public administrative references only; no document text or scientific evidence.",records=rows)
def publish(out,catalogue):
    payload=project(catalogue)
    (out/"archiva-publica-exchange.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("CONVERGENTIA:",len(payload["records"]),"metadata-only references")
    return payload
