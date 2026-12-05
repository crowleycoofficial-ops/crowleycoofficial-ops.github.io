"""Lux Ferox: deterministic educational tests; Python standard library only."""
import hashlib
import cmath
import math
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
    # Campaign VII: observed results computed independently of reference constants.
    sizes=[4,8,16]; sums=[]; counts=[]
    for n in sizes:
        total=0; count=0
        for i in range(1,n+1):
            total+=i; count+=1
        sums.append(total); counts.append(count)
    check(9,sizes,{'additions':counts,'sums':sums},{'additions':[4,8,16],'sums':[10,36,136]})
    sizes=[3,6,12]; visits=[]
    for n in sizes:
        count=0
        for _ in range(n):
            for _ in range(n):
                count+=1
        visits.append(count)
    check(10,sizes,visits,[9,36,144])
    years=[2020,2021,2021,2023,2023,None]
    check(11,years,{'years':list(range(2020,2024)),'counts':[years.count(y) for y in range(2020,2024)],'missing':years.count(None)},{'years':[2020,2021,2022,2023],'counts':[1,2,0,2],'missing':1})
    nodes=['A','B','C']; edges=[('A','B'),('A','C'),('B','C')]
    matrix=[[int((a,b) in edges) for b in nodes] for a in nodes]
    check(12,{'nodes':nodes,'edges':edges},{'matrix':matrix,'in':[sum(col) for col in zip(*matrix)],'out':[sum(row) for row in matrix]},{'matrix':[[0,1,1],[0,0,1],[0,0,0]],'in':[0,1,2],'out':[2,1,0]})
    def dft(samples):
        n=len(samples)
        return [sum(x*cmath.exp(-2j*math.pi*k*i/n) for i,x in enumerate(samples)) for k in range(n)]
    samples=[1,0,-1,0,1,0,-1,0]
    magnitudes=[abs(x) for x in dft(samples)]
    reference=[0,0,4,0,0,0,4,0]
    check(13,samples,[round(x,9) for x in magnitudes],reference)
    cases[-1]['raw_magnitudes']=magnitudes
    cases[-1]['absolute_tolerance']=1e-9
    cases[-1]['status']='PASS' if all(abs(a-b)<=1e-9 for a,b in zip(magnitudes,reference)) else 'FAIL'
    samples=[1,2,3,4]
    energy_time=sum(x*x for x in samples); energy_spectrum=sum(abs(x)**2 for x in dft(samples))/len(samples)
    check(14,samples,[energy_time,round(energy_spectrum,9)],[30,30])
    cases[-1]['raw_spectral_sum_normalized']=energy_spectrum
    cases[-1]['absolute_tolerance']=1e-9
    cases[-1]['status']='PASS' if energy_time==30 and abs(energy_spectrum-30)<=1e-9 else 'FAIL'
    x=list(map(Q,[0,1,2,3,4])); y=list(map(Q,[2,5,8,11,14]))
    xm=sum(x)/len(x); ym=sum(y)/len(y)
    slope=sum((a-xm)*(b-ym) for a,b in zip(x,y))/sum((a-xm)**2 for a in x)
    intercept=ym-slope*xm
    check(15,{'x':[int(a) for a in x],'y':[int(b) for b in y]},[str(slope),str(intercept),[str(b-slope*a-intercept) for a,b in zip(x,y)]],['3','2',['0']*5])
    rh=[45,50,None,55,50]; valid=[v for v in rh if v is not None]
    check(16,rh,{'available':len(valid),'missing':rh.count(None),'mean':statistics.mean(valid),'range_pp':max(valid)-min(valid)},{'available':4,'missing':1,'mean':50,'range_pp':10})
    # Campaign VIII: cross-checks, documentary robustness and preservation.
    n=20
    check(17,{'n':n},[sum(range(1,n+1)),n*(n+1)//2],[210,210])
    a=b'abc'; b=b'abd'
    ha=hashlib.sha256(a).hexdigest(); hb=hashlib.sha256(b).hexdigest()
    check(18,{'ascii':['abc','abd']},[ha!=hb,ha==hashlib.sha256(a).hexdigest()],[True,True])
    records=[{'title':'A','date':'2020'},{'title':'B','date':None},{'title':None,'date':'2021'},{'title':'D','date':None}]
    check(19,records,[str(Q(sum(bool(r[k]) for r in records),len(records))) for k in ('title','date')],['3/4','1/2'])
    refs=[('A',1),('A',2),('A',1)]
    check(20,refs,[len(set(refs)),len(refs)-len(set(refs))],[2,1])
    series=[[1,2,3,4,5],[1,2,3,4,50]]
    check(21,series,[[statistics.mean(s),statistics.median(s)] for s in series],[[3,3],[12,3]])
    samples=[0,2,None,4]; valid=[x for x in samples if x is not None]
    check(22,samples,[len(valid),valid.count(0),statistics.mean(valid),str(Q(samples.count(None),len(samples)))],[3,1,2,'1/4'])
    import io
    text='Échantillon — α'; raw=text.encode('utf-8'); stream=io.BytesIO(raw)
    restored=stream.read()
    check(23,{'text':text,'encoding':'utf-8'},[restored==raw,restored.decode('utf-8')==text],[True,True])
    archive=[{'id':'P','version':1,'value':'initial'},{'id':'P','version':2,'value':'revised'}]
    restored=json.loads(json.dumps(archive,ensure_ascii=False))
    check(24,archive,[[r['version'] for r in restored],next(r['value'] for r in restored if r['id']=='P' and r['version']==1)],[[1,2],'initial'])
    report={'schema_version':'1.0','suite_version':'1.2','scope':'Educational deterministic calculations, synthetic inputs except standard hash vector; not physical measurements.','python_version':sys.version.split()[0],'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'passed':sum(c['status']=='PASS' for c in cases),'total':len(cases),'cases':cases}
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
    import scientia
    fr=l=='fr'
    scope='Calculs déterministes à visée pédagogique. Données fictives sauf le vecteur SHA-256 de référence. Aucun résultat expérimental physique.' if fr else 'Deterministic educational calculations. Synthetic data except the reference SHA-256 vector. No physical experimental results.'
    body=f'<p class="scope-note">{h(scope)}</p><p><strong>{report["passed"]}/{report["total"]} PASS</strong> · Python {h(report["python_version"])} · v{h(report["suite_version"])}</p>'
    body+=f'<p><a class="button" href="{h(local(d,"lab-results.json"))}">{"Rapport JSON" if fr else "JSON report"}</a> <a class="button ghost" href="{h(local(d,"lab-cases.py"))}">{"Code Python" if fr else "Python source"}</a></p><p>{"Reproduire en local" if fr else "Reproduce locally"} : <code>python3 lab-cases.py</code></p><p>SHA-256 : <code>{h(report["source_sha256"])}</code></p>'
    for c in report['cases']:
        n=next(n for n in notes['notes'] if n['id']==c['note'])
        body+=f'<article class="card"><span class="kicker">{h(c["id"])} · {h(c["status"])}</span><h2><a href="{h(local(d,l+"/notes/"+n["slug"]))}">{h(n["title"][l])}</a></h2>'
        for key,frlabel,enlabel in [('inputs','Entrées','Inputs'),('expected','Attendu','Expected'),('observed','Observé','Observed')]:
            body+=f'<h3>{frlabel if fr else enlabel}</h3><pre style="white-space:pre-wrap;overflow-wrap:anywhere">{h(json.dumps(c[key],ensure_ascii=False))}</pre>'
        if 'raw_magnitudes' in c or 'raw_spectral_sum_normalized' in c:
            raw={k:v for k,v in c.items() if k.startswith('raw_') or k=='absolute_tolerance'}
            body+=f'<h3>{"Valeurs brutes et tolérance" if fr else "Raw values and tolerance"}</h3><pre style="white-space:pre-wrap;overflow-wrap:anywhere">{h(json.dumps(raw,ensure_ascii=False))}</pre>'
        body+=scientia.render(l,c)
        body+='</article>'
    return body

if __name__=='__main__':
    result=run()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(0 if result['passed']==result['total'] else 1)
