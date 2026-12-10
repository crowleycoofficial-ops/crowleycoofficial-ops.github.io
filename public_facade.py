"""Public orientation layer; reuses existing corpora, images and routes."""
from html import escape as h
from html.parser import HTMLParser
import conversio
import json

def tr(l,fr,en):return fr if l=='fr' else en

def description(l):
    return tr(l,"Lux Ferox réunit les créations artisanales, livres, recherches indépendantes et projets technologiques de François Mathieu.","Lux Ferox brings together François Mathieu’s craft works, books, independent research and technology projects.")

PATHS=(
    ('craft','Explorer l’atelier','Explore the workshop','Forge, fouets, sellerie, joaillerie, gravure et sculpture : réalisations, gestes et histoire.','Forging, whipmaking, saddlery, jewellery, engraving and sculpture: works, techniques and history.'),
    ('books','Découvrir les livres','Discover the books','Essais sur les technologies, le renseignement, les UAP et l’histoire du fouet, en français et en anglais.','Essays on technology, intelligence, UAP and whip history, in French and English.'),
    ('research','Consulter les recherches','Browse the research','Publications, notes, sources et méthode pour vérifier le statut de chaque travail.','Publications, notes, sources and methods for checking the status of each work.'),
    ('technology','Découvrir les technologies','Explore technology','SkyWatch, MINERS, intelligence artificielle et outils documentaires, avec leurs résultats et leurs limites.','SkyWatch, MINERS, artificial intelligence and documentary tools, with their results and limits.'),
)

def gateway(base,url,motto,style_version,graph):
    columns=[]
    for l in ('fr','en'):
        heading=tr(l,'Français','English')
        links=''.join(f'<a href="{h(url(l,r))}">{h(a if l=="fr" else b)}</a>' for r,a,b,_,_ in PATHS)
        columns.append(f'<section lang="{l}"><h2>{heading}</h2><p>{h(description(l))}</p><a class="button" href="{l}/">{tr(l,"Entrer sur le site","Enter the site")} ↗</a><div class="gateway-paths">{links}</div></section>')
    desc=description('fr')
    ld=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lux Ferox — François Mathieu | Artisanat, livres, recherche</title><meta name="description" content="{h(desc)}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"><meta name="theme-color" content="#0F0E0C"><meta property="og:title" content="Lux Ferox — François Mathieu"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{h(base)}"><meta property="og:type" content="website"><meta property="og:site_name" content="Lux Ferox"><meta name="twitter:card" content="summary"><link rel="canonical" href="{h(base)}"><link rel="alternate" hreflang="fr" href="{h(url("fr"))}"><link rel="alternate" hreflang="en" href="{h(url("en"))}"><link rel="alternate" hreflang="x-default" href="{h(base)}"><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="style.css?v={h(style_version)}"><script type="application/ld+json">{ld}</script></head><body><main class="gateway public-gateway"><span class="kicker">FRANÇOIS MATHIEU · PORTAIL INDÉPENDANT</span><h1>LUX FEROX<span class="dot">.</span></h1><p lang="la" class="public-motto">{h(motto["la"])}</p><div class="gateway-choices">{"".join(columns)}</div></main></body></html>'''

def anchor(l,d,local,route,fr,en,cls=''):
    return f'<a{(" class="+chr(34)+cls+chr(34)) if cls else ""} href="{h(local(d,l+"/"+route))}">{h(tr(l,fr,en))}</a>'

# STEP 1: the French home is an independent composition, not a new OCULUS.
HOME_FR_PATHS=(
    ('craft','Ateliers','Forge, sellerie, tressage, joaillerie, sculpture…'),
    ('books','Livres','Ouvrages, éditions et versions bilingues'),
    ('research','Recherche','Phénomènes aérospatiaux non identifiés (UAP), agences, cognition et technologies émergentes'),
    ('technology','Technologies','Cryptographie, intelligence artificielle et veille documentaire (MINERS)'),
    ('archives','Archives','Documents, corpus, rapports et sources'),
    ('about','À propos','Parcours, méthodes et contacts'),
)
HOME_FR_BOOKS=('daemon','agency-wars','blood-to-spectacle','rocket-beast-complex')

