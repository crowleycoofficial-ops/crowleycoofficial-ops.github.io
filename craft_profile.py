"""Public career record from the author's supplied CV; no private contact details."""
import json,re
from html import escape as h

def load(root,out):
    data=json.loads((root/'craft-profile.json').read_text(encoding='utf-8'))
    assert data['source']['status']=='self-reported'
    ids={e['id'] for e in data['experience']}
    assert len(ids)==len(data['experience'])
    assert all(re.fullmatch(r'\d{4}(?:-\d{2})?',e['start']) and (e['end'] is None or re.fullmatch(r'\d{4}(?:-\d{2})?',e['end'])) for e in data['experience'])
    for e in data['experience']:
        assert e['end'] is None or e['end']>=e['start']
        assert all(e['role'][l] and all(x[l] for x in e['details']) for l in ('fr','en'))
    for e in data['experience']:
        if 'context' in e:
            assert e['context']['status']=='institutional-context-not-employment-verification'
            assert all(s['url'].startswith('https://') for s in e['context']['sources'])
    for skill in data['expertise']:
        assert set(skill['evidence'])<=ids
    (out/'craft-profile.json').write_bytes((root/'craft-profile.json').read_bytes())
    return data

def period(l,e):
    return e['start']+' – '+(e['end'] or ('présent' if l=='fr' else 'present'))

def links(l,routes,d,local):
    labels={'craft/metalwork':('Forge et taillanderie','Forging and toolmaking'),'craft/leatherwork':('Sellerie et maroquinerie','Saddlery and leather goods'),'craft/jewellery':('Joaillerie','Jewellery'),'craft/gallery':('Galerie','Portfolio'),'craft/history':('Histoire des métiers','Craft history'),'craft/works':('Fiches patrimoniales','Heritage records'),'craft/profile':('Parcours','Background'),'research':('Recherche','Research'),'archives':('Archives','Archives'),'notes':('Notes scientifiques','Research notes'),'notes/lab':('Laboratoire numérique','Digital laboratory'),'technology':('Technologies','Technology')}
    return ' · '.join(f'<a href="{h(local(d,l+"/"+r))}">{h(labels[r][0 if l=="fr" else 1])}</a>' for r in routes)

def render(l,data,d,local):
    fr=l=='fr'
    introduction=('Mon parcours relie la forge, la sellerie et le polissage joaillier à la transmission du patrimoine et à la recherche indépendante.'
                  if fr else 'My background connects forging, saddlery and jewellery polishing with heritage education and independent research.')
    body=f'<section class="section"><p>{introduction}</p><h2>{"Chronologie professionnelle" if fr else "Professional timeline"}</h2><ol class="career-timeline">'
    for e in data['experience']:
        details=''.join(f'<li>{h(x[l])}</li>' for x in e['details'])
        place=' · '+h(e['place']) if e['place'] else ''
        context=''
        if e.get('context'):
            c=e['context']
            sources=' · '.join(f'<a href="{h(s["url"])}">{h(s["title"])}</a>' for s in c['sources'])
            context=f'<div class="scope-note"><strong>{"Contexte institutionnel" if fr else "Institutional context"}</strong><p>{h(c["text"][l])}</p><p>{sources}</p></div>'
        body+=f'<li id="career-{h(e["id"])}"><span class="kicker">{h(period(l,e))}{place}</span><h3>{h(e["organization"])}</h3><p><strong>{h(e["role"][l])}</strong></p><ul>{details}</ul>{context}<p class="muted">{links(l,e["related"],d,local)}</p></li>'
    body+='</ol><h2>'+('Domaines d’expertise' if fr else 'Areas of expertise')+'</h2><div class="grid">'
    for skill in data['expertise']:
        evidence=' · '.join(f'<a href="#career-{h(i)}">{h(next(e["organization"] for e in data["experience"] if e["id"]==i))}</a>' for i in skill['evidence'])
        body+=f'<article class="card"><h3>{h(skill["title"][l])}</h3><p>{h(skill["description"][l])}</p><p class="muted">{evidence}</p><p>{links(l,skill["related"],d,local)}</p></article>'
    body+=f'</div><h2>{"Formation et langues" if fr else "Education and languages"}</h2><p>{h(data["education"][l])}</p><p>{"Français" if fr else "French"} · {h(data["languages"][0]["level"][l])} / {"Anglais" if fr else "English"} · {h(data["languages"][1]["level"][l])}</p>'
    body+=f'<h2>{"De l’atelier à la recherche" if fr else "From workshop to research"}</h2><p>{"Je prolonge le travail de l’atelier par l’étude des gestes et des matériaux, dans mes dossiers et mes livres." if fr else "I take my workshop practice further by studying techniques and materials in my research and books."}</p><p><a href="{h(local(d,l+"/books/blood-to-spectacle"))}">{"Ouvrage sur le patrimoine artisanal" if fr else "Book on craft heritage"}</a> · {links(l,["craft/works","notes","notes/lab"],d,local)}</p>'
    source=h("Je retrace ici mon parcours dans les métiers d’art et la recherche indépendante. Les liens publics donnent le contexte des institutions citées." if fr else "This is my account of my work in craft and independent research. Public links provide background on the institutions mentioned.")
    structured=h(local(d,"craft-profile.json"))
    body+=f'<details class="craft-trace"><summary>{"Sources et méthode" if fr else "Sources and method"}</summary><p>{source}</p><p>{"Les pièces de collaborations confidentielles restent privées." if fr else "Work from confidential collaborations remains private."}</p><p><a href="{structured}">{"Notice publique structurée (JSON)" if fr else "Structured public profile (JSON)"}</a></p></details>'
    body+=f'<p><a class="button" href="{h(local(d,l+"/craft/gallery"))}">{"Galerie" if fr else "Portfolio"}</a> <a class="button ghost" href="{h(local(d,l+"/craft/contact"))}">Contact</a></p></section>'
    body+=f'<section class="section"><h2>{"Patrimoine vivant et transmission" if fr else "Living heritage and education"}</h2><p><a class="button ghost" href="{h(local(d,l+"/craft/living-heritage"))}">{"Dossiers documentaires" if fr else "Documentary dossiers"}</a></p></section>'
    body+=f'<section class="section"><h2>{"Fabrication de fouets" if fr else "Whipmaking"}</h2><p>{"Je fabrique des fouets et j’ai enseigné le métier ainsi que ses usages en combat." if fr else "I make whips and have taught the craft and its use in combat."}</p><p><a href="{h(local(d,l+"/craft/whipmaking"))}">{"Métier et patrimoine du fouet" if fr else "Whipmaking and heritage"}</a></p></section>'
    return body
