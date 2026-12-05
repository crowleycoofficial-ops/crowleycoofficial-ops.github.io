"""WhipsFromChaos editorial pages with distinct search intents."""
from html import escape as h
import base64, hashlib, zipfile

EVENT_PHOTO='assets/whipsfromchaos/fosse-aux-lions-photo.webp'

# Public documentary gallery, drawn from the supplied event recordings.
EVENT_CLIPS = [
  [
    "01",
    "fosse-aux-lions-01.mp4",
    "c9b573b1978805227ad4e107d58c955f61f5ea094e5b5bd0b441a40fc8e9f830",
    640,
    368,
    "Démonstration dans la salle du tournoi",
    "Demonstration in the tournament hall"
  ],
  [
    "02",
    "fosse-aux-lions-02.mp4",
    "6041b03cf0b84c942d52e6a561f0d89bb0d6ab3fd661478a9799d275a431aab0",
    640,
    368,
    "Démonstration en binôme — vue d’ensemble",
    "Paired demonstration — wide view"
  ],
  [
    "02",
    "fosse-aux-lions-03.mp4",
    "9dc5910502f700d0df99a5a40afd435da42fee2d5f34339f795de13b8a59f88d",
    368,
    640,
    "Séquence individuelle de maniement",
    "Individual whip performance"
  ],
  [
    "02",
    "fosse-aux-lions-04.mp4",
    "5e3eb0b2c1996df2005605d1dcf7fc021753ac76f9fc04eb14e3d459ba1a5bbe",
    368,
    640,
    "Démonstration individuelle",
    "Individual demonstration"
  ],
  [
    "01",
    "fosse-aux-lions-06.mp4",
    "a2c212ae94055006b49d9c17a911765f733a18257ec2eaa4e83cdf3c16d5521f",
    640,
    368,
    "Rencontre AMHE — démonstration en binôme",
    "HEMA event — paired demonstration"
  ],
  [
    "01",
    "fosse-aux-lions-09.mp4",
    "3b9c8d42d1a0fc02c3ddc65977fd7ded42e48e514179f356dfddb3c0859f6da9",
    368,
    640,
    "Séquence individuelle de la rencontre",
    "Individual event footage"
  ],
  [
    "01",
    "fosse-aux-lions-10.mp4",
    "5a62b435210763e31fdd441b963c869e049277833e878292daeded43a7c3a9e0",
    368,
    640,
    "Démonstration en tenue de protection",
    "Demonstration in protective clothing"
  ],
  [
    "01",
    "fosse-aux-lions-11.mp4",
    "c32413efe35d50abc3d235d70fe92667642e3f084cdec4e1ab4aa65e2984f0f2",
    368,
    640,
    "Vue de la salle et des participants",
    "View of the hall and participants"
  ],
  [
    "01",
    "fosse-aux-lions-12.mp4",
    "67499cc2a0584a6b63b56fb9d391c606a0793255f2ba4e724d79cd9ff1d20381",
    368,
    640,
    "Séquence de l’atelier",
    "Workshop footage"
  ],
  [
    "01",
    "fosse-aux-lions-13.mp4",
    "8a76c4edcf7e088107155a938d36b8bb2c6b97c6ca5ec742dd5ca03ff2dde631",
    368,
    640,
    "Démonstration individuelle",
    "Individual demonstration"
  ],
  [
    "02",
    "fosse-aux-lions-14.mp4",
    "5b61c82d447a1ba4aff93840675041e6055c0472c423ca9f338cebf493fb6f9d",
    640,
    368,
    "Vue panoramique de l’atelier",
    "Wide view of the workshop"
  ],
  [
    "01",
    "fosse-aux-lions-15.mp4",
    "a66696dae24fc19c95e5699d5842f2230eb58ef387a90aa85205b13331cabed6",
    640,
    368,
    "Ambiance du tournoi AMHE",
    "HEMA tournament atmosphere"
  ],
  [
    "01",
    "fosse-aux-lions-16.mp4",
    "4cae4aa04ad3b558178de56df229e89d7ad1771cbf617ce2edf3918081a259c5",
    640,
    368,
    "Démonstration dans le gymnase",
    "Demonstration in the sports hall"
  ],
  [
    "02",
    "fosse-aux-lions-17.mp4",
    "9584ee78f89cff04737a1ef443e5c3a4bbf1e010dd28df33ddca09c4f180de9f",
    640,
    368,
    "Séquence individuelle de démonstration",
    "Individual demonstration footage"
  ],
  [
    "01",
    "fosse-aux-lions-18.mp4",
    "c805ae6eda17f80c96f12cd697e75f91283cfd055ee13853eb20ce9ce647795f",
    640,
    368,
    "Vue d’ensemble de l’espace de pratique",
    "Wide view of the practice area"
  ],
  [
    "02",
    "fosse-aux-lions-19.mp4",
    "fe044100fb32e13fa3850192d788cfa457d9214d33fa03256bfbcd668423f833",
    640,
    368,
    "Séquences de démonstration individuelle",
    "Individual demonstration footage"
  ],
  [
    "01",
    "fosse-aux-lions-20.mp4",
    "95d855252ec4ca83f3c060053ecc54ac597689c0e0e4d3e18c7c7fe6e3efad2c",
    640,
    368,
    "Démonstration publique",
    "Public demonstration"
  ],
  [
    "01",
    "fosse-aux-lions-21.mp4",
    "2b3c523b17db6f5d05d73f784b26d35dd73ebbc3c3570becfb2e27b91b0dc1ca",
    640,
    368,
    "Vue d’ensemble de la rencontre",
    "Wide view of the gathering"
  ]
]