HOME_EN_PATHS=(
    ('craft','Workshops','Forging, saddlery, braiding, jewellery, sculpture…'),
    ('books','Books','Books, editions and bilingual versions'),
    ('research','Research','Unidentified anomalous phenomena (UAP), agencies, cognition and emerging technologies'),
    ('technology','Technology','Cryptography, artificial intelligence and documentary monitoring (MINERS)'),
    ('archives','Archives','Documents, corpora, reports and sources'),
    ('about','About','Background, methods and contact'),
)
def insignia(l,link,author):
    """Shared homepage identity. Original author-supplied emblem."""
    texts=[["Lux Ferox, accueil","Lux Ferox, home"],["Emblème Lux Ferox : dragon ailé, métal argenté et lumière bleue","Lux Ferox emblem: winged dragon, silver metal and blue light"],["Anecdote de Lugdunum · Une aquila égarée","Lugdunum anecdote · A lost aquila"],["Selon une hypothèse historique, des vétérans de la ","According to one historical hypothesis, veterans of the "],[" auraient participé à la fondation de Lugdunum en 43 av. J.-C. "," may have taken part in the founding of Lugdunum in 43 BC. "],["Quelques décennies plus tard, une Ve légion, généralement identifiée aux Alaudae, perdit son ","A few decades later, a Fifth Legion, commonly identified as the Alaudae, lost its "],[" (emblème des légions romaines en forme d’aigle) en Gaule belgique face aux Sicambres, vers 17–16 av. J.-C."," (the eagle-shaped standard of a Roman legion) in Belgic Gaul against the Sugambri, around 17–16 BC."],["Quant à notre emblème, nous comptons bien le garder.","As for our own emblem, we intend to keep it."],["Sources : ","Sources: "]]
    def t(i):return h(tr(l,*texts[i]))
    return (
        '<div class="home-fr-identity">'
        f'<a class="brand home-fr-brand" href="{h(link(l))}" aria-label="{t(0)}">'
        f'<img class="home-fr-emblem" src="{h(link("assets/home-fr/lux-ferox-insignia.webp"))}" width="1254" height="1254" decoding="async" alt="{t(1)}">'
        '<span class="home-fr-wordmark"><strong>LUX FEROX</strong>'
        '<span>INDEPENDENT RESEARCH</span>'
        f'<small>{h(author["name"])}</small></span></a>'
        f'<details class="home-fr-anecdote"><summary>{t(2)}</summary>'
        f'<p>{t(3)}<i lang="la">Legio V Alaudae</i>{t(4)}'
        f'{t(5)}<i lang="la">aquila</i>{t(6)}</p>'
        f'<p>{t(7)}</p>'
        f'<p class="home-fr-anecdote-sources">{t(8)}'
        '<a href="https://www.persee.fr/doc/crai_0065-0536_1964_num_108_2_11743">Rambaud (1964)</a> · '
        '<a href="https://www.persee.fr/doc/galia_0016-4119_1986_num_44_1_2859">Goudineau (1986)</a> · '
        '<a href="https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Velleius_Paterculus/2D%2A.html">Velleius Paterculus, II, 97</a> · '
        '<a href="https://www.livius.org/articles/legion/legio-v-alaudae/">Livius, Legio V Alaudae</a>.</p>'
        '</details></div>'
    )

HOME_FR_CARD_ART={
    'craft':('card-ateliers.webp','74a96802df3524c7a1d162b9fd6bf5d2ea076b2094da54d961416e2c3caec6aa'),
    'books':('card-livres.webp','7e9a1264882bf6e2071f762a81c3a23c25debf2c8cdbd5bf08d1129c3005da48'),
    'research':('card-recherche.webp','6adf3c7988d3f3f542ace865ae183b6fa979ba767a5e6df554a6a002bec9b20c'),
    'technology':('card-technologies.webp','8e7503d5eedcb7fdade6f92617ed5eaa082dd51d7b63c0186dd79fb4a4a368af'),
    'archives':('card-archives.webp','a5da91b7a5218eb82627805bcf53631bd6533d8baa046c57c40e039e8eb1670d'),
    'about':('card-a-propos.webp','9820ffed7286929ee9e800c0d3f9aa807c4cde4aeac38802c91d42f95b279589'),
}

