"""Static bilingual discovery layer for the public heritage corpus."""
from html import escape as h
import json
from urllib.parse import urlsplit
ROUTES={
 'convergence':('Convergence technologique','Technological convergence','Ontologie des compétences et liens documentaires.','Competency ontology and documentary links.'),
 'search':('Recherche documentaire','Document search','Rechercher dans les dossiers publics.','Search public dossiers.'),
 'bibliography':('Bibliographie','Bibliography','Sources et renvois aux articles.','Sources and article references.'),
 'collections':('Collections muséales','Museum collections','Notices patrimoniales et droits.','Heritage records and rights.'),
 'timeline':('Chronologie','Timeline','Repères historiques documentés.','Documented historical milestones.'),
 'atlas':('Atlas historique','Historical atlas','Lieux et régions des études de cas.','Places and regions in the case studies.'),
 'index':('Index des métiers et des artisans','Craft and artisan index','Profils documentaires et liens entre métiers.','Documentary profiles and craft relationships.')
}
# Each landmark refers to an existing section by a unique French title fragment.
LANDMARKS=[
 ('metalwork','Douroula',-750,'VIIIe s. av. n.è.','8th c. BCE','Douroula','Burkina Faso','Africa',12.6,-3.3),
 ('metalwork','Sheffield',1870,'1870','1870','Sheffield','Royaume-Uni / United Kingdom','Europe',53.38,-1.47),
 ('metalwork','Franche-Comté',1828,'1828','1828','Nans-sous-Sainte-Anne','France','Europe',46.97,6),
 ('whipmaking','Metylovice',2010,'2010','2010','Metylovice','Tchéquie / Czechia','Europe',49.61,18.34),
 ('whipmaking','XVI. Westfield :',1850,'XIXe siècle','19th century','Westfield','États-Unis / United States','Americas',42.12,-72.75),
 ('whipmaking','Sydney 2000',2000,'2000','2000','Sydney','Australie / Australia','Oceania',-33.87,151.21),
 ('whipmaking','Pérouse',1260,'1260','1260','Perugia','Italie / Italy','Europe',43.11,12.39),
 ('jewellery','Étrurie',-350,'IVe siècle av. n.è.','4th c. BCE','Étrurie / Etruria','Italie / Italy','Europe',42.8,11.3),
 ('jewellery','Inde moghole',1590,'Fin du XVIe siècle','Late 16th century','Jaipur / Mumbai','Inde / India','Asia',26.92,75.79),
 ('jewellery','Paris au XVIIIe',1733,'1733','1733','Paris','France','Europe',48.86,2.35),
 ('leatherwork','Archéologie des origines',-550,'700–400 av. n.è.','700–400 BCE','Yanghai / Turfan','Chine / China','Asia',42.9,89.2),
 ('leatherwork','Californie, vers',1855,'Vers 1855','Circa 1855','California','États-Unis / United States','Americas',37,-120),
 ('leatherwork','Le Haras du Pin',1715,'1715–1730','1715–1730','Le Pin-au-Haras','France','Europe',48.74,0.15),
 ('leatherwork','Peaux, cuir et archéologie',-3640,'3653–3627 av. n.è.','3653–3627 BCE','Areni','Arménie / Armenia','Asia',39.72,45.18),
 ('leatherwork','Londres médiéval',1280,'Fin du XIIIe siècle','Late 13th century','London','Royaume-Uni / United Kingdom','Europe',51.51,-0.13),
 ('leatherwork','Graulhet et Mazamet',None,'','', 'Graulhet / Mazamet','France','Europe',43.76,1.99),
 ('engraving','Dunhuang, 868',868,'868','868','Dunhuang','Chine / China','Asia',40.14,94.66),
 ('engraving','Dürer et Nuremberg',1504,'1504','1504','Nürnberg','Allemagne / Germany','Europe',49.45,11.08),
 ('engraving','Edo :',1765,'1765','1765','Edo / Tokyo','Japon / Japan','Asia',35.68,139.76),
 ('sculpture','Gandhara',5,'5–6 de n.è.','5–6 CE','Gandhara','Pakistan / Afghanistan','Asia',34.1,71.5),
 ('sculpture','Bénin : la corporation des fondeurs',2021,'2021 : restitution','2021: restitution','Benin City','Nigeria','Africa',6.34,5.62),
 ('sculpture','Madagascar :',2008,'2008 : inscription UNESCO','2008: UNESCO inscription','Hautes terres / Highlands','Madagascar','Africa',-20.5,47.3),
 ('sculpture','Camille Claudel',1884,'Vers 1884','Circa 1884','Paris','France','Europe',48.86,2.35),
 ('precision-machining','Londres : Maudslay',1800,'Vers 1800','Circa 1800','London','Royaume-Uni / United Kingdom','Europe',51.51,-0.13),
 ('electrical-electronics','Londres : Faraday',1821,'1821','1821','London','Royaume-Uni / United Kingdom','Europe',51.51,-0.13)
]
RELATIONS=[
 ('metalwork','jewellery','Métaux et histoire des ateliers','Metals and workshop history'),
 ('leatherwork','whipmaking','Patrimoine des métiers du cuir','Leatherworking heritage'),
 ('jewellery','engraving','Gravure, ciselure et décor métallique','Engraving, chasing and metal decoration'),
 ('metalwork','engraving','Ciselets, plasticité et formage des métaux','Chasing tools, plasticity and metal forming'),
 ('engraving','sculpture','Relief, ciselure de fonderie et auteur','Relief, bronze chasing and authorship'),
 ('sculpture','metalwork','Patrimoine des métiers du métal','Metalworking heritage'),
 ('leatherwork','metalwork','Métiers associés à la culture équestre','Trades linked to equestrian culture'),
 ('automata-robotics','metalwork','Mécanique et communautés artisanales','Mechanics and craft communities'),
 ('automata-robotics','engraving','Précision et acquisition du geste','Precision and skill acquisition'),
 ('automata-robotics','sculpture','Figures articulées et mouvement artificiel','Articulated figures and artificial motion'),
 ('automata-robotics','jewellery','Micromécanique et horlogerie','Micromechanics and horology'),
 ('glass-ceramics','sculpture','Verre sculpté et transformations céramiques','Glass sculpture and ceramic transformations'),
 ('glass-ceramics','jewellery','Émaux, verre et interfaces','Enamels, glass and interfaces'),
 ('glass-ceramics','automata-robotics','Réfractaires et protection thermique','Refractories and thermal protection'),
 ('glass-ceramics','metalwork','Fours, réfractaires et fonderie','Kilns, refractories and casting'),
 ('precision-machining','metalwork','Métallurgie, outils et usinabilité','Metallurgy, tools and machinability'),
 ('precision-machining','automata-robotics','Transmissions, guidages et commande','Transmissions, guides and control'),
 ('precision-machining','jewellery','Micromécanique et métrologie','Micromechanics and metrology'),
 ('precision-machining','glass-ceramics','Rectification et composants techniques','Grinding and technical components'),
 ('precision-machining','engraving','Géométrie, outils et surfaces','Geometry, tooling and surfaces'),
 ('electrical-electronics','precision-machining','Entraînements et commande numérique','Drives and numerical control'),
 ('electrical-electronics','automata-robotics','Capteurs, commande et calcul embarqué','Sensors, control and embedded computing'),
 ('electrical-electronics','glass-ceramics','Diélectriques, substrats et isolation','Dielectrics, substrates and insulation'),
 ('electrical-electronics','metalwork','Conducteurs, noyaux et matériaux magnétiques','Conductors, cores and magnetic materials'),
 ('electrical-electronics','jewellery','Microassemblage et contacts','Microassembly and contacts'),
 ('electrical-electronics','leatherwork','Enveloppes, ergonomie et supports souples','Covers, ergonomics and flexible substrates'),
 ('electrical-electronics','engraving','Marquage, motifs et microfabrication','Marking, patterns and microfabrication'),
 ('electrical-electronics','sculpture','Volumes, enveloppes et intégration des interfaces','Volumes, enclosures and interface integration'),
 ('electrical-electronics','whipmaking','Patrimoine des structures tressées et comparaison des matériaux souples','Heritage of braided structures and comparison of flexible materials')
]

