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
    body=f'<section class="section"><span class="kicker">LUX FEROX</span><p>{h(data["summary"][l])}</p><p class="scope-note">{h(data["source"]["note"][l])}</p><h2>{"Chronologie professionnelle" if fr else "Professional timeline"}</h2><ol class="career-timeline">'
    for e in data['experience']:
        details=''.join(f'<li>{h(x[l])}</li>' for x in e['details'])
        place=' · '+h(e['place']) if e['place'] else ''
        context=''
        if e.get('context'):
            c=e['context']
            sources=' · '.join(f'<a href="{h(s["url"])}">{h(s["title"])}</a>' for s in c['sources'])
            context=f'<div class="scope-note"><strong>{"Contexte institutionnel" if fr else "Institutional context"}</strong><p>{h(c["text"][l])}</p><p>{sources}</p></div>'
        body+=f'<li id="career-{h(e["id"])}"><span class="kicker">{h(period(l,e))}{place}</span><h3>{h(e["organization"])}</h3><p><strong>{h(e["role"][l])}</strong></p><ul>{details}</ul>{context}<p class="muted">{links(l,e["related"],d,local)}</p></li>'
    body+='</ol><p>'+h(data['editorial_policy'][l])+'</p><h2>'+('Domaines d’expertise' if fr else 'Areas of expertise')+'</h2><div class="grid">'
    for skill in data['expertise']:
        evidence=' · '.join(f'<a href="#career-{h(i)}">{h(next(e["organization"] for e in data["experience"] if e["id"]==i))}</a>' for i in skill['evidence'])
        body+=f'<article class="card"><h3>{h(skill["title"][l])}</h3><p>{h(skill["description"][l])}</p><p class="muted">{evidence}</p><p>{links(l,skill["related"],d,local)}</p></article>'
    body+=f'</div><h2>{"Formation et langues" if fr else "Education and languages"}</h2><p>{h(data["education"][l])}</p><p>{"Français" if fr else "French"} : {h(data["languages"][0]["level"][l])} · {"Anglais" if fr else "English"} : {h(data["languages"][1]["level"][l])}</p><h2>{"De l’atelier à la recherche" if fr else "From workshop to research"}</h2><p>{"La pratique artisanale et la médiation constituent le contexte de cette démarche documentaire et scientifique. Les ressources du portail permettent de distinguer réalisations personnelles, corpus de recherche et ouvrages." if fr else "Craft practice and heritage interpretation provide context for this documentary and scientific approach. Portal resources distinguish personal works, research collections and books."}</p><p><a href="{h(local(d,l+"/books/blood-to-spectacle"))}">{"Ouvrage sur le patrimoine artisanal" if fr else "Book on craft heritage"} ↗</a> · {links(l,["craft/works","notes","notes/lab"],d,local)}</p><p class="muted">{"Les pièces de collaborations confidentielles ne sont pas publiées. Cette chronologie ne constitue pas une attestation des employeurs ni une liste de prestations actuellement disponibles." if fr else "Confidential collaborative pieces are not published. This timeline is not employer certification or a list of currently available services."}</p><p><a href="{h(local(d,"craft-profile.json"))}">{"Notice publique structurée (JSON)" if fr else "Structured public profile (JSON)"} ↗</a></p><p><a class="button" href="{h(local(d,l+"/craft/gallery"))}">{"Galerie" if fr else "Portfolio"} ↗</a> <a class="button ghost" href="{h(local(d,l+"/craft/contact"))}">Contact ↗</a></p></section>'
    body+=f'<section class="section"><h2>{"Patrimoine vivant et transmission" if fr else "Living heritage and transmission"}</h2><p><a class="button ghost" href="{h(local(d,l+"/craft/living-heritage"))}">{"Dossiers documentaires" if fr else "Documentary dossiers"} ↗</a></p></section>'
    body+=f'<section class="section"><h2>Fabrication de fouets / Whipmaking</h2><p>{"François Mathieu déclare exercer comme artisan whipmaker, formateur au métier et instructeur de combat au fouet. Ces activités complètent le parcours issu du CV ; elles sont présentées comme déclarées par l’auteur." if fr else "François Mathieu reports working as a whipmaker, craft educator and whip combat instructor. These activities supplement the CV-based career record and are self-reported."}</p><p><a href="{h(local(d,l+"/craft/whipmaking"))}">{"Métier et patrimoine du fouet" if fr else "Whipmaking and heritage"} ↗</a></p></section>'
    return body