def home(l,d,local,author,motto,craft,books,oculus,illustration):
    texts=[["ARTISANAT · LIVRES · RECHERCHE","CRAFT · BOOKS · RESEARCH"],["Artisanat · Recherche · Transmission","Craft · Research · Knowledge sharing"],["Découvrez mes réalisations artisanales, mes livres et mes recherches indépendantes.","Explore my craft works, books and independent research."],["Artisan, auteur et chercheur indépendant","Craft practitioner, author and independent researcher"],["Besoin d’aide ? OCULUS ↗","Need help? OCULUS ↗"],["Glossaire des projets","Project glossary"],["Un guide pour explorer le portail","A guide to exploring the portal"],["OCULUS vous aide à trouver les documents du site. Le dialogue, l’œil 3D et la voix sont facultatifs.","OCULUS helps you find documents on the website. Dialogue, the 3D eye and voice are optional."],["Que souhaitez-vous découvrir ?","What would you like to discover?"],["Vignettes : illustrations artistiques fournies par l’auteur, non documentaires.","Thumbnails: artistic illustrations supplied by the author, not documentary images."],["En ce moment","Current projects"],["Dernières publications","Latest publications"],["Bibliothèque, observatoire et ressources techniques","Library, observatory and technical resources"],["Pour les lecteurs spécialisés et les agents artificiels, l’infrastructure documentaire complète reste accessible.","The full documentary infrastructure remains accessible to specialist readers and artificial agents."],["Laboratoires et outils de démonstration","Labs and demonstration tools"]]
    def t(i):return h(tr(l,*texts[i]))
    def link(route,label,cls=''):
        return anchor(l,d,local,route,label,label,cls)
    def image(path,width,height,alt='',cls=''):
        return f'<img class="{h(cls)}" src="{h(local(d,path))}" alt="{h(alt)}" width="{width}" height="{height}" loading="lazy" decoding="async">'
    cards=[]
    for route,label,desc in (HOME_FR_PATHS if l=='fr' else HOME_EN_PATHS):
        name,_=HOME_FR_CARD_ART[route]
        art=image('assets/home-fr/'+name,960,640,'','home-fr-card-illustration')
        cards.append(f'<article class="card public-path" data-public-path="{route}"><div class="public-path-art">{art}</div><div class="public-path-copy"><h2>{link(route,label)}</h2><p>{h(desc)}</p></div></article>')
    quick=''.join('<li>'+link(r,a if l=='fr' else b)+'</li>' for r,a,b,_,_ in PATHS)
    quick+='<li>'+link('craft/whipmaking/atelier',tr(l,'Fabrication de fouets à Lyon','Whipmaking in Lyon'))+'</li>'
    quick_nav='<nav class="limen-quick" aria-label="'+h(tr(l,'Accès directs','Direct routes'))+'"><ul>'+quick+'</ul></nav>'
    # Original SCENOGRAPHIA WebP files supplied by the author. Publish only
    # these local files here, including INSIGNIA; no change to the shared asset pipeline.
    from pathlib import Path
    source_dir=Path(__file__).resolve().parent/'assets'/'home-fr'
    target_dir=d.parent/'assets'/'home-fr'
    target_dir.mkdir(parents=True,exist_ok=True)
    for name in ('hero-forge.webp','hero-cabinet.webp','hero-texture.webp','lux-ferox-insignia.webp'):
        raw=(source_dir/name).read_bytes()
        if not (12<=len(raw)<=400_000 and raw[:4]==b'RIFF' and raw[8:12]==b'WEBP'):
            raise ValueError('Invalid home hero WebP: '+name)
        if name=='lux-ferox-insignia.webp':
            import hashlib
            if hashlib.sha256(raw).hexdigest()!='c5413f552be65ec389c1ca50e1a15f508ecbdd1eab601fe0488562ce78e271b0':
                raise ValueError('INSIGNIA original integrity check failed')
        (target_dir/name).write_bytes(raw)
    # ICONOGRAPHIA: publish the six author-supplied, web-optimized illustrations.
    import hashlib
    for name,digest in HOME_FR_CARD_ART.values():
        raw=(source_dir/name).read_bytes()
        if not (12<=len(raw)<=200_000 and raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and hashlib.sha256(raw).hexdigest()==digest):
            raise ValueError('ICONOGRAPHIA integrity check failed: '+name)
        (target_dir/name).write_bytes(raw)
    # Keep the optical viewport and its controls outside the disclosure.
    # Preserve the complete dialogue subtree and every data-oculus hook.
    dialogue_start='<section class="oculus-dialogue" data-oculus-dialogue=""'
    dialogue_end='</section></figure>'
    if oculus.count(dialogue_start)!=1 or not oculus.endswith(dialogue_end):
        raise ValueError('OCULUS dialogue markup contract changed')
    oculus=oculus.replace(dialogue_start,
        '<details class="home-fr-dialogue-fold"><summary>'+h(tr(l,'Dialoguer avec OCULUS','Talk to OCULUS'))+'</summary>'+dialogue_start,1)
    oculus=oculus[:-len(dialogue_end)]+'</section></details></figure>'
    hero=(
        '<div class="public-hero home-fr-stage">'
        f'<section class="public-intro"><span class="kicker">{t(0)}</span>'
        '<h1>Lux Ferox<span class="dot">.</span></h1>'
        f'<p class="home-fr-subtitle">{t(1)}</p>'
        f'<p class="public-lead">{t(2)}</p>'
        f'<p class="public-author">{h(author["name"])}</p>'
        f'<p class="public-role">{t(3)}</p>'
        f'{quick_nav}<div class="actions">{link("about",tr(l,"Mon parcours","About me"),"button ghost")} {link("craft/contact",tr(l,"Me contacter","Contact me"),"button ghost")} '
        f'<a class="button ghost" href="#oculus-guide">{t(4)}</a></div>'
        f'<p class="public-motto" lang="la">{h(motto["la"])}</p>'
        f'<p><a href="{h(local(d,l+"/technology"))}#project-glossary">{t(5)}</a></p></section>'
        f'<section class="section public-oculus" id="oculus-guide"><h2>{t(6)}</h2>'
        f'<p>{t(7)}</p>'
        f'<div class="hero-art">{oculus}</div></section></div>'
    )
    paths=(
        f'<section class="section public-paths" aria-labelledby="public-path-title"><h2 id="public-path-title">{t(8)}</h2>'
        f'<div class="public-path-grid">{"".join(cards)}</div>'
        f'<p class="muted">{t(9)}</p></section>'
    )
    by_slug={b['slug']:b for b in books}
    publications=[]
    for slug in HOME_FR_BOOKS:
        b=by_slug.get(slug)
        if not b:
            continue
        published=b.get('_published_covers',{})
        lang=l if l in published else next((k for k in ('fr','en') if k in published),None)
        art=''
        if lang:
            spec=b['covers'][lang]
            art=image(published[lang],spec['width'],spec['height'],b['title'][lang],'home-fr-book-cover')
        else:
            # Do not simulate a book cover that is absent from the catalogue.
            art='<span class="home-fr-cover-missing" aria-hidden="true">LUX FEROX</span>'
        note='<small class="muted">'+h(tr(l,'Couverture de l’édition anglaise','French-edition cover'))+'</small>' if lang and lang!=l else ''
        subtitle=b.get('subtitle',{}).get(l) or (b['title'].get('en','') if l=='fr' else '')
        date=b.get('release',{}).get('date') or b.get('editions',{}).get(l,{}).get('publication_date')
        meta=f'<time datetime="{h(date)}">{h(date)}</time>' if date else ''
        publications.append(f'<article class="home-fr-book"><a class="home-fr-book-art" href="{h(local(d,l+"/books/"+slug))}" aria-label="{h(b["title"][l])}">{art}</a><div class="home-fr-book-copy"><h3>{link("books/"+slug,b["title"][l])}</h3><p>{h(subtitle)}</p>{note}{meta}{conversio.purchase(l,b,"home")}</div></article>')
    activity=(
        f'<aside class="home-fr-now" aria-labelledby="home-fr-now-title"><h2 id="home-fr-now-title">{t(10)}</h2><ul>'
        f'<li>{link("miners","MINERS v22.0 — MAGNUM OPUS")}</li>'
        f'<li>{link("books/daemon",tr(l,"DÆMON v1.5 — Finalisation","DÆMON v1.5 — Finalization"))}</li>'
        f'<li>{link("archives",tr(l,"ARCHIVA — Acquisition des corpus","ARCHIVA — Corpus acquisition"))}</li>'
        f'<li>{h(tr(l,"Site — Optimisation & contenu (FR/EN)","Website — Optimisation & content (FR/EN)"))}</li></ul></aside>'
    )
    shelf=(
        '<section class="section home-fr-publications" aria-labelledby="home-fr-publications-title"><div class="home-fr-shelf">'
        f'<div class="home-fr-section-heading"><h2 id="home-fr-publications-title">{t(11)}</h2>'
        f'{link("books",tr(l,"Toutes les publications","All publications"))} </div>'
        f'<div class="home-fr-book-grid">{"".join(publications)}</div></div>{activity}</section>'
    )
    more=[('library','Bibliothèque et PDF'),('notes','Notes scientifiques'),('news','Veille et analyses'),('miners','MINERS · collecte documentaire'),('ai','Assistant, explorateur et données'),('archives','Archives')] if l=='fr' else [('library','Library and PDFs'),('notes','Research notes'),('news','News and analysis'),('miners','MINERS · documentary collection'),('ai','Assistant, explorer and data'),('archives','Archives')]
    links=''.join('<li>'+link(r,label)+'</li>' for r,label in more)
    resources=(
        f'<section class="section public-resources"><details><summary>{t(12)}</summary>'
        f'<p>{t(13)}</p>'
        f'<ul>{links}<li><a href="../orchestratio/{l}.html">{t(14)}</a></li></ul></details></section>'
    )
    return hero+paths+shelf+resources

