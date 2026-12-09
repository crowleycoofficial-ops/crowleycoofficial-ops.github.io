"""Post-deploy comparison of canonical and legacy Pages origins.
A redirect to the exact canonical route is acceptable; a served mirror must
match the release bytes. This is HTTP evidence, not proof of audio playback.
"""
import hashlib
import json
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

CANONICAL = 'https://www.luxferox.eu/'
MIRROR = 'https://crowleycoofficial-ops.github.io/'

class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonicals.append(a.get('href'))

def location(url):
    p = urlsplit(url)
    return p.scheme, p.netloc, p.path

def fetch(base, route, revision):
    req = urllib.request.Request(urljoin(base, route)+'?release='+revision,
        headers={'Cache-Control':'no-cache','User-Agent':'Lux-Ferox-release-verification'})
    with urllib.request.urlopen(req,timeout=20) as r:
        if r.status != 200:
            raise ValueError(f'HTTP {r.status}')
        return r.geturl(),r.read()

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def verify(root, deployed):
    if deployed.rstrip('/')+'/' != CANONICAL:
        raise ValueError('Pages canonical must be '+CANONICAL+'; received '+deployed)
    release = json.loads((root/'site-release.json').read_text(encoding='utf-8'))
    rev = release['commit']
    voice = json.loads((root/'vox/manifest.json').read_text(encoding='utf-8'))
    routes = {
        '': 'index.html', 'fr/':'fr/index.html', 'en/':'en/index.html',
        'site-release.json':'site-release.json','app.js':'app.js',
        'oculus-guide.js':'oculus-guide.js','oculus-remote.js':'oculus-remote.js',
        'vox/manifest.json':'vox/manifest.json',
        'sitemap.xml':'sitemap.xml','robots.txt':'robots.txt',
    }
    for lang in ('fr','en'):
        clips=[r for r in voice['records'] if r['lang']==lang and r['kind']=='greeting']
        assert clips,lang
        name=clips[0]['file']
        p='vox/'+name
        assert digest((root/p).read_bytes())==clips[0]['sha256']
        routes[p]=p
    evidence=[]
    failures=[]
    for route,path in routes.items():
        expected=digest((root/path).read_bytes())
        final,body=fetch(CANONICAL,route,rev)
        assert location(final)==location(urljoin(CANONICAL,route)),(route,final)
        assert digest(body)==expected,(route,'canonical differs from release')
        if route in ('','fr/','en/'):
            h=Head()
            h.feed(body.decode('utf-8'))
            assert h.canonicals==[urljoin(CANONICAL,route)],(route,h.canonicals)
        row={'route':route or '/', 'canonical':'exact', 'sha256':expected}
        try:
            final,body=fetch(MIRROR,route,rev)
            if location(final)==location(urljoin(CANONICAL,route)):
                row['mirror']='redirect-to-canonical'
            elif location(final)==location(urljoin(MIRROR,route)):
                row['mirror']='same-origin-copy'
            else:
                raise ValueError('unexpected redirect '+final)
            if digest(body)!=expected:
                raise ValueError('mirror bytes differ')
            row['mirror_final']=final
        except (urllib.error.URLError,TimeoutError) as e:
            row['mirror']='unavailable'
            row['detail']=str(e)
        except (ValueError,OSError) as e:
            row['mirror']='mismatch'
            row['detail']=str(e)
            failures.append(row['route'])
        evidence.append(row)
    report={'schema':'lf.origin-comparison.v1','revision':rev,'canonical':CANONICAL,'mirror':MIRROR,'routes':evidence,
        'scope':'HTTP bytes, two greeting clips and complete voice manifest; not a browser playback test. Unavailable mirror is not certified.'}
    Path('origin-comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('ORIGIN_COMPARISON',json.dumps(report))
    if failures: raise ValueError('Mirror differs from canonical: '+', '.join(failures))

if __name__=='__main__':
    verify(Path(sys.argv[1]),sys.argv[2])
