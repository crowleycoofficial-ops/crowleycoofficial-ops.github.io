"""Portfolio publishing and documentary craft SEO. Original assets remain byte-identical."""
import museum_ui
import hashlib,io,re,unicodedata
from html import escape as h
from commercia import contact_actions, availability, enquiry_routes
from PIL import Image,ImageOps
import portfolio_packs
from taxonomia import PRACTICE, scope_note

PILLARS={
 'metalwork':('Forge et taillanderie : patrimoine et réalisations','Forging and toolmaking: heritage and portfolio','Travail du métal, outils forgés, patrimoine de la coutellerie et réalisations documentées.','Metalwork, forged tools, knifemaking heritage and documented works.'),
 'whipmaking':('Lux Ferox : artisan whipmaker, métier et patrimoine du fouet','Lux Ferox: whipmaker, craft and whip heritage','François Mathieu, artisan whipmaker : réalisations, patrimoine du cuir, transmission du métier et ouvrage spécialisé sur le fouet.','François Mathieu, whipmaker: portfolio, leather heritage, craft education and specialized book on the whip.'),
 'jewellery':('Joaillerie et orfèvrerie : métiers et savoir-faire','Jewellery and goldsmithing: craft and expertise','Arts du bijou, métaux précieux, finitions et patrimoine des ateliers.','Jewellery arts, precious metals, finishing and workshop heritage.'),
 'leatherwork':('Sellerie et maroquinerie : arts du cuir','Saddlery and leather goods: leather craft','Sellerie, maroquinerie, articles en cuir, assemblage, finitions et réalisations de l’atelier.','Saddlery, leather goods, assembly, finishing and workshop portfolio.'),
 'engraving':('Gravure décorative et scrimshaw','Decorative engraving and scrimshaw','Gravure, ciselage, arts décoratifs et provenance des matières.','Engraving, chasing, decorative arts and material provenance.'),
 'sculpture':('Sculpture : modelage et taille directe','Sculpture: modelling and direct carving','Sculpture, volumes, matières, modelage, taille directe et réalisations documentées.','Sculpture, volumes, materials, modelling, carving and documented works.'),
 'automata-robotics':('Automates, mécanique d’art et robotique','Automata, mechanical arts and robotics','Dossier documentaire sur les automates, la mécanique d’art et la robotique.','Documentary dossier on automata, mechanical arts and robotics.'),
 'glass-ceramics':('Verrerie et céramique : matériaux et patrimoine','Glassmaking and ceramics: materials and heritage','Dossier documentaire sur le verre, les céramiques et leurs propriétés.','Documentary dossier on glass, ceramics and their properties.'),
 'precision-machining':('Mécanique de précision et machines-outils','Precision engineering and machine tools','Dossier documentaire sur l’usinage civil, la métrologie et les machines-outils.','Documentary dossier on civilian machining, metrology and machine tools.'),
 'electrical-electronics':('Électrotechnique, électronique et informatique matérielle','Electrical engineering, electronics and computer hardware','Dossier documentaire sur les composants, circuits et systèmes informatiques.','Documentary dossier on components, circuits and computing systems.')
}
PROJECTS={'jewellery','leatherwork','engraving','sculpture','painting'}

def metadata(l,t):
    v=PILLARS[t['slug']]
    return (v[0],v[2]) if l=='fr' else (v[1],v[3])