# Convergence campaign I: editorial links, not verified compatibility or qualification.
CONVERGENCE_TYPES=[
  [
    "material",
    "Matière",
    "Material",
    "Composition, état et provenance.",
    "Composition, condition and provenance."
  ],
  [
    "process",
    "Procédé",
    "Process",
    "Transformation et résultat attendu.",
    "Transformation and expected outcome."
  ],
  [
    "measurement",
    "Mesure",
    "Measurement",
    "Grandeur, méthode, unité et incertitude.",
    "Quantity, method, unit and uncertainty."
  ],
  [
    "model",
    "Modèle",
    "Model",
    "Représentation avec hypothèses et domaine de validité.",
    "Representation with assumptions and validity domain."
  ],
  [
    "knowledge",
    "Connaissance",
    "Knowledge",
    "Définition, classification ou principe documenté.",
    "Documented definition, classification or principle."
  ],
  [
    "component",
    "Composant",
    "Component",
    "Fonction et interfaces documentées.",
    "Documented function and interfaces."
  ],
  [
    "maintenance",
    "Maintenance",
    "Maintenance",
    "Diagnostic, conservation, réparation et vérification.",
    "Diagnosis, conservation, repair and verification."
  ],
  [
    "validation",
    "Validation",
    "Validation",
    "Méthode et critères d'acceptation explicites.",
    "Explicit method and acceptance criteria."
  ]
]
CONVERGENCE_NODES=[
  [
    "material-characterisation",
    "metalwork",
    "materials",
    "material",
    "Caractérisation des métaux",
    "Metal characterization"
  ],
  [
    "textile-provenance",
    "whipmaking",
    "material-traceability",
    "material",
    "Traçabilité des matières souples",
    "Flexible material traceability"
  ],
  [
    "surface-finish",
    "jewellery",
    "tribology-finishing",
    "process",
    "Tribologie et finition",
    "Tribology and finishing"
  ],
  [
    "casting-measurement",
    "jewellery",
    "casting-metrology",
    "measurement",
    "Métrologie de fonderie",
    "Casting metrology"
  ],
  [
    "material-naming",
    "leatherwork",
    "material-nomenclature",
    "knowledge",
    "Nomenclature des matériaux",
    "Material nomenclature"
  ],
  [
    "repair-leather",
    "leatherwork",
    "leather-aging-repair",
    "maintenance",
    "Vieillissement et conservation",
    "Ageing and conservation"
  ],
  [
    "process-classification",
    "engraving",
    "engraving-process-taxonomy",
    "knowledge",
    "Classification des procédés de gravure",
    "Engraving process classification"
  ],
  [
    "surface-metrology",
    "engraving",
    "engraving-metrology",
    "measurement",
    "Métrologie des surfaces",
    "Surface metrology"
  ],
  [
    "shape-taxonomy",
    "sculpture",
    "sculpture-process-taxonomy",
    "process",
    "Transformations volumétriques",
    "Three-dimensional transformations"
  ],
  [
    "shape-model",
    "sculpture",
    "sculpture-mesh-geometry",
    "model",
    "Géométrie numérique",
    "Digital geometry"
  ],
  [
    "robot-calibration",
    "automata-robotics",
    "adaptive-calibration",
    "measurement",
    "Étalonnage adaptatif",
    "Adaptive calibration"
  ],
  [
    "robot-maintenance",
    "automata-robotics",
    "soft-repair",
    "maintenance",
    "Réparation des structures souples",
    "Flexible structure repair"
  ],
  [
    "ceramic-classification",
    "glass-ceramics",
    "glass-ceramics-taxonomy",
    "material",
    "Classification des verres et céramiques",
    "Glass and ceramic classification"
  ],
  [
    "thermal-transfer",
    "glass-ceramics",
    "glass-ceramics-thermal-transfer",
    "model",
    "Transfert thermique",
    "Heat transfer"
  ],
  [
    "dimensional-measurement",
    "precision-machining",
    "precision-machining-dimensional-metrology",
    "measurement",
    "Métrologie dimensionnelle",
    "Dimensional metrology"
  ],
  [
    "tolerance",
    "precision-machining",
    "precision-machining-tolerance-stack",
    "model",
    "Chaînes de tolérances",
    "Tolerance stacks"
  ],
  [
    "measurement-units",
    "electrical-electronics",
    "electrical-electronics-units",
    "knowledge",
    "Grandeurs et unités électriques",
    "Electrical quantities and units"
  ],
  [
    "sensors",
    "electrical-electronics",
    "electrical-electronics-viii-sensors",
    "component",
    "Capteurs et acquisition",
    "Sensors and acquisition"
  ],
  [
    "test-bench",
    "electrical-electronics",
    "electrical-electronics-viii-test",
    "validation",
    "Bancs de validation",
    "Validation benches"
  ],
  [
    "electronics-maintenance",
    "electrical-electronics",
    "electrical-electronics-viii-repair",
    "maintenance",
    "Maintenance électronique",
    "Electronic maintenance"
  ]
]
CONVERGENCE_EDGES=[
  [
    "material-characterisation",
    "surface-finish",
    "informs",
    "Les propriétés du substrat orientent le choix des finitions.",
    "Substrate properties inform finishing choices."
  ],
  [
    "material-naming",
    "textile-provenance",
    "informs",
    "La désignation exacte facilite la traçabilité documentaire.",
    "Accurate naming supports documentary traceability."
  ],
  [
    "textile-provenance",
    "repair-leather",
    "informs",
    "L'origine et la composition éclairent les choix de conservation.",
    "Origin and composition inform conservation choices."
  ],
  [
    "casting-measurement",
    "dimensional-measurement",
    "shares_method",
    "Les deux domaines utilisent des mesures dimensionnelles traçables.",
    "Both domains use traceable dimensional measurements."
  ],
  [
    "surface-finish",
    "surface-metrology",
    "evaluated_by",
    "Les états de surface exigent des critères mesurables.",
    "Surface finishes require measurable criteria."
  ],
  [
    "process-classification",
    "shape-taxonomy",
    "shares_method",
    "Les classifications séparent transformation, support et résultat.",
    "Both taxonomies separate transformation, substrate and result."
  ],
  [
    "shape-model",
    "dimensional-measurement",
    "evaluated_by",
    "La géométrie numérique peut être comparée aux mesures physiques.",
    "Digital geometry can be compared with physical measurements."
  ],
  [
    "tolerance",
    "dimensional-measurement",
    "evaluated_by",
    "La conformité dimensionnelle nécessite une méthode de mesure.",
    "Dimensional conformity requires a measurement method."
  ],
  [
    "ceramic-classification",
    "thermal-transfer",
    "informs",
    "Les propriétés thermiques dépendent de la matière et de sa structure.",
    "Thermal properties depend on material and structure."
  ],
  [
    "sensors",
    "measurement-units",
    "informs",
    "Les mesures doivent préciser grandeur, unité et conditions.",
    "Measurements must specify quantity, unit and conditions."
  ],
  [
    "robot-calibration",
    "sensors",
    "shares_method",
    "Les deux domaines mobilisent l'acquisition de mesures et leur interprétation.",
    "Both domains involve acquisition and interpretation of measurements."
  ],
  [
    "sensors",
    "test-bench",
    "evaluated_by",
    "Les performances d'acquisition peuvent être évaluées sur banc.",
    "Acquisition performance can be evaluated on a test bench."
  ],
  [
    "electronics-maintenance",
    "test-bench",
    "evaluated_by",
    "Une réparation demande une vérification fonctionnelle documentée.",
    "Repair requires documented functional verification."
  ],
  [
    "robot-maintenance",
    "repair-leather",
    "shares_method",
    "Les deux domaines distinguent diagnostic, conservation et réparation.",
    "Both domains distinguish diagnosis, conservation and repair."
  ]
]
CONVERGENCE_ROADMAP=[
  [
    "I",
    "Ontologie commune des compétences",
    "Common competency ontology"
  ],
  [
    "II",
    "Graphe des matières, procédés et équipements",
    "Materials, processes and equipment graph"
  ],
  [
    "III",
    "Dépendances et chaînes de fabrication",
    "Dependencies and manufacturing chains"
  ],
  [
    "IV",
    "Composants réutilisables et interfaces",
    "Reusable components and interfaces"
  ],
  [
    "V",
    "Simulation et validation expérimentale",
    "Simulation and experimental validation"
  ],
  [
    "VI",
    "Conception générative multidisciplinaire",
    "Multidisciplinary generative design"
  ],
  [
    "VII",
    "Automatisation et industrialisation",
    "Automation and industrialization"
  ],
  [
    "VIII",
    "Démonstrateurs intégrés",
    "Integrated demonstrators"
  ]
]

