import argparse, json, html, pathlib, re, hashlib, os, xml.etree.ElementTree as ET
import craft_pages
import acquisitio
import taxonomia
import craft_seo
import commercia
import conversio
import navigatio
import public_facade
import quaestio
import public_semantics
import whip_editorial
import craft_profile
import living_heritage
import craft_heritage
import book_pages
import note_pages
import substack_pages
import editorial_language
import substack_full
import substack_index
import substack_errata
import substack_media
import substack_bibliotheca
import substack_convergentia
import substack_propagatio
import substack_perfectio
import lab_cases
import discovery
import research_pages
import humanitas_identity
import assistant_pages
import library_pages
import technical_library
import archiva_publica
import archiva_provenance
import archiva_acquisition
import archiva_catalogue
import archiva_exchange
import archiva_final
import materia
import ornamentum
import anatomia
import codex
import museum_ui
import scientia
import finishes
import integratio
import authority_paths
import observatorium_pages
import oculus
import shutil
p=argparse.ArgumentParser(); p.add_argument('--base',default='https://crowleycoofficial-ops.github.io/'); p.add_argument('--oculus-preview',type=pathlib.Path); a=p.parse_args()
base=a.base.rstrip('/')+'/'; assert re.fullmatch(r'https://[^\s]+/',base)
root=pathlib.Path(__file__).parent; out=root/'site'; out.mkdir(exist_ok=True)
if a.oculus_preview:
 assert a.oculus_preview.is_file() and 0<a.oculus_preview.stat().st_size<=262144
 (out/'master').mkdir(exist_ok=True)
 shutil.copyfile(a.oculus_preview,out/'master'/'oculus-preview.jpg')
data=json.loads((root/'catalogue.json').read_text()); author=data['author']; langs=['fr','en']; urls=[]
config=json.loads((root/'portal.json').read_text())
book_pages.publish_covers(root,out,data['books'])
whip_editorial.publish_event_photo(root,out)
whip_editorial.publish_event_clips(root,out)
notes=note_pages.load(root,data['books'])
data['notes']=notes['notes']
substack=substack_pages.load(root)
substack_bodies=substack_full.load(root,substack)
for article in substack:
 if erratum:=substack_errata.ERRATA.get(article['id']):
  article['erratum']=erratum
data['substack']=substack
substack_pages.publish(out,substack)
identity=base+'#author'; person=public_semantics.person(base,author); org=public_semantics.organization(base,author,config)
profile=craft_profile.load(root,out)
living=living_heritage.load(root,out)
craft=craft_pages.load(root)
craft_seo.prepare(root,out,craft)
craft_pages.prepare_workshop_previews(out,craft)
heritage=craft_heritage.prepare(out,craft)
home_images,home_covers,home_assets=public_facade.prepare_home(root,out,craft,data["books"])
history=craft_pages.load_history(root,craft)
research=research_pages.load(root)
substack_rows=substack_index.build(substack,substack_bodies,research,data['books'])
substack_by_url={x['url']:x for x in substack_rows}
data['substack_rows']=substack_rows
substack_index.publish(out,substack_rows)
substack_topics=substack_propagatio.publish(out,base,substack_rows)
substack_media_map=substack_media.publish(root,out,substack_bodies)
motto=config['motto']; sections=config['sections']; projects=config['projects']
related_labels={
 l:{
  **{x['slug']:x['title'][l] for x in sections},
  **{'craft/'+t['slug']:t['title'][l] for t in craft['trades']},
  **{'technology/'+p['id']:p['name'] for p in research['projects']},
  **{'notes/'+n['slug']:n['title'][l] for n in notes['notes']},
  **{living_heritage.INDEX+'/'+x['slug']:x['title'][l] for x in living['dossiers']},
  **{r:meta[0 if l=='fr' else 1] for r,meta in research_pages.ROUTES.items()},
  **{'books/'+b['slug']:b['title'][l] for b in data['books']},
  'notes/substack/themes/uap':'Articles classés par thème UAP' if l=='fr' else 'Articles grouped under the UAP topic',
  'archives/publica':'Catalogue des archives publiques' if l=='fr' else 'Public archives catalogue',
  'notes/lab':'Laboratoire numérique' if l=='fr' else 'Digital laboratory',
  'craft/history':'Histoire des métiers' if l=='fr' else 'Craft history',
  'craft/gallery':'Galerie des réalisations' if l=='fr' else 'Portfolio',
  'craft/gallery/whipmaking':'Galerie de fabrication de fouets' if l=='fr' else 'Whipmaking portfolio',
  'craft/profile':'Parcours professionnel' if l=='fr' else 'Professional background',
  'craft/works':'Fiches patrimoniales des réalisations' if l=='fr' else 'Portfolio heritage records',
 } for l in langs
}
def h(s):return html.escape(str(s),quote=True)
def url(l,s=''):return base+l+'/'+(s+'/' if s else '')
def local(path, target):return pathlib.Path(__import__('os').path.relpath(out/target,path)).as_posix()+'/' if (out/target).is_dir() else pathlib.Path(__import__('os').path.relpath(out/target,path)).as_posix()
# Build targets before calculating relative links.
for l in langs:
 for s in ['',*[x['slug'] for x in sections],*['books/'+b['slug'] for b in data['books']],*craft_pages.routes(craft),*craft_heritage.routes(heritage),*living_heritage.routes(living),*whip_editorial.routes(),'craft/profile','craft/contact','miners',*commercia.ROUTES,*['craft/'+s for s in discovery.ROUTES],*research_pages.routes(research),*note_pages.routes(notes),'notes/lab','notes/substack','notes/substack/bibliotheca','notes/substack/convergentia',archiva_catalogue.ROUTE,*[substack_propagatio.route(k) for k in substack_topics],*[substack_pages.route(x) for x in substack]]:(out/l/s).mkdir(parents=True,exist_ok=True)
lab_report=lab_cases.publish(out)
idx=discovery.write_index(out,craft,history)
public_index=research_pages.make_public_index(out,research,idx,data)
assistant_corpus=assistant_pages.write_corpus(out,craft,history,research,data,profile)
library_index=library_pages.build_index(out,data,research,history)
archiva_check=archiva_acquisition.audit(root)
if archiva_check['counts']['approved-mismatch'] or archiva_check['unadmitted_local_files']:print('ARCHIVA: isolated unadmitted or mismatched originals')
research['published_pdf_hashes'] = technical_library.build(root,out)
library_entries=json.loads((out/technical_library.ASSET/'index.json').read_text(encoding='utf-8'))['entries']
archiva_sources=archiva_publica.publish(root,out)
archiva_provenance.publish(root,out)
archiva_acquisition.publish(root,out)
archiva_catalogue_data=archiva_catalogue.publish(root,out,archiva_sources)
archiva_exchange.publish(out,archiva_catalogue_data)
bibliotheca=substack_bibliotheca.publish(root,out,substack_rows)
substack_convergence=substack_convergentia.publish(out,substack_rows,research,data['books'],bibliotheca,assistant_corpus['passages'])
# Preserve the exact Google Search Console verification file in every Pages build.
for verification in root.glob('google*.html'):
 if re.fullmatch(r'google[0-9a-f]+[.]html',verification.name):
  assert verification.read_text().strip()=='google-site-verification: '+verification.name
  (out/verification.name).write_bytes(verification.read_bytes())
