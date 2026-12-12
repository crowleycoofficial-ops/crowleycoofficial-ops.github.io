"""Public biography and publishing identities."""
from html import escape as h

from commercia import press_link, tr


def heraldry(l, d, local):
    link = h(local(d, 'assets/home-fr/lux-ferox-insignia.webp'))
    legend = tr(l, 'L’emblème de Lux Ferox', 'The Lux Ferox emblem')
    title = tr(l, 'Anecdote de Lugdunum · Une aquila égarée', 'Lugdunum anecdote · A lost aquila')
    first = tr(l, 'Selon une hypothèse historique, des vétérans de la ', 'According to one historical hypothesis, veterans of the ')
    founding = tr(l, ' auraient participé à la fondation de Lugdunum en 43 av. J.-C. ', ' may have taken part in the founding of Lugdunum in 43 BC. ')
    loss = tr(l, 'Quelques décennies plus tard, une Ve légion, généralement identifiée aux Alaudae, perdit son ', 'A few decades later, a Fifth Legion, commonly identified as the Alaudae, lost its ')
    setting = tr(l, ' (emblème des légions romaines en forme d’aigle) en Gaule belgique face aux Sicambres, vers 17–16 av. J.-C.', ' (the eagle-shaped standard of a Roman legion) in Belgic Gaul against the Sugambri, around 17–16 BC.')
    closing = tr(l, 'Quant à notre emblème, nous comptons bien le garder.', 'As for our own emblem, we intend to keep it.')
    return (
        f'<section class="section" id="heraldry"><h2>{h(legend)}</h2>'
        f'<img src="{link}" width="112" height="112" loading="lazy" decoding="async" alt="{h(tr(l, "Dragon ailé argenté", "Silver winged dragon"))}">'
        f'<details><summary>{h(title)}</summary>'
        f'<p>{h(first)}<i lang="la">Legio V Alaudae</i>{h(founding)}'
        f'{h(loss)}<i lang="la">aquila</i>{h(setting)}</p><p>{h(closing)}</p>'
        '<p><a href="https://www.persee.fr/doc/crai_0065-0536_1964_num_108_2_11743">Rambaud (1964)</a> · '
        '<a href="https://www.persee.fr/doc/galia_0016-4119_1986_num_44_1_2859">Goudineau (1986)</a> · '
        '<a href="https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Velleius_Paterculus/2D%2A.html">Velleius Paterculus, II, 97</a> · '
        '<a href="https://www.livius.org/articles/legion/legio-v-alaudae/">Livius, Legio V Alaudae</a>.</p>'
        '</details></section>'
    )


def render(l, d, local, author, config, books):
    entries = [
        ('L’artisan et le geste', 'Craft and skilled practice',
         'J’ai pratiqué la forge, le travail du cuir et le polissage joaillier. Au Bois du Cazier, j’ai présenté la forge au public et raconté son lien avec l’histoire minière.',
         'I have worked in blacksmithing, leatherwork and jewellery polishing. At Bois du Cazier I demonstrated blacksmithing to visitors and explained its connection with mining history.',
         'craft/profile', 'Mon parcours en atelier', 'My workshop background'),
        ('L’auteur et la transmission', 'Writing and sharing knowledge',
         'Mes livres abordent l’histoire du renseignement, les phénomènes aérospatiaux non identifiés, le patrimoine du fouet et la cryptographie appliquée aux agents autonomes.',
         'My books cover intelligence history, unidentified aerospace phenomena, the heritage of whips and cryptography for autonomous agents.',
         'books', 'Mes livres', 'My books'),
        ('La recherche indépendante', 'Independent research',
         'J’ai une formation en biotechnologie. Mes recherches et mes projets technologiques prolongent mon travail sur la documentation, les systèmes techniques et leurs usages.',
         'My educational background is in biotechnology. My research and technology projects extend my work on documentation, technical systems and how they are used.',
         'research', 'Mes recherches', 'My research'),
    ]
    book_links = ''.join(
        f'<li><a href="{h(local(d,l+"/books/"+book["slug"]))}">{h(book["title"][l])}</a></li>'
        for book in books
    )
    biography = []
    for title_fr, title_en, text_fr, text_en, route, link_fr, link_en in entries:
        context = f'<ul>{book_links}</ul>' if route == 'books' else ''
        biography.append(
            f'<section class="section"><h2>{h(tr(l, title_fr, title_en))}</h2>'
            f'<p>{h(tr(l, text_fr, text_en))}</p>{context}'
            f'<p><a href="{h(local(d,l+"/"+route))}">{h(tr(l, link_fr, link_en))}</a></p></section>'
        )
    identity = config['identity']
    labels = ' · '.join(h(label) for label in identity['research_labels'])
    profiles = []
    for profile in author['links']:
        if profile['group'] not in {'research', 'craft', 'technology', 'archive', 'media'}:
            continue
        label = 'Substack — profile' if l == 'en' and profile['id'] == 'substack-profile' else profile['label']
        profiles.append(f'<li><a href="{h(profile["url"])}">{h(label)}</a></li>')
    return (
        "".join(biography) + heraldry(l, d, local)
        + f'<section class="section" id="identitas"><h2>{h(tr(l, "Identité et signatures publiques", "Identity and publishing names"))}</h2>'
        + f'<dl class="public-glossary"><dt>Lux Ferox</dt><dd>{h(identity["description"][l])}</dd>'
        + f'<dt>{h(identity["craft_identity"])}</dt><dd>{h(identity["craft_description"][l])}</dd>'
        + f'<dt>{labels}</dt><dd>{h(tr(l, "Signatures de recherche indépendante", "Independent research publishing names"))}</dd></dl>'
        + f'<details><summary>{h(tr(l, "Sites et profils", "Websites and profiles"))}</summary><ul>{"".join(profiles)}</ul></details></section>'
        + f'<section class="section"><h2>Contact</h2><p>{h(tr(l, "Pour une question sur mon travail, une citation ou un entretien, vous pouvez m’écrire.", "You can write to me about my work, citations or interviews."))}</p>'
        + f'<p><a class="button" href="{h(local(d, l+"/craft/contact"))}">{h(tr(l, "Me contacter", "Contact me"))}</a></p>'
        + press_link(l, d, local) + '</section>'
    )
