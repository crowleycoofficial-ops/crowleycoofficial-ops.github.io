"""Museum-based craft pages and sourced artisan directory."""
import json,re
import portfolio_packs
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
def render_home(l,data,local,d):
    fr=l=='fr'
    items=[(t['slug'],t['title'][l],t['description'][l]) for t in data['trades']]
    items += [('history','Histoire des métiers' if fr else 'Craft history','Sources muséales et archives' if fr else 'Museum and archival sources'),('gallery','Galerie des réalisations' if fr else 'Portfolio','Photographies originales de l’atelier' if fr else 'Original workshop photographs')]
    return '<section class="section"><div class="grid">'+''.join(f'<article class="card"><span class="kicker">CRAFT / HERITAGE</span><h2><a href="{h(local(d,l+"/craft/"+slug))}">{h(title)}</a></h2><p>{h(desc)}</p></article>' for slug,title,desc in items)+'</div></section>'
def museum(l,a):
    fr=l=='fr'
    image=f'<img src="{h(a["image"])}" alt="{h(a["title"])}" loading="lazy" referrerpolicy="no-referrer">' if a.get('image') else ''
    return f'<figure class="museum-card">{image}<figcaption><strong>{h(a["title"])}</strong><p>{h(a["creator"])} · {h(a["date"] or ("Date à confirmer" if fr else "Date pending"))}</p><p>{h(a["institution"])} · {h(a["inventory"])}</p><p>{h(a["rights"])}</p><a href="{h(a["url"])}">{"Notice institutionnelle" if fr else "Institutional record"} ↗</a></figcaption></figure>'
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
        parts.append(f'<article class="section history-dossier"><span class="kicker">CRAFT / MATERIAL CULTURE</span><h2>{"Métiers, matériaux et techniques" if fr else "Trades, materials and techniques"}</h2><div class="history-layout"><aside class="history-toc"><strong>{"Sommaire" if fr else "Contents"}</strong><ol>{toc}</ol></aside><div>{"".join(sections)}</div></div></article>')
    if resources:
        cards=''.join(f'<article class="card" id="resource-{h(i["id"])}"><span class="kicker">{h(i["kind"][l])}</span><h3><a href="{h(i["url"])}">{h(i["title"])} ↗</a></h3><p>{h(i["description"][l])}</p></article>' for i in resources)
        parts.append(f'<section class="section"><h2>{"Musées, collections et réseaux professionnels" if fr else "Museums, collections and professional networks"}</h2><div class="grid">{cards}</div></section>')
    return ''.join(parts)

def render_trade(l,t,data):
    fr=l=='fr'
    heritage=''.join(museum(l,a) for a in t['heritage'])
    return render_workshop(l,t)+f'<section class="section"><h2>{"Patrimoine et iconographie" if fr else "Heritage and imagery"}</h2>'+ (f'<div class="museum-grid">{heritage}</div>' if heritage else '<p>'+('Sélection de reproductions authentiques en cours.' if fr else 'Authentic reproductions pending.')+'</p>')+'</section>'+directory(l,t,data)
def render_history(l,data):
    return '<section class="section museum-grid">'+''.join(museum(l,a) for t in data['trades'] for a in t['heritage'])+'</section>'

def gallery_title(l,t):
    names={
        'whipmaking': {'fr':'Fabrication de fouets','en':'Whipmaking'},
        'metalwork': {'fr':'Coutellerie, forge et taillanderie','en':'Knifemaking, forging and toolmaking'},
    }
    return names.get(t['slug'],t['title'])[l]

def render_gallery_index(l,data,d,local):
    fr=l=='fr'; cards=[]
    for t in portfolio_packs.gallery_categories(data):
        items=t.get('portfolio',[])
        if not items: continue
        target=h(local(d,l+'/craft/gallery/'+t['slug']))
        name=gallery_title(l,t)
        count=f'{len(items)} '+('photographies' if fr else 'photographs')
        image=h(local(d,'assets/portfolio/'+items[0]['file']))
        cards.append(f'<article class="card"><a href="{target}"><img src="{image}" alt="" loading="lazy" decoding="async" style="width:100%;height:220px;object-fit:contain"><h2>{h(name)}</h2></a><p>{h(count)}</p><a class="button ghost" href="{target}">{"Voir la galerie" if fr else "View gallery"} ↗</a></article>')
    if not cards:
        return '<p>'+('Aucune photographie publiée.' if fr else 'No photographs published.')+'</p>'
    return '<section class="section"><div class="grid">'+''.join(cards)+'</div></section>'

def render_portfolio(l,data,root,out,d,local,trade=None):
    fr=l=='fr'; figures=[]
    for t in portfolio_packs.gallery_categories(data):
        if trade and t['slug']!=trade: continue
        for a in t.get('portfolio',[]):
            assert re.fullmatch(r'[a-z0-9-]+\.(?:webp|jpg|png)',a['file'])
            path='assets/portfolio/'+a['file']
            if '_pack' in a:
                photo=portfolio_packs.image_bytes(root,a)
            else:
                original=a.get('source_file',a['file'])
                assert re.fullmatch(r'[A-Za-z0-9_ .-]+\.(?:webp|jpg|png)',original) and '..' not in original
                assert original.rsplit('.',1)[1]==a['file'].rsplit('.',1)[1]
                src=root/'assets/portfolio'/original
                if not src.is_file(): continue
                photo=src.read_bytes()
            dst=out/path
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(photo)
            img=h(local(d,path))
            title=h(a['title'][l])
            figures.append(f'<figure class="museum-card"><img src="{img}" alt="{title}" loading="lazy" decoding="async"><figcaption><strong>{title}</strong><p>{h(a["description"][l])}</p><p>{h(a["credit"])}</p><p>{h(a["rights"][l])}</p></figcaption></figure>')
    if not figures:return ''
    return f'<section class="section"><h2>{"Réalisations de l’atelier" if fr else "Workshop portfolio"}</h2><div class="museum-grid">{"".join(figures)}</div></section>'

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
    return f'<article class="section history-dossier"><span class="kicker">CRAFT / HISTORICAL DOSSIER</span><h2>{title}</h2><p class="muted">{h(history["status"][l])}</p><div class="history-layout"><aside class="history-toc"><strong>{"Sommaire" if fr else "Contents"}</strong><ol>{contents}</ol></aside><div>{"".join(parts)}<section class="history-sources"><h3>{"Sources et lectures" if fr else "Sources and further reading"}</h3><ol>{bibliography}</ol></section></div></div></article>'