def convergence(craft):
    catalog={(t['slug'],p['id']):p for t in craft['trades'] for p in t.get('workshop',[])}
    kinds={k:dict(title={'fr':f,'en':e},definition={'fr':df,'en':de}) for k,f,e,df,de in CONVERGENCE_TYPES}
    nodes=[]
    ids=set()
    for ident,trade,dossier,kind,fr,en in CONVERGENCE_NODES:
        assert ident not in ids and kind in kinds and (trade,dossier) in catalog,(ident,trade,dossier)
        assert fr.strip() and en.strip()
        ids.add(ident)
        nodes.append(dict(id=ident,kind=kind,title={'fr':fr,'en':en},status='documented',reference=dict(trade=trade,dossier=dossier,route='craft/'+trade,anchor='workshop-'+dossier),source_count=len(catalog[trade,dossier].get('sources',[]))))
    assert {n['reference']['trade'] for n in nodes}=={t['slug'] for t in craft['trades']}
    edges=[]; seen=set()
    for a,b,relation,fr,en in CONVERGENCE_EDGES:
        assert a in ids and b in ids and a!=b and (a,b,relation) not in seen
        assert relation in ('informs','shares_method','evaluated_by') and fr.strip() and en.strip()
        seen.add((a,b,relation))
        edges.append(dict(source=a,target=b,relation=relation,rationale={'fr':fr,'en':en},status='editorial_hypothesis'))
    return dict(version='0.1.0',corpus_version=craft['version'],types=kinds,nodes=nodes,edges=edges,roadmap=[dict(campaign=i,title={'fr':f,'en':e},status='documented' if i=='I' else 'planned') for i,f,e in CONVERGENCE_ROADMAP],evidence_policy={'fr':'Un dossier documenté ne constitue ni une compétence démontrée ni une compatibilité qualifiée. Les liens sont des rapprochements éditoriaux à évaluer dans un contexte précis.','en':'A documented dossier is neither demonstrated competency nor qualified compatibility. Links are editorial associations to be evaluated in a specific context.'})

