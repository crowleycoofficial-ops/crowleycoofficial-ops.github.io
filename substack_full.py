"""Read the author-approved public HTML bundle without extracting arbitrary files."""
import hashlib
import json
import re
import zipfile
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit

TAGS=set("a blockquote br code div em figcaption figure h1 h2 h3 h4 h5 hr img li ol p pre s span strong ul table thead tbody tr th td sup sub".split())
VOID={"br","hr","img"}
ID=re.compile(r"substack-[0-9a-f]{20}")
MEDIA="substack-post-media.s3.amazonaws.com"

def https(value):
    p=urlsplit(value)
    return p.scheme=="https" and bool(p.hostname) and p.username is None and p.password is None

class SafeHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag not in TAGS:
            raise ValueError("Unexpected HTML element: "+tag)
        safe={}
        for key,value in attrs:
            value=value or ""
            if tag=="a" and key=="href" and (https(value) or value.startswith("#")):
                safe[key]=value
            elif tag=="img" and key=="src" and https(value) and urlsplit(value).netloc==MEDIA and urlsplit(value).path.startswith("/public/images/"):
                safe[key]=value
            elif tag=="img" and key in ("alt","title"):
                safe[key]=value
            elif tag=="img" and key in ("width","height") and value.isdecimal() and 0<int(value)<=20000:
                safe[key]=value
            elif key=="lang" and re.fullmatch(r"[a-zA-Z0-9-]{2,20}",value):
                safe[key]=value
            else:
                raise ValueError("Unexpected HTML attribute: "+tag+"/"+key)
        if tag=="img":
            if "src" not in safe:
                return
            safe.setdefault("alt","")
            safe.update(loading="lazy",decoding="async",referrerpolicy="no-referrer")
        if tag=="a" and safe.get("href","").startswith("https://"):
            safe["rel"]="noopener noreferrer"
        self.parts.append("<"+tag+"".join(" "+k+'="'+escape(v,quote=True)+'"' for k,v in safe.items())+">")
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        if tag not in TAGS:raise ValueError("Unexpected closing element")
        if tag not in VOID:self.parts.append("</"+tag+">")
    def handle_data(self,data):
        self.parts.append(escape(data,quote=False))
    def handle_decl(self,decl):
        raise ValueError("Unexpected declaration")

def sanitize(content):
    p=SafeHTML()
    p.feed(content)
    p.close()
    return "".join(p.parts)

def load(root,records):
    path=root/"data"/"substack-public.zip"
    if not path.exists():
        return {}
    if path.stat().st_size>20*1024*1024:
        raise ValueError("Substack package too large")
    known={x["id"]:x for x in records}
    bodies={}
    with zipfile.ZipFile(path) as z:
        infos=z.infolist()
        names=[i.filename for i in infos]
        if len(names)!=len(set(names)) or len(names)>2001 or sum(i.file_size for i in infos)>50*1024*1024:
            raise ValueError("Invalid archive dimensions")
        manifest=json.loads(z.read("manifest.json"))
        if manifest.get("schema")!="lf.substack.full.v1" or manifest.get("source")!="https://francoismathieu.substack.com":
            raise ValueError("Unexpected package provenance")
        expected={"manifest.json"}
        for row in manifest["articles"]:
            ident=row["id"]
            if not ID.fullmatch(ident) or ident in bodies or ident not in known or row["url"]!=known[ident]["url"]:
                raise ValueError("Unknown or duplicate article: "+ident)
            name="articles/"+ident+".html"
            expected.add(name)
            content=z.read(name)
            if len(content)!=row["bytes"] or hashlib.sha256(content).hexdigest()!=row["sha256"]:
                raise ValueError("Invalid article hash: "+ident)
            bodies[ident]=sanitize(content.decode("utf-8"))
        if set(names)!=expected:
            raise ValueError("Unexpected files in public archive")
    print("Substack full-text pages:",len(bodies))
    return bodies
