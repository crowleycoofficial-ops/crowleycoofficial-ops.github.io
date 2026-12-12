"""Copy the reviewed static Observatory portal into the real Pages build."""
import os,re,json,hashlib
from html import unescape
from pathlib import Path
from xml.etree import ElementTree as ET
BASE="https://crowleycoofficial-ops.github.io/"
ROUTES=("","ai","science","intelligence","geopolitics","defense-industry","robotics","transhumanism","cybernetics","industry","energy-space","cognitive-warfare","economics","methodology","ai/super-intelligence-terminology","sources","roadmap","speculum")

def publish(root,out,base,header,footer,search_script,breadcrumb):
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
            def relative(match):
                attr,target=match.groups()
                path,sep,frag=target.partition("#")
                rel=Path(os.path.relpath(out/path,dst.parent)).as_posix()
                if path.endswith("/"):rel+="/"
                return attr+'="'+rel+(sep+frag if sep else "")+'"'
            content=re.sub(r'(href|src)="/(?!/)([^"]+)"',relative,content)
            def link(target):
                relative = Path(os.path.relpath(out/target,dst.parent)).as_posix()
                return relative if Path(target).suffix else relative+'/'
            content,n=re.subn(r'<header>.*?</header>',lambda _:header(lang,route,link),content,count=1,flags=re.S)
            assert n==1,name
            # Apply the same cache and metadata contract as the main page builder.
            style_hash=hashlib.sha256((out/'style.css').read_bytes()).hexdigest()[:16]
            app_hash=hashlib.sha256((out/'app.js').read_bytes()).hexdigest()[:16]
            content=re.sub(r'(href="[^"]*style[.]css)(")',r'\1?v='+style_hash+r'\2',content,count=1)
            content=re.sub(r'(src="[^"]*app[.]js)(")',r'\1?v='+app_hash+r'\2',content,count=1)
            title_match=re.search(r'<title>(.*?)</title>',content,re.S)
            page_title=re.sub('<[^>]+>','',title_match.group(1)).strip() if title_match else 'Observatorium · Lux Ferox'
            page_url=base+name.removesuffix('index.html')
            meta='<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"><meta name="theme-color" content="#0F0E0C"><meta property="og:title" content="'+page_title.replace('"','&quot;')+'"><meta property="og:url" content="'+page_url+'"><meta property="og:type" content="article"><meta property="og:site_name" content="Lux Ferox"><meta name="twitter:card" content="summary"><link rel="icon" href="'+link('favicon.svg')+'" type="image/svg+xml"><script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'CollectionPage','name':page_title,'url':page_url,'inLanguage':lang},ensure_ascii=False).replace('<','\\\\u003c')+'</script>'
            default_lang=f'<link rel="alternate" hreflang="x-default" href="{base}fr/{route}/">'
            if 'hreflang="x-default"' not in content:
                meta+=default_lang
            content=content.replace('</head>',meta+search_script(link)+'</head>',1)
            content=re.sub(r'<span class="kicker">OBSERVATORIUM / [A-Z]+</span>','',content,count=1)
            heading=re.search(r'<h1(?: [^>]*)?>(.*?)</h1>',content,re.S)
            trail_title=unescape(re.sub('<[^>]+>','',heading.group(1)).strip()) if heading else page_title
            trail=breadcrumb(lang,route,trail_title,link)
            content=re.sub(r'<main id="content"(?: tabindex="-1")?>',lambda _:'<main id="content" tabindex="-1">'+trail,content,count=1)
            content,n=re.subn(r'<footer>.*?</footer>',lambda _:footer(lang,link),content,count=1,flags=re.S)
            assert n==1,name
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
