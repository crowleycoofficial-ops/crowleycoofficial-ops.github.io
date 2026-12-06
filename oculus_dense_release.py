"""Explicit release import of a previously measured, corpus-bound vector artifact.
No model download or vector generation happens during an ordinary site build.
"""
import hashlib
import json
import shutil
from pathlib import Path

MODEL='Xenova/multilingual-e5-small'
REV='761b726dd34fb83930e26aab4e9ac3899aa1fa78'
def sha(data):
    return hashlib.sha256(data).hexdigest()

def install(out, artifact):
    artifact=Path(artifact)
    raw=(out/'assistant-corpus.json').read_bytes()
    meta=json.loads((artifact/'manifest.json').read_bytes())
    vectors=(artifact/'vectors.i8').read_bytes()
    rows=[]
    for p in json.loads(raw)['passages']:
        for lang in ('fr','en'):
            if lang=='en' and p['title']['en']==p['title']['fr'] and p['text']['en']==p['text']['fr']:
                continue
            rows.append({'id':p['id'],'lang':lang})
    expected={'schema':'oculus.dense.v1','model':MODEL,'revision':REV,
              'dtype':'q8','dimension':384,'encoding':'signed-int8-unit-l2',
              'corpusSha256':sha(raw),'sha256':sha(vectors),'bytes':len(vectors),'rows':rows}
    if any(meta.get(k)!=v for k,v in expected.items()) or len(vectors)!=384*len(rows):
        raise ValueError('Dense artifact does not match the exact public corpus or index contract')
    if any(not any(vectors[i:i+384]) for i in range(0,len(vectors),384)):
        raise ValueError('Empty vector row')
    dest=out/'dense-index'
    dest.mkdir(exist_ok=True)
    for name in ('manifest.json','vectors.i8'):
        shutil.copyfile(artifact/name,dest/name)
    print(f'PASS: explicit dense artifact import, {len(rows)} rows; integrity only, not a relevance certification.')
