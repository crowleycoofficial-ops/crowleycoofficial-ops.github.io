"""Independent, read-only bibliographic library of existing portal records."""
from html import escape as h
import json

def build_index(out,data,research,history):
    entries=[]
    for p in research['publications']:
        entries.append(dict(id='paper-'+p['id'],kind='paper',title={'fr':p['title'],'en':p['title']},description=p['description'],author=data['author']['name'],version=p['version'],date=p['date'],doi=p.get('doi'),status=p['status'],route=p.get('detail_route','research/publications'),anchor='' if p.get('detail_route') else p['id'],access='reference',source=p['source']))
    for p in data['books']:
        entries.append(dict(id='book-'+p['slug'],kind='book',title=p['title'],description=p['description'],author=data['author']['name'],editions=p['editions'],route='books/'+p['slug'],anchor='',access='catalogue'))
    for slug,p in history['trades'].items():
        entries.append(dict(id='history-'+slug,kind='history',title={'fr':slug,'en':slug},description={'fr':f"{len(p['sections'])} sections historiques · {len(p['sources'])} références.",'en':f"{len(p['sections'])} historical sections · {len(p['sources'])} references."},route='craft/'+slug,anchor='',access='portal-text',version=history['version']))
    assert len({p['id'] for p in entries})==len(entries)
    payload=dict(schema_version='1.0',entries=entries,scope='Bibliographic index of existing public portal records; no automatic ingestion.')
    (out/'library.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    return payload

def render(l,index,craft,local,d):
    fr=l=='fr'; names={x['slug']:x['title'][l] for x in craft['trades']}
    kinds={'paper':('Publication scientifique','Research publication'),'book':('Livre','Book'),'history':('Dossier historique','Historical dossier')}
    access={'reference':('Notice et référence','Record and reference'),'catalogue':('Notice de livre','Book record'),'portal-text':('Texte sur le portail','Portal text')}
    cards=[]
    for p in index['entries']:
        title=names[p['route'].split('/')[-1]] if p['kind']=='history' else p['title'][l]
        href=h(local(d,l+'/'+p['route'])+('#'+p['anchor'] if p['anchor'] else ''))
        meta=' · '.join(h(p[k]) for k in ('author','version','date') if p.get(k))
        ids=[]
        if p.get('doi'):ids.append('DOI : '+h(p['doi']))
        for k,v in p.get('editions',{}).items():
            if v.get('isbn'):ids.append(h(k.upper())+' · ISBN '+h(v['isbn']))
        cards.append(f'<article class="discovery-record library-record" data-kind="{h(p["kind"])}"><span class="kicker">{h(kinds[p["kind"]][0 if fr else 1])}</span><h2><a href="{href}">{h(title)}</a></h2><p class="muted">{meta}</p><p>{h(p["description"][l])}</p><p class="muted">{" · ".join(ids)}</p><span class="research-status">{h(access[p["access"]][0 if fr else 1])}</span></article>')
    import research_pages
    count=len(index['entries'])
    return f'<section class="library-intro"><div class="research-metrics"><div><strong>{count}</strong><span>{"Notices et dossiers" if fr else "Records and dossiers"}</span></div><div><strong>FR / EN</strong><span>{"Catalogue bilingue" if fr else "Bilingual catalogue"}</span></div></div><p>{"Bibliothèque de références, distincte de l’assistant documentaire. Le statut de chaque entrée distingue les textes consultables sur le portail des simples notices." if fr else "Reference library, separate from the documentary assistant. Each entry distinguishes portal texts from catalogue records."}</p><div class="actions"><a class="button ghost" href="{h(local(d,"library.json"))}">JSON ↗</a><a class="button ghost" href="{h(local(d,l+"/ai/assistant"))}">{"Assistant documentaire" if fr else "Documentary assistant"} ↗</a></div></section>'+research_pages.filter_panel(l,cards,[(k,v[0 if fr else 1]) for k,v in kinds.items()],"Collection" if fr else "Collection")

def validate(out,index):
    for p in index['entries']:
        for l in ('fr','en'):
            target=out/l/p['route']/'index.html'
            assert target.is_file(),(p['id'],l)
            if p['anchor']:assert 'id="'+p['anchor']+'"' in target.read_text(),(p['id'],l)
    print(f'PASS: {len(index["entries"])} library records with bilingual targets.')
