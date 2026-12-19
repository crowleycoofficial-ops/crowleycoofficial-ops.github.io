"""Public orientation layer; reuses existing corpora, images and routes."""
from html import escape as h
from hashlib import sha256

from PIL import Image, ImageOps

import conversio
import json

def tr(l,fr,en):return fr if l=='fr' else en

def description(l):
    return tr(l,"François Mathieu, artisan et auteur à Lyon : forge, cuir et patrimoine du fouet, livres sur le renseignement et les UAP, recherche indépendante.","François Mathieu, craft practitioner and author in Lyon: metalwork, leatherwork, whipmaking heritage, books on intelligence and UAP, and independent research.")

PATHS = (
    ('craft', 'Atelier', 'Workshop', 'Forge, fouets, cuir et autres métiers d’art.',
     'Forging, whipmaking, leatherwork and other crafts.'),
    ('books', 'Livres', 'Books', 'Essais sur le renseignement, les technologies et l’histoire du fouet.',
     'Books on intelligence, technology and the history of the whip.'),
    ('research', 'Recherche', 'Research', 'Publications, notes et sources de recherche indépendante.',
     'Independent research publications, notes and sources.'),
    ('technology', 'Technologies', 'Technology', 'Projets sur l’intelligence artificielle, la cryptographie et la veille.',
     'Projects in artificial intelligence, cryptography and research monitoring.'),
)