def publish_event_clips(root,out):
    for archive,name,digest,width,height,fr,en in EVENT_CLIPS:
        with zipfile.ZipFile(root/('fosse-aux-lions-videos-'+archive+'.zip')) as z:
            data=z.read(name)
        assert hashlib.sha256(data).hexdigest()==digest, name
        target=out/'assets'/'whipsfromchaos'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)

def render_event_clips(l,d,local):
    fr=l=='fr'
    cards=[]
    for archive,name,digest,w,ht,caption_fr,caption_en in EVENT_CLIPS:
        path=h(local(d,'assets/whipsfromchaos/'+name))
        caption=h(caption_fr if fr else caption_en)
        cards.append(f'<figure class="card"><video controls playsinline preload="none" width="{w}" height="{ht}" style="display:block;width:100%;height:auto;max-height:420px;aspect-ratio:{w}/{ht};background:#111" aria-label="{caption}"><source src="{path}" type="video/mp4">{"Vidéo MP4" if fr else "MP4 video"}</video><figcaption>{caption}</figcaption></figure>')
    title="Galerie vidéo — La Fosse aux Lions" if fr else "Video gallery — La Fosse aux Lions"
    intro="Démonstrations publiques, individuelles et en binôme, et vues de la rencontre AMHE à Écully. L’enseignement pratique se déroule en présentiel." if fr else "Public solo and paired demonstrations and views of the HEMA event in Écully. Practical teaching takes place in person."
    return f'<section class="section" id="videos"><h2>{title}</h2><p>{intro}</p><p>{len(cards)} {"vidéos" if fr else "videos"}</p><div class="grid">'+''.join(cards)+'</div></section>'

def publish_event_photo(root,out):
    photo=base64.b64decode((root/'event-photo.webp.b64').read_text().strip(),validate=True)
    assert hashlib.sha256(photo).hexdigest()=='d3df42d9ff8408fda7a628ea2aa732d2fa82300a6fdce98c53afd7d16aac5aab'
    target=out/EVENT_PHOTO
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(photo)

