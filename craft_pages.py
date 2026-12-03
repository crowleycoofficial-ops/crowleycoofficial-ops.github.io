"""Museum-based craft pages and sourced artisan directory."""
import json,re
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
    return data
def routes(data):
    return ['craft/'+t['slug'] for t in data['trades']]+['craft/history','craft/gallery']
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
    fr=l=='fr'
    rows=[]
    for a in sorted(t['artisans'],key=lambda a:a['name'].casefold()):
        status=('Historique' if fr else 'Historical') if a['status']=='historical' else ('Contemporain' if fr else 'Contemporary')
        rows.append(f'<article class="card"><span class="kicker">{status} · {h(a["country"][l])}</span><h2>{h(a["name"])}</h2><p>{h(a["specialty"][l])}</p><p>{h(a["evidence"][l])}</p><a href="{h(a["url"])}">{"Source documentaire" if fr else "Documentary source"} ↗</a><p class="record-date">{("Vérifié" if fr else "Checked")} : {h(a["checked"])}</p></article>')
    empty='Aucune fiche publiée pour le moment.' if fr else 'No profile published yet.'
    return f'<section class="section"><h2>{"Annuaire des artisans" if fr else "Artisan directory"}</h2><p>{h(data["selectionPolicy"][l])}</p>'+ (f'<label for="filter">{"Rechercher par nom, pays ou spécialité" if fr else "Search by name, country or specialty"}</label><input id="filter" type="search" data-filter><div class="grid">{"".join(rows)}</div>' if rows else f'<p>{empty}</p>')+'</section>'
def render_trade(l,t,data):
    fr=l=='fr'
    heritage=''.join(museum(l,a) for a in t['heritage'])
    return f'<section class="section"><h2>{"Patrimoine et iconographie" if fr else "Heritage and imagery"}</h2>'+ (f'<div class="museum-grid">{heritage}</div>' if heritage else '<p>'+('Sélection de reproductions authentiques en cours.' if fr else 'Authentic reproductions pending.')+'</p>')+'</section>'+directory(l,t,data)
def render_history(l,data):
    return '<section class="section museum-grid">'+''.join(museum(l,a) for t in data['trades'] for a in t['heritage'])+'</section>'

def render_portfolio(l,data,root,out,d,local,trade=None):
    fr=l=='fr'; figures=[]
    for t in data['trades']:
        if trade and t['slug']!=trade: continue
        for a in t.get('portfolio',[]):
            assert re.fullmatch(r'[a-z0-9-]+\.(?:webp|jpg|png)',a['file'])
            original=a.get('source_file',a['file'])
            assert re.fullmatch(r'[A-Za-z0-9_ .-]+\.(?:webp|jpg|png)',original) and '..' not in original
            assert original.rsplit('.',1)[1]==a['file'].rsplit('.',1)[1]
            path='assets/portfolio/'+a['file']
            src=root/'assets/portfolio'/original
            if not src.is_file(): continue
            dst=out/path
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(src.read_bytes())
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