def author_intro(l,d,local):
    return '<p>'+h(tr(l,"De la fabrication et de la transmission des métiers d’art, mon travail s’étend à l’écriture et à la recherche sur les systèmes techniques. Ce portail réunit ces activités, sans prétendre qu’un prototype est une réalisation industrielle validée.","From craft practice and heritage education, my work extends into writing and research on technical systems. This portal brings these activities together without presenting prototypes as validated industrial systems."))+'</p>'

def identity_intro(l,d,local,config):
    i=config["identity"]
    fr=l=="fr"
    items=[
        ("Lux Ferox",i["description"][l],""),
        (i["craft_identity"],i["craft_description"][l],"craft/profile"),
        (" / ".join(i["research_labels"]),i["research_description"][l],"research"),
    ]
    text=tr(l,"Ce portail identifie François Mathieu par ses réalisations, ses ouvrages et ses notices. Un nom identique sur un autre site ne constitue pas une preuve d’affiliation. Les profils externes ci-dessous sont distingués selon leur rôle ; un lien de consultation ne certifie pas une identité commune.","This portal identifies François Mathieu through his works, books and records. An identical name on another website does not establish affiliation. External profiles below are distinguished by role; a reference link does not certify common identity.")
    entries=[]
    for name,description,route in items:
        label=anchor(l,d,local,route,name,name) if route else h(name)
        entries.append('<dt>'+label+'</dt><dd>'+h(description)+'</dd>')
    return '<section class="section" id="identitas"><h2>'+h(tr(l,"Identité et signatures publiques","Identity and public labels"))+'</h2><p>'+h(text)+'</p><dl class="public-glossary">'+''.join(entries)+'</dl></section>'

