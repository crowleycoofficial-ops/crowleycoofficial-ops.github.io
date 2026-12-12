"""Museum-based craft pages and sourced artisan directory."""
import json,re
import portfolio_packs
import craft_seo
import commercia
import taxonomia
import documentary_records as canonical
from html import escape as h
def load(root):
    data=json.loads((root/'craft.json').read_text(encoding='utf-8'))
    seen=set()
    for t in data['trades']:
        assert re.fullmatch(r'[a-z-]+',t['slug']) and t['slug'] not in seen
        seen.add(t['slug'])
        for a in t['artisans']:
            assert a['url'].startswith('https://') and a['checked'] and a['evidence']['fr'] and a['evidence']['en']
        for a in t['heritage']:
            assert a['url'].startswith('https://') and a['institution'] and a['inventory']
            if a['image']: assert a['image'].startswith('https://') and a['rights']!='Rights to confirm'
        for item in t.get('workshop', []):
            assert re.fullmatch(r'[a-z0-9-]+',item['id'])
            assert all(item['title'][l] and item['body'][l] for l in ['fr','en'])
            assert item['sources'] and all(s['url'].startswith('https://') and s['title'] for s in item['sources'])
        for item in t.get('resources', []):
            assert re.fullmatch(r'[a-z0-9-]+',item['id']) and item['url'].startswith('https://')
            assert item['title'] and all(item['kind'][l] and item['description'][l] for l in ['fr','en'])
        assert len({i['id'] for i in t.get('workshop',[])})==len(t.get('workshop',[]))
        assert len({i['id'] for i in t.get('resources',[])})==len(t.get('resources',[]))
    portfolio_packs.load_packs(root, data)
    return data
def routes(data):
    return ['craft/'+t['slug'] for t in data['trades']]+['craft/history','craft/gallery']+['craft/gallery/'+t['slug'] for t in portfolio_packs.gallery_categories(data) if t.get('portfolio')]
WORKSHOP_PREVIEWS={
    'metalwork':'cutlery-2026-12-001.jpg',
    'whipmaking':'bullwhip.jpg',
    'leatherwork':'leatherwork-2026-12-002.jpg',
    'sculpture':'sculpture-bois-flotte-01.jpg',
}

def workshop_photos(data):
    return {t['slug']:a for t in data['trades'] for a in t.get('portfolio',[])
            if a['file']==WORKSHOP_PREVIEWS.get(t['slug'])}

def prepare_workshop_previews(out,data):
    craft_seo.prepare_card_images(out,workshop_photos(data).values())


def render_home(l,data,local,d):
    fr=l=='fr'
    description=('Je travaille le métal, le cuir et le bois. Je rassemble ici mes réalisations, les gestes de l’atelier et les sources qui éclairent leur histoire.'
                 if fr else 'I work with metal, leather and wood. Here I share my work, workshop techniques and the sources that shed light on their history.')
    gallery=f'<a class="button" href="{h(local(d,l+"/craft/gallery"))}">{"Voir les réalisations" if fr else "Browse the portfolio"}</a>'
    contact=commercia.link(l,d,local,'craft/contact','Me contacter' if fr else 'Contact me')
    opening=f'<section class="section">{commercia.availability(l)}<p>{description}</p><div class="actions">{gallery}{contact}</div></section>'
    images={}
    for slug,a in workshop_photos(data).items():
        target=h(local(d,l+'/'+a['_heritage_route']))
        image=craft_seo.image_markup(l,a,d,local,responsive=True)
        images[slug]=(f'<figure class="craft-photo-card">{image}'
                      f'<figcaption><a href="{target}">{h(a["title"][l])}</a></figcaption></figure>')
    links=[
        ('craft/works','Fiches des œuvres','Work records'),
        ('craft/history','Histoire des métiers','Craft history'),
        ('craft/living-heritage','Patrimoine vivant','Living heritage'),
        ('craft/profile','Mon parcours','My background'),
    ]
    list_items=''.join(f'<li><a href="{h(local(d,l+"/"+route))}">{label_fr if fr else label_en}</a></li>'
                       for route,label_fr,label_en in links)
    more=f'<section class="section"><h2>{"Pour approfondir" if fr else "Further reading"}</h2><ul>{list_items}</ul></section>'
    return opening+taxonomia.home(l,data,d,local,images)+more