def slugify(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')[:72].rstrip('-') or 'photo'

def prepare(root,out,data):
    seen=set()
    for t in portfolio_packs.gallery_categories(data):
        for a in t.get('portfolio',[]):
            name=a['file']
            assert re.fullmatch(r'[a-z0-9-]+\.(?:webp|jpg|png)',name),name
            if '_pack' in a:
                raw=portfolio_packs.image_bytes(root,a)
            else:
                original=a.get('source_file',name)
                assert re.fullmatch(r'[A-Za-z0-9_ .-]+\.(?:webp|jpg|png)',original) and '..' not in original
                raw=(root/'assets/portfolio'/original).read_bytes()
            # Preserve established JPEG/PNG URLs for existing links.
            original_path=out/'assets/portfolio'/name
            original_path.parent.mkdir(parents=True,exist_ok=True)
            original_path.write_bytes(raw)
            digest=hashlib.sha256(raw).hexdigest()
            stem=t['slug']+'-'+slugify(a['title']['fr'])+'-'+hashlib.sha256(name.encode()).hexdigest()[:10]
            dest='assets/portfolio/webp/'+stem+'.webp'
            assert dest not in seen,dest
            seen.add(dest)
            path=out/dest; path.parent.mkdir(parents=True,exist_ok=True)
            with Image.open(io.BytesIO(raw)) as im:
                im=ImageOps.exif_transpose(im)
                im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
                im=im.convert('RGBA' if 'A' in im.getbands() or 'transparency' in im.info else 'RGB')
                # Do not copy EXIF (including GPS). Preserve the source in its existing URL.
                im.save(path,format='WEBP',quality=84,method=4)
                w,height=im.size
            a['_seo']={'path':dest,'width':w,'height':height,'source_sha256':digest,'bytes':path.stat().st_size,'source_bytes':len(raw),'anchor':'photo-'+stem}
    assert len(seen)==sum(len(t.get('portfolio',[])) for t in portfolio_packs.gallery_categories(data))
    print(f'PASS: {len(seen)} portfolio WebP derivatives; source bytes preserved.')

def image_markup(l,a,d,local,eager=False):
    m=a['_seo']
    return f'<img src="{h(local(d,m["path"]))}" alt="{h(a["title"][l])}" width="{m["width"]}" height="{m["height"]}" loading="{"eager" if eager else "lazy"}" decoding="async">'

def image_node(base,l,title,caption,a,person):
    # Credit is the evidence; do not infer photographer or a reuse licence.
    path=a["path"]
    node={"@type":"ImageObject","@id":base+path+"#image","contentUrl":base+path,
          "name":title,"caption":caption,"creditText":a["credit"],
          "copyrightNotice":a["rights"][l],"width":a["width"],"height":a["height"],
          "encodingFormat":"image/webp","acquireLicensePage":base+l+"/craft/contact/#rights"}
    if a["credit"].strip().casefold()==person["name"].casefold():
        node["creator"]={"@id":person["@id"]}
    return node

def gallery_schema(l,t,base,person):
    route=base+l+'/craft/gallery/'+t['slug']+'/'
    images=[image_node(base,l,a['title'][l],a['description'][l],
                      {**a['_seo'],"credit":a["credit"],"rights":a["rights"]},person) for a in t['portfolio']]
    return [person,{'@type':'CollectionPage','@id':route+'#gallery','url':route,'name':t['title'][l],'inLanguage':l,'primaryImageOfPage':{'@id':images[0]['@id']},'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'item':im} for i,im in enumerate(images,1)]}}]

def portfolio(l,t,d,local):
    fr=l=='fr'; items=t.get('portfolio',[])
    if not items:return ''
    figures=[]
    for i,a in enumerate(items):
        m=a['_seo']; title=h(a['title'][l])
        detail=f'<p><a href="{h(local(d,l+"/"+a["_heritage_route"]))}">{"Fiche documentaire" if fr else "Documentary record"} ↗</a></p>' if a.get('_heritage_route') else ''
        photo=image_markup(l,a,d,local,i==0)
        art=museum_ui.enabled(t["slug"])
        if art: photo=museum_ui.mount(l,photo,local(d,m["path"]))
        figures.append(f'<figure class="museum-card{(" museum-exhibit" if art else "")}" id="{h(m["anchor"])}" data-portfolio-record>{photo}<figcaption><strong>{title}</strong><p>{h(a["description"][l])}</p><p class="muted">{h(a["credit"])} · {h(a["rights"][l])}</p>{detail}</figcaption></figure>')
    title='Réalisations documentées' if fr else 'Documented works'
    label='Filtrer les légendes' if fr else 'Filter captions'
    return f'<section class="section" data-portfolio><h2>{title}</h2><p>{"Les légendes décrivent les éléments documentés ; les matériaux et procédés non confirmés ne sont pas attribués." if fr else "Captions describe documented features; unconfirmed materials and processes are not attributed."}</p><label for="portfolio-query">{label}</label><input id="portfolio-query" type="search" data-portfolio-query><p role="status" data-portfolio-count>{len(items)}</p><div class="museum-grid">{"".join(figures)}</div></section>'

def trade_intro(l,t,d,local):
    fr=l=='fr'; slug=t['slug']; items=t.get('portfolio',[])
    status=('Savoir-faire et documentation' if fr else 'Craft practice and documentation') if slug in PRACTICE else ('Corpus technique documentaire' if fr else 'Technical reference corpus')
    body=f'<section class="section"><span class="kicker">{status}</span>'+scope_note(l,slug,d,local)
    if items:
        body+=f'<p><strong>{len(items)} {"photographies originales documentées" if fr else "documented original photographs"}</strong></p><a class="button" href="{h(local(d,l+"/craft/gallery/"+slug))}">{"Voir les réalisations" if fr else "View portfolio"} ↗</a> '
    if slug in PROJECTS:
        body+=f'<a class="button ghost" href="{h(local(d,l+"/craft/contact"))}">{"Échanger sur un projet" if fr else "Discuss a project"} ↗</a>'
    else:
        body+=f'<a class="button ghost" href="{h(local(d,l+"/craft/profile"))}">{"Parcours et démarche documentaire" if fr else "Background and documentary approach"} ↗</a>'
    return body+'</section>'

def profile(l,data,d,local):
    fr=l=='fr'
    p=('François Mathieu présente sous l’identité Lux Ferox un parcours multidisciplinaire associant métiers d’art, recherche historique et documentation technique. Les réalisations originales sont distinguées des collections muséales et des dossiers de recherche ; les métiers étudiés ne sont pas automatiquement des prestations proposées.' if fr else 'Under the Lux Ferox name, François Mathieu presents a multidisciplinary practice connecting crafts, historical research and technical documentation. Original works are distinguished from museum collections and research dossiers; studied trades are not automatically services offered.')
    cards=''.join(f'<li><a href="{h(local(d,l+"/craft/"+t["slug"]))}">{h(t["title"][l])}</a></li>' for t in data['trades'] if t['slug'] in PRACTICE)
    return f'<section class="section"><p>{h(p)}</p><h2>{"Domaines du parcours" if fr else "Areas of practice"}</h2><ul>{cards}</ul><p>{"Les informations sur les collaborations et les pièces sous confidentialité ne sont pas publiées sans autorisation." if fr else "Confidential collaborations and pieces are not published without authorization."}</p><a class="button" href="{h(local(d,l+"/craft/gallery"))}">{"Galerie des réalisations" if fr else "Portfolio"} ↗</a> <a class="button ghost" href="{h(local(d,l+"/craft/contact"))}">Contact ↗</a></section>'

def contact(l,author,d,local):
    fr=l=='fr'
    p=('Ce portail documente les réalisations et le parcours de François Mathieu dans les métiers d’art, ainsi que la recherche et la transmission du patrimoine. La production commerciale de pièces pour clients est actuellement inactive. Vous pouvez prendre contact au sujet d’une réalisation, d’une référence, d’un échange documentaire ou d’une éventuelle intervention culturelle, sans engagement ni promesse de disponibilité.' if fr else 'This portal documents François Mathieu’s works and professional craft background, research and heritage education. Commercial production of pieces for clients is currently inactive. Enquiries about past works, references, documentary exchange or potential cultural events are welcome, without commitment or a promise of availability.')
    area = ('Le contact se fait par Instagram ou courriel. Aucune boutique physique ni permanence d’accueil n’est annoncée.' if fr else 'Contact is via Instagram or email. No physical shop or public reception hours are advertised.')
    services = [
        ('leatherwork','Sellerie et couture du cuir','Saddlery and leather sewing'),
        ('jewellery','Joaillerie et orfèvrerie','Jewellery and goldsmithing'),
        ('engraving','Gravure décorative','Decorative engraving'),
        ('sculpture','Sculpture et modelage','Sculpture and modelling'),
    ]
    links = ''.join(f'<li><a href="{h(local(d,l+"/craft/"+slug))}">{h(label_fr if fr else label_en)}</a></li>' for slug,label_fr,label_en in services)
    service_section = f'<h2>{"Domaines documentés" if fr else "Documented craft fields"}</h2><ul>{links}</ul><h2>{"Modalités de contact" if fr else "Contact arrangements"}</h2><p>{h(area)}</p>'
    # Public email explicitly supplied by the owner; external profiles are secondary.
    profile_url=next(x['url'] for x in author['links'] if x['id']=='facebook')
    return f'<section class="section">{availability(l)}{contact_actions(l,d,local)}<p>{h(p)}</p><p><a href="{h(profile_url)}">Facebook · Lux Ferox ↗</a></p><p class="muted">{"Pas d’accueil du public au domicile." if fr else "No public access at the home address."}</p></section>'+enquiry_routes(l,d,local)+f'<section class="section">{service_section}</section>'
