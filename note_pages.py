"""Versioned bilingual editorial notes; no book excerpts or experimental claims."""
import json,re
from datetime import date
from html import escape as h

def load(root,books):
    data=json.loads((root/'notes.json').read_text(encoding='utf-8'))
    notes=data['notes']; slugs={b['slug'] for b in books}
    assert len({n['id'] for n in notes})==len(notes)==len({n['slug'] for n in notes})
    for n in notes:
        assert re.fullmatch(r'LF-NOT-[0-9]{3,}',n['id'])
        assert re.fullmatch(r'[a-z0-9-]+',n['slug']) and n['book'] in slugs
        assert n['status']=='editorial-synthesis' and re.fullmatch(r'[0-9]+[.][0-9]+',n['version'])
        date.fromisoformat(n['date'])
        for field in ('title','description','limits'):
            assert all(n[field][l].strip() for l in ('fr','en'))
        assert n['sources'] and n['sections']
        for src in n['sources']:
            assert src['title'] and src['url'].startswith('https://')
        for s in n['sections']:
            assert all(s[k][l].strip() for k in ('title','text') for l in ('fr','en'))
            assert all(type(i) is int and 1<=i<=len(n['sources']) for i in s['refs'])
    return data

def routes(data):
    return ['notes/'+n['slug'] for n in data['notes']]

def render_index(l,data,books,d,local):
    fr=l=='fr'; result=f'<p class="scope-note">{h(data["scope"][l])}</p>'
    result+=f'<label for="filter">{"Rechercher une note" if fr else "Search notes"}</label><input id="filter" type="search" data-filter>'
    for b in books:
        result+=f'<section class="section"><h2><a href="{h(local(d,l+"/books/"+b["slug"]))}">{h(b["title"][l])}</a></h2><div class="grid">'
        for n in data['notes']:
            if n['book']!=b['slug']:continue
            result+=f'<article class="card"><span class="kicker">{h(n["id"])} · v{h(n["version"])} · {h(n["date"])}</span><h3><a href="{h(local(d,l+"/notes/"+n["slug"]))}">{h(n["title"][l])}</a></h3><p>{h(n["description"][l])}</p></article>'
        result+='</div></section>'
    return result

def render(l,n,b,data,d,local,url,base,related_labels):
    fr=l=='fr'; route='notes/'+n['slug']; bookroute='books/'+b['slug']
    status='Synthèse éditoriale · non évaluée par les pairs' if fr else 'Editorial synthesis · not peer reviewed'
    body=f'<article class="section"><p class="kicker">{h(n["id"])} · v{h(n["version"])} · <time datetime="{h(n["date"])}">{h(n["date"])}</time></p><p class="research-status">{h(status)}</p><p class="scope-note">{h(data["scope"][l])}</p><p><strong>{"Ouvrage associé" if fr else "Related book"} :</strong> <a href="{h(local(d,l+"/"+bookroute))}">{h(b["title"][l])}</a></p>'
    for i,s in enumerate(n['sections'],1):
        refs=' '.join(f'<a href="#ref-{j}">[{j}]</a>' for j in s['refs'])
        body+=f'<section class="history-part" id="part-{i}"><h2>{h(s["title"][l])}</h2><p>{h(s["text"][l])} {refs}</p></section>'
    body+=f'<h2>{"Limites" if fr else "Limitations"}</h2><p>{h(n["limits"][l])}</p><h2>{"Références" if fr else "References"}</h2><ol>'
    for i,s in enumerate(n['sources'],1):
        body+=f'<li id="ref-{i}"><a href="{h(s["url"])}">{h(s["title"])}</a></li>'
    citation=f'Lux Ferox. {n["title"][l]}. {n["id"]}, v{n["version"]} ({n["date"]}). {url(l,route)}'
    body+=f'</ol><h2>{"Citer cette note" if fr else "Cite this note"}</h2><p>{h(citation)}</p><h2>{"Ressources connexes" if fr else "Related resources"}</h2><ul>'
    for r in n['related']:
        body+=f'<li><a href="{h(local(d,l+"/"+r))}">{h(related_labels[r])}</a></li>'
    for other in data['notes']:
        if other['book']==n['book'] and other['id']!=n['id']:
            body+=f'<li><a href="{h(local(d,l+"/notes/"+other["slug"]))}">{h(other["title"][l])}</a></li>'
    body+=f'</ul><a class="button ghost" href="{h(local(d,l+"/notes"))}">{"Toutes les notes" if fr else "All notes"}</a></article>'
    schema={'@type':'Article','@id':url(l,route)+'#article','headline':n['title'][l],'description':n['description'][l],'inLanguage':l,'url':url(l,route),'mainEntityOfPage':url(l,route),'datePublished':n['date'],'version':n['version'],'identifier':n['id'],'publisher':{'@type':'Organization','name':'Lux Ferox','url':base},'author':{'@type':'Organization','name':'Lux Ferox','url':base},'about':{'@id':url('fr',bookroute)+'#work'},'citation':[{'@type':'CreativeWork','name':s['title'],'url':s['url']} for s in n['sources']]}
    return body,schema

def audit(out,data,books,report,public,corpus,urls,base):
    """Check internal documentary relationships; not external reference availability."""
    notes=data['notes']
    by_id={n['id']:n for n in notes}
    by_book={b['slug']:b for b in books}
    assert len(notes)==len(by_id)
    assert len(urls)==len(set(urls)), 'duplicate sitemap URL'
    entries={p['id']:p for p in public['entries']}
    passages={p['id']:p for p in corpus['passages']}
    assert len(report['cases'])==report['total']==report['passed']
    assert len({c['id'] for c in report['cases']})==report['total']
    for n in notes:
        route='notes/'+n['slug']
        book=by_book[n['book']]
        assert sum(x['route']==route for x in book['internal'])==1,n['id']
        assert entries[n['id'].lower()]['route']==route,n['id']
        for i,s in enumerate(n['sections'],1):
            p=passages[n['id'].lower()+'-'+str(i)]
            assert p['route']==route and p['anchor']=='part-'+str(i),n['id']
            assert p['text']==s['text'],n['id']
        for l in ('fr','en'):
            here=base+l+'/'+route+'/'
            assert here in urls,here
            page=(out/l/route/'index.html').read_text(encoding='utf-8')
            assert 'href="'+here+'"' in page and 'id="part-1"' in page,n['id']
            for i in range(1,len(n['sources'])+1):
                assert 'id="ref-'+str(i)+'"' in page,n['id']
    for case in report['cases']:
        n=by_id[case['note']]
        assert 'notes/lab' in n['related'],case['id']
        assert any(case['id'] in s['title'][l] for s in n['sections'] for l in ('fr','en')),case['id']
    print(f'PASS: editorial audit — {len(notes)} notes, {2*len(notes)} bilingual pages, {sum(len(n["sections"]) for n in notes)} passages, {report["total"]} lab references.')