def render_convergence(l,craft,idx,local,d):
    fr=l=='fr'; data=idx['convergence']; names={n['id']:n['title'][l] for n in data['nodes']}
    kinds=data['types']; trades={t['slug']:t['title'][l] for t in craft['trades']}
    types=''.join(f'<article class="card"><h3>{h(v["title"][l])}</h3><p>{h(v["definition"][l])}</p></article>' for v in kinds.values())
    rows=[]
    for n in data['nodes']:
        ref=n['reference']; href=h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
        rows.append(f'<article class="discovery-record" id="competency-{h(n["id"])}"><span class="kicker">{h(trades[ref["trade"]])} · {h(kinds[n["kind"]]["title"][l])}</span><h3><a href="{href}">{h(n["title"][l])}</a></h3><p>{n["source_count"]} {"références dans le dossier" if fr else "references in the dossier"} · {"documenté, non qualifié" if fr else "documented, not qualified"}</p></article>')
    rels=''.join(f'<p><a href="#competency-{h(e["source"])}">{h(names[e["source"]])}</a> → <a href="#competency-{h(e["target"])}">{h(names[e["target"]])}</a> · {h(e["rationale"][l])}</p>' for e in data['edges'])
    plan=''.join(f'<li>{h(p["campaign"])} · {h(p["title"][l])} · {("documenté" if fr else "documented") if p["status"]=="documented" else ("prévu" if fr else "planned")}</li>' for p in data['roadmap'])
    return hub(l,local,d)+f'<section class="section"><p>{h(data["evidence_policy"][l])}</p><p><a href="{h(local(d,"discovery.json"))}">JSON · convergence v{h(data["version"])}</a></p><h2>{"Classes de compétences" if fr else "Competency classes"}</h2><div class="grid">{types}</div><h2>{"Compétences documentées" if fr else "Documented competencies"} ({len(rows)})</h2>{"".join(rows)}<h2>{"Relations à évaluer" if fr else "Relationships to evaluate"} ({len(data["edges"])})</h2>{rels}<h2>{"Programme des campagnes" if fr else "Campaign roadmap"}</h2><ol>{plan}</ol></section>'