# IndexNow public host-ownership key: preserve exact bytes in every build.
indexnow_key_file='bf42d2d22fa64dda945a76ea2e94da1b.txt'
indexnow_key_bytes=(root/indexnow_key_file).read_bytes()
assert indexnow_key_bytes==indexnow_key_file.removesuffix('.txt').encode('ascii')
(out/indexnow_key_file).write_bytes(indexnow_key_bytes)
print('INDEXNOW_KEY_PASS',indexnow_key_file)
for asset in ['style.css','forge.svg','oculus-proof.js','oculus-remote.js','oculus-guide.js','oculus-console.js','oculus-cognition.js','app.js','atlas-land.svg','assistant-engine.js','assistant-ui.js','favicon.svg','substack-search.js','archiva-catalogue.js','quaestio.js','navigation.js']:(out/asset).write_bytes((root/asset).read_bytes())
shutil.copytree(root/'assets/fonts',out/'assets/fonts',dirs_exist_ok=True)
(out/'scientia.py').write_bytes((root/'scientia.py').read_bytes())
materia.publish(out)
ornamentum.publish(out)
anatomia.publish(out)
finishes.publish(out)
codex.selftest()
museum_ui.selftest()
scientia.selftest()
def versioned(target):
 return target+'?v='+hashlib.sha256((out/target).read_bytes()).hexdigest()[:16]
def footer(l,link):
 fr=l=='fr'
 internal=(('library','Bibliothèque','Library'),('archives','Archives','Archives'),
           ('news','Observatory','Observatory'),('about','À propos','About'),
           ('craft/contact','Contact','Contact'),('legal','Mentions légales','Legal notice'),
           ('privacy','Confidentialité','Privacy'),('accessibility','Accessibilité','Accessibility'),
           ('ai','Données et outils','Data and tools'))
 pages=''.join(f'<a href="{h(link(l+"/"+route))}">{h(label_fr if fr else label_en)}</a>' for route,label_fr,label_en in internal)
 profiles={entry['id']:entry['url'] for entry in author['links']}
 social=(('Substack',author['profiles'][0]),('Facebook',profiles['facebook']),
         ('Zenodo',profiles['zenodo']),('GitHub','https://github.com/crowleycoofficial-ops'))
 platforms=''.join(f'<a href="{h(href)}">{label}</a>' for label,href in social)
 label='Liens de pied de page' if fr else 'Footer links'
 return f'<footer class="portal-footer"><div><strong>Lux Ferox</strong><p>{h(author["name"])} · {h(config["subtitle"][l])}</p></div><nav class="links" aria-label="{label}">{pages}{platforms}</nav></footer>'

def render_breadcrumb(l,route,title,link):
 if not route:return ''
 fr=l=='fr'
 parent=route.split('/')[0]
 label=next((section['title'][l] for section in sections if section['slug']==parent),None)
 if parent=='news':label='Observatory'
 parents=[('', 'Accueil' if fr else 'Home')]
 if '/' in route and label:parents.append((parent,label))
 if route.startswith('notes/substack/'):
  parents.append(('notes/substack','Substack'))
 steps=''.join(f'<li><a href="{h(link(l+("/"+target if target else "")))}">{h(label)}</a></li>' for target,label in parents)
 return f'<nav class="portal-breadcrumb" aria-label="{"Fil d’Ariane" if fr else "Breadcrumb"}"><ol>{steps}<li aria-current="page">{h(title)}</li></ol></nav>'

def header(l,s,link):
 other='en' if l=='fr' else 'fr'
 nav=navigatio.render(l,s,link)
 brand=public_facade.insignia(l,link,author)
 search_label='Rechercher' if l=='fr' else 'Search'
 language_label='EN · English' if other=='en' else 'FR · Français'
 search_markup=f'<details class="portal-search"><summary>{search_label}</summary>{quaestio.render(l,link)}</details>'
 return (
  f'<header class="portal-header">{brand}{nav}{search_markup}'
  f'<a class="lang" href="{h(link(other+"/"+s))}" lang="{other}" hreflang="{other}" aria-label="{language_label}">{other.upper()}</a></header>'
  f'<script src="{h(link("navigation.js"))}?v={versioned("navigation.js").split("=")[1]}"></script>'
 )

def search_script(link):
 return f'<script defer src="{h(link("quaestio.js"))}?v={versioned("quaestio.js").split("=")[1]}"></script>'

def prepare_rosat_thumbnail():
 # Download the public thumbnail at build time, never in the visitor's browser.
 target=out/'assets'/'interviews'/'sylvia-rosat.jpg'
 source=root/'assets'/'interviews'/'sylvia-rosat.jpg'
 try:
  from PIL import Image
  from io import BytesIO
  if source.is_file():
   raw=source.read_bytes()
  elif target.is_file():
   raw=target.read_bytes()
  elif os.environ.get('GITHUB_ACTIONS')=='true':
   from urllib.request import urlopen
   with urlopen('https://i.ytimg.com/vi/EmfWnshRp88/hqdefault.jpg',timeout=6) as response:
    raw=response.read(1048577)
  else:
   return None
  if len(raw)>1048576:
   raise ValueError('thumbnail exceeds size limit')
  with Image.open(BytesIO(raw)) as image:
   if image.format!='JPEG' or not (320<=image.width<=1920 and 180<=image.height<=1080):
    raise ValueError('unexpected thumbnail format or dimensions')
   image.verify()
  target.parent.mkdir(parents=True,exist_ok=True)
  target.write_bytes(raw)
  return target.relative_to(out).as_posix()
 except Exception as exc:
  print('INTERVIEW_THUMBNAIL_UNAVAILABLE:',type(exc).__name__)
  return None

rosat_thumbnail=prepare_rosat_thumbnail()

def interview_rosat(l,s):
 if s not in ('craft','craft/profile','books/blood-to-spectacle'):
  return ''
 fr=l=='fr'
 heading='Rencontres & Rayonnement' if fr else 'Encounters & Recognition'
 title='Entretien vidéo — Whips Around the World (2026)' if fr else 'Video interview — Whips Around the World (2026)'
 description=('Sylvia Rosat (Silver Whips), artiste suisse de fouet artistique et ancienne détentrice d’un record Guinness établi en 2019, consacre l’épisode 02 de sa série internationale à François Mathieu : histoire du fouet, matériaux, cultures du fouet dans le monde et création d’objets pour le jeu de rôle grandeur nature.' if fr else 'Sylvia Rosat (Silver Whips), Swiss whipcracking artist and former Guinness World Record holder (2019), interviews François Mathieu in episode 02 of her international series: the history of the whip, materials, whip cultures around the world, and making objects for live-action role play.')
 context=({'craft/profile':'Un échange public autour du parcours artisanal et de la transmission des savoir-faire.','books/blood-to-spectacle':'Cet échange prolonge les thèmes historiques, matériels et culturels abordés dans l’ouvrage.'} if fr else {'craft/profile':'A public conversation about craft experience and the transmission of knowledge.','books/blood-to-spectacle':'This conversation complements the historical, material and cultural themes explored in the book.'}).get(s,'')
 context_html=f'<p>{h(context)}</p>' if context else ''
 subtitles='Sous-titres anglais préparés pour la communauté internationale.' if fr else 'English subtitles prepared for the international community.'
 play='Lire l’entretien vidéo' if fr else 'Play the video interview'
 poster=(f'<img src="{h(local(out/l/s,rosat_thumbnail))}" alt="" width="480" height="360" loading="lazy" decoding="async">' if rosat_thumbnail else '')
 poster_label='Entretien vidéo · Épisode 02' if fr else 'Video interview · Episode 02'
 notice='La lecture charge un service externe de YouTube.' if fr else 'Playback loads an external YouTube service.'
 watch='Regarder sur YouTube' if fr else 'Watch on YouTube'
 discover='Découvrir le travail de Sylvia Rosat :' if fr else 'Discover Sylvia Rosat’s work:'
 return (f'<section class="section" id="rencontres-rayonnement"><h2>{h(heading)}</h2><article class="card"><h3>{h(title)}</h3>'
         f'<div class="interview-player" data-rosat-player><a class="interview-poster" href="https://www.youtube.com/watch?v=EmfWnshRp88" target="_blank" rel="noopener" data-rosat-play aria-label="{h(play)}">{poster}<span class="interview-poster-label" aria-hidden="true">{h(poster_label)}<strong>Whips Around the World</strong></span><span class="interview-play-icon" aria-hidden="true"></span></a></div>'
         f'<p class="muted">{h(notice)}</p><p>{h(description)}</p>{context_html}<p>{h(subtitles)}</p>'
         f'<p><a class="button ghost" href="https://www.youtube.com/watch?v=EmfWnshRp88" target="_blank" rel="noopener">{h(watch)}</a></p>'
         f'<p>{h(discover)} <a href="https://www.youtube.com/@silverwhips7085" target="_blank" rel="noopener">Fouet artistique</a> · <a href="https://silverwhips.jimdofree.com" target="_blank" rel="noopener">Silver Whips</a></p></article></section>')

