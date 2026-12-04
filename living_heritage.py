"""Institutional context and living heritage editorial dossiers."""
import json,re,hashlib
from urllib.parse import urlsplit
from html.parser import HTMLParser
from html import escape as h

INDEX='craft/living-heritage'
def load(root,out):
    data=json.loads((root/'craft-living-heritage.json').read_text(encoding='utf-8'))
    assert len({d['id'] for d in data['dossiers']})==len(data['dossiers'])==len({d['slug'] for d in data['dossiers']})
    for d in data['dossiers']:
        assert re.fullmatch(r'[a-z0-9-]+',d['slug'])
        assert d['status']=='editorial-synthesis'
        assert all(s['url'].startswith('https://') for s in d['sources'])
        for s in d['sections']:
            assert all(s[k][l] for k in ('title','text') for l in ('fr','en'))
            assert all(type(i) is int and 1<=i<=len(d['sources']) for i in s['refs'])
    (out/'craft-living-heritage.json').write_bytes((root/'craft-living-heritage.json').read_bytes())
    return data

def routes(data):
    return [INDEX]+[INDEX+'/'+d['slug'] for d in data['dossiers']]

def render_index(l,data,d,local):
    fr=l=='fr'
    cards=''.join(f'<article class="card"><span class="kicker">{h(x["id"])}</span><h2><a href="{h(local(d,l+"/"+INDEX+"/"+x["slug"]))}">{h(x["title"][l])}</a></h2><p>{h(x["summary"][l])}</p></article>' for x in data['dossiers'])
    return f'<section class="section"><p class="scope-note">{h(data["scope"][l])}</p><p><strong>{len(data["dossiers"])} {"dossiers bilingues" if fr else "bilingual dossiers"}</strong></p><div class="grid">{cards}</div><p><a href="{h(local(d,"craft-heritage-audit.json"))}">{"Rapport d’audit structurel (JSON)" if fr else "Structural audit report (JSON)"} ↗</a></p><p><a href="{h(local(d,l+"/craft/profile"))}">{"Parcours professionnel" if fr else "Professional background"} ↗</a></p></section>'

def render(l,x,d,local):
    fr=l=='fr'
    body=f'<article class="section"><p class="kicker">{h(x["id"])} · v{h(x["version"])} · {h(x["updated"])}</p><p class="scope-note">{"Synthèse documentaire avec assistance IA ; non évaluée par les pairs." if fr else "AI-assisted documentary synthesis; not peer reviewed."}</p>'
    for i,s in enumerate(x['sections'],1):
        refs=' '.join(f'<a href="#ref-{j}">[{j}]</a>' for j in s['refs'])
        body+=f'<section id="part-{i}" class="history-part"><h2>{h(s["title"][l])}</h2><p>{h(s["text"][l])} {refs}</p></section>'
    body+=f'<h2>{"Références" if fr else "References"}</h2><ol>'
    for i,s in enumerate(x['sources'],1):
        body+=f'<li id="ref-{i}"><a href="{h(s["url"])}">{h(s["title"])}</a></li>'
    body+=f'</ol><h2>{"Ressources connexes" if fr else "Related resources"}</h2><ul>'
    for r in x['related']:
        body+=f'<li><a href="{h(local(d,l+"/"+r))}">{h(r)}</a></li>'
    return body+f'</ul><p><a href="{h(local(d,l+"/"+INDEX))}">{"Tous les dossiers" if fr else "All dossiers"} ↗</a></p></article>'

class PageAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.canonicals=[]
        self.alternates={}
        self.lang=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, 'duplicate anchor: '+a['id']
            self.ids.add(a['id'])
        if tag=='html': self.lang=a.get('lang')
        if tag=='link' and a.get('rel')=='canonical': self.canonicals.append(a.get('href'))
        if tag=='link' and a.get('rel')=='alternate' and a.get('hreflang'):
            self.alternates[a['hreflang']]=a.get('href')

def audit(out,data,urls,base):
    """Offline structural checks; external availability and evidence adequacy are not tested."""
    dossiers=data['dossiers']
    routeset=set(urls)
    checks={'dossiers':len(dossiers),'sections':0,'pages':0,'reference_entries':0,'citation_occurrences':0,'related_route_occurrences':0}
    distinct=set()
    assert len({x['id'] for x in dossiers})==len(dossiers)
    assert len({x['slug'] for x in dossiers})==len(dossiers)
    for x in dossiers:
        assert re.fullmatch(r'LF-VIV-[0-9]{3}',x['id'])
        assert re.fullmatch(r'[0-9]+[.][0-9]+',x['version'])
        assert all(isinstance(x[k][l],str) and x[k][l].strip() for k in ('title','summary') for l in ('fr','en'))
        assert x['sources'] and x['sections']
        used=set()
        for s in x['sources']:
            p=urlsplit(s['url'])
            assert p.scheme=='https' and p.hostname and not p.username and s['title'].strip(),x['id']
            distinct.add(s['url'])
            checks['reference_entries']+=1
        for s in x['sections']:
            assert all(isinstance(s[k][l],str) and s[k][l].strip() for k in ('title','text') for l in ('fr','en'))
            assert all(type(i) is int and 1<=i<=len(x['sources']) for i in s['refs'])
            used.update(s['refs'])
            checks['citation_occurrences']+=len(s['refs'])
            checks['sections']+=1
        assert used==set(range(1,len(x['sources'])+1)), 'unused source: '+x['id']
        for route in x['related']:
            assert all(base+l+'/'+route+'/' in routeset for l in ('fr','en')), (x['id'],route)
            checks['related_route_occurrences']+=1
        route=INDEX+'/'+x['slug']
        for l in ('fr','en'):
            here=base+l+'/'+route+'/'
            assert here in routeset,here
            p=PageAudit()
            p.feed((out/l/route/'index.html').read_text(encoding='utf-8'))
            assert p.lang==l and p.canonicals==[here],here
            assert all(p.alternates.get(k)==base+k+'/'+route+'/' for k in ('fr','en')),here
            assert all('part-'+str(i) in p.ids for i in range(1,len(x['sections'])+1)),here
            assert all('ref-'+str(i) in p.ids for i in range(1,len(x['sources'])+1)),here
            checks['pages']+=1
    checks['distinct_source_urls']=len(distinct)
    report={'schema_version':'1.0','status':'PASS','checks':checks,'registry_sha256':hashlib.sha256((out/'craft-living-heritage.json').read_bytes()).hexdigest(),'external_availability':'NOT_CHECKED','claim_support':'NOT_CHECKED','translation_semantics':'NOT_CHECKED'}
    (out/'craft-heritage-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS: living heritage structural audit '+json.dumps(checks))