PAGES=[
  {
    "slug": "craft/whipmaking/training",
    "title": {
      "fr": "Formation au métier de whipmaker : transmission du savoir-faire",
      "en": "Whipmaking education: transmitting craft knowledge"
    },
    "description": {
      "fr": "WhipsFromChaos : ateliers de sellerie et couture du cuir sur demande, patrimoine du fouet, histoire des métiers et transmission culturelle.",
      "en": "WhipsFromChaos: on-request saddlery and leather sewing workshops, whip heritage, craft history and cultural interpretation."
    },
    "sections": [
      {
        "title": {
          "fr": "Le métier et sa transmission",
          "en": "The craft and its transmission"
        },
        "text": {
          "fr": "Sous le nom WhipsFromChaos, François Mathieu présente son activité de whipmaker et de formateur au métier. Son parcours de direction de projets artisanaux et de formation d’apprentis nourrit cette démarche.",
          "en": "Under the WhipsFromChaos name, François Mathieu presents his work as a whipmaker and craft educator. His experience directing craft projects and training apprentices informs this approach."
        }
      },
      {
        "title": {
          "fr": "Ressources pédagogiques",
          "en": "Educational resources"
        },
        "text": {
          "fr": "Les dossiers sur les cuirs, la conservation, la terminologie des objets et le patrimoine vivant constituent des ressources de culture technique. Du sang au spectacle fournit un contexte historique et artisanal complémentaire. Ces ressources permettent de contextualiser les objets historiques, les collections et les ateliers de médiation patrimoniale, sans constituer un programme de formation pratique.",
          "en": "Dossiers on leather, conservation, object terminology and living heritage provide resources for technical literacy. From Blood to Spectacle supplies complementary historical and craft context. These resources contextualize historical objects, collections and heritage interpretation workshops; they do not constitute a practical training syllabus."
        }
      },
      {
        "title": {
          "fr": "Cadre professionnel",
          "en": "Professional context"
        },
        "text": {
          "fr": "Les ateliers de sellerie, de couture du cuir et de médiation patrimoniale sont proposés sur demande, en déplacement. Le thème, le public, le lieu, les dates, la durée et les conditions sont définis lors d’un échange préalable. Il n’existe pas de calendrier fixe ni de tarif standard publié. Aucun accueil du public au domicile ni certification professionnelle n’est annoncé.",
          "en": "Saddlery, leather sewing and heritage interpretation workshops are arranged on request at an agreed venue. The topic, audience, venue, dates, duration and terms are discussed beforehand. No fixed calendar or standard rate is published. No public home access or professional accreditation is advertised."
        }
      }
    ],
    "related": [
      "craft/whipmaking",
      "craft/profile",
      "craft/living-heritage/pedagogie-metiers",
      "craft/leatherwork",
      "books/blood-to-spectacle"
    ]
  },
  {
    "slug": "craft/whipmaking/practice",
    "title": {
      "fr": "Maniement du fouet : spectacle, arts martiaux historiques et patrimoine",
      "en": "Whip practice: performance, historical martial arts and heritage"
    },
    "description": {
      "fr": "Parcours déclaré de François Mathieu comme instructeur de combat au fouet, contexte historique et scénique de la discipline.",
      "en": "François Mathieu’s self-reported background as a whip combat instructor, historical and performance contexts."
    },
    "sections": [
      {
        "title": {
          "fr": "Une pratique et ses contextes",
          "en": "Practice and its contexts"
        },
        "text": {
          "fr": "François Mathieu indique exercer comme instructeur de combat au fouet. Les arts martiaux historiques, les démonstrations patrimoniales et le spectacle constituent des contextes distincts.",
          "en": "François Mathieu reports working as a whip combat instructor. Historical martial arts, heritage demonstrations and performance are distinct contexts."
        }
      },
      {
        "title": {
          "fr": "Histoire, geste et culture matérielle",
          "en": "History, movement and material culture"
        },
        "text": {
          "fr": "L’étude documentaire du fouet mobilise l’histoire des objets, l’iconographie et les sciences du geste. Le corpus du patrimoine vivant aborde l’apprentissage sensorimoteur à un niveau conceptuel.",
          "en": "Documentary study of the whip draws on object history, iconography and movement science. The living heritage corpus considers sensorimotor learning at a conceptual level."
        }
      },
      {
        "title": {
          "fr": "Cadre de pratique",
          "en": "Practice context"
        },
        "text": {
          "fr": "Les démonstrations publiques documentent la pratique des arts martiaux historiques européens et la transmission d’un patrimoine gestuel. L’enseignement pratique se déroule en présentiel, dans un cadre encadré.",
          "en": "Public demonstrations document European historical martial arts and the transmission of movement heritage. Practical teaching takes place in person, under supervision."
        }
      }
    ],
    "related": [
      "craft/whipmaking",
      "craft/profile",
      "books/blood-to-spectacle",
      "craft/living-heritage/synthese-sciences-geste"
    ]
  },
  {
    "slug": "craft/whipmaking/contemporary-contexts",
    "title": {
      "fr": "Le fouet dans les cultures contemporaines : usages et représentations",
      "en": "The whip in contemporary cultures: uses and representations"
    },
    "description": {
      "fr": "Notice culturelle sur les contextes contemporains du fouet, notamment les communautés adultes BDSM et les arts du spectacle.",
      "en": "Cultural record of contemporary whip contexts, including adult BDSM communities and performance arts."
    },
    "sections": [
      {
        "title": {
          "fr": "Des contextes distincts",
          "en": "Distinct contexts"
        },
        "text": {
          "fr": "Le fouet apparaît dans les traditions artisanales, les arts du spectacle et les communautés adultes BDSM. François Mathieu indique avoir des liens professionnels et communautaires avec ce dernier milieu sous l’identité WhipsFromChaos.",
          "en": "The whip appears in craft traditions, performance arts and adult BDSM communities. François Mathieu reports professional and community connections with the latter milieu under the WhipsFromChaos identity."
        }
      },
      {
        "title": {
          "fr": "Culture matérielle",
          "en": "Material culture"
        },
        "text": {
          "fr": "Une lecture documentaire distingue la description de l’objet, son contexte social et ses représentations. Le portail ne prétend pas documenter des pratiques privées ni établir l’identité de participants.",
          "en": "A documentary reading distinguishes an object’s description, social context and representations. The portal does not claim to document private practices or identify participants."
        }
      },
      {
        "title": {
          "fr": "Respect et confidentialité",
          "en": "Respect and privacy"
        },
        "text": {
          "fr": "Les contextes adultes sont abordés de manière non explicite. Consentement, respect des limites et confidentialité constituent des principes essentiels. Cette notice n’est ni un catalogue de produits ni un guide de pratiques sexuelles.",
          "en": "Adult contexts are addressed non-explicitly. Consent, respect for boundaries and privacy are essential principles. This record is neither a product catalogue nor a guide to sexual practices."
        }
      }
    ],
    "related": [
      "craft/whipmaking",
      "books/blood-to-spectacle",
      "notes/documentation-fouets-patrimoine"
    ]
  }
]
LABELS={
  "craft/whipmaking": {
    "fr": "WhipsFromChaos : métier et patrimoine",
    "en": "WhipsFromChaos: craft and heritage"
  },
  "craft/profile": {
    "fr": "Parcours professionnel",
    "en": "Professional background"
  },
  "craft/living-heritage/pedagogie-metiers": {
    "fr": "Pédagogie des métiers",
    "en": "Craft education"
  },
  "craft/leatherwork": {
    "fr": "Sellerie et maroquinerie",
    "en": "Saddlery and leather goods"
  },
  "books/blood-to-spectacle": {
    "fr": "Du sang au spectacle : le fouet",
    "en": "From Blood to Spectacle: The Whip"
  },
  "craft/living-heritage/synthese-sciences-geste": {
    "fr": "Sciences du geste artisanal",
    "en": "Craft movement sciences"
  },
  "notes/documentation-fouets-patrimoine": {
    "fr": "Documentation et provenance du fouet",
    "en": "Whip documentation and provenance"
  }
}