def page(l,s,title,desc,body,schema,share_image=None):
 d=out/l/s; here=url(l,s); urls.append(here)
 link=lambda target:local(d,target)
 alt=title
 key={'':'hero','craft':'workshop','craft/profile':'whip','craft/gallery':'leather','books':'books'}.get(s)
 if key and not share_image:
  photo,variants=home_images[key]
  share_image=variants[-1][0]
  if photo:
   alt=photo['title'][l]
 elif s==acquisitio.ATELIER:
  alt=craft_pages.workshop_photos(craft)['whipmaking']['title'][l]
 body+=interview_rosat(l,s)
 body=codex.reading(l,s,body+authority_paths.render(l,s,related_labels[l],link))
 engine_script=f'<script defer src="{link("assistant-engine.js")}?v={versioned("assistant-engine.js").split("=")[1]}"></script>' if not s else ''
 oculus_scripts=(f'<script defer src="{link("oculus-proof.js")}?v={versioned("oculus-proof.js").split("=")[1]}"></script><script defer src="{link("oculus-cognition.js")}?v={versioned("oculus-cognition.js").split("=")[1]}"></script><script defer src="{link("oculus-console.js")}?v={versioned("oculus-console.js").split("=")[1]}"></script><script defer src="{link("oculus-remote.js")}?v={versioned("oculus-remote.js").split("=")[1]}"></script><script defer src="{link("oculus-guide.js")}?v={versioned("oculus-guide.js").split("=")[1]}"></script>' if not s else '')
 ld=json.dumps({'@context':'https://schema.org','@graph':public_semantics.page_graph(base,l,s,title,desc,schema,person,config,research,org,library_entries if s=='library' else ())},ensure_ascii=False).replace('<','\\u003c')
 social=f'<meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{h(here)}"><meta property="og:type" content="{"book" if s.startswith("books/") else ("article" if s.startswith("notes/") else "website")}"><meta property="og:site_name" content="Lux Ferox"><meta property="og:locale" content="{"fr_FR" if l=="fr" else "en_US"}"><meta name="twitter:card" content="{"summary_large_image" if share_image else "summary"}">'
 social+=f'<meta name="twitter:title" content="{h(title)}"><meta name="twitter:description" content="{h(desc)}">'
 social+=f'<link rel="alternate" type="application/rss+xml" title="Lux Ferox RSS" href="{h(base+"substack-rss.xml")}"><link rel="alternate" type="application/feed+json" title="Lux Ferox JSON Feed" href="{h(base+"substack-feed.json")}">'
 if share_image:
  social+=f'<meta name="twitter:image:alt" content="{h(alt)}">'
  social+=f'<meta property="og:image" content="{h(base+share_image)}"><meta property="og:image:alt" content="{h(alt)}"><meta name="twitter:image" content="{h(base+share_image)}">'
 page_footer=footer(l,link)
 trail=render_breadcrumb(l,s,title,link)
 (d/'index.html').write_text(f'''<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)} | Lux Ferox</title><meta name="description" content="{h(desc)}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"><meta name="theme-color" content="#0F0E0C">{social}<link rel="canonical" href="{h(here)}"><link rel="alternate" hreflang="fr" href="{url('fr',s)}"><link rel="alternate" hreflang="en" href="{url('en',s)}"><link rel="alternate" hreflang="x-default" href="{h(base if not s else url('fr',s))}"><link rel="icon" href="{link('favicon.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{link('style.css')}?v={versioned('style.css').split('=')[1]}"><script type="application/ld+json">{ld}</script><script defer src="{link('app.js')}?v={versioned('app.js').split('=')[1]}"></script>{engine_script}{oculus_scripts}{search_script(link)}</head><body><a class="skip" href="#content">{'Aller au contenu' if l=='fr' else 'Skip to content'}</a>{header(l,s,link)}<main id="content" tabindex="-1">{trail}{body}</main>{page_footer}</body></html>''',encoding='utf-8')
urls.extend(observatorium_pages.publish(root,out,base,header=header,footer=footer,search_script=search_script,breadcrumb=render_breadcrumb))

def external_links(l,groups):
 fr=l=='fr'
 items=[x for x in author['links'] if x['group'] in groups]
 return '<div class="grid">'+''.join(f'<article class="card"><h2><a href="{h(x["url"])}">{h("Substack — profile" if l=="en" and x["id"]=="substack-profile" else x["label"])}</a></h2><p>{h(x["description"][l])}</p></article>' for x in items)+'</div>'
def external_section(l,groups,title):
 return f'<section class="section"><h2>{h(title)}</h2>{external_links(l,groups)}</section>'
def intro(l,title,desc,section=''):
 art=section if section in ('craft','books','research','technology','archives','about') else ''
 attrs=f' data-section-art="{art}"' if art else ''
 return f'<section class="intro"{attrs}><h1>{h(title)}</h1><p>{h(desc)}</p></section>'

def cards(l,items,dir):
 parts=[]
 for x in items:
  art=anatomia.illustration(x["slug"])
  plate=f'<img class="anatomia-vignette" src="{h(local(dir,art))}" alt="" width="360" height="320" loading="lazy" decoding="async">' if art else ''
  parts.append(f'<article class="card{(" anatomia-card" if art else "")}">{plate}<div class="card-copy"><h2><a href="{h(local(dir,l+"/"+x["slug"]))}">{h(x["title"][l])}</a></h2><p>{h(x["description"][l])}</p></div></article>')
 return '<div class="grid">'+''.join(parts)+'</div>'