def records(craft,history):
    result=[]
    for t in craft['trades']:
        slug=t['slug']; dossier=history['trades'][slug]
        for i,p in enumerate(dossier['sections'],1):
            result.append(dict(kind='article',trade=slug,title=p['title'],body=p['body'],anchor=f'history-{slug}-{i}',refs=p['refs']))
        for i,p in enumerate(dossier['sources'],1):
            result.append(dict(kind='reference',trade=slug,title=p['title'],url=p['url'],anchor=f'history-{slug}-ref-{i}'))
        for p in t['heritage']:
            result.append(dict(kind='museum',trade=slug,**p))
        for p in t['artisans']:
            # Existing public cultural profiles, not a commercial sourcing directory.
            if slug=='whipmaking' and p['status']!='historical': continue
            result.append(dict(kind='artisan',trade=slug,**p))
    return result
def landmarks(history):
    out=[]
    for slug,needle,year,fr,en,place,country,region,lat,lon in LANDMARKS:
        hits=[(i,p) for i,p in enumerate(history['trades'][slug]['sections'],1) if needle in p['title']['fr']]
        assert len(hits)==1,(slug,needle,len(hits))
        i,p=hits[0]
        out.append(dict(trade=slug,anchor=f'history-{slug}-{i}',title=p['title'],date={'fr':fr,'en':en},sort_year=year,place=place,country=country,region=region,lat=lat,lon=lon,precision='approximate regional marker'))
    return out