def routes():
    return [x['slug'] for x in PAGES]

def topic_links(l,d,local):
    cards=''.join(f'<article class="card"><h3><a href="{h(local(d,l+"/"+x["slug"]))}">{h(x["title"][l])}</a></h3><p>{h(x["description"][l])}</p></article>' for x in PAGES)
    return f'<section class="section"><h2>{"WhipsFromChaos : domaines documentaires" if l=="fr" else "WhipsFromChaos: documentary topics"}</h2><div class="grid">{cards}</div></section>'

def render(l,x,d,local):
    fr=l=='fr'
    body=''.join(f'<section class="section"><h2>{h(s["title"][l])}</h2><p>{h(s["text"][l])}</p></section>' for s in x['sections'])
    if x['slug']=='craft/whipmaking/practice':
        body+=f'<section class="section"><h2>La Fosse aux Lions — Lyon AMHE, Écully</h2><p>{"François Mathieu rapporte être intervenu lors de La Fosse aux Lions, organisée par Lyon AMHE à Écully. Une affiche nominative et une transcription d’une annonce publique de Lyon AMHE, communiquées par l’auteur, présentent son atelier « Introduction au maniement du fouet » et le désignent comme fabricant. Ces pièces documentent l’annonce de l’intervention ; la publication originale, sa date et la réalisation effective restent à vérifier indépendamment." if fr else "François Mathieu reports having participated at La Fosse aux Lions, organized by Lyon AMHE in Écully. A named event poster and a transcription of a public Lyon AMHE announcement, supplied by the author, describe his introductory whip workshop and identify him as a maker. These records document the announced appearance; the original publication, its date and actual delivery remain to be independently verified."}</p><p><a href="https://www.lyonamhe.fr/">Lyon AMHE — {"site officiel" if fr else "official website"} ↗</a> · <a href="https://www.facebook.com/LyonAMHE">Lyon AMHE — Facebook ↗</a></p></section>'
    if x['slug']=='craft/whipmaking/practice':
        body+=f'<section class="section"><h2>{"La rencontre en images" if fr else "The event in pictures"}</h2><figure><img src="{h(local(d,EVENT_PHOTO))}" width="240" height="320" loading="lazy" alt="{"Photographie documentaire dans une salle de sport, avec matériel présenté sur une table" if fr else "Documentary photograph in a sports hall, with equipment displayed on a table"}"><figcaption>{"Photographie communiquée par l’auteur ; date et crédit photographique non établis." if fr else "Photograph supplied by the author; date and photographer credit not established."}</figcaption></figure><p>{"La galerie présente une sélection de vidéos originales de la rencontre et une photographie. Le corpus réunit des témoignages audiovisuels du patrimoine martial vivant. Date exacte et crédit photographique restent à confirmer." if fr else "The gallery presents a selection of original footage from the event and one photograph. These audiovisual records document living martial heritage. Exact date and photographer credit remain unconfirmed."}</p></section>'
        body+=render_event_clips(l,d,local)
    if x['slug']=='craft/whipmaking/training':
        body+=f'<section class="section"><h2>{"Transmission et échanges documentaires" if fr else "Education and documentary exchange"}</h2><p>{"Pour un atelier de couture du cuir, de sellerie ou une intervention de médiation culturelle, précisez votre projet et le public concerné." if fr else "For a leather sewing or saddlery workshop, or a cultural interpretation session, describe your project and intended audience."}</p><a class="button" href="{h(local(d,l+"/craft/contact"))}">{"Contacter l’auteur" if fr else "Contact the author"} ↗</a></section>'
    links=''.join(f'<li><a href="{h(local(d,l+"/"+r))}">{h(LABELS[r][l])}</a></li>' for r in x['related'])
    return body+f'<section class="section"><h2>{"Ressources connexes" if fr else "Related resources"}</h2><ul>{links}</ul></section>'

def audit(out,urls,base):
    for archive,name,digest,w,ht,fr,en in EVENT_CLIPS:
        assert hashlib.sha256((out/'assets'/'whipsfromchaos'/name).read_bytes()).hexdigest()==digest
    for lang in ('fr','en'):
        rendered=(out/lang/'craft/whipmaking/practice/index.html').read_text(encoding='utf-8')
        assert rendered.count('<video controls')==len(EVENT_CLIPS)
    for x in PAGES:
        for l in ('fr','en'):
            route=x['slug']
            assert base+l+'/'+route+'/' in urls
            assert (out/l/route/'index.html').is_file()
            for r in x['related']:
                assert base+l+'/'+r+'/' in urls,(route,r)
    print('PASS: WhipsFromChaos bilingual editorial routes and cross-links')