for l in langs:
 fr=l=='fr'; d=out/l; label='français' if fr else 'English'; subtitle=config['subtitle'][l]
 hero=public_facade.home(l,d,local,author,motto,data['books'],oculus.render(l,preview=bool(a.oculus_preview)),home_images,home_covers)
 hero+=substack_propagatio.latest(l,substack_rows,d,local,conversio.follow(l,author,compact=True))+public_facade.home_contact(l,d,local)
 page(l,'','François Mathieu — Artisanat, livres et recherche' if fr else 'François Mathieu — Craft, books and research',public_facade.description(l),hero,[person,{'@type':'WebSite','name':'Lux Ferox','url':url(l),'inLanguage':l,'publisher':{'@id':identity}},{'@type':'ProfilePage','mainEntity':{'@id':identity},'url':url(l),'inLanguage':l}])
 for x in sections:
  s=x['slug']; d=out/l/s; body=intro(l,x['title'][l],x['description'][l],s)
  if s=='books':
   body+=book_pages.render_catalogue(l,data['books'],d,local)
   body+=f'<p><a class="button ghost" href="{h(local(d,l+"/notes"))}">{"Notes scientifiques et éditoriales" if fr else "Scientific and editorial notes"}</a></p>'
  elif s=='notes':body+=f'<p><a class="button" href="{h(local(d,l+"/notes/lab"))}">{"Laboratoire numérique" if fr else "Digital lab"}</a></p>'+f'<p><a class="button ghost" href="{h(local(d,l+"/notes/substack"))}">Substack ↗</a></p>'+note_pages.render_index(l,notes,data['books'],d,local)
  elif s=='library':body+=library_pages.render(l,library_index,craft,local,d)+technical_library.render(l,local,d)
  elif s=='ai':
   body+=research_pages.hub(l,s,research,local,d)+'<section class="section"><div class="grid">'+''.join(f'<article class="card"><span class="kicker">PUBLIC / READ ONLY</span><h2><a href="{local(d,path)}">{label}</a></h2><p>{desc}</p></article>' for path,label,desc in [('catalogue.json','Catalogue JSON','Bibliographic metadata / Métadonnées bibliographiques'),('llms.txt','llms.txt','Resource index / Index des ressources'),('sitemap.xml','Sitemap XML','Public pages / Pages publiques'),('portal.json','Portal JSON','Identity and navigation / Identité et navigation'),('craft.json','Craft JSON','Museum references and artisan directory / Notices et annuaire'),('craft-history.json','Craft history JSON','Historical dossiers and sources / Dossiers historiques et sources'),('discovery.json','Discovery JSON','Public document index / Index documentaire')])+'</div></section>'+research_pages.oculus_modes(l,d,local)
  elif s=='research':body+=research_pages.overview(l,research,author,d,local)
  elif s=='technology':body+=public_facade.technology_intro(l,d,local)+public_facade.glossary(l,d,local)+research_pages.hub(l,s,research,local,d)+taxonomia.technology(l,craft,d,local)
  elif s=='about':body=intro(l,'François Mathieu',x['description'][l])+humanitas_identity.render(l,d,local,author,config,data['books'])
  elif s=='archives':body+=f'<section class="section"><a class="button" href="{local(d,"catalogue.json")}">Catalogue JSON</a> <a class="button ghost" href="{h(author["profiles"][0])}">Substack ↗</a></section>'+external_section(l,{'archive'},'Ancien site' if fr else 'Former website')
  elif s=='craft':body+=craft_pages.render_home(l,craft,local,d)+discovery.hub(l,local,d)+external_section(l,{'craft'},'Profils de l’atelier' if fr else 'Workshop profiles')
  if s in ('library','archives'):body+=archiva_publica.render(l,archiva_sources,d,local)+archiva_catalogue.nav(l,d,local)
  if s in ('research','library','ai','archives'):body+=substack_propagatio.research_links(l,substack_rows,d,local)
  marketing_titles={
      'books': ('Livres de François Mathieu', 'Books by François Mathieu'),
      'research': ('Publications et recherche indépendante', 'Publications and independent research'),
  }
  page(l,s,marketing_titles[s][0 if fr else 1] if s in marketing_titles else x['title'][l],x['description'][l],body,[person])
 s=archiva_catalogue.ROUTE; d=out/l/s
 title='Archives publiques' if fr else 'Public archives'
 desc='Références administratives officielles et originaux autorisés.' if fr else 'Official administrative references and admitted originals.'
 page(l,s,title,desc,intro(l,title,desc)+archiva_catalogue.render(l,archiva_catalogue_data,d,local),[{'@type':'CollectionPage','name':title,'url':url(l,s),'inLanguage':l}])
 for t in craft['trades']:
  s='craft/'+t['slug']; d=out/l/s; title,desc=craft_seo.metadata(l,t)
  portfolio=t.get('portfolio',[])
  share=portfolio[0]['_seo']['path'] if portfolio else None
  page(l,s,title,desc,intro(l,title,desc)+craft_seo.trade_intro(l,t,d,local)+(commercia.dossier_link(l,d,local)+whip_editorial.topic_links(l,d,local) if t['slug']=='whipmaking' else '')+craft_pages.render_portfolio(l,craft,root,out,d,local,t['slug'])+craft_pages.render_dossier(l,t['slug'],history)+(f'<section class="section"><h2>{"Pour approfondir" if fr else "Further reading"}</h2><p>{"François Mathieu, Du sang au spectacle : Le fouet, de la domination à l’artisanat (2026)." if fr else "François Mathieu, From Blood to Spectacle: The Whip, from Domination to Craft (2026)."}</p><a class="button ghost" href="{local(d,l+"/books/blood-to-spectacle")}">{"Consulter la fiche de l’ouvrage" if fr else "View the book record"}</a></section>' if t['slug']=='whipmaking' else '')+craft_pages.render_trade(l,t,craft)+taxonomia.related(l,t['slug'],craft,d,local,discovery.RELATIONS),[person,{'@type':'CollectionPage','url':url(l,s),'name':title,'description':desc,'inLanguage':l,'author':{'@id':identity},'about':{'@type':'Thing','@id':url('fr',s)+'#topic','name':t['title'][l]}}],share)
 s=craft_heritage.INDEX; d=out/l/s
 title='Fiches patrimoniales des réalisations' if fr else 'Portfolio heritage records'
 desc='Notices photographiques bilingues, légendes originales et provenance numérique.' if fr else 'Bilingual photographic records, original captions and digital provenance.'
 page(l,s,title,desc,intro(l,title,desc)+craft_heritage.render_index(l,heritage,craft,d,local),[person,{'@type':'CollectionPage','name':title,'url':url(l,s),'inLanguage':l}])
 for r in heritage['records']:
  s=r['route']; d=out/l/s; title=craft_heritage.title(l,r); desc=r['description'][l]
  page(l,s,title,desc,intro(l,title,desc)+craft_heritage.render(l,r,d,local)+(conversio.related_book(l,next(b for b in data['books'] if b['slug']=='blood-to-spectacle'),d,local,'related-photo') if r['category']=='whipmaking' else ''),craft_heritage.schema(l,r,base,person),r['photos'][0]['path'])
 for x in whip_editorial.PAGES:
  s=x['slug']; d=out/l/s; title=x['title'][l]; desc=x['description'][l]
  page(l,s,title,desc,intro(l,title,desc)+whip_editorial.render(l,x,d,local),[person,{'@type':'WebPage','name':title,'description':desc,'url':url(l,s),'inLanguage':l,'about':{'@id':identity}}])
 s=living_heritage.INDEX; d=out/l/s
 title='Patrimoine vivant et transmission' if fr else 'Living heritage and transmission'
 desc=living['scope'][l]
 page(l,s,title,desc,intro(l,title,desc)+living_heritage.render_index(l,living,d,local),[person,{'@type':'CollectionPage','name':title,'url':url(l,s),'inLanguage':l}])
 for x in living['dossiers']:
  s=living_heritage.INDEX+'/'+x['slug']; d=out/l/s
  title=x['title'][l]; desc=x['summary'][l]
  page(l,s,title,desc,intro(l,title,desc)+living_heritage.render(l,x,d,local,related_labels[l]),[person,{'@type':'Article','headline':title,'description':desc,'url':url(l,s),'inLanguage':l,'identifier':x['id'],'dateModified':x['updated'],'publisher':{'@type':'Organization','name':'Lux Ferox'},'citation':[{'@type':'CreativeWork','name':a['title'],'url':a['url']} for a in x['sources']]}])
 s='craft/profile'; d=out/l/s
 title='L’atelier et le parcours' if fr else 'Workshop and background'
 desc='François Mathieu : forge, sellerie, polissage joaillier, patrimoine vivant, numismatique et recherche indépendante.' if fr else 'François Mathieu: blacksmithing, saddlery, jewellery polishing, living heritage, numismatics and independent research.'
 page(l,s,title,desc,intro(l,title,desc)+craft_profile.render(l,profile,d,local)+'<p>'+commercia.link(l,d,local,'craft/whipmaking/atelier',commercia.tr(l,'Fabrication de fouets à Lyon','Whipmaking in Lyon'))+'</p>',[person,{'@type':'ProfilePage','mainEntity':{'@id':identity},'url':url(l,s),'inLanguage':l}])
 s='craft/contact'; d=out/l/s
 title='Contact'
 desc='Questions documentaires, presse, interventions culturelles et droits de réutilisation. Informations sur la disponibilité de l’atelier.' if fr else 'Documentary enquiries, press, cultural events and reuse rights. Workshop availability information.'
 page(l,s,title,desc,intro(l,title,desc)+craft_seo.contact(l,author,d,local),[person,{'@type':'ContactPage','url':url(l,s),'inLanguage':l,'about':{'@id':identity}}])
 for s in commercia.ROUTES:
  d=out/l/s; title,desc,body=commercia.render(l,s,d,local)
  share=None
  if s==acquisitio.ATELIER:
   featured=craft_pages.workshop_photos(craft)['whipmaking']
   share=featured['_seo']['path']
   image=craft_seo.image_markup(l,featured,d,local,responsive=True)
   body=acquisitio.workshop(l,d,local,featured,image,home_images['whip'])+body
  page(l,s,title,desc,intro(l,title,desc)+body,[person,{'@type':'WebPage','url':url(l,s),'name':title,'description':desc,'inLanguage':l,'about':{'@id':identity}}],share)
 # Preserve old saddlery URLs and historical citation fragments without a duplicate craft entry.
 legacy=out/l/'craft/saddlery'; legacy.mkdir(parents=True,exist_ok=True)
 legacy_fragments={"history-saddlery-1":"history-leatherwork-11","history-saddlery-2":"history-leatherwork-12","history-saddlery-3":"history-leatherwork-13","history-saddlery-4":"history-leatherwork-14","history-saddlery-5":"history-leatherwork-15","history-saddlery-6":"history-leatherwork-16","history-saddlery-7":"history-leatherwork-17","history-saddlery-8":"history-leatherwork-18","history-saddlery-9":"history-leatherwork-19","history-saddlery-10":"history-leatherwork-20","history-saddlery-11":"history-leatherwork-21","history-saddlery-ref-1":"history-leatherwork-ref-17","history-saddlery-ref-2":"history-leatherwork-ref-18","history-saddlery-ref-3":"history-leatherwork-ref-19","history-saddlery-ref-4":"history-leatherwork-ref-20","history-saddlery-ref-5":"history-leatherwork-ref-21","history-saddlery-ref-6":"history-leatherwork-ref-22","history-saddlery-ref-7":"history-leatherwork-ref-23","history-saddlery-ref-8":"history-leatherwork-ref-24","history-saddlery-ref-9":"history-leatherwork-ref-25","history-saddlery-ref-10":"history-leatherwork-ref-26","history-saddlery-ref-11":"history-leatherwork-ref-27","history-saddlery-ref-12":"history-leatherwork-ref-28","history-saddlery-ref-13":"history-leatherwork-ref-29","history-saddlery-ref-14":"history-leatherwork-ref-30","history-saddlery-ref-15":"history-leatherwork-ref-31","history-saddlery-ref-16":"history-leatherwork-ref-16","history-saddlery-ref-17":"history-leatherwork-ref-32"}
 target='../leatherwork/'
 label='Sellerie et maroquinerie' if fr else 'Saddlery and leather goods'
 script='const fragments='+json.dumps(legacy_fragments)+';const hash=location.hash.slice(1);location.replace("../leatherwork/"+(hash?"#"+(Object.hasOwn(fragments,hash)?fragments[hash]:hash):""));'
 (legacy/'index.html').write_text(f'<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{h(label)} | Lux Ferox</title><link rel="canonical" href="{url(l,"craft/leatherwork")}"><script>{script}</script></head><body><h1>{h(label)}</h1><p><a href="{target}">{h(label)}</a></p></body></html>',encoding='utf-8')
 for old_anchor,new_anchor in legacy_fragments.items():
  assert 'id="'+new_anchor+'"' in (out/l/'craft/leatherwork/index.html').read_text(),(old_anchor,new_anchor)
 for slug, title, desc, extra in [('history','Histoire des métiers' if fr else 'Craft history','Collections et archives' if fr else 'Collections and archives',craft_pages.render_history(l,craft)),('gallery','Galerie des réalisations' if fr else 'Portfolio','Photographies originales de l’atelier.' if fr else 'Original workshop photography.',craft_pages.render_gallery_index(l,craft,out/l/'craft/gallery',local))]:
  page(l,'craft/'+slug,title,desc,intro(l,title,desc)+extra,[person])
 for t in craft_pages.portfolio_packs.gallery_categories(craft):
  if not t.get('portfolio'): continue
  s='craft/gallery/'+t['slug']; d=out/l/s
  title=craft_pages.gallery_title(l,t)
  title+=(' — galerie de François Mathieu' if fr else ' — François Mathieu’s portfolio')
  desc=f"{title} : {len(t['portfolio'])} "+('photographies originales et légendes documentaires.' if fr else 'original photographs and documentary captions.')
  if t['slug']=='whipmaking':
   count=len(t['portfolio'])
   desc=(f'{count} photographies de François Mathieu, artisan whipmaker à Lyon. Bullwhip en paracorde, étui au loup et détails du tressage, avec fiches des pièces.' if fr else f'{count} photographs from François Mathieu’s workshop in Lyon, France. Explore a paracord bullwhip, a wolf motif case and braid details with individual records.')
  back=f'<p><a class="button ghost" href="{h(local(d,l+"/craft/gallery"))}">{"← Toutes les galeries" if fr else "← All galleries"}</a></p>'
  page(l,s,title,desc,intro(l,title,desc)+back+('<p>'+commercia.link(l,d,local,'craft/whipmaking/atelier',commercia.tr(l,'Fabrication de fouets à Lyon','Whipmaking in Lyon'))+'</p>' if t['slug']=='whipmaking' else '')+craft_pages.render_portfolio(l,craft,root,out,d,local,t['slug'])+(conversio.related_book(l,next(b for b in data['books'] if b['slug']=='blood-to-spectacle'),d,local,'related-gallery') if t['slug']=='whipmaking' else '')+back,craft_seo.gallery_schema(l,t,base,person),t['portfolio'][0]['_seo']['path'])
 for slug, meta in discovery.ROUTES.items():
  s='craft/'+slug; d=out/l/s; title=meta[0 if fr else 1]; desc=meta[2 if fr else 3]
  page(l,s,title,desc,intro(l,title,desc)+discovery.render(l,slug,craft,idx,local,d),[person])
 for s in research_pages.routes(research):
  d=out/l/s
  if s in research_pages.ROUTES:
   meta=research_pages.ROUTES[s]; title=meta[0 if fr else 1]; desc=meta[2 if fr else 3]
  else:
   p=next(p for p in research['projects'] if s.endswith('/'+p['id'])); title=p['name']; desc=p['description'][l]
  body=research_pages.render(l,s,research,public_index,local,d)
  if s=='ai/data':body+=technical_library.render_batch(l,local,d)
  page(l,s,title,desc,intro(l,title,desc)+body,[person])
 s='notes/substack'; d=out/l/s
 title='Publications Substack' if fr else 'Substack publications'
 desc='Articles et analyses de François Mathieu, notices issues du RSS public.' if fr else 'Articles and analysis by François Mathieu, records from the public RSS feed.'
 page(l,s,title,desc,intro(l,title,desc)+f'<p><a class="button ghost" href="{h(substack_pages.SOURCE)}">Substack ↗</a></p>'+f'<p><a class="button ghost" href="{h(local(d,l+"/notes/substack/bibliotheca"))}">BIBLIOTHECA</a></p>'+f'<p><a class="button ghost" href="{h(local(d,l+"/notes/substack/convergentia"))}">CONVERGENTIA</a></p>'+substack_propagatio.new_links(l,substack_rows)+substack_propagatio.feed_links(l,d,local)+substack_propagatio.topic_links(l,substack_topics,d,local)+substack_index.render_index(l,substack_rows,d,local)+conversio.follow(l,author),[{'@type':'CollectionPage','name':title,'url':url(l,s),'inLanguage':l}])
 s='notes/substack/bibliotheca'; d=out/l/s
 title='Bibliothèque des références Substack' if fr else 'Substack reference library'
 desc='Identifiants, provenance et liens documentaires.' if fr else 'Identifiers, provenance and documentary links.'
 dataset={'@type':'Dataset','name':title,'description':desc,'url':url(l,s),'creator':{'@id':identity},'distribution':{'@type':'DataDownload','encodingFormat':'application/json','contentUrl':base+'substack-bibliotheca.json'}}
 breadcrumb={'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Lux Ferox','item':url(l)},{'@type':'ListItem','position':2,'name':'Substack','item':url(l,'notes/substack')},{'@type':'ListItem','position':3,'name':title,'item':url(l,s)}]}
 page(l,s,title,desc,intro(l,title,desc)+substack_bibliotheca.render(l,bibliotheca,d,local),[person,{'@type':'CollectionPage','name':title,'url':url(l,s),'inLanguage':l,'mainEntity':dataset},breadcrumb])
 s='notes/substack/convergentia'; d=out/l/s
 title='Convergence documentaire' if fr else 'Documentary convergence'
 desc='Rapprochement des notices, identifiants et éditions entre plateformes.' if fr else 'Cross-platform records, identifiers and editions.'
 page(l,s,title,desc,intro(l,title,desc)+substack_convergentia.render(l,substack_convergence,d,local),[{'@type':'CollectionPage','name':title,'url':url(l,s),'inLanguage':l,'mainEntity':{'@type':'Dataset','name':title,'description':desc,'distribution':{'@type':'DataDownload','encodingFormat':'application/json','contentUrl':base+'substack-convergentia.json'}}}])
 for k,group in substack_topics.items():
  s=substack_propagatio.route(k); d=out/l/s
  label=substack_index.TOPICS[k][0 if fr else 1]
  title=label+' — '+('Articles de François Mathieu' if fr else 'Articles by François Mathieu')
  desc=(f'{len(group)} publications classées par thème dans le corpus Lux Ferox.' if fr else f'{len(group)} thematic publications in the Lux Ferox corpus.')
  items=[{'@type':'ListItem','position':i,'url':row['url'],'name':row['title']} for i,row in enumerate(group,1)]
  page(l,s,title,desc,intro(l,title,desc)+substack_propagatio.render_topic(l,k,group,d,local),[person,{'@type':'CollectionPage','name':title,'description':desc,'url':url(l,s),'inLanguage':l,'mainEntity':{'@type':'ItemList','itemListElement':items}}])
 for article,row in zip(substack,substack_rows):
  s=substack_pages.route(article); d=out/l/s
  title=article['title']; desc=substack_pages.description(article)
  schema={'@type':'WebPage','name':title,'url':url(l,s),'inLanguage':l,'mainEntity':{'@type':'BlogPosting','headline':title,'url':article['url'],'author':{'@id':identity}}}
  if article['date']:schema['mainEntity']['datePublished']=article['date']
  if erratum:=article.get('erratum'):
   desc=erratum['text'][l]
   schema['mainEntity']['correction']={'@type':'CorrectionComment','text':desc,'datePublished':erratum['date'],
    'url':url(l,s)+'#erratum-'+erratum['id'],'citation':[source['url'] for source in erratum['sources']]}
  schema['mainEntity']['keywords']=[substack_index.TOPICS[k][0 if fr else 1] for k in row['topics']]
  schema['mainEntity']['mentions']=[{'@type':'CreativeWork','url':ref['url']} for ref in row['references'] if ref['kind'] in ('doi','zenodo','ssrn','arxiv')]
  schema['relatedLink']=[url(l,'notes/substack/bibliotheca'),*[url(l,'books/'+slug) for slug in row['related_books']]]
  page(l,s,title,desc,editorial_language.intro(l,article,row,substack_by_url)+substack_pages.render_article(l,article,d,local,substack_media.rewrite(substack_bodies.get(article['id']),substack_media_map,d,local),row=row)+substack_index.related(l,row,d,local,research,data['books'])+substack_propagatio.article_topics(l,row,substack_topics,d,local),[schema])
  # Both interfaces show the same original article; prefer the original publisher as canonical.
  target=d/'index.html'; markup=target.read_text(encoding='utf-8')
  markup=markup.replace(f'<link rel="canonical" href="{h(url(l,s))}">',f'<link rel="canonical" href="{h(article["url"])}">')
  markup=re.sub(r'<link rel="alternate" hreflang="(?:fr|en|x-default)"[^>]+>','',markup)
  target.write_text(markup,encoding='utf-8')
 s='notes/lab'; d=out/l/s
 title='Laboratoire numérique' if fr else 'Digital laboratory'
 desc='Bancs de calcul reproductibles, entrées et résultats de référence.' if fr else 'Reproducible computational checks, inputs and reference results.'
 page(l,s,title,desc,intro(l,title,desc)+lab_cases.render(l,lab_report,notes,d,local),[person])
 for n in notes['notes']:
  s='notes/'+n['slug']; d=out/l/s
  b=next(b for b in data['books'] if b['slug']==n['book'])
  body,schema=note_pages.render(l,n,b,notes,d,local,url,base,related_labels[l])
  page(l,s,n['title'][l],n['description'][l],intro(l,n['title'][l],n['description'][l])+body+conversio.related_book(l,b,d,local,'editorial-note'),[schema])
 for b in data['books']:
  s='books/'+b['slug']; d=out/l/s
  body, schema=book_pages.render_book(l,b,d,local,url,identity)
  title=b['title'][l]+(' — '+b['subtitle'][l] if b.get('subtitle') else '')
  breadcrumb={'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Lux Ferox','item':url(l)},{'@type':'ListItem','position':2,'name':'Livres' if fr else 'Books','item':url(l,'books')},{'@type':'ListItem','position':3,'name':title,'item':url(l,s)}]}
  authorline=f'<p class="muted">{"Auteur" if fr else "Author"} : <a href="{h(local(d,l+"/about"))}">{h(author["name"])}</a></p>'
  page(l,s,title,b.get('seo_description',b['description'])[l],intro(l,title,b['description'][l])+authorline+body+substack_propagatio.reciprocal(l,substack_rows,d,local,b['slug']),[person,schema,breadcrumb],b.get('_published_covers',{}).get(l))
