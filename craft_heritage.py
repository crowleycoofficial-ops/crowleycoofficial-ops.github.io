"""Documentary portfolio notices derived from existing bilingual captions, not object authentication."""
import museum_ui
import hashlib
import json
from html import escape as h
import portfolio_packs
import craft_seo

CATEGORIES=('leatherwork','sculpture','painting','metalwork','whipmaking','jewellery','engraving')
INDEX='craft/works'

# Reading notes drawn from the existing photographic captions. Canonical
# descriptions, record identities and determinations stay in the registry.
WORK_NOTES={
    'cutlery-2026-12-001.jpg':(
        'Sur cette hache, les entrelacs donnent son rythme au manche sombre. La vue d’ensemble permet de suivre le décor le long de la pièce.',
        'Interlacing patterns give the dark handle of this axe its rhythm. The full view lets the eye follow the ornament along the piece.'),
    'cutlery-2026-12-007.jpg':(
        'Le gros plan rapproche le décor animalier clair du couteau et l’ornement de l’étui rouge. Les deux surfaces se répondent par leurs couleurs.',
        'The close-up pairs the light animal motif on the knife with the ornament of its red sheath. The colours set the two surfaces in conversation.'),
    'cutlery-2026-12-045.jpg':(
        'Le cadrage réunit trois matières dans un même détail. Il laisse voir la transition du bois apparent au métal et au cuir.',
        'The close-up brings three materials together in a single view. It shows the transitions between exposed wood, metal and leather.'),
    'nagaika.png':(
        'Cette nagaïka est une pièce d’atelier destinée à l’entraînement. Elle prend place dans le fonds consacré aux formes et aux usages du fouet.',
        'This nagaika was made in the workshop for training. It belongs to the collection exploring the forms and uses of whips.'),
    'bullwhip.jpg':(
        'Le noir et le rouge viennent de la paracorde utilisée pour cette pièce. Les deux couleurs permettent de suivre le dessin du tressage.',
        'The colours come from the black and red paracord used in this piece. The contrasting strands make the braid pattern easier to follow.'),
    'whips-archive-2026-12-004.jpg':(
        'Le gros plan porte sur la poignée. Les ornements tressés se lisent à l’échelle de leur texture, dans les croisements de brins.',
        'The close-up concentrates on the handle. The braided ornament can be read in the texture and crossings of individual strands.'),
    'whips-archive-2026-12-010.jpg':(
        'Le fouet est présenté avec son étui figuratif. Le rouge et le noir de l’ensemble relient le tressage au motif du loup.',
        'The whip is shown with its decorated case. Black and red tie the braid to the wolf motif.'),
    'leatherwork-2026-12-001.jpg':(
        'Les deux panneaux sont encore séparés, avant l’assemblage. Disposés côte à côte, ils montrent la symétrie des motifs et la place des éléments circulaires.',
        'The two panels are still separate before assembly. Side by side, they show the symmetry of the patterns and the positions of the circular elements.'),
    'leatherwork-2026-12-002.jpg':(
        'Les deux panneaux partagent un même dessin. Le repoussage introduit des reliefs autour des réserves circulaires, préservées à l’intérieur du motif.',
        'The two panels share a design. The relief work raises the ornament around circular spaces left within the pattern.'),
    'leatherwork-2026-12-007.jpg':(
        'Le décor du casque suit les panneaux bruns. Les bordures contrastées marquent leur découpe et donnent au motif sa structure.',
        'The helmet’s ornament follows the brown panels. Contrasting borders pick out their shapes and give structure to the decoration.'),
    'leatherwork-2026-12-039.jpg':(
        'Chaque brassard présente une surface courbe et un décor d’entrelacs. Le laçage prolonge le dessin sur les bords.',
        'Each bracer has a curved surface and an interlaced pattern. The lacing carries the design along the edges.'),
    'sculpture-bois-flotte-01.jpg':(
        'Le relief d’Odin et des deux oiseaux suit les irrégularités du bois flotté. Le contour du support participe à la composition.',
        'The relief of Odin and the two birds follows the irregular shape of the driftwood. The outline of the wood is part of the composition.'),
}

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
    fr=l=='fr'; body=""
    categories={t['slug']:t for t in portfolio_packs.gallery_categories(craft)}
    for slug in CATEGORIES:
        rows=[r for r in data['records'] if r['category']==slug]
        if not rows: continue
        # Promote richer captions in the listing; every group remains available at a stable route.
        rows.sort(key=lambda r:(-len(r['description']['fr']),r['id']))
        cards=[]
        for r in rows:
            a=r['photos'][0]; target=h(local(d,l+'/'+r['route']))
            cards.append(f'<article class="card" data-portfolio-record><a href="{target}"><img src="{h(local(d,a["path"]))}" alt="{h(r["title"][l])}" width="{a["width"]}" height="{a["height"]}" loading="lazy" decoding="async"><h3>{h(r["title"][l])}</h3></a><p>{h(r["description"][l])}</p><p class="muted">{len(r["photos"])} {"photographie(s)" if fr else "photograph(s)"}</p></article>')
        controls=craft_seo.collection_controls(l,slug+'-records',len(rows))
        pager=craft_seo.collection_pager(l) if controls else ''
        body+=f'<section class="section" data-portfolio="records"><h2><a href="{h(local(d,l+"/craft/gallery/"+slug))}">{h(categories[slug]["title"][l])}</a></h2>{controls}<div class="grid heritage-notices">{"".join(cards)}</div>{pager}</section>'
    return body