def museum(l,a,slug):
    fr=l=='fr'
    image=f'<img src="{h(a["image"])}" alt="{h(a["title"])}" loading="lazy" referrerpolicy="no-referrer">' if a.get('image') else ''
    return f'<figure class="museum-card" id="{h(canonical.museum_id(slug,a))}">{image}<figcaption><strong>{h(a["title"])}</strong><p>{h(a["creator"])} · {h(a["date"] or ("Date à confirmer" if fr else "Date pending"))}</p><p>{h(a["institution"])} · {h(a["inventory"])}</p><p>{h(a["rights"])}</p><a href="{h(a["url"])}">{"Notice institutionnelle" if fr else "Institutional record"} ↗</a></figcaption></figure>'
def directory(l,t,data):
    fr=l=='fr'; rows=[]
    countries=sorted({a['country'][l] for a in t['artisans']},key=str.casefold)
    options=''.join(f'<option value="{h(c)}">{h(c)}</option>' for c in countries)
    for a in sorted(t['artisans'],key=lambda a:(a['country'][l].casefold(),a['name'].casefold())):
        historical=a['status']=='historical'
        status=('Historique / archives' if fr else 'Historical / archival') if historical else ('Contemporain' if fr else 'Contemporary')
        rows.append(f'<article class="card" data-artisan-record data-country="{h(a["country"][l])}" data-status="{h(a["status"])}"><span class="kicker">{status} · {h(a["country"][l])}</span><h2>{h(a["name"])}</h2><p>{h(a["specialty"][l])}</p><p>{h(a["evidence"][l])}</p><a href="{h(a["url"])}">{"Source documentaire" if fr else "Documentary source"} ↗</a><p class="record-date">{"Vérifié" if fr else "Checked"} : {h(a["checked"])}</p></article>')
    empty='Aucune fiche publiée pour le moment.' if fr else 'No profile published yet.'
    controls=f'<label for="artisan-query">{"Rechercher par nom, pays ou spécialité" if fr else "Search by name, country or specialty"}</label><input id="artisan-query" type="search" data-artisan-query><label for="artisan-country">{"Pays" if fr else "Country"}</label><select id="artisan-country" data-artisan-country><option value="">{"Tous les pays" if fr else "All countries"}</option>{options}</select><label for="artisan-status">{"Statut documentaire" if fr else "Record status"}</label><select id="artisan-status" data-artisan-status><option value="">{"Tous" if fr else "All"}</option><option value="contemporary">{"Contemporains" if fr else "Contemporary"}</option><option value="historical">{"Historiques / archives" if fr else "Historical / archival"}</option></select><p role="status" data-artisan-count>{len(rows)} {"fiches" if fr else "records"}</p><div class="grid">{"".join(rows)}</div>'
    return f'<section class="section" data-artisan-directory><h2>{"Annuaire des artisans" if fr else "Artisan directory"}</h2><p>{h(data["selectionPolicy"][l])}</p>'+(controls if rows else f'<p>{empty}</p>')+'</section>'

def render_workshop(l,t):
    fr=l=='fr'; items=t.get('workshop',[]); resources=t.get('resources',[])
    if not items and not resources:return ''
    parts=[]
    if items:
        toc=''.join(f'<li><a href="#workshop-{h(i["id"])}">{h(i["title"][l])}</a></li>' for i in items)
        sections=[]
        for i in items:
            sources=' · '.join(f'<a href="{h(s["url"])}">{h(s["title"])}</a>' for s in i['sources'])
            sections.append(f'<section class="history-part" id="workshop-{h(i["id"])}"><h3>{h(i["title"][l])}</h3><p>{h(i["body"][l])}</p><p class="muted">{sources}</p></section>')
        parts.append(f'<article class="section history-dossier"><span class="kicker">{"Culture matérielle" if fr else "Material culture"}</span><h2>{"Métiers, matériaux et techniques" if fr else "Trades, materials and techniques"}</h2><div class="history-layout"><aside class="history-toc"><strong>{"Sommaire" if fr else "Contents"}</strong><ol>{toc}</ol></aside><div>{"".join(sections)}</div></div></article>')
    if resources:
        cards=''.join(f'<article class="card" id="resource-{h(i["id"])}"><span class="kicker">{h(i["kind"][l])}</span><h3><a href="{h(i["url"])}">{h(i["title"])} ↗</a></h3><p>{h(i["description"][l])}</p></article>' for i in resources)
        parts.append(f'<section class="section"><h2>{"Musées, collections et réseaux professionnels" if fr else "Museums, collections and professional networks"}</h2><div class="grid">{cards}</div></section>')
    return ''.join(parts)