def research_intro(l,d,local):
    return '<section class="section"><h2>'+h(tr(l,"Comment lire les recherches","How to read the research"))+'</h2><p>'+h(tr(l,"Une publication est un document signé ; une note explique une question précise ; une simulation explore un modèle ; un test logiciel vérifie un comportement. Aucun de ces éléments ne vaut à lui seul validation empirique indépendante.","A publication is an authored document; a note explains a specific question; a simulation explores a model; a software test verifies behaviour. None alone constitutes independent empirical validation."))+'</p><div class="actions">'+anchor(l,d,local,"research/publications","Publications","Publications","button")+anchor(l,d,local,"notes","Notes et explications","Notes and explanations","button ghost")+anchor(l,d,local,"research/methodology","Méthode et preuves","Method and evidence","button ghost")+'</div></section>'

def technology_intro(l,d,local):
    return '<section class="section"><h2>'+h(tr(l,"Choisir un projet technologique","Explore the technology projects"))+'</h2><p>'+h(tr(l,"Cherchez-vous des documents publics, une méthode d’analyse ou des travaux sur l’intelligence artificielle ? Chaque fiche explique le projet, ses résultats et ses limites. Aucune validation empirique indépendante des capacités générales n’est revendiquée.","Looking for public documents, an analysis method or research on artificial intelligence? Each record explains the project, its results and limitations. No independent empirical validation of general capabilities is claimed."))+'</p><p>'+anchor(l,d,local,"miners","MINERS : preuves et collecte","MINERS: evidence and collection")+' · <a href="#project-glossary">'+h(tr(l,"Comprendre les noms des projets","Understand the project names"))+'</a></p></section>'

