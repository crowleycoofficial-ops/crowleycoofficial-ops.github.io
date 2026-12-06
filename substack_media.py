"""Bounded local image archive; only the known public Substack image origin."""
import concurrent.futures
import hashlib
import io
import json
import pathlib
import re
import shutil
import sys
import urllib.request
from html import escape
from urllib.parse import urlsplit
from PIL import Image
import substack_full
import substack_pages
import substack_index

MAX_IMAGE=8*1024*1024
MAX_TOTAL=100*1024*1024
FORMATS={"PNG":"png","JPEG":"jpg","WEBP":"webp","GIF":"gif"}
Image.MAX_IMAGE_PIXELS=24_000_000

def allowed(url):
    p=urlsplit(url)
    return p.scheme=="https" and p.netloc==substack_full.MEDIA and p.path.startswith("/public/images/") and not p.fragment
def key(url):
    return hashlib.sha256(url.encode()).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):
        return None
def inspect(raw):
    if not raw or len(raw)>MAX_IMAGE: raise ValueError("Invalid image length")
    with Image.open(io.BytesIO(raw)) as im:
        ext=FORMATS.get(im.format)
        if not ext or im.width*im.height>Image.MAX_IMAGE_PIXELS: raise ValueError("Unsupported image")
        im.verify()
    return ext
def get(url,cache):
    if not allowed(url):raise ValueError("Unexpected image origin")
    stem=key(url)
    for path in cache.glob(stem+".*"):
        try:
            raw=path.read_bytes()
            if path.suffix=="."+inspect(raw):return path
        except (OSError,ValueError,Image.DecompressionBombError):pass
    request=urllib.request.Request(url,headers={"User-Agent":"LuxFeroxImageArchive/1.0","Accept":"image/png,image/jpeg,image/webp,image/gif"})
    with urllib.request.build_opener(NoRedirect()).open(request,timeout=8) as response:
        raw=response.read(MAX_IMAGE+1)
    ext=inspect(raw)
    path=cache/(stem+"."+ext); tmp=path.with_suffix(".tmp")
    tmp.write_bytes(raw);tmp.replace(path)
    return path
def urls(bodies):
    return sorted({u for body in bodies.values() for u in substack_index.extract(body)[1] if allowed(u)})
def refresh(root):
    cache=root/".substack-media-cache";cache.mkdir(exist_ok=True)
    records=substack_pages.load(root); bodies=substack_full.load(root,records)
    items=urls(bodies)
    def one(url):
        try:return (url,get(url,cache).name)
        except Exception as e:return (url,None)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(one,items))
    print("Substack image downloads:",sum(bool(p) for _,p in results),"/",len(items))
def publish(root,out,bodies):
    cache=root/".substack-media-cache"
    dest=out/"substack-media";dest.mkdir(exist_ok=True)
    rows=[]; mapping={};total=0
    for url in urls(bodies):
        row={"source":url,"status":"external-reference"}
        for path in sorted(cache.glob(key(url)+".*")):
            try:
                raw=path.read_bytes();ext=inspect(raw)
                if path.suffix!="."+ext or total+len(raw)>MAX_TOTAL:continue
                target=dest/path.name;shutil.copyfile(path,target)
                route="substack-media/"+path.name
                row.update(status="archived",path=route,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
                mapping[url]=route;total+=len(raw);break
            except (OSError,ValueError,Image.DecompressionBombError):continue
        rows.append(row)
    (out/"substack-media.json").write_text(json.dumps({"schema":"lf.substack.media.v1","total_bytes":total,"images":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Substack images archived:",len(mapping),"/",len(rows))
    return mapping
def rewrite(markup,mapping,d,local):
    if markup is None:return None
    escaped={escape(u,quote=True):escape(local(d,p),quote=True) for u,p in mapping.items()}
    return re.sub(r'(<img\b[^>]*?\bsrc=")([^"]+)(")',lambda m:m[1]+escaped.get(m[2],m[2])+m[3],markup)

if __name__=="__main__":
    if sys.argv[1:]!=["--refresh"]:raise SystemExit("Usage: substack_media.py --refresh")
    refresh(pathlib.Path(__file__).parent)
