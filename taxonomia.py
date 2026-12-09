"""Editorial scope for existing craft topics. No new routes or service claims."""
from html import escape as h
from html.parser import HTMLParser
import os

PRACTICE = frozenset(("metalwork", "whipmaking", "jewellery", "leatherwork", "engraving", "sculpture"))
DOCUMENTARY = frozenset(("automata-robotics", "glass-ceramics", "precision-machining", "electrical-electronics"))

def tr(l, fr, en):
    return fr if l == "fr" else en

def scope(slug):
    if slug in PRACTICE:
        return "practice"
    if slug in DOCUMENTARY:
        return "documentary"
    raise ValueError("Unclassified craft topic: "+slug)

def validate(data):
    slugs = [t["slug"] for t in data["trades"]]
    assert not PRACTICE & DOCUMENTARY
    assert len(slugs) == len(set(slugs))
    assert set(slugs) == PRACTICE | DOCUMENTARY, ("Taxonomy needs editorial review", slugs)

def entry_route(slug):
    return "craft/"+slug+("/atelier" if slug == "whipmaking" else "")

def card(l,t,d,local,entry=True):
    slug=t["slug"]
    route=entry_route(slug) if entry else "craft/"+slug
    label=tr(l,"Pratique et patrimoine","Practice and heritage") if scope(slug)=="practice" else tr(l,"Dossier documentaire","Documentary dossier")
    return f'<article class="card" data-taxonomia-topic="{h(slug)}"><span class="kicker">{h(label)}</span><h3><a href="{h(local(d,l+"/"+route))}">{h(t["title"][l])}</a></h3><p>{h(t["description"][l])}</p></article>'

def group(l,data,d,local,kind):
    validate(data)
    if kind=="practice":
        title=tr(l,"Métiers pratiqués et patrimoine professionnel","Practised crafts and professional heritage")
        note=tr(l,"Domaines du parcours déclaré de François Mathieu et réalisations documentées. Cette sélection ne constitue pas un catalogue de prestations disponibles.","Areas of François Mathieu’s self-reported professional background and documented works. This selection is not a catalogue of available services.")
    else:
        title=tr(l,"Disciplines documentées, matériaux et techniques","Documented disciplines, materials and technology")
        note=tr(l,"Dossiers historiques et techniques étudiés dans le cadre du portail. Ils ne constituent ni une revendication de pratique professionnelle ni une offre de prestations.","Historical and technical reference dossiers studied by the portal. They do not claim professional practice or offer services.")
    cards="".join(card(l,t,d,local) for t in data["trades"] if scope(t["slug"])==kind)
    return f'<section class="section" id="taxonomia-{kind}" data-taxonomia-group="{kind}"><h2>{h(title)}</h2><p>{h(note)}</p><div class="grid">{cards}</div></section>'

def home(l,data,d,local):
    return group(l,data,d,local,"practice")+group(l,data,d,local,"documentary")

def scope_note(l,slug,d,local):
    kind=scope(slug)
    if kind=="practice":
        note=tr(l,"Métier du parcours déclaré : cette page associe pratique artisanale et documentation patrimoniale, sans présumer de prestations disponibles.","Self-reported practice: this page combines craft practice and heritage documentation without implying available services.")
        route="craft/profile"
        label=tr(l,"Parcours professionnel","Professional background")
    else:
        note=tr(l,"Discipline documentée : ce dossier relève du patrimoine technique et de la recherche documentaire, non d'une activité artisanale professionnelle revendiquée.","Documented discipline: this dossier concerns technical heritage and documentary research, not a claimed professional craft activity.")
        route="technology"
        label=tr(l,"Projets technologiques du portail","Technology projects on the portal")
    return f'<p class="scope-note" data-taxonomia-scope="{kind}">{h(note)} <a href="{h(local(d,l+"/"+route))}">{h(label)} ↗</a></p>'

def related(l,slug,data,d,local,relations):
    """Reuse established thematic relations, with explicit scope for every target."""
    names={t["slug"]:t["title"][l] for t in data["trades"]}
    items=[]
    for a,b,fr,en in relations:
        if slug not in (a,b):
            continue
        target=b if a==slug else a
        if target not in names:
            continue
        label=tr(l,"Métier pratiqué","Practised craft") if scope(target)=="practice" else tr(l,"Discipline documentée","Documented discipline")
        items.append(f'<li><a href="{h(local(d,l+"/craft/"+target))}">{h(names[target])}</a> <span class="muted">· {h(label)} · {h(tr(l,fr,en))}</span></li>')
    if not items:
        return ""
    return '<section class="section" data-taxonomia-related><h2>'+h(tr(l,"Disciplines et métiers associés","Related disciplines and crafts"))+'</h2><ul>'+"".join(items)+'</ul></section>'

def technology(l,data,d,local):
    validate(data)
    return '<section class="section" data-taxonomia-technology><h2>'+h(tr(l,"Patrimoine technique : dossiers de référence","Technical heritage: reference dossiers"))+'</h2><p>'+h(tr(l,"Ces quatre dossiers documentaires complètent les projets technologiques sans être présentés comme des réalisations industrielles du portail.","These four reference dossiers complement the technology projects without being presented as industrial achievements of the portal."))+'</p><div class="grid">'+''.join(card(l,t,d,local,False) for t in data["trades"] if scope(t["slug"])=="documentary")+'</div></section>'

class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.groups=[]
        self.topics=[]
        self.scopes=[]
        self.hrefs=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "data-taxonomia-group" in a:
            self.groups.append(a["data-taxonomia-group"])
        if "data-taxonomia-topic" in a:
            self.topics.append(a["data-taxonomia-topic"])
        if "data-taxonomia-scope" in a:
            self.scopes.append(a["data-taxonomia-scope"])
        if tag=="a" and a.get("href"):
            self.hrefs.append(a["href"])

def audit(out,data):
    validate(data)
    def parse(path):
        p=Parser()
        p.feed(path.read_text(encoding="utf-8"))
        return p
    def href(path,target):
        return os.path.relpath(target,path.parent)+"/"
    for l in ("fr","en"):
        root=out/l
        home_path=root/"craft/index.html"
        p=parse(home_path)
        assert p.groups==["practice","documentary"],(l,p.groups)
        assert len(p.topics)==10 and set(p.topics)==PRACTICE|DOCUMENTARY,(l,p.topics)
        assert set(p.topics[:6])==PRACTICE and set(p.topics[6:])==DOCUMENTARY
        for slug in p.topics:
            assert href(home_path,root/entry_route(slug)) in p.hrefs,(l,slug)
        tech_path=root/"technology/index.html"
        p=parse(tech_path)
        assert len(p.topics)==4 and set(p.topics)==DOCUMENTARY,(l,p.topics)
        for slug in PRACTICE|DOCUMENTARY:
            path=root/"craft"/slug/"index.html"
            p=parse(path)
            assert p.scopes==[scope(slug)],(l,slug,p.scopes)
            target=root/("craft/profile" if slug in PRACTICE else "technology")
            assert href(path,target) in p.hrefs,(l,slug,target)
    print("TAXONOMIA_PASS 6 practice + 4 documentary topics; 20 bilingual detail pages; 4 hubs; routes preserved")