def glossary(l,d,local):
    entries=[
        ('OCULUS','Personnage interactif et guide documentaire local.','Interactive character and local documentary guide.',''),
        ('MINERS','Infrastructure de collecte et de conservation de références publiques.','Infrastructure for collecting and preserving public references.','miners'),
        ('SkyWatch','Projet expérimental de comparaison des observations à des références de plateformes.','Experimental project comparing observations with platform references.','technology/skywatch'),
        ('AGI Lux Ferox','Recherche expérimentale sur des architectures cognitives, sans preuve d’intelligence générale opérationnelle.','Experimental cognitive architecture research, without proof of operational general intelligence.','technology/agi-lux-ferox'),
        ('TECH MINER','Projet conceptuel de veille scientifique et technologique.','Conceptual project for scientific and technological discovery.','technology/tech-miner'),
        ('DÆMON','Ouvrage publié sur la cryptographie autonome.','Published book on autonomous cryptography.','books/daemon'),
        ('OBSERVATORIUM','Veille documentaire et analyses éditoriales.','Documentary monitoring and editorial analyses.','news'),
        ('NIDUS','Infrastructure de conservation et de restauration des données, décrite dans MINERS.','Data preservation and recovery infrastructure described in MINERS.','miners'),
    ]
    parts=[]
    for name,a,b,r in entries:
        label=anchor(l,d,local,r,name,name) if r else f'<a href="../#oculus-guide">{h(name)}</a>'
        parts.append(f'<dt>{label}</dt><dd>{h(tr(l,a,b))}</dd>')
    return '<section class="section" id="project-glossary"><h2>'+h(tr(l,"Les noms des projets en langage clair","Project names in plain language"))+'</h2><dl class="public-glossary">'+''.join(parts)+'</dl></section>'

def audit(out):
    root=(out/'index.html').read_text(encoding='utf-8')
    assert 'François Mathieu' in root and 'gateway-choices' in root
    for l in ('fr','en'):
        page=(out/l/'index.html').read_text(encoding='utf-8')
        assert page.count('data-public-path=')==6
        assert page.count('class="home-fr-insignia"')==1
        assert page.count('class="home-fr-emblem"')==1
        assert page.count('class="home-fr-anecdote"')==1
        assert (out/'assets/home-fr/lux-ferox-insignia.webp').is_file()
        assert all(f'data-public-path="{r}"' in page for r,_,_ in (HOME_FR_PATHS if l=='fr' else HOME_EN_PATHS))
        assert 'id="home-fr-publications-title"' in page and 'id="home-fr-now-title"' in page
        assert page.count('class="home-fr-book"')==4
        assert page.count('class="home-fr-card-illustration"')==6
        for name,digest in HOME_FR_CARD_ART.values():
            import hashlib
            assert hashlib.sha256((out/'assets/home-fr'/name).read_bytes()).hexdigest()==digest
            assert page.count('assets/home-fr/'+name)==1
        assert page.index('public-intro')<page.index('id="oculus-guide"')<page.index('data-public-path=')
        assert 'public-resources' in page and 'data-oculus-activate' in page
        for r,_,_,_,_ in PATHS:assert (out/l/r/'index.html').is_file()
        assert 'id="project-glossary"' in (out/l/'technology/index.html').read_text(encoding='utf-8')
        assert page.index('class="limen-quick"')<page.index('id="oculus-guide"')
        assert 'data-limen-static' in page and 'data-oculus-form="" hidden' in page
        assert 'data-limen-status' in (out/l/'technology/index.html').read_text(encoding='utf-8')
    print('PASS: public facade, bilingual gateway, direct visitor paths, static fallback, status and OCULUS retained.')
