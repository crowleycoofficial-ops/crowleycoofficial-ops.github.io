"""Institutional context and living heritage editorial dossiers."""
import json,re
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
    return f'<section class="section"><p class="scope-note">{h(data["scope"][l])}</p><p><strong>{len(data["dossiers"])} {"dossiers bilingues" if fr else "bilingual dossiers"}</strong></p><div class="grid">{cards}</div><p><a href="{h(local(d,l+"/craft/profile"))}">{"Parcours professionnel" if fr else "Professional background"} ↗</a></p></section>'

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
