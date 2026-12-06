"""Compare deployed public bytes to the exact build; never infer cache consistency."""
import hashlib,json,sys,time,urllib.request
from pathlib import Path
from urllib.parse import urljoin

root=Path(sys.argv[1])
base=sys.argv[2].rstrip('/')+'/'
release=json.loads((root/'site-release.json').read_text())
assert release['schema']=='lf.site.release.v1'
revision=release['commit']
def fetch(path):
    req=urllib.request.Request(urljoin(base,path)+'?release='+revision,headers={'Cache-Control':'no-cache','User-Agent':'Lux-Ferox-release-verification'})
    with urllib.request.urlopen(req,timeout=25) as r:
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