def render(l,r,d,local):
    fr=l=='fr'; slug=r['category']; gallery=l+'/craft/gallery/'+slug
    description=h(r["description"][l])
    notes=next((WORK_NOTES[a["file"]] for a in r["photos"] if a["file"] in WORK_NOTES),None)
    elaboration=f'<p>{h(notes[0 if fr else 1])}</p>' if notes else ''
    body=f'<section class="section"><h2>{"La pièce en images" if fr else "The piece in photographs"}</h2><p>{description}</p>{elaboration}<div class="museum-grid">'
    for i,a in enumerate(r['photos']):
        photo=f'<img src="{h(local(d,a["path"]))}" alt="{h(r["title"][l])}" width="{a["width"]}" height="{a["height"]}" loading="{"eager" if i==0 else "lazy"}" decoding="async">'
        art=museum_ui.enabled(slug)
        if art:
            photo=museum_ui.mount(l,photo,local(d,a["path"]))
        classes="museum-card museum-exhibit" if art else "museum-card"
        photo_link=f'<a href="{h(local(d,gallery))}#{h(a["gallery_anchor"])}">{"Photographie dans la galerie" if fr else "Photograph in gallery"}</a>'
        body+=f'<figure class="{classes}">{photo}<figcaption>{craft_seo.credit_markup(l,a)}{photo_link}</figcaption></figure>'
    body+='</div>'
    digest_rows=''.join(f'<li>{h(a["file"])} · SHA-256 <code>{h(a["source_sha256"])}</code></li>' for a in r['photos'])
    basis=('La notice repose sur les légendes des photographies. Un même libellé peut désigner des pièces différentes. La date de fabrication, les dimensions, le cahier des charges et le commanditaire restent à documenter.'
           if fr else 'This record draws on the photographic captions. Identical captions may refer to different pieces. Creation date, dimensions, brief and client remain to be documented.')
    rights=h(r['photos'][0]['rights'][l])
    body+=(f'<details class="craft-trace"><summary>{"Traçabilité de l’œuvre" if fr else "Work provenance"}</summary>'
           f'<p>{h(r["id"])} · v{h(r["version"])}</p><p>{h(basis)}</p><p>{rights}</p><ul>{digest_rows}</ul></details>')
    body+=f'<h2>{"Contexte et ressources" if fr else "Context and resources"}</h2><p><a href="{h(local(d,gallery))}">{"Galerie de la discipline" if fr else "Discipline gallery"}</a></p>'
    if slug!='painting':
        body+=f'<p><a href="{h(local(d,l+"/craft/"+slug))}">{"Histoire, matériaux et techniques du métier" if fr else "Craft history, materials and techniques"}</a></p>'
    body+=f'<p><a href="{h(local(d,l+"/craft/profile"))}">{"Parcours de l’atelier" if fr else "Workshop background"}</a></p><p><a href="{h(local(d,l+"/craft/contact"))}">{"Contact pour renseignements" if fr else "Contact for information"}</a></p><p><a class="button ghost" href="{h(local(d,l+"/"+INDEX))}">{"Toutes les fiches" if fr else "All records"}</a></p></section>'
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
