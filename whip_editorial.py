"""WhipsFromChaos editorial pages with distinct search intents."""
from html import escape as h
import base64, hashlib, zipfile

EVENT_PHOTO='assets/whipsfromchaos/fosse-aux-lions-photo.webp'

# Documentary views of the event space; archives remain unmodified.
EVENT_CLIPS = [
    ('fosse-aux-lions-11.mp4', 'c32413efe35d50abc3d235d70fe92667642e3f084cdec4e1ab4aa65e2984f0f2', 368, 640, 'Vue de la salle et des participants', 'View of the hall and participants'),
    ('fosse-aux-lions-15.mp4', 'a66696dae24fc19c95e5699d5842f2230eb58ef387a90aa85205b13331cabed6', 640, 368, 'Ambiance du tournoi AMHE', 'HEMA tournament atmosphere'),
]

def publish_event_clips(root,out):
    archive=root/'fosse-aux-lions-videos-01.zip'
    with zipfile.ZipFile(archive) as z:
        for name, digest, width, height, fr, en in EVENT_CLIPS:
            data=z.read(name)
            assert hashlib.sha256(data).hexdigest()==digest, name
            target=out/'assets'/'whipsfromchaos'/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)

def render_event_clips(l,d,local):
    fr=l=='fr'
    cards=[]
    for name,digest,w,ht,caption_fr,caption_en in EVENT_CLIPS:
        path=h(local(d,'assets/whipsfromchaos/'+name))
        caption=h(caption_fr if fr else caption_en)
        cards.append(f'<figure><video controls playsinline preload="none" width="{w}" height="{ht}" style="max-width:100%;height:auto" aria-label="{caption}"><source src="{path}" type="video/mp4">{"Vidéo MP4" if fr else "MP4 video"}</video><figcaption>{caption}</figcaption></figure>')
    return '<div class="grid">'+''.join(cards)+'</div>'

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
      "fr": "François Mathieu, artisan whipmaker et formateur : culture des matériaux, patrimoine du cuir et transmission des connaissances.",
      "en": "François Mathieu, whipmaker and educator: material culture, leather heritage and knowledge transmission."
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
          "fr": "Les dossiers sur les cuirs, la conservation, la terminologie des objets et le patrimoine vivant constituent des ressources de culture technique. Du sang au spectacle fournit un contexte historique et artisanal complémentaire.",
          "en": "Dossiers on leather, conservation, object terminology and living heritage provide resources for technical literacy. From Blood to Spectacle supplies complementary historical and craft context."
        }
      },
      {
        "title": {
          "fr": "Cadre professionnel",
          "en": "Professional context"
        },
        "text": {
          "fr": "L’activité de transmission est déclarée par l’auteur. Durée, tarifs, prérequis, dates et lieux ne sont pas publiés à ce stade. Aucun accueil du public au domicile ni certification professionnelle n’est annoncé.",
          "en": "The teaching activity is self-reported by the author. Duration, fees, prerequisites, dates and venues are not published at this stage. No public home access or professional accreditation is advertised."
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
          "fr": "Les activités présentant un risque de blessure exigent un encadrement adapté et le respect des personnes et des règles applicables. Cette notice ne présente ni programme de combat ni calendrier de stages.",
          "en": "Activities involving injury risk require appropriate supervision, respect for others and applicable rules. This record presents neither a combat curriculum nor a course schedule."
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
        body+=f'<section class="section"><h2>{"Archives photographiques et audiovisuelles" if fr else "Photographic and audiovisual archives"}</h2><figure><img src="{h(local(d,EVENT_PHOTO))}" width="240" height="320" loading="lazy" alt="{"Photographie documentaire dans une salle de sport, avec matériel présenté sur une table" if fr else "Documentary photograph in a sports hall, with equipment displayed on a table"}"><figcaption>{"Photographie communiquée par l’auteur ; date et crédit photographique non établis." if fr else "Photograph supplied by the author; date and photographer credit not established."}</figcaption></figure><p>{"Le fonds communiqué comprend 21 séquences vidéo distinctes, d’une durée cumulée de 3 min 28 s environ, et une photographie. Deux courts extraits d’ambiance sont présentés ci-dessous ; les autres séquences sont conservées dans le fonds d’origine. L’inventaire technique des fichiers ne constitue pas une attestation indépendante de leur date ni de leur provenance." if fr else "The supplied archive contains 21 distinct video recordings totaling approximately 3 min 28 s, and one photograph. Two short documentary views are presented below; the other recordings remain in the original archive. Technical inventory of the files does not independently establish their date or provenance."}</p></section>'
        body+=render_event_clips(l,d,local)
    links=''.join(f'<li><a href="{h(local(d,l+"/"+r))}">{h(LABELS[r][l])}</a></li>' for r in x['related'])
    return body+f'<section class="section"><h2>{"Ressources connexes" if fr else "Related resources"}</h2><ul>{links}</ul></section>'

def audit(out,urls,base):
    for x in PAGES:
        for l in ('fr','en'):
            route=x['slug']
            assert base+l+'/'+route+'/' in urls
            assert (out/l/route/'index.html').is_file()
            for r in x['related']:
                assert base+l+'/'+r+'/' in urls,(route,r)
    print('PASS: WhipsFromChaos bilingual editorial routes and cross-links')