(out/'404.html').write_text(f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="theme-color" content="#0F0E0C"><title>404 — Page introuvable | Lux Ferox</title><link rel="icon" href="{base}favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{base}style.css?v={versioned('style.css').split('=')[1]}"></head><body><a class="skip" href="#content">Aller au contenu</a><header><a class="brand" href="{base}fr/"><span class="mark">✶</span>LUX FEROX</a><a class="lang" href="{base}en/">EN</a></header><main id="content" class="gateway"><span class="kicker">ERREUR 404 / PAGE NOT FOUND</span><h1>Cette page n’existe plus.</h1><p>Le portail reste accessible par ses quatre parcours principaux.</p><div class="actions"><a class="button" href="{url('fr')}">Accueil</a><a class="button ghost" href="{url('fr','craft')}">Atelier</a><a class="button ghost" href="{url('fr','books')}">Livres</a><a class="button ghost" href="{url('fr','research')}">Recherche</a></div><p><a href="{url('en')}">English homepage</a></p></main><footer><strong>LUX FEROX</strong><a href="{url('fr','craft/contact')}">Contact</a></footer></body></html>''',encoding='utf-8')
(out/'index.html').write_text(public_facade.gateway(base,url,versioned('style.css').split('=')[1],public_semantics.gateway_graph(base,person,config,org)),encoding='utf-8')
for f in ['catalogue.json','portal.json','craft.json','craft-history.json','research.json','notes.json']:(out/f).write_bytes((root/f).read_bytes())
(out/'llms.txt').write_text('# Lux Ferox\n\nIndependent bilingual portal by François Mathieu: craft heritage, bibliography, independent research and experimental software. Public data only. Published book records link to external distributors; the site has no checkout. Research records distinguish author-reported findings from independent verification. Software test results are not empirical validation. Use the technical library for approved PDFs and the data manifest for integrity, not authenticity. The full human-readable entry points are below.\n\n## Human-readable sections\n\n- [FR — Atelier et patrimoine]('+url('fr','craft')+')\n- [EN — Craft heritage]('+url('en','craft')+')\n- [FR — Publications]('+url('fr','research/publications')+')\n- [EN — Publications]('+url('en','research/publications')+')\n- [FR — Bibliothèque]('+url('fr','library')+')\n- [EN — Library]('+url('en','library')+')\n- [FR — MINERS evidence]('+url('fr','miners')+')\n- [EN — MINERS evidence]('+url('en','miners')+')\n\n- [FR — Assistant documentaire]('+url('fr','ai/assistant')+')\n- [EN — Documentary assistant]('+url('en','ai/assistant')+')\n- [FR — Explorateur]('+url('fr','ai/explorer')+')\n- [EN — Explorer]('+url('en','ai/explorer')+')\n\n## Machine-readable resources\n\n- [Catalogue]('+base+'catalogue.json)\n- [Portal]('+base+'portal.json)\n- [Editorial notes]('+base+'notes.json)\n- [Digital laboratory results]('+base+'lab-results.json)\n- [Digital laboratory source]('+base+'lab-cases.py)\n- [Craft heritage and directory]('+base+'craft.json)\n- [Craft history dossiers]('+base+'craft-history.json)\n- [Portfolio heritage records]('+base+'craft-portfolio.json)\n- [Public professional profile]('+base+'craft-profile.json)\n- [Living heritage dossiers]('+base+'craft-living-heritage.json)\n- [Living heritage structural audit]('+base+'craft-heritage-audit.json)\n- [Discovery index]('+base+'discovery.json)\n- [Research register]('+base+'research.json)\n- [Library catalogue]('+base+'library.json)\n- [Public cross-domain index]('+base+'public-index.json)\n- [Extractive assistant corpus]('+base+'assistant-corpus.json)\n- [Data integrity manifest]('+base+'data-manifest.json)\n- [FR]('+url('fr')+')\n- [EN]('+url('en')+')\n',encoding='utf-8')
for l in langs:
 (out/l/'miners').mkdir(parents=True,exist_ok=True)
 source=(root/l/'miners'/'index.html').read_text(encoding='utf-8')
 body=source.split('<main>',1)[1].split('</main>',1)[0]
 body+=archiva_catalogue.nav(l,out/l/'miners',local)+f'<p><a href="{h(local(out/l/"miners","archiva-publica-exchange.json"))}">ARCHIVA PUBLICA · JSON</a></p>'
 body+=f'<section class="section"><h2>Substack / corpus éditorial</h2><p><a href="{h(local(out/l/"miners","substack-miners.json"))}">MINERS · JSON</a> · <a href="{h(local(out/l/"miners",l+"/notes/substack"))}">Substack</a></p></section>'
 page(l,'miners','MINERS','MAGNUM OPUS v22.0',body,[{'@type':'WebPage','url':url(l,'miners'),'inLanguage':l}])
with (out/'llms.txt').open('a',encoding='utf-8') as stream:
 stream.write('\n## Substack editorial records\n- [FR]('+url('fr','notes/substack')+')\n- [EN]('+url('en','notes/substack')+')\n- [JSON]('+base+'substack.json)\n- [Corpus]('+base+'substack-corpus.json)\n- [MINERS exchange]('+base+'substack-miners.json)\n- [Media manifest]('+base+'substack-media.json)\n- [Bibliotheca]('+base+'substack-bibliotheca.json)\n- [Convergentia]('+base+'substack-convergentia.json)\n- [RSS]('+base+'substack-rss.xml)\n- [JSON Feed]('+base+'substack-feed.json)\n- [Propagation audit]('+base+'substack-propagatio.json)\n- [Perfectio integrity report]('+base+'substack-perfectio.json)\n')
 for l in langs:
  for k in substack_topics:
   stream.write('- ['+substack_index.TOPICS[k][0 if l=='fr' else 1]+']('+url(l,substack_propagatio.route(k))+')\n')
note_pages.audit(out,notes,data['books'],lab_report,public_index,assistant_corpus,urls,base)
craft_heritage.audit(out,heritage,urls,base)
living_heritage.audit(out,living,urls,base)
whip_editorial.audit(out,urls,base)
commercia.audit(out,urls,base,data['books'])
conversio.audit(out,base,data['books'],notes,heritage)
navigatio.audit(out,urls,base)
public_facade.audit(out)
acquisitio.audit(out,base,data['books'])
for l in langs:quaestio.publish(l,out,urls,base,public_index,assistant_corpus,library_index,archiva_catalogue_data)
substack_propagatio.audit(out,base,substack_rows,substack_topics)
substack_perfectio.audit(root,out,substack_bodies)
editorial_language.audit(out,base,substack_rows,data['books'],author)
if os.environ.get('OCULUS_DENSE_INDEX'):
 import oculus_dense_release
 oculus_dense_release.install(out,os.environ['OCULUS_DENSE_INDEX'])
archiva_final.publish(root,out)
research_pages.manifest(out,idx['version'])
library_pages.validate(out,library_index)
for p in assistant_corpus['passages']:
 for l in langs:
  target=out/l/p['route']/'index.html'
  assert target.exists(),p['id']
  if p['anchor']:assert 'id="'+p['anchor']+'"' in target.read_text(),(p['id'],l)
print(f'PASS: {len(assistant_corpus["passages"])} documentary passages with bilingual citation targets.')
ns='http://www.sitemaps.org/schemas/sitemap/0.9'; ET.register_namespace('',ns); tree=ET.Element('{'+ns+'}urlset')
image_ns='http://www.google.com/schemas/sitemap-image/1.1'; ET.register_namespace('image',image_ns)
gallery_images={url(l,'craft/gallery/'+t['slug']):[base+a['_seo']['path'] for a in t['portfolio']] for l in langs for t in craft_pages.portfolio_packs.gallery_categories(craft) if t.get('portfolio')}
record_images={url(l,r['route']):[base+a['path'] for a in r['photos']] for l in langs for r in heritage['records']}
assert not set(gallery_images)&set(record_images)
image_pages={**gallery_images,**record_images}
for u in [base]+urls:
 if '/notes/substack/substack-' in u:continue  # syndicated copies canonicalize to the original
 entry=ET.SubElement(tree,'{'+ns+'}url'); ET.SubElement(entry,'{'+ns+'}loc').text=u
 for img in image_pages.get(u,[]):
  ET.SubElement(ET.SubElement(entry,'{'+image_ns+'}image'),'{'+image_ns+'}loc').text=img
# Contact and craft project pages must remain crawlable in both languages.
for l in langs:
 for route in ('craft/contact','craft/leatherwork','craft/jewellery','craft/engraving','craft/sculpture'):
  expected=url(l,route)
  assert expected in urls,(l,route)
  html=(out/l/route/'index.html').read_text(encoding='utf-8')
  assert f'<link rel="canonical" href="{expected}">' in html,(l,route,'canonical')
  for other_lang in langs:
   assert f'<link rel="alternate" hreflang="{other_lang}" href="{url(other_lang,route)}">' in html,(l,route,other_lang)
  assert 'name="robots" content="noindex"' not in html,(l,route,'noindex')
print('PASS: bilingual craft enquiry and project indexing checks.')
assert all(u in urls for u in image_pages)
print(f'PASS: {sum(map(len,image_pages.values()))} image sitemap associations.')
ET.ElementTree(tree).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True); (out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n');(out/'.nojekyll').touch()
substack_propagatio.audit_sitemap(out/'sitemap.xml',base,substack_topics)
import patrimonium
patrimonium.audit(out,base,heritage,gallery_images,record_images)
shutil.copytree(root/'artifex'/'cognitio',out/'cognitio',dirs_exist_ok=True)
import subprocess,sys
memoria_dir=out/'memoria'; memoria_dir.mkdir(exist_ok=True)
for name in ('index.html','engine.js','ui.js'):
 shutil.copyfile(root/'artifex'/'memoria'/name,memoria_dir/name)
subprocess.run([sys.executable,str(root/'artifex'/'memoria'/'build_index.py'),str(memoria_dir)],check=True)
semantica_dir=out/'semantica'; semantica_dir.mkdir(exist_ok=True)
for name in ('index.html','engine.js','ui.js'):
 shutil.copyfile(root/'artifex'/'semantica'/name,semantica_dir/name)
subprocess.run([sys.executable,str(root/'artifex'/'semantica'/'build_graph.py'),str(memoria_dir),str(semantica_dir)],check=True)
synthesis_dir=out/'synthesis'; synthesis_dir.mkdir(exist_ok=True)
for name in ('index.html','engine.js','ui.js'):
 shutil.copyfile(root/'artifex'/'synthesis'/name,synthesis_dir/name)
expansio_dir=out/'expansio'; expansio_dir.mkdir(exist_ok=True)
for name in ('index.html','observatory.js'):
 shutil.copyfile(root/'artifex'/'expansio'/name,expansio_dir/name)
subprocess.run([sys.executable,str(root/'artifex'/'expansio'/'build_snapshot.py'),str(memoria_dir),str(semantica_dir),str(expansio_dir)],check=True)
subprocess.run([sys.executable,str(root/'artifex'/'convergentia'/'exchange.py'),str(out/'convergentia')],check=True)
critica_dir=out/'critica'; critica_dir.mkdir(exist_ok=True)
for name in ('index.html','ui.js'):
 shutil.copyfile(root/'artifex'/'critica'/name,critica_dir/name)
subprocess.run([sys.executable,str(root/'artifex'/'critica'/'qualify.py'),str(expansio_dir/'memory'),str(out/'convergentia'),str(critica_dir)],check=True)
subprocess.run([sys.executable,str(root/'artifex'/'dialectica'/'build_cases.py'),str(expansio_dir/'memory'),str(critica_dir),str(out/'dialectica')],check=True)
subprocess.run([sys.executable,str(root/'artifex'/'episteme'/'ledger.py'),str(expansio_dir/'memory'),str(out/'dialectica'),str(out/'episteme')],check=True)
subprocess.run([sys.executable,str(root/'artifex'/'logica'/'logic.py'),str(out/'episteme'),str(out/'logica')],check=True)
subprocess.run([sys.executable,str(root/'artifex'/'inferentia'/'infer.py'),str(out/'logica'),str(out/'inferentia')],check=True)
subprocess.run([sys.executable,str(root/'artifex'/'orchestratio'/'dashboard.py'),str(out),str(out/'orchestratio')],check=True)
subprocess.run([sys.executable,str(root/'artifex'/'consummatio'/'release.py'),str(out),str(out/'consummatio')],check=True)
# Pinterest domain ownership verification on every generated HTML page.
pinterest_verify = '<meta name="p:domain_verify" content="c461864c500d39bdabf20f588abf63af"/>'
for html_file in out.rglob('*.html'):
 page = html_file.read_text(encoding='utf-8')
 if '<head>' in page and 'name="p:domain_verify"' not in page:
  html_file.write_text(page.replace('<head>', '<head>' + pinterest_verify, 1), encoding='utf-8')
for f in out.rglob('*.html'):
 for ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>',f.read_text(),re.S):json.loads(ld)
 for link in re.findall(r'(?:href|src)="([^"]+)"',f.read_text()):
  if not link.startswith(('https://','mailto:','#')):assert (f.parent/link.split('#',1)[0].split('?',1)[0]).exists(),(f,link)
print(f'PASS: {len(urls)+1} HTML pages, relative links, JSON-LD parsing, ISBN checksums.')

oculus.selftest()
integratio.audit(out)
taxonomia.audit(out,craft)
# Audit the actual final tree on every build, including scheduled production builds.
from audit_generated_inventory import classify as classify_inventory
inventory=classify_inventory(out,base)
print('INDEXATIO_INVENTORY',json.dumps({k:v for k,v in inventory.items() if k!='excluded'},ensure_ascii=False))
if inventory['findings']:
 raise RuntimeError('INDEXATIO: generated sitemap contract failed')
# Release proof binds the exact generated artifact to the CI revision.
release_paths=['index.html','fr/index.html','en/index.html','fr/notes/substack/substack-e6a5a63c376ff510e4d4/index.html','en/notes/substack/substack-e6a5a63c376ff510e4d4/index.html','style.css','app.js','oculus-proof.js','assistant-ui.js','catalogue.json','research.json','technical-library/index.json','oculus-console.js','oculus-remote.js','oculus-guide.js','oculus-cognition.js','assistant-engine.js','assistant-corpus.json','cognitio/dialogue-worker.js','cognitio/intelligentia.js','cognitio/dense-engine.js','cognitio/dense-worker.js','data-manifest.json','substack-corpus.json','substack-miners.json','substack-media.json','substack-bibliotheca.json','substack-convergentia.json','substack-rss.xml','substack-feed.json','substack-propagatio.json','substack-perfectio.json','archiva-publica-sources.json','archiva-publica-provenance.json','archiva-publica-acquisition.json','archiva-publica-catalogue.json','archiva-publica-exchange.json','archiva-publica-final.json','archiva-catalogue.js','fr/archives/publica/index.html','en/archives/publica/index.html','sitemap.xml','fr/notes/substack/index.html','en/notes/substack/index.html']
release_paths.extend(['quaestio.js','navigation.js','quaestio-fr.json','quaestio-en.json','robots.txt','craft-portfolio.json','patrimonium-report.json','conversio-report.json'])
release_paths.append(indexnow_key_file)
release_paths.extend(f'{l}/{route}/index.html' for l in langs for route in ('craft','books','library','research','technology','archives','about','books/daemon'))
# PERFECTIO: bind the actual home illustrations and catalogue covers to the
# deployed release, not merely their HTML and CSS references.
home_art=['hero-forge.webp','hero-cabinet.webp','hero-texture.webp','lux-ferox-insignia.webp',*[name for name,_ in public_facade.HOME_FR_CARD_ART.values()]]
assert len(home_art)==10 and len(set(home_art))==10
for name in home_art:
 path='assets/home-fr/'+name
 assert (out/path).read_bytes()==(root/path).read_bytes(),path
 release_paths.append(path)
release_paths.extend(home_assets)
if rosat_thumbnail:release_paths.append(rosat_thumbnail)
release_paths.extend(p.relative_to(out).as_posix() for p in sorted((out/'assets/fonts').glob('*.woff2')))
for book in data['books']:
 for l in langs:
  path=book.get('_published_covers',{}).get(l)
  if path:
   assert hashlib.sha256((out/path).read_bytes()).hexdigest()==book['covers'][l]['sha256'],path
   release_paths.append(path)
release_paths.extend(['episteme/ledger.json','episteme/manifest.json'])
release_paths.extend(
 f'{lang}/notes/substack/{article_id}/index.html'
 for article_id in substack_errata.ERRATA
 for lang in langs
 if (out/f'{lang}/notes/substack/{article_id}/index.html').is_file()
)
release_paths=list(dict.fromkeys(release_paths))
print('PERFECTIO_ASSETS_PASS',len(home_art),'home assets; bilingual catalogue covers bound to release.')
if (out/'dense-index/manifest.json').exists():release_paths.extend(['dense-index/manifest.json','dense-index/vectors.i8'])
(out/'site-release.json').write_text(json.dumps({'schema':'lf.site.release.v1','commit':os.environ.get('GITHUB_SHA','local-build'),'files':{p:hashlib.sha256((out/p).read_bytes()).hexdigest() for p in release_paths}},indent=2)+'\n',encoding='utf-8')
