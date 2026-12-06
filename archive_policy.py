"""Admission policy for the public technical library. No network or Drive access."""
from urllib.parse import urlsplit
import re
import unicodedata

OWN_AUTHOR="François Mathieu"
CLASSES={"author-owned","official-public-record","third-party","private-shared","unknown"}
# A government host is a provenance candidate, not an automatic rights grant.
OFFICIAL_SUFFIXES=(".gov",".mil",".gouv.fr",".gov.uk",".gc.ca",".fgov.be",".europa.eu")
def official_url(value):
    if not isinstance(value,str) or not value or any(c.isspace() or ord(c)<32 for c in value) or "\\" in value:return False
    try:
        u=urlsplit(value);host=u.hostname or ""
        return (u.scheme=="https" and u.username is None and u.password is None and u.port in (None,443)
                and not u.fragment and not host.endswith(".") and bool(re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+",host))
                and any(host.endswith(s) for s in OFFICIAL_SUFFIXES) and bool(u.path.strip("/")))
    except ValueError:return False

def admission(meta,digest):
    """Return policy status; only 'full-text' authorizes copying/extraction.

    Editorial declarations must be made before committing a public PDF.
    This is not a legal determination, identity check, or authenticity check.
    """
    category=meta.get("rights_class","")
    if category not in CLASSES:return "unclassified"
    if category in {"third-party","private-shared","unknown"}:return "reference-only" if category=="third-party" else "withheld"
    if (meta.get("publication_status")!="approved" or meta.get("approved_sha256")!=digest
        or not re.fullmatch(r"[0-9a-f]{64}",digest)
        or not all(isinstance(meta.get(k),str) and meta[k].strip() for k in ("author","provenance","license","rights_basis"))
        or meta.get("rights_review")!="cleared-for-public-copy-and-index"
        or not (meta.get("sensitive_data_review")=="cleared"
                or (category=="author-owned" and meta.get("sensitive_data_review")=="legacy-public-edition"
                    and digest=="79301dca9db15967cb66f4eb497c78f25d512086353f7cad8ba57ad729f216e8"))):
        return "review-required"
    if category=="author-owned":
        if unicodedata.normalize("NFC",meta["author"].strip()).casefold()!=OWN_AUTHOR.casefold():
            return "review-required"
    elif category=="official-public-record":
        if not official_url(meta["provenance"]) or meta.get("official_release") not in {"public-foia-release","public-declassified-release","official-publication"}:
            return "review-required"
    return "full-text"
