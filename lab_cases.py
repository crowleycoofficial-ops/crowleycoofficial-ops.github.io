"""Lux Ferox: deterministic educational tests; Python standard library only."""
import hashlib
import json
import statistics
import sys
from fractions import Fraction as Q
from pathlib import Path
from html import escape as h

def run():
    cases=[]
    def check(i,inputs,actual,expected):
        cases.append(dict(id=f'LF-LAB-{i:03d}',note=f'LF-NOT-{40+i:03d}',inputs=inputs,observed=actual,expected=expected,status='PASS' if actual==expected else 'FAIL'))
    check(1,{'ascii':'abc'},hashlib.sha256(b'abc').hexdigest(),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')
    a={'a':1,'b':2}; b={'b':2,'a':1}
    check(2,[a,b],[json.dumps(x,sort_keys=True,separators=(',',':')) for x in (a,b)],['{"a":1,"b":2}']*2)
    counts=[0,1,2,3,24]
    check(3,counts,[sum(counts),statistics.mean(counts),statistics.median(counts)],[30,6,2])
    ids=['A','B','A','C']
    check(4,ids,[len(ids),len(set(ids)),len(ids)-len(set(ids))],[4,3,1])
    u,v=Q(3,10),Q(4,10)
    check(5,{'u_K':['3/10','4/10'],'rho':['0','1/2']},[str(u*u+v*v+2*r*u*v) for r in (Q(0),Q(1,2))],['1/4','37/100'])
    obs=[2,4,6]; pred=[[2,3,6],[1,3,5]]
    check(6,{'observed':obs,'predictions':pred},[str(Q(sum((x-y)**2 for x,y in zip(obs,p)),len(obs))) for p in pred],['1/3','1'])
    scale=Q(50,250)
    check(7,{'reference_mm':50,'reference_pixels':250,'segment_pixels':125},[str(scale),str(125*scale)],['1/5','25'])
    before=[10,20,30]; after=[10,21,29]; delta=[b-a for a,b in zip(before,after)]
    check(8,{'before_mm':before,'after_mm':after},[delta,max(map(abs,delta))],[[0,1,-1],1])
    report={'schema_version':'1.0','suite_version':'1.0','scope':'Educational deterministic calculations, synthetic inputs except standard hash vector; not physical measurements.','python_version':sys.version.split()[0],'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'passed':sum(c['status']=='PASS' for c in cases),'total':len(cases),'cases':cases}
    return report

def publish(out):
    report=run()
    (out/'lab-cases.py').write_bytes(Path(__file__).read_bytes())
    (out/'lab-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if report['passed']!=report['total']:
        raise RuntimeError('Digital lab checks failed: '+json.dumps(report))
    print(f'PASS: digital lab {report["passed"]}/{report["total"]}')
    return report

def render(l,report,notes,d,local):
    fr=l=='fr'
    scope='Calculs déterministes à visée pédagogique. Données fictives sauf le vecteur SHA-256 de référence. Aucun résultat expérimental physique.' if fr else 'Deterministic educational calculations. Synthetic data except the reference SHA-256 vector. No physical experimental results.'
    body=f'<p class="scope-note">{h(scope)}</p><p><strong>{report["passed"]}/{report["total"]} PASS</strong> · Python {h(report["python_version"])} · v{h(report["suite_version"])}</p>'
    body+=f'<p><a class="button" href="{h(local(d,"lab-results.json"))}">{"Rapport JSON" if fr else "JSON report"}</a> <a class="button ghost" href="{h(local(d,"lab-cases.py"))}">{"Code Python" if fr else "Python source"}</a></p><p>{"Reproduire en local" if fr else "Reproduce locally"} : <code>python3 lab-cases.py</code></p><p>SHA-256 : <code>{h(report["source_sha256"])}</code></p>'
    for c in report['cases']:
        n=next(n for n in notes['notes'] if n['id']==c['note'])
        body+=f'<article class="card"><span class="kicker">{h(c["id"])} · {h(c["status"])}</span><h2><a href="{h(local(d,l+"/notes/"+n["slug"]))}">{h(n["title"][l])}</a></h2>'
        for key,frlabel,enlabel in [('inputs','Entrées','Inputs'),('expected','Attendu','Expected'),('observed','Observé','Observed')]:
            body+=f'<h3>{frlabel if fr else enlabel}</h3><pre style="white-space:pre-wrap;overflow-wrap:anywhere">{h(json.dumps(c[key],ensure_ascii=False))}</pre>'
        body+='</article>'
    return body

if __name__=='__main__':
    result=run()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(0 if result['passed']==result['total'] else 1)