def gateway(base,url,style_version,graph):
    columns = []
    for l in ('fr', 'en'):
        heading = tr(l, 'Français', 'English')
        label = tr(l, 'Visiter le site en français', 'Visit the site in English')
        destinations = PATHS + (('craft/contact', 'Contact et presse', 'Contact and press', '', ''),)
        paths = ''.join(f'<li><a href="{l}/{route}/">{h(tr(l, fr_label, en_label))}</a></li>'
                        for route, fr_label, en_label, _, _ in destinations)
        columns.append(f'<section lang="{l}"><h2>{heading}</h2><p>{h(description(l))}</p>'
                       f'<a class="button" href="{l}/" hreflang="{l}">{label}</a><ul>{paths}</ul></section>')
    desc='Lux Ferox, le site bilingue de François Mathieu : atelier, livres, recherche indépendante et projets technologiques. Atelier, books and research in French and English.'
    ld=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lux Ferox — François Mathieu | Artisanat, livres, recherche</title><meta name="description" content="{h(desc)}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"><meta name="theme-color" content="#0F0E0C"><meta property="og:title" content="Lux Ferox — François Mathieu"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{h(base)}"><meta property="og:type" content="website"><meta property="og:site_name" content="Lux Ferox"><meta name="twitter:card" content="summary"><link rel="canonical" href="{h(base)}"><link rel="alternate" hreflang="fr" href="{h(url("fr"))}"><link rel="alternate" hreflang="en" href="{h(url("en"))}"><link rel="alternate" hreflang="x-default" href="{h(base)}"><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css?v={h(style_version)}"><script type="application/ld+json">{ld}</script></head><body><main class="gateway public-gateway"><h1>Lux Ferox</h1><p>François Mathieu · Artisanat, livres et recherche / Craft, books and research</p><div class="gateway-choices">{"".join(columns)}</div></main></body></html>'''

def anchor(l,d,local,route,fr,en,cls=''):
    return f'<a{(" class="+chr(34)+cls+chr(34)) if cls else ""} href="{h(local(d,l+"/"+route))}">{h(tr(l,fr,en))}</a>'

def insignia(l,link,author):
    """Brand link shared by the bilingual portal headers."""
    return (
        f'<a class="brand portal-brand" href="{h(link(l))}">'
        f'<img src="{h(link("assets/home-fr/emblem-96.webp"))}" width="48" height="48" decoding="async" alt="">'
        '<span>Lux Ferox</span></a>'
    )


HOME_FR_CARD_ART={
    'craft':('card-ateliers.webp','74a96802df3524c7a1d162b9fd6bf5d2ea076b2094da54d961416e2c3caec6aa'),
    'books':('card-livres.webp','7e9a1264882bf6e2071f762a81c3a23c25debf2c8cdbd5bf08d1129c3005da48'),
    'research':('card-recherche.webp','6adf3c7988d3f3f542ace865ae183b6fa979ba767a5e6df554a6a002bec9b20c'),
    'technology':('card-technologies.webp','8e7503d5eedcb7fdade6f92617ed5eaa082dd51d7b63c0186dd79fb4a4a368af'),
    'archives':('card-archives.webp','a5da91b7a5218eb82627805bcf53631bd6533d8baa046c57c40e039e8eb1670d'),
    'about':('card-a-propos.webp','9820ffed7286929ee9e800c0d3f9aa807c4cde4aeac38802c91d42f95b279589'),
}

HOME_BOOK_ORDER = ('daemon', 'agency-wars', 'blood-to-spectacle', 'rocket-beast-complex')

HERO_PHOTO = 'leatherwork-2026-12-006.jpg'
WORKSHOP_PHOTOS = ('cutlery-2026-12-001.jpg', 'whips-archive-2026-12-010.jpg', 'leatherwork-2026-12-007.jpg')
HOME_IMAGES = {
    'hero': (HERO_PHOTO, (480, 960)),
    'workshop': (WORKSHOP_PHOTOS[0], (256, 512)),
    'whip': (WORKSHOP_PHOTOS[1], (256, 512)),
    'leather': (WORKSHOP_PHOTOS[2], (256, 512)),
    'books': ('card-livres.webp', (256, 512)),
    'research': ('card-recherche.webp', (256, 512)),
    'technology': ('card-technologies.webp', (256, 512)),
}


def prepare_home(root, out, craft, books):
    """Publish responsive previews from portfolio originals already admitted by the build."""
    assets = root / 'assets' / 'home-fr'
    target = out / 'assets' / 'home-fr'
    target.mkdir(parents=True, exist_ok=True)
    # Keep all established asset URLs and preserve their signed bytes.
    originals = {
        'hero-forge.webp': None, 'hero-cabinet.webp': None, 'hero-texture.webp': None,
        'lux-ferox-insignia.webp': 'c5413f552be65ec389c1ca50e1a15f508ecbdd1eab601fe0488562ce78e271b0',
        **dict(HOME_FR_CARD_ART.values()),
    }
    for filename, digest in originals.items():
        raw = (assets / filename).read_bytes()
        if not (12 <= len(raw) <= 400_000 and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'):
            raise ValueError(f'Invalid home WebP: {filename}')
        if digest and sha256(raw).hexdigest() != digest:
            raise ValueError(f'Home asset integrity check failed: {filename}')
        (target / filename).write_bytes(raw)
    photos = {photo['file']: photo for trade in craft['trades'] for photo in trade.get('portfolio', ())}
    images = {}
    emblem = 'assets/home-fr/emblem-96.webp'
    with Image.open(target / 'lux-ferox-insignia.webp') as original:
        original.resize((96, 96), Image.Resampling.LANCZOS).save(out / emblem, format='WEBP', lossless=True, method=4)
    derived = [emblem]
    for name, (filename, widths) in HOME_IMAGES.items():
        photo = photos.get(filename)
        source = out / photo['_seo']['path'] if photo else assets / filename
        if photo is None and not source.is_file():
            raise ValueError(f'Missing homepage portfolio record: {filename}')
        variants = []
        with Image.open(source) as image:
            for width in widths:
                height = round(width * (0.8 if name == 'hero' else 2 / 3))
                path = f'assets/home-fr/{name}-{width}.webp'
                crop = ImageOps.fit(image.convert('RGB'), (width, height), Image.Resampling.LANCZOS)
                crop.save(out / path, format='WEBP', quality=81, method=4)
                variants.append((path, width, height))
                derived.append(path)
        images[name] = (photo, variants)

    covers = {}
    for book in books:
        for original in book.get('_published_covers', {}).values():
            if original in covers:
                continue
            with Image.open(out / original) as cover:
                cover = cover.convert('RGB')
                cover.thumbnail((340, 480), Image.Resampling.LANCZOS)
                path = f'assets/home-fr/cover-{sha256(original.encode()).hexdigest()[:16]}.webp'
                cover.save(out / path, format='WEBP', quality=85, method=4)
                covers[original] = (path, *cover.size)
                derived.append(path)
    return images, covers, derived


def home(l,d,local,author,motto,books,oculus,images,covers):
    def t(fr, en):
        return h(tr(l, fr, en))

    def link(route,label,cls=''):
        path, sep, fragment = route.partition('#')
        if not sep:
            return anchor(l,d,local,path,label,label,cls)
        return f'<a href="{h(local(d,l+"/"+path)+"#"+fragment)}">{h(label)}</a>'

    def picture(name, sizes, eager=False, alt=''):
        _, variants = images[name]
        path, width, height = variants[-1]
        srcset = ', '.join(f'{local(d, src)} {w}w' for src, w, _ in variants)
        priority = ' fetchpriority="high"' if eager else ' loading="lazy"'
        return (f'<img src="{h(local(d, path))}" srcset="{h(srcset)}" sizes="{h(sizes)}" '
                f'alt="{h(alt)}" width="{width}" height="{height}" decoding="async"{priority}>')

    hero_caption = link(images['hero'][0]['_heritage_route'], images['hero'][0]['title'][l])
    hero = (
        '<section class="home-intro" aria-labelledby="home-title">'
        '<div class="home-intro-copy">'
        '<h1 id="home-title">Lux Ferox</h1>'
        f'<p class="home-author">{h(author["name"])}</p>'
        f'<p class="home-role">{t("Artisan, auteur et chercheur indépendant", "Craft practitioner, author and independent researcher")}</p>'
        f'<p>{t("Je forge le métal, je travaille le cuir et je tresse des fouets. J’écris sur l’histoire des métiers, le renseignement et les technologies.", "I forge metal, work leather and make whips. I write about craft history, intelligence and technology.")}</p>'
        f'<div class="actions">{link("craft", tr(l, "Découvrir l’atelier", "Explore the workshop"), "button")}'
        f'{link("books", tr(l, "Voir les livres", "Browse books"), "button ghost")}</div>'
        f'<p class="home-motto"><span lang="la">{h(motto["la"])}</span><span>{h(motto[l])}</span></p>'
        '</div>'
        '<figure class="home-intro-art">'
        f'{picture("hero", "(max-width: 700px) 90vw, 44vw", eager=True, alt=images["hero"][0]["description"][l])}'
        f'<figcaption>{hero_caption}</figcaption></figure></section>'
    )

    cards = []
    for route, fr_label, en_label, fr_desc, en_desc in PATHS:
        art = picture('workshop' if route == 'craft' else route, '(max-width: 900px) 43vw, 21vw')
        cards.append(
            f'<li data-public-path="{route}"><a href="{h(local(d, l+"/"+route))}">{art}'
            f'<div><h3>{t(fr_label, en_label)}</h3><p>{t(fr_desc, en_desc)}</p></div></a></li>'
        )
    paths = (
        '<section class="section home-section" aria-labelledby="public-path-title">'
        f'<h2 id="public-path-title">{t("Commencer ici", "Start here")}</h2>'
        f'<ul class="home-path-grid">{"".join(cards)}</ul>'
        f'<p>{link("craft/contact#press-resources", tr(l, "Presse et collaborations", "Press and collaborations"))}</p></section>'
    )

    order = {slug: pos for pos, slug in enumerate(HOME_BOOK_ORDER)}
    publications = []
    for b in sorted(books, key=lambda book: order.get(book['slug'], len(order))):
        slug = b['slug']
        route = 'books/' + slug
        title = b['title'][l]
        published = b.get('_published_covers', {})
        cover_lang = l if l in published else next(iter(published), None)
        art = ''
        if cover_lang:
            cover, width, height = covers[published[cover_lang]]
            art = (f'<img class="home-fr-book-cover" src="{h(local(d, cover))}" '
                   f'width="{width}" height="{height}" alt="" loading="lazy" decoding="async">')
        note = (f'<small>{t("Couverture de l’édition anglaise", "French-edition cover")}</small>'
                if cover_lang and cover_lang != l else '')
        publications.append(
            f'<article class="home-fr-book"><div class="home-book-art">{art}</div>'
            f'<div class="home-book-copy"><h3>{link(route,title)}</h3>{note}'
            f'{conversio.purchase(l,b,"home",limit=1)}</div></article>'
        )
    shelf = (
        '<section class="section home-section" aria-labelledby="home-fr-publications-title">'
        f'<h2 id="home-fr-publications-title">{t("Livres de François Mathieu", "Books by François Mathieu")}</h2>'
        f'<div class="home-book-grid">{"".join(publications)}</div>'
        f'<p>{link("books", tr(l,"Tous les ouvrages","All books"))}</p></section>'
    )

    pieces = []
    for name in ('workshop', 'whip', 'leather'):
        photo, _ = images[name]
        label = photo['title'][l]
        pieces.append(
            f'<li><a href="{h(local(d, l+"/"+photo["_heritage_route"]))}">'
            f'{picture(name,"(max-width: 550px) 28vw, 29vw")}<span>{h(label)}</span></a></li>'
        )
    workshop = (
        '<section class="section home-section" aria-labelledby="home-workshop-title">'
        f'<h2 id="home-workshop-title">{t("Pièces de l’atelier", "From the workshop")}</h2>'
        f'<ul class="home-piece-grid">{"".join(pieces)}</ul>'
        f'<p>{link("craft/gallery", tr(l, "Voir les galeries", "See the galleries"))}'
        f' · {link("craft/whipmaking/atelier", tr(l, "Fabrication de fouets à Lyon", "Whipmaking in Lyon"))}</p>'
        '</section>'
    )

    guide = (
        '<section class="section home-section home-guide" id="oculus-guide" aria-labelledby="home-oculus-title">'
        f'<h2 id="home-oculus-title">{t("Une question sur Lux Ferox ?", "A question about Lux Ferox?")}</h2>'
        f'<p>{t("Vous cherchez un livre, la source d’une affirmation ou un dossier sur un métier ? Posez votre question à OCULUS pour retrouver les pages à lire.", "Looking for a book, the source of a claim or a craft dossier? Ask OCULUS to find the pages worth reading.")}</p>'
        f'<details class="home-fr-dialogue-fold" data-oculus-fold><summary>{t("Ouvrir OCULUS", "Open OCULUS")}</summary>'
        f'<div class="home-oculus-panel">{oculus}</div></details></section>'
    )
    return hero + paths + shelf + workshop + guide


def home_contact(l,d,local):
    label = tr(l, 'Écrire à François Mathieu', 'Contact François Mathieu')
    target = anchor(l,d,local,'craft/contact',label,label,'button ghost')
    subject = tr(l, 'Pour une question sur un document, une collaboration ou un entretien.',
                 'For documentary enquiries, collaboration proposals or interviews.')
    return f'<section class="section home-section"><h2>Contact</h2><p>{h(subject)}</p>{target}</section>'


def technology_intro(l,d,local):
    return '<section class="section"><h2>'+h(tr(l,"Choisir un projet technologique","Explore the technology projects"))+'</h2><p>'+h(tr(l,"Ces projets explorent l’archivage, l’analyse documentaire et les architectures cognitives. Chaque fiche présente les résultats, la façon dont ils ont été obtenus et leur niveau de validation.","These projects explore archiving, document analysis and cognitive architectures. Each record describes the results, how they were obtained and the level of validation."))+'</p><p>'+anchor(l,d,local,"miners","MINERS : preuves et collecte","MINERS: evidence and collection")+' · <a href="#project-glossary">'+h(tr(l,"Comprendre les noms des projets","Understand the project names"))+'</a></p></section>'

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
    root = (out/'index.html').read_text(encoding='utf-8')
    assert all(f'href="{l}/" hreflang="{l}"' in root for l in ('fr','en'))
    assert 'gateway-choices' in root and 'http-equiv="refresh"' not in root
    for l in ('fr','en'):
        page = (out/l/'index.html').read_text(encoding='utf-8')
        assert page.count('data-public-path=') == len(PATHS)
        assert page.count('class="brand portal-brand"') == 1
        assert 'home-fr-anecdote' not in page
        assert 'aquila' in (out/l/'about/index.html').read_text(encoding='utf-8')
        for route, *_ in PATHS:
            assert f'data-public-path="{route}"' in page
            assert (out/l/route/'index.html').is_file()
        assert 'id="home-fr-publications-title"' in page and 'home-fr-now-title' not in page
        assert page.count('fetchpriority="high"') == 1
        assert page.index('id="home-title"') < page.index('data-public-path=')
        assert page.index('id="home-fr-publications-title"') < page.index('id="home-workshop-title"')
        assert page.index('id="home-workshop-title"') < page.index('id="oculus-guide"')
        assert '<details class="home-fr-dialogue-fold" data-oculus-fold>' in page
        assert 'data-oculus-activate' in page and 'data-limen-static' in page
        assert 'id="project-glossary"' in (out/l/'technology/index.html').read_text(encoding='utf-8')
    print('PASS: bilingual gateway, four visitor paths, portfolio previews, and opt-in OCULUS.')
