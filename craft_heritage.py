"""Documentary portfolio notices derived from existing bilingual captions, not object authentication."""
import museum_ui
import hashlib
import json
from html import escape as h
import portfolio_packs
import craft_seo

CATEGORIES=('leatherwork','sculpture','painting','metalwork','whipmaking','jewellery','engraving')
INDEX='craft/works'

def prepare(out,craft):
    records=[]
    for t in portfolio_packs.gallery_categories(craft):
        if t.get('portfolio') and t['slug'] not in CATEGORIES:
            raise ValueError("Unclassified portfolio category: "+t['slug'])
        if t['slug'] not in CATEGORIES: continue
        groups={}
        for a in t.get('portfolio',[]):
            key=json.dumps([a['title'],a['description']],ensure_ascii=False,sort_keys=True)
            groups.setdefault(key,[]).append(a)
        for key,photos in sorted(groups.items()):
            # A caption group is not an assertion that the photos show the same object.
            photos.sort(key=lambda a:a['file'])
            a=photos[0]
            ident=hashlib.sha256((t['slug']+'\0'+key).encode('utf-8')).hexdigest()[:16]
            route=INDEX+'/'+t['slug']+'-'+ident
            rec={'id':'LF-PAT-'+ident,'route':route,'category':t['slug'],'title':a['title'],'description':a['description'],'status':'caption-documentation','version':'1.0','object_identity':'unconfirmed','materials':None,'techniques':None,'date_of_creation':None,'client':None,'photos':[]}
            for p in photos:
                m=p['_seo']
                rec['photos'].append({'file':p['file'],'path':m['path'],'width':m['width'],'height':m['height'],'source_sha256':m['source_sha256'],'credit':p['credit'],'rights':p['rights'],'gallery_anchor':m['anchor']})
                p['_heritage_route']=route
            records.append(rec)
    expected={a['file'] for t in portfolio_packs.gallery_categories(craft) for a in t.get('portfolio',[])}
    actual=[a['file'] for r in records for a in r['photos']]
    assert set(actual)==expected and len(actual)==len(expected), "Portfolio record coverage"
    assert len({r['id'] for r in records})==len(records)
    assert len({r['route'] for r in records})==len(records)
    result={'schema_version':'1.0','scope':{'fr':'Notices issues des légendes existantes, regroupées par libellé identique. Un regroupement ne prouve pas une identité d’objet.','en':'Notices derived from existing captions, grouped by identical wording. A group does not establish object identity.'},'records':records}
    (out/'craft-portfolio.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'PASS: {len(records)} caption-based heritage notices, {sum(len(r["photos"]) for r in records)} source photographs.')
    return result

def routes(data):
    return [INDEX]+[r['route'] for r in data['records']]

def title(l,r):
    return r['title'][l]+(' — fiche photographique' if l=='fr' else ' — photographic record')

def render_index(l,data,craft,d,local):
    fr=l=='fr'; body=f'<p class="scope-note">{h(data["scope"][l])}</p>'
    categories={t['slug']:t for t in portfolio_packs.gallery_categories(craft)}
    for slug in CATEGORIES:
        rows=[r for r in data['records'] if r['category']==slug]
        if not rows: continue
        # Promote richer captions in the listing; every group remains available at a stable route.
        rows.sort(key=lambda r:(-len(r['description']['fr']),r['id']))
        cards=[]
        for r in rows:
            a=r['photos'][0]; target=h(local(d,l+'/'+r['route']))
            cards.append(f'<article class="card"><a href="{target}"><img src="{h(local(d,a["path"]))}" alt="{h(r["title"][l])}" width="{a["width"]}" height="{a["height"]}" loading="lazy" decoding="async"><h3>{h(r["title"][l])}</h3></a><p>{h(r["description"][l])}</p><p class="muted">{len(r["photos"])} {"photographie(s)" if fr else "photograph(s)"}</p></article>')
        body+=f'<section class="section"><h2><a href="{h(local(d,l+"/craft/gallery/"+slug))}">{h(categories[slug]["title"][l])}</a></h2><div class="grid heritage-notices">{"".join(cards)}</div></section>'
    return body

def render(l,r,d,local):
    fr=l=='fr'; slug=r['category']; gallery=l+'/craft/gallery/'+slug
    body=f'<section class="section"><p class="kicker">{h(r["id"])} · v{h(r["version"])}</p><p class="scope-note">{"Notice photographique : les légendes sont reproduites sans extrapolation. Plusieurs images portant le même libellé ne sont pas nécessairement des vues d’une même pièce." if fr else "Photographic record: existing captions are reproduced without extrapolation. Images with identical captions are not necessarily views of the same object."}</p><h2>{"Description documentée" if fr else "Documented description"}</h2><p>{h(r["description"][l])}</p><div class="museum-grid">'
    for i,a in enumerate(r['photos']):
        photo=f'<img src="{h(local(d,a["path"]))}" alt="{h(r["title"][l])}" width="{a["width"]}" height="{a["height"]}" loading="{"eager" if i==0 else "lazy"}" decoding="async">'
        art=museum_ui.enabled(slug)
        if art: photo=museum_ui.mount(l,photo,local(d,a["path"]))
        body+=f'<figure class="museum-card{(" museum-exhibit" if art else "")}">{photo}<figcaption><p>{h(a["credit"])} · {h(a["rights"][l])}</p><a href="{h(local(d,gallery))}#{h(a["gallery_anchor"])}">{"Photographie dans la galerie" if fr else "Photograph in gallery"} ↗</a><details><summary>{"Provenance numérique" if fr else "Digital provenance"}</summary><p>{h(a["file"])}</p><p>SHA-256: <code>{h(a["source_sha256"])}</code></p></details></figcaption></figure>'
    body+='</div>'
    body+=f'<h2>{"Informations à compléter" if fr else "Information to complete"}</h2><p>{"Les matériaux et procédés ne sont attestés que lorsqu’ils sont explicitement nommés dans la description. Les champs structurés restent non renseignés en l’absence de validation distincte. Date de fabrication, dimensions, cahier des charges et identité du commanditaire ne sont pas déduits des images." if fr else "Materials and processes are attested only when explicitly named in the description. Structured fields remain empty pending separate validation. Creation date, dimensions, brief and client identity are not inferred from images."}</p>'
    body+=f'<h2>{"Contexte et ressources" if fr else "Context and resources"}</h2><p><a href="{h(local(d,gallery))}">{"Galerie de la discipline" if fr else "Discipline gallery"} ↗</a></p>'
    if slug!='painting':
        body+=f'<p><a href="{h(local(d,l+"/craft/"+slug))}">{"Dossier métier : histoire, matériaux et techniques" if fr else "Craft dossier: history, materials and techniques"} ↗</a></p>'
    body+=f'<p><a href="{h(local(d,l+"/craft/profile"))}">{"Parcours de l’atelier" if fr else "Workshop background"} ↗</a></p><p><a href="{h(local(d,l+"/craft/contact"))}">{"Contact pour renseignements" if fr else "Contact for information"} ↗</a></p><p><a class="button ghost" href="{h(local(d,l+"/"+INDEX))}">{"Toutes les fiches" if fr else "All records"} ↗</a></p></section>'
    return body

def schema(l,r,base,person):
    here=base+l+'/'+r['route']+'/'
    images=[craft_seo.image_node(base,l,r['title'][l],r['description'][l],a,person) for a in r['photos']]
    return [person,{'@type':'CollectionPage','@id':here+'#record','url':here,'name':title(l,r),'description':r['description'][l],'identifier':r['id'],'inLanguage':l,'primaryImageOfPage':{'@id':images[0]['@id']},'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'item':im} for i,im in enumerate(images,1)]}}]

def audit(out,data,urls,base):
    for r in data['records']:
        for a in r['photos']:
            assert hashlib.sha256((out/'assets/portfolio'/a['file']).read_bytes()).hexdigest()==a['source_sha256']
            assert (out/a['path']).is_file()
        for l in ('fr','en'):
            assert base+l+'/'+r['route']+'/' in urls
            assert (out/l/r['route']/'index.html').is_file()
    print('PASS: heritage record pages and original image digests.')