def render_trade(l,t,data):
    fr=l=='fr'
    heritage=''.join(museum(l,a,t['slug']) for a in t['heritage'])
    return render_workshop(l,t)+f'<section class="section"><h2>{"Patrimoine et iconographie" if fr else "Heritage and imagery"}</h2>'+ (f'<div class="museum-grid">{heritage}</div>' if heritage else '<p>'+('Sélection de reproductions authentiques en cours.' if fr else 'Authentic reproductions pending.')+'</p>')+'</section>'+directory(l,t,data)
def render_history(l,data):
    return '<section class="section museum-grid">'+''.join(museum(l,a,t['slug']) for t in data['trades'] for a in t['heritage'])+'</section>'

def gallery_title(l,t):
    names={
        'whipmaking': {'fr':'Fabrication de fouets','en':'Whipmaking'},
        'metalwork': {'fr':'Coutellerie, forge et taillanderie','en':'Knifemaking, forging and toolmaking'},
    }
    return names.get(t['slug'],t['title'])[l]

def render_gallery_index(l,data,d,local):
    fr=l=='fr'; main=[]; visual=[]
    for t in portfolio_packs.gallery_categories(data):
        items=t.get('portfolio',[])
        if not items:
            continue
        slug=t['slug']
        target=h(local(d,l+'/craft/gallery/'+slug))
        name=gallery_title(l,t)
        count=f'{len(items)} '+('photographies' if fr else 'photographs')
        image=craft_seo.image_markup(l,items[0],d,local)
        card=f'<article class="card craft-photo-card">{image}<h3><a href="{target}">{h(name)}</a></h3><p>{h(count)}</p></article>'
        (visual if slug in ('painting','sculpture') else main).append(card)
    if not main and not visual:
        return '<p>'+('Aucune photographie publiée.' if fr else 'No photographs published.')+'</p>'
    works=h(local(d,l+"/craft/works"))
    intro=f'<p><a class="button ghost" href="{works}">{"Fiches des œuvres" if fr else "Work records"}</a></p>'
    gallery=''
    for title,cards in (('Métiers d’art' if fr else 'Crafts',main),('Arts plastiques et études' if fr else 'Visual arts and studies',visual)):
        if cards:
            gallery+=f'<section class="section"><h2>{title}</h2><div class="grid">{"".join(cards)}</div></section>'
    return intro+gallery

def render_portfolio(l,data,root,out,d,local,trade=None):
    return ''.join(craft_seo.portfolio(l,t,d,local) for t in portfolio_packs.gallery_categories(data) if trade is None or t['slug']==trade)

def load_history(root,data):
    history=json.loads((root/'craft-history.json').read_text(encoding='utf-8'))
    assert set(history['trades'])=={t['slug'] for t in data['trades']}
    for slug,dossier in history['trades'].items():
        assert len(dossier['sections'])>=4
        for source in dossier['sources']:
            assert source['url'].startswith('https://') and source['title']
        for part in dossier['sections']:
            assert all(part['body'][l] and part['title'][l] for l in ['fr','en'])
            assert part['refs'] and all(isinstance(n,int) and 1<=n<=len(dossier['sources']) for n in part['refs'])
    return history
def render_dossier(l,slug,history):
    fr=l=='fr'; d=history['trades'][slug]; title='Histoire du métier' if fr else 'History of the craft'
    prefix='history-'+slug
    contents=''.join(f'<li><a href="#{prefix}-{i}">{h(p["title"][l])}</a></li>' for i,p in enumerate(d['sections'],1))
    parts=[]
    for i,p in enumerate(d['sections'],1):
        refs=' '.join(f'<a href="#{prefix}-ref-{n}" aria-label="{("Source" if fr else "Reference")} {n}">[{n}]</a>' for n in p['refs'])
        parts.append(f'<section id="{prefix}-{i}" class="history-part"><h3>{h(p["title"][l])}</h3><p>{h(p["body"][l])} <span class="history-citations">{refs}</span></p></section>')
    bibliography=''.join(f'<li id="{prefix}-ref-{i}"><a href="{h(s["url"])}">{h(s["title"])}</a></li>' for i,s in enumerate(d['sources'],1))
    return f'<article class="section history-dossier"><span class="kicker">{"Dossier historique" if fr else "Historical dossier"}</span><h2>{title}</h2><p class="muted">{h(history["status"][l])}</p><div class="history-layout"><aside class="history-toc"><strong>{"Sommaire" if fr else "Contents"}</strong><ol>{contents}</ol></aside><div>{"".join(parts)}<section class="history-sources"><h3>{"Sources et lectures" if fr else "Sources and further reading"}</h3><ol>{bibliography}</ol></section></div></div></article>'
