"""Copy the reviewed static Observatory portal into the real Pages build."""
import os,re,json,hashlib
import navigatio
from pathlib import Path
from xml.etree import ElementTree as ET
BASE="https://crowleycoofficial-ops.github.io/"
ROUTES=("","ai","science","intelligence","geopolitics","defense-industry","robotics","transhumanism","cybernetics","industry","energy-space","cognitive-warfare","economics","methodology","ai/super-intelligence-terminology","sources","roadmap","speculum")
def relative_link(out,dst,target):
    return Path(os.path.relpath(out/target,dst.parent)).as_posix()+'/'

def publish(root,out,base):
    root=Path(root);out=Path(out)
    paths=[f"{l}/news/"+(s+"/" if s else "")+"index.html" for l in ("fr","en") for s in ROUTES]
    paths += [f"{l}/news/feed.xml" for l in ("fr","en")]
    paths += ["data/observatorium/sources.json","data/observatorium/sources.schema.json","assets/observatorium-speculum.js","assets/observatorium-speculum.css"]
    urls=[]
    for name in paths:
        src=root/name;dst=out/name
        assert src.is_file(),name
        dst.parent.mkdir(parents=True,exist_ok=True)
        if name.endswith(".html"):
            content=src.read_text(encoding="utf-8").replace(BASE,base)
            lang=name.split('/')[0]
            route=name.split('/',1)[1].removesuffix('index.html').rstrip('/')
            # Shared navigation, using root-relative URLs which are resolved below.
            nav=navigatio.render(lang,route,lambda target:'/'+target+'/')
            content,n=re.subn(r'<nav aria-label="Navigation">.*?</nav>',lambda _:nav,content,count=1,flags=re.S)
            assert n==1,name
            def relative(match):
                attr,target=match.groups()
                path,sep,frag=target.partition("#")
                rel=Path(os.path.relpath(out/path,dst.parent)).as_posix()
                if path.endswith("/"):rel+="/"
                return attr+'="'+rel+(sep+frag if sep else "")+'"'
            content=re.sub(r'(href|src)="/(?!/)([^"]+)"',relative,content)
            # Apply the same cache and metadata contract as the main page builder.
            style_hash=hashlib.sha256((out/'style.css').read_bytes()).hexdigest()[:16]
            app_hash=hashlib.sha256((out/'app.js').read_bytes()).hexdigest()[:16]
            content=re.sub(r'(href="[^"]*style[.]css)(")',r'\\1?v='+style_hash+r'\\2',content,count=1)
            content=re.sub(r'(src="[^"]*app[.]js)(")',r'\\1?v='+app_hash+r'\\2',content,count=1)
            title_match=re.search(r'<title>(.*?)</title>',content,re.S)
            page_title=re.sub('<[^>]+>','',title_match.group(1)).strip() if title_match else 'Observatorium · Lux Ferox'
            page_url=base+name.removesuffix('index.html')
            meta='<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"><meta name="theme-color" content="#0F0E0C"><meta property="og:title" content="'+page_title.replace('"','&quot;')+'"><meta property="og:url" content="'+page_url+'"><meta property="og:type" content="article"><meta property="og:site_name" content="Lux Ferox"><meta name="twitter:card" content="summary"><link rel="icon" href="'+relative_link(out,dst,'favicon.svg')[:-1]+'" type="image/svg+xml"><script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'CollectionPage','name':page_title,'url':page_url,'inLanguage':lang},ensure_ascii=False).replace('<','\\\\u003c')+'</script>'
            content=content.replace('</head>',meta+'</head>',1)
            # Keep editorial navigation and public legal links consistent.
            extra=' <a href="'+relative_link(out,dst,lang+'/legal/')+'">'+('Mentions légales' if lang=='fr' else 'Legal notice')+'</a> · <a href="'+relative_link(out,dst,lang+'/privacy/')+'">'+('Confidentialité' if lang=='fr' else 'Privacy')+'</a>'
            content=content.replace('</footer>',extra+'</footer>')
            dst.write_text(content,encoding="utf-8")
            urls.append(base+name.removesuffix("index.html"))
        elif name.endswith(".xml"):
            content=src.read_text(encoding="utf-8").replace(BASE,base)
            ET.fromstring(content);dst.write_text(content,encoding="utf-8")
        else:dst.write_bytes(src.read_bytes())
    for name in paths:assert (out/name).is_file(),name
    assert len(urls)==36
    print("PASS: Observatory publication: 36 bilingual HTML pages, 2 RSS feeds, 2 source registry files.")
    return urls
