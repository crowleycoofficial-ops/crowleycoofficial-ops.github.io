"""Bilingual entry points built only from published assets and catalogue records."""
from html import escape as h
from html.parser import HTMLParser
from urllib.parse import urljoin

ATELIER = 'craft/whipmaking/atelier'
GALLERY = 'craft/gallery/whipmaking'
BOOK = 'books/blood-to-spectacle'

# Editorial questions, not quotations or chapter titles.
READINGS = {
    'blood-to-spectacle': ('documentation-fouets-patrimoine',
        'Que peut raconter un fouet dont on a perdu la provenance ?',
        'What can a whip tell us when its provenance has been lost?'),
    'agency-wars': ('uap-qualite-donnees',
        'Que reste-t-il d’une observation d’OVNI quand on vérifie les données disponibles ?',
        'What remains of a UAP sighting once the available data have been checked?'),
    'rocket-beast-complex': ('declassification-lacunes',
        'Comment écrire l’histoire du renseignement quand une partie des archives reste classifiée ?',
        'How do you write intelligence history when some of the records remain classified?'),
    'daemon': ('identite-federation',
        'Qui garantit l’identité d’un agent logiciel quand il change de système ?',
        'Who vouches for a software agent’s identity when it moves between systems?'),
}


def reading(l, book, d, local):
    slug = book['slug']
    if slug not in READINGS:
        return ''
    note, fr, en = READINGS[slug]
    route = 'notes/' + note
    entry = next(row for row in book['internal'] if row['route'] == route)
    label = 'Lire la note' if l == 'fr' else 'Read the note'
    link = h(local(d, l + '/' + route))
    more = ''
    if slug == 'blood-to-spectacle':
        text = 'Voir les pièces de mon atelier à Lyon' if l == 'fr' else 'See my work in Lyon'
        more = f'<p><a href="{h(local(d,l+"/"+ATELIER))}">{text}</a></p>'
    return (f'<section class="section" data-acquisitio="reading"><h2>{h(fr if l=="fr" else en)}</h2>'
            f'<p>{label} · <a href="{link}">{h(entry["title"][l])}</a></p>{more}</section>')


def workshop(l, d, local, photo, image, wolf):
    fr = l == 'fr'
    heading = 'Deux pièces de mon atelier lyonnais' if fr else 'Two pieces from my Lyon workshop'
    first = ('Sur le bullwhip, le rouge et le noir dessinent le motif de la tresse en paracorde.'
             if fr else 'On the bullwhip, red and black paracord bring out the pattern of the braid.')
    second = ('Sur la seconde pièce, ces couleurs se retrouvent jusque dans le motif du loup sur l’étui.'
              if fr else 'On the second piece, the same colours carry through to the wolf on the case.')
    def card(a, markup, caption):
        target = h(local(d,l+'/'+a['_heritage_route']))
        return (f'<figure class="craft-photo-card">{markup}<figcaption>'
                f'<a href="{target}">{h(a["title"][l])}</a><p>{caption}</p></figcaption></figure>')
    a, variants = wolf
    path, w, height = variants[-1]
    srcset = ', '.join(f'{local(d,p)} {width}w' for p,width,_ in variants)
    art = (f'<img src="{h(local(d,path))}" width="{w}" height="{height}" alt="{h(a["title"][l])}" '
           f'srcset="{h(srcset)}" sizes="(max-width: 600px) 90vw, 350px" loading="lazy" decoding="async">')
    interview = h(local(d,l+'/'+BOOK)) + '#rencontres-rayonnement'
    label = ('Mon entretien avec Sylvia Rosat sur l’histoire du fouet' if fr else
             'My interview with Sylvia Rosat on whip history (in French)')
    return (f'<section class="section" data-acquisitio="workshop"><h2>{heading}</h2><div class="grid">'
            + card(photo,image,first) + card(a,art,second)
            + f'</div><p><a href="{interview}">{label}</a></p></section>')


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.ids = set()
        self.images = set()

    def handle_starttag(self, tag, attrs):
        row = dict(attrs)
        if 'id' in row:
            self.ids.add(row['id'])
        if tag == 'a' and 'href' in row:
            self.links.add(row['href'])
        if tag == 'meta' and row.get('property') == 'og:image':
            self.images.add(row['content'])


def audit(out, base, books):
    for l in ('fr','en'):
        prefix = base + l + '/'
        def check(route, targets):
            page = Links()
            page.feed((out/l/route/'index.html').read_text(encoding='utf-8'))
            links = {urljoin(prefix + (route+'/' if route else ''), a) for a in page.links}
            for target in targets:
                assert prefix + target + '/' in links, (l, route, target)
                assert (out/l/target/'index.html').is_file(), target
            for src in page.images:
                assert src.startswith(base) and (out/src[len(base):]).is_file(), src
            return page
        for route in ('','craft','craft/profile','craft/gallery',GALLERY,ATELIER):
            page = check(route, [GALLERY,BOOK] if route==ATELIER else [])
            assert len(page.images)==1, (l,route,page.images)
        for book in books:
            slug = book['slug']
            if slug in READINGS:
                route = 'books/'+slug
                targets = ['notes/'+READINGS[slug][0]]
                if route == BOOK:
                    targets.append(ATELIER)
                page = check(route,targets)
                assert 'reading-guide' in page.ids and 'editions' in page.ids
                if route == BOOK:
                    assert 'rencontres-rayonnement' in page.ids
    print('PASS: bilingual workshop, social images and book reading routes')