def write_index(out,craft,history):
    payload=dict(version='0.9.0',corpus_version=history['version'],convergence=convergence(craft),records=records(craft,history),landmarks=landmarks(history),relations=[dict(a=a,b=b,label={'fr':fr,'en':en}) for a,b,fr,en in RELATIONS])
    (out/'discovery.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    return payload
def hub(l,local,d):
    return '<nav class="discovery-nav" aria-label="Documentation">'+''.join(f'<a href="{h(local(d,l+"/craft/"+slug))}"'+(' aria-current="page"' if d.name==slug else '')+f'>{h(v[0 if l=="fr" else 1])}</a>' for slug,v in ROUTES.items())+'</nav>'
def graph(l,names,link,relations):
    import math
    fr=l=='fr'; keys=list(names); pos={}
    for i,k in enumerate(keys):
        angle=-math.pi/2+2*math.pi*i/len(keys)
        pos[k]=(400+265*math.cos(angle),210+145*math.sin(angle))
    lines=[]
    for a,b,f,e in relations:
        x,y=pos[a]; xx,yy=pos[b]
        lines.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{xx:.1f}" y2="{yy:.1f}"><title>{h(f if fr else e)}</title></line>')
    short={'metalwork':('Forge','Metalwork'),'whipmaking':('Whipmaking','Whipmaking'),'jewellery':('Joaillerie','Jewellery'),'leatherwork':('Métiers du cuir','Leather crafts'),'engraving':('Gravure','Engraving'),'sculpture':('Sculpture','Sculpture'),'automata-robotics':('Automates','Automata'),'glass-ceramics':('Verre/céramique','Glass/ceramics'),'precision-machining':('Mécanique','Precision engineering'),'electrical-electronics':('Électronique','Electronics')}
    nodes=[]
    for k,(x,y) in pos.items():
        nodes.append(f'<a href="{link(k)}" aria-label="{h(names[k])}"><title>{h(names[k])}</title><rect x="{x-82:.1f}" y="{y-22:.1f}" width="164" height="44" rx="3"/><text x="{x:.1f}" y="{y+5:.1f}">{h(short[k][0 if fr else 1])}</text></a>')
    return f'<svg class="knowledge-graph" viewBox="0 0 800 420" role="group" aria-label="{"Relations entre les métiers" if fr else "Relationships among crafts"}"><g class="graph-edges">{"".join(lines)}</g><text class="graph-center" x="400" y="215">LUX FEROX</text><g class="graph-nodes">{"".join(nodes)}</g></svg>'

def render(l,slug,craft,idx,local,d):
    if slug=='convergence':return render_convergence(l,craft,idx,local,d)
    fr=l=='fr'; names={t['slug']:t['title'][l] for t in craft['trades']}
    def link(t,anchor=''):
        return h(local(d,l+'/craft/'+t)+('#'+anchor if anchor else ''))
    def title(p):
        return p['title'][l] if isinstance(p['title'],dict) else p['title']
    def row(t,heading,body,region='',ident=''):
        return f'<article class="discovery-record" data-trade="{h(t)}" data-region="{h(region)}"'+(f' id="{h(ident)}"' if ident else '')+f'><span class="kicker">{h(names[t])}</span><h2>{heading}</h2>{body}</article>'
    items=[]; extra=''
    if slug=='search':
        for p in idx['records']:
            if p['kind']!='article':continue
            items.append(row(p['trade'],f'<a href="{link(p["trade"],p["anchor"])}">{h(title(p))}</a>',f'<p>{h(p["body"][l])}</p>'))
    elif slug=='bibliography':
        groups={}
        for p in idx['records']:
            if p['kind']=='reference':groups.setdefault(p['url'],[]).append(p)
        for url,ps in groups.items():
            p=ps[0];links=' · '.join(f'<a href="{link(q["trade"],q["anchor"])}">{h(names[q["trade"]])}</a>' for q in ps)
            # One entry per source and discipline, to keep filters faithful.
            for q in ps:
                items.append(row(q['trade'],f'<a href="{h(url)}">{h(title(q))}</a>',f'<p>{links}</p>'))
    elif slug=='collections':
        for p in idx['records']:
            if p['kind']!='museum':continue
            image=f'<a href="{h(p["url"])}"><img class="collection-image" src="{h(p["image"])}" alt="{h(title(p))}" loading="lazy" decoding="async" referrerpolicy="no-referrer"></a>' if p.get('image') else ''
            items.append(row(p['trade'],f'<a href="{h(p["url"])}">{h(title(p))}</a>',image+f'<p>{h(p["creator"])} · {h(p["date"] or ("Date à confirmer" if fr else "Date pending"))}</p><p>{h(p["institution"])} · {h(p["inventory"])}</p><p>{h(p["rights"])}</p>'))
        extra='<p class="muted">'+('Catalogue initial des notices enregistrées. Les droits concernent chaque reproduction et restent à confirmer lorsque signalé.' if fr else 'Initial catalogue of registered records. Image rights are specific to each reproduction and remain unconfirmed where indicated.')+'</p>'
    elif slug in ('timeline','atlas'):
        marks=idx['landmarks']
        if slug=='timeline':marks=sorted((p for p in marks if p['sort_year'] is not None),key=lambda p:p['sort_year'])
        else:
            marks=sorted(marks,key=lambda p:(p['region'],p['place']))
            extra='<p class="muted">'+('Repères régionaux approximatifs, non des coordonnées de fouille. Le filtre géographique utilise les régions actuelles, non les frontières historiques.' if fr else 'Approximate regional markers, not excavation coordinates. Geographic filters use present-day regions, not historical borders.')+'</p>'
            dots=[]
            for n,p in enumerate(marks,1):
                x=(p['lon']+180)*2;y=(90-p['lat'])*2
                dots.append(f'<a href="#place-{n}" data-place="place-{n}" data-trade="{h(p["trade"])}" aria-label="{h(p["place"])}"><circle cx="{x:.2f}" cy="{y:.2f}" r="5"><title>{h(p["place"])}</title></circle></a>')
            grid=''.join(f'<path d="M{x} 0V360"/>' for x in range(0,721,60))+''.join(f'<path d="M0 {y}H720"/>' for y in range(0,361,60))
            extra+=f'<svg class="atlas-grid" viewBox="0 0 720 360" role="group" aria-label="{"Grille géographique" if fr else "Geographic grid"}"><image href="{h(local(d,"atlas-land.svg"))}" width="720" height="360"/><g class="graticule">{grid}</g><g class="atlas-points">{"".join(dots)}</g></svg><p class="map-credit">Made with <a href="https://www.naturalearthdata.com/about/terms-of-use/">Natural Earth</a> · 1:110m</p>'
        for n,p in enumerate(marks,1):
            date=p['date'][l];heading=f'<a href="{link(p["trade"],p["anchor"])}">{h(title(p))}</a>'
            items.append(row(p['trade'],heading,f'<p><strong>{h(date)}</strong> {h(p["place"])} · {h(p["country"])}</p>',p['region'],f'place-{n}'))
    elif slug=='index':
        for p in idx['records']:
            if p['kind']!='artisan':continue
            items.append(row(p['trade'],h(p['name']),f'<p>{h(p["country"][l])} · {h(p["specialty"][l])}</p><p>{h(p["evidence"][l])}</p><a href="{link(p["trade"])}">{"Dossier métier" if fr else "Craft dossier"}</a>'))
        extra=graph(l,names,link,RELATIONS)+'<section class="relations"><h2>'+('Relations documentaires' if fr else 'Documentary relationships')+'</h2>'+''.join(f'<p><a href="{link(a)}">{h(names[a])}</a> ↔ <a href="{link(b)}">{h(names[b])}</a> · {h(f if fr else e)}</p>' for a,b,f,e in RELATIONS)+'</section>'
    opts='<option value="">'+('Tous les métiers' if fr else 'All crafts')+'</option>'+''.join(f'<option value="{h(t)}">{h(n)}</option>' for t,n in names.items())
    regions=''
    if slug in ('atlas','timeline'):
        regions='<label>'+('Région' if fr else 'Region')+'<select data-region-filter><option value="">'+('Toutes' if fr else 'All')+'</option>'+''.join(f'<option value="{k}">{v}</option>' for k,v in [('Africa','Afrique' if fr else 'Africa'),('Asia','Asie' if fr else 'Asia'),('Europe','Europe'),('Americas','Amériques' if fr else 'Americas'),('Oceania','Océanie' if fr else 'Oceania')])+'</select></label>'
    return hub(l,local,d)+extra+f'<section class="section discovery discovery-{h(slug)}" data-discovery><div class="discovery-controls"><label>{"Recherche" if fr else "Search"}<input type="search" data-query></label><label>{"Métier" if fr else "Craft"}<select data-trade-filter>{opts}</select></label>{regions}<button type="button" class="button ghost" data-reset>{"Réinitialiser" if fr else "Reset"}</button></div><p aria-live="polite" data-count>{len(items)} {"résultats" if fr else "results"}</p><div>{"".join(items)}</div></section>'
