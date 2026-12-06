"""Install the previously measured exact E5 artifact after a normal site build.
The approved artifact is immutable; refreshed corpora must be evaluated separately.
If unavailable or incompatible, keep the documentary release and hide E5.
"""
import hashlib, json, shutil, sys
from pathlib import Path
from oculus_dense_release import install

APPROVED_VECTOR_SHA='96a0f26d0dab1dca8439cf872f393f9668f30240628b2ab6e62e2035443a74ec'
APPROVED_CORPUS_SHA='93f067aeb88d53a87f33a4949eb1eeb830c601c8d04a102ed177d940024c8193'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def promote(site, artifact, required=False):
    data_path=site/'data-manifest.json'
    release_path=site/'site-release.json'
    data=json.loads(data_path.read_text(encoding='utf-8'))
    release=json.loads(release_path.read_text(encoding='utf-8'))
    names=['dense-index/manifest.json','dense-index/vectors.i8']
    data['files']=[r for r in data['files'] if r['path'] not in names]
    for name in names: release['files'].pop(name,None)
    shutil.rmtree(site/'dense-index',ignore_errors=True)
    enabled=False
    try:
        if digest(site/'assistant-corpus.json')!=APPROVED_CORPUS_SHA:
            raise ValueError('Corpus changed since neural evaluation')
        if digest(artifact/'vectors.i8')!=APPROVED_VECTOR_SHA:
            raise ValueError('Vector bytes differ from measured artifact')
        install(site,artifact)
        for name in names:
            p=site/name
            data['files'].append(dict(path=name,bytes=p.stat().st_size,sha256=digest(p)))
            release['files'][name]=digest(p)
        enabled=True
    except (OSError,ValueError,KeyError,TypeError) as exc:
        shutil.rmtree(site/'dense-index',ignore_errors=True)
        print('DENSE_OPTIONAL_DISABLED:',type(exc).__name__,str(exc))
        if required: raise
    data_path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    release['files']['data-manifest.json']=digest(data_path)
    release_path.write_text(json.dumps(release,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('DENSE_PUBLICATION', 'enabled' if enabled else 'disabled')
    return enabled

if __name__=='__main__':
    promote(Path(sys.argv[1]),Path(sys.argv[2]),'--required' in sys.argv[3:])
