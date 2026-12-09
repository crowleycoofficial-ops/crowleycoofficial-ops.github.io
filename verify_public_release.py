"""Compare deployed public bytes to the exact build; never infer cache consistency."""
import hashlib,json,sys,time,urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from audit_public_inspectio import noindex_token

root=Path(sys.argv[1])
base=sys.argv[2].rstrip('/')+'/'
release=json.loads((root/'site-release.json').read_text())
assert release['schema']=='lf.site.release.v1'
revision=release['commit']
def fetch(path):
    req=urllib.request.Request(urljoin(base,path)+'?release='+revision,headers={'Cache-Control':'no-cache','User-Agent':'Lux-Ferox-release-verification'})
    with urllib.request.urlopen(req,timeout=25) as r:
        if r.status != 200:
            raise ValueError(f'{path}: HTTP {r.status}')
        if path=='bf42d2d22fa64dda945a76ea2e94da1b.txt':
            requested=urlsplit(urljoin(base,path))
            final=urlsplit(r.geturl())
            if (final.scheme,final.netloc,final.path)!=(requested.scheme,requested.netloc,requested.path):
                raise ValueError(f'{path}: unexpected final URL {r.geturl()}')
            if r.headers.get_content_type()!='text/plain':
                raise ValueError(f'{path}: unexpected MIME type {r.headers.get_content_type()}')
            print('INDEXNOW_KEY_HTTP',path,r.status,r.headers.get_content_type())
        if path in ('robots.txt','sitemap.xml') or not path or path.endswith('/'):
            requested=urlsplit(urljoin(base,path))
            final=urlsplit(r.geturl())
            if (final.scheme,final.netloc,final.path)!=(requested.scheme,requested.netloc,requested.path):
                raise ValueError(f'{path}: unexpected final URL {r.geturl()}')
            if noindex_token(r.headers.get_all('X-Robots-Tag',[])):
                raise ValueError(f'{path}: X-Robots-Tag noindex')
            if path=='sitemap.xml' and r.headers.get_content_type() not in ('application/xml','text/xml'):
                raise ValueError(f'{path}: unexpected MIME type {r.headers.get_content_type()}')
            print('INDEXATIO_HTTP',path or '/',r.status,r.headers.get_content_type(),r.geturl())
        return r.read()
for attempt in range(6):
    try:
        assert json.loads(fetch('site-release.json'))==release,'Public release mismatch'
        for path,digest in release['files'].items():
            route=path.removesuffix('index.html') if path.endswith('index.html') else path
            assert hashlib.sha256(fetch(route)).hexdigest()==digest,path
        print('PUBLIC_RELEASE_PASS',revision,len(release['files']))
        break
    except Exception as e:
        print('Public release not yet verified:',type(e).__name__,str(e))
        if attempt==5:raise
        time.sleep(10)
