"""Public research and technology pages, provenance-aware static indexes."""
from html import escape as h
import json, hashlib, re
import assistant_pages
ROUTES={
 'research/civilizational-cognitive-war':('Civilizational Cognitive War — v3.0','Civilizational Cognitive War — v3.0','Notice de recherche, version et accès à la publication.','Research record, version and publication access.'),
 'research/publications':('Catalogue scientifique','Research catalogue','Notices bibliographiques et provenance.','Bibliographic records and provenance.'),
 'research/methodology':('Méthode et statuts épistémiques','Method and epistemic status','Principes de documentation et d’évaluation.','Documentation and evaluation principles.'),
 'ai/assistant':('Assistant documentaire','Documentary assistant','Questions, extraits et citations du corpus public.','Questions, excerpts and citations from the public corpus.'),
 'ai/explorer':('Explorateur des ressources','Resource explorer','Index transversal des contenus publics.','Cross-domain index of public content.'),
 'ai/data':('Interface de données','Data interface','Registres JSON et contrôle d’intégrité.','JSON registries and integrity checks.')
}
def load(root):
    r=json.loads((root/'research.json').read_text(encoding='utf-8'))
    for key in ('publications','projects','preprints'):
        ids=set()
        for p in (r.get('preprints', []) if key == 'preprints' else r[key]):
            assert re.fullmatch(r'[a-z0-9-]+',p['id']) and p['id'] not in ids
            ids.add(p['id'])
            assert all(p['description'][l] for l in ('fr','en'))
            if key!='projects':
                assert p['source'].startswith('https://') and (p['doi'] is None or re.fullmatch(r'10\.\d{4,9}/[^\s]+',p['doi']))
            else:
                assert all(s['url'].startswith('https://') or re.fullmatch(r'/(?:fr|en)/[a-z0-9-]+(?:/[a-z0-9-]+)*/', s['url']) for s in p['sources'])
    return r
def routes(r):
    return [*ROUTES,*['technology/'+p['id'] for p in r['projects']]]
def hub(l,section,r,local,d):
    fr=l=='fr'; opts=[]
    for slug,m in ROUTES.items():
        if slug.startswith(section+'/'):opts.append((slug,m[0 if fr else 1],m[2 if fr else 3],None))
    if section=='technology':
        opts.extend(('technology/'+p['id'],p['name'],p['description'][l],p) for p in r['projects'])
    return '<div class="grid research-hub">'+''.join(f'<article class="card"><span class="kicker">{h(section.upper())}</span><h2><a href="{h(local(d,l+"/"+slug))}">{h(t)}</a></h2>{project_status_block(l,p) if p else ""}<p>{h(desc)}</p></article>' for slug,t,desc,p in opts)+'</div>'
def project_status(l,p):
    return h(p['status'][l])
def project_status_block(l,p):
    fr=l=='fr'
    kind={
      'agi-lux-ferox':('Recherche expérimentale','Experimental research'),
      'skywatch':('Projet expérimental · références publiques','Experimental project · public references'),
      'tech-miner':('Concept en développement','Concept in development'),
      'daemon':('Ouvrage publié','Published book'),
    }.get(p['id'],('Statut déclaré par l’auteur','Author-reported status'))
    limit=('Publication ≠ validation empirique' if fr else 'Publication is not empirical validation') if p['id']=='daemon' else ('Validation indépendante non établie' if fr else 'Independent validation not established')
    return '<p class="research-status" data-limen-status>'+h(kind[0 if fr else 1])+'</p><p class="limen-status-detail">'+project_status(l,p)+' · '+h(limit)+'</p>'
def catalogue(r):
    return r['publications'] + r.get('preprints', [])

def record_title(p, l):
    return p.get('titles', {}).get(l, p['title'])

def overview(l, r, author, d, local):
    fr = l == 'fr'
    publications = sorted(catalogue(r), key=lambda p: p['date'], reverse=True)
    visible = [p for p in publications if p.get('detail_route') or p.get('external_notice') or p.get('repository') == 'Zenodo']
    cards = []
    for p in visible:
        if p.get('detail_route'):
            label = 'Lire sur SSRN' if fr else 'Read on SSRN'
            source = f'<p><a href="{h(p["source"])}">{label} ↗</a></p>'
        elif p.get('repository') == 'Zenodo':
            source = f'<p><a href="{h(p["source"])}">Zenodo · DOI {h(p["doi"])} ↗</a></p>'
        else:
            source = external_notice_link(l, p)
        record_url = local(d, l+'/'+p.get('detail_route', 'research/publications'))
        if not p.get('detail_route'):
            record_url += '#'+p['id']
        cards.append(
            f'<article class="card"><time datetime="{h(p["date"])}">{h(p["date"])}</time>'
            f'<h3 lang="{l if p.get("titles") else "en"}"><a href="{h(record_url)}">{h(record_title(p,l))}</a></h3>'
            f'<p class="research-status">{h(p["status"][l])}</p>'
            f'<p>{h(p["description"][l])}</p>{source}</article>'
        )
    all_records = local(d, l+'/research/publications')
    method = local(d, l+'/research/methodology')
    contact = local(d, l+'/craft/contact')
    notes = local(d, l+'/notes')
    section_title = 'Publications et notices' if fr else 'Publications and records'
    scope = ('Le catalogue distingue les publications accessibles, les notices de dépôt et les références bibliographiques. Consultez la méthode pour interpréter le statut de chaque travail.' if fr else 'The catalogue distinguishes accessible publications, repository records and bibliographic references. See the methodology for how to interpret each work’s status.')
    links = ''.join(
        f'<li><a href="{h(profile["url"])}">{h(profile["label"])}</a></li>'
        for profile in author['links'] if profile['id'] in {'zenodo', 'substack-publication', 'github'}
    )
    return (
        f'<section class="section"><h2>{section_title}</h2><p>{h(scope)}</p>'
        f'<div class="grid">{"".join(cards)}</div>'
        f'<div class="actions"><a class="button" href="{h(all_records)}">{"Catalogue complet" if fr else "Full catalogue"}</a>'
        f'<a class="button ghost" href="{h(method)}">{"Méthode et statuts" if fr else "Research methodology"}</a>'
        f'<a href="{h(notes)}">{"Notes et explications" if fr else "Notes and explanations"}</a></div></section>'
        f'<section class="section"><h2>{"Dépôts et échanges" if fr else "Repositories and enquiries"}</h2><ul>{links}</ul>'
        f'<p><a href="{h(contact)}#research">{"Proposer une collaboration scientifique" if fr else "Propose a research collaboration"}</a> · '
        f'<a href="{h(contact)}#rights">{"Citation et réutilisation" if fr else "Citation and reuse"}</a> · '
        f'<a href="{h(contact)}#press">{"Presse, entretiens et interventions" if fr else "Press, interviews and talks"}</a></p></section>'
    )

def make_public_index(out,r,idx,data):
    entries=[]
    for p in catalogue(r):
        entries.append(dict(id='publication-'+p['id'],kind='publication',title={l:record_title(p,l) for l in ('fr','en')},description=p['description'],route='research/publications',anchor=p['id'],source=p['source'],provenance={k:p[k] for k in ('register','register_basis','evaluation','existence','identification','integrity','archival_status','external_notice','contained_in_record') if k in p}))
    for p in r['projects']:
        entries.append(dict(id='project-'+p['id'],kind='project',title={'fr':p['name'],'en':p['name']},description=p['description'],route='technology/'+p['id'],anchor=''))
    for p in data['books']:
        entries.append(dict(id='book-'+p['slug'],kind='book',title=p['title'],description=p['description'],route='books/'+p['slug'],anchor=''))
    for n in data.get('notes',[]):
        entries.append(dict(id=n['id'].lower(),kind='note',title=n['title'],description=n['description'],route='notes/'+n['slug'],anchor=''))
    for p in idx['records']:
        if p['kind']=='article':
            entries.append(dict(id=p['anchor'],kind='history',title=p['title'],description=p['body'],route='craft/'+p['trade'],anchor=p['anchor']))
    for x in data.get('substack',[]):
        erratum=x.get('erratum')
        description=erratum['text'] if erratum else {l:x['description'] or x['title'] for l in ('fr','en')}
        anchor='erratum-'+erratum['id'] if erratum else ''
        entries.append(dict(id=x['id'],kind='note',title={'fr':x['title'],'en':x['title']},description=description,route='notes/substack/'+x['id'],anchor=anchor,source=x['url']))
    public=dict(schema_version='1.0',corpus_version=idx['corpus_version'],entries=entries)
    (out/'public-index.json').write_text(json.dumps(public,ensure_ascii=False,indent=2),encoding='utf-8')
    return public
def manifest(out,version):
    names=['catalogue.json','portal.json','craft.json','craft-history.json','discovery.json','research.json','public-index.json','assistant-corpus.json','library.json','llms.txt','technical-library/index.json','notes.json','lab-results.json','lab-cases.py','craft-portfolio.json','craft-profile.json','craft-living-heritage.json','craft-heritage-audit.json','substack.json','substack-corpus.json','substack-miners.json','substack-media.json','substack-bibliotheca.json','substack-convergentia.json','substack-rss.xml','substack-feed.json','substack-propagatio.json','substack-perfectio.json','archiva-publica-sources.json','archiva-publica-provenance.json','archiva-publica-acquisition.json','archiva-publica-catalogue.json','archiva-publica-exchange.json','archiva-publica-final.json']
    if (out/'dense-index/manifest.json').exists():
        names.extend(['dense-index/manifest.json','dense-index/vectors.i8'])
    files=[]
    for name in names:
        b=(out/name).read_bytes()
        files.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    payload=dict(version=version,algorithm='SHA-256',scope='Public data files; this manifest is excluded. Integrity only, no signature.',files=files)
    (out/'data-manifest.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
def contained_record_links(l,p):
    rows=p.get("contained_in_record",[])
    if not rows:return ""
    fr=l=="fr"
    links=" · ".join(f'<a href="{h(row["record_url"])}">Zenodo {row["record_id"]} ↗</a>' for row in rows)
    label="Fichier apparenté dans des dépôts collectifs ; version à confirmer." if fr else "Related file in collective deposits; version pending confirmation."
    return f'<p class="muted">{h(label)} {links}</p>'

def external_notice_link(l,p):
    notice=p.get("external_notice")
    if not notice:return ""
    assert notice["status"]=="title_author_date_corroborated_version_unconfirmed"
    assert notice["url"]=="https://zenodo.org/records/"+str(notice["record_id"])
    assert notice["version"] is None and notice["integrity"]=="not_retrieved"
    fr=l=="fr"
    label="Notice Zenodo (version du manuscrit à confirmer)" if fr else "Zenodo record (manuscript version pending confirmation)"
    return f'<p class="muted"><a href="{h(notice["url"])}">{h(label)} ↗</a></p>'

def render(l,s,r,public,local,d):
    fr=l=='fr'
    if s=='ai/assistant':return assistant_pages.render(l,local,d)
    if s=='research/civilizational-cognitive-war':return render_ccw(l,r,local,d)
    if s=='research/publications':
        parts=[]
        for p in sorted(catalogue(r),key=lambda x:x['date'],reverse=True):
            citation='François Mathieu. '+record_title(p,l)+(' ' if p.get('titles') else '. ')+p['version']+' ('+p['date']+'). '+p['source']
            doi_note = ('DOI '+p['doi']) if p.get('doi') else ('DOI non confirmé' if fr else 'DOI not confirmed')
            detail = f'<p><a href="{h(local(d,l+"/"+p["detail_route"]))}">{"Dossier dédié" if fr else "Dedicated record"}</a></p>' if p.get('detail_route') else ''
            index_only = p.get("evidence_scope") == "bibliographic-index-only"
            provenance = (
                ("Référence relevée dans l’index bibliographique." if fr else "Reference listed in the bibliographic index.")
                if index_only else
                ("Notice établie à partir du manuscrit et des métadonnées SSRN." if fr else "Record based on the manuscript and SSRN metadata.")
            )
            source_label = ("Index bibliographique" if fr else "Bibliographic index") if index_only else ("Publication SSRN" if fr else "SSRN publication")
            if p.get('repository') == 'Zenodo':
                provenance = ('Date du manuscrit et DOI communiqués par l’auteur.' if fr else 'Manuscript date and DOI supplied by the author.')
                source_label = 'Zenodo · DOI ' + p['doi']
            parts.append(
                f'<article class="discovery-record" id="{h(p["id"])}" data-kind="{h(p["layer"])}">'
                f'<time datetime="{h(p["date"])}">{h(p["date"])}</time><h2 lang="{l if p.get("titles") else "en"}">{h(record_title(p,l))}</h2>'
                f'<p>{h(p["description"][l])}</p><p class="research-status">{h(p["status"][l])}</p>'
                f'{external_notice_link(l,p)}{detail}<p><a href="{h(p["source"])}">{source_label} ↗</a></p>'
                f'<details><summary>{"Citation et provenance" if fr else "Citation and provenance"}</summary>'
                f'<p>{h(doi_note)} · {h(p["version"])} · {h(p["layer"])}</p><p>{h(provenance)}</p>'
                f'<p>{h(citation)}</p>{contained_record_links(l,p)}</details></article>'
            )
        extra=r.get('index_only_references',[])
        references=''.join(f'<li id="{h(p["id"])}"><span lang="en">{h(p["title"])}</span> · {h(p["version"])} · {h(p["date"])} · <a href="{h(p["source"])}">{"Index source" if fr else "Source index"}</a>{external_notice_link(l,p)}</li>' for p in extra)
        supplementary=(f'<section class="section"><h2>{"Références complémentaires de l’index" if fr else "Additional index references"}</h2><p class="muted">{h(r["index_concordance"]["note"][l])}</p><ul>{references}</ul></section>' if extra else '')
        review_policy=r.get('editorial_review_policy',{}).get(l,'')
        filters=sorted({p['layer'] for p in catalogue(r)})
        method = h(local(d, l+'/research/methodology'))
        summary = "Une notice bibliographique renseigne sur une référence. Les statuts décrivent la nature des travaux et leur niveau d’évaluation. Aucune évaluation indépendante par les pairs n’est établie pour ce catalogue." if fr else "A bibliographic record describes a reference. Status labels describe the nature of the work and its evaluation. Independent peer review has not been established for this catalogue."
        provenance_label = "Sources du catalogue" if fr else "Catalogue sources"
        return (
            f'<p class="scope-note">{h(summary)} <a href="{method}">{"Méthode et statuts" if fr else "Research methodology"}</a>.</p>'
            f'<details><summary>{provenance_label}</summary><p>{h(r["publication_scope"][l])}</p>'
            + (f'<p>{h(review_policy)}</p>' if review_policy else '')
            + '</details>'
            + f'<p><a href="{h(r["community"])}">{"Communauté Zenodo" if fr else "Zenodo community"} ↗</a></p>'
            + filter_panel(l, parts, [(x,x) for x in filters], "Couche" if fr else "Layer") + supplementary
        )
    if s=='research/methodology':
        return '<article class="section">'+''.join(f'<section class="history-part" id="method-{i}"><h2>{h(p["title"][l])}</h2><p>{h(p["body"][l])}</p></section>' for i,p in enumerate(r['method'],1))+f'<p><a href="{h(r["source"])}">{"Index de référence" if fr else "Reference index"} ↗</a></p></article>'
    if s.startswith('technology/'):
        p=next(x for x in r['projects'] if s.endswith('/'+x['id']))
        src=''.join(f'<li><a href="{h(x["url"])}">{h(x["label"])}</a></li>' for x in p['sources'])
        return f'<article class="section">{project_status_block(l,p)}'+''.join(f'<section class="history-part" id="detail-{i}"><h2>{h(x["title"][l])}</h2><p>{h(x["body"][l])}</p></section>' for i,x in enumerate(p['details'],1))+(f'<h2>{"Sources publiques" if fr else "Public sources"}</h2><ul>{src}</ul>' if src else f'<p class="muted">{"Présentation éditoriale ; aucun dépôt public associé dans ce registre." if fr else "Editorial overview; no associated public repository in this registry."}</p>')+'</article>'
    if s=='ai/explorer':
        labels={'publication':('Recherche','Research'),'project':('Projet','Project'),'book':('Livre','Book'),'history':('Histoire','History'),'note':('Note éditoriale','Editorial note')}
        parts=[]
        for p in public['entries']:
            target=h(local(d,l+'/'+p['route'])+('#'+p['anchor'] if p['anchor'] else ''))
            desc=p['description'][l]
            parts.append(f'<article class="discovery-record" data-kind="{h(p["kind"])}"><span class="kicker">{h(labels[p["kind"]][0 if fr else 1])}</span><h2><a href="{target}">{h(p["title"][l])}</a></h2><p>{h(desc)}</p></article>')
        return filter_panel(l,parts,[(k,v[0 if fr else 1]) for k,v in labels.items()],"Type" if fr else "Type")
    if s=='ai/data':
        files=['catalogue.json','portal.json','craft.json','craft-history.json','discovery.json','research.json','public-index.json','assistant-corpus.json','library.json','data-manifest.json','llms.txt','notes.json','lab-results.json','lab-cases.py','craft-portfolio.json','craft-profile.json','craft-living-heritage.json','craft-heritage-audit.json']
        rows=''.join(f'<li><a href="{h(local(d,x))}">{h(x)}</a></li>' for x in files)
        msg=('Le portail expose des fichiers statiques en lecture seule. Le manifeste SHA-256 permet de comparer les octets téléchargés à ceux du registre publié ; il ne constitue pas une signature ni une attestation d’identité. Cette interface de données ne fournit ni MCP ni endpoint d’inférence. Le mode distant facultatif d’OCULUS est présenté sur l’accueil.' if fr else 'The portal exposes read-only static files. The SHA-256 manifest compares downloaded bytes with published records; it is neither a signature nor an identity attestation. This data interface provides no MCP or inference endpoint. The home page describes OCULUS’s optional remote mode.')
        return f'<section class="section"><p class="scope-note">{h(msg)}</p><ul>{rows}</ul><h2>{"Vérification locale" if fr else "Local verification"}</h2><pre><code>sha256sum research.json</code></pre><p>{"Comparer le résultat au champ sha256 dans data-manifest.json." if fr else "Compare the result with the sha256 field in data-manifest.json."}</p></section>'
    raise ValueError(s)
def oculus_modes(lang,d,local):
    fr=lang=='fr'
    modes=(
        ('Portail statique','Static portal',
         'Les pages et registres sont publiés en lecture seule.',
         'Pages and registers are published as read-only files.'),
        ('Recherche extractive locale','Local extractive search',
         'L’assistant documentaire classe le corpus public et restitue des extraits dans le navigateur.',
         'The documentary assistant ranks the public corpus and returns excerpts in the browser.'),
        ('Similarité sémantique locale','Local semantic similarity',
         'La similarité est facultative et dépend de la disponibilité du modèle et de l’index compatibles.',
         'Similarity is optional and depends on a compatible model and index being available.'),
        ('Inférence distante facultative','Optional remote inference',
         'La configuration du portail prévoit Groq (GPT-OSS-120B) via la passerelle Cloudflare. Une configuration ne garantit ni l’accès au fournisseur ni le succès d’une requête. Le guide vérifie l’état du service et demande une action explicite avant un envoi.',
         'The portal is configured to use Groq (GPT-OSS-120B) through the Cloudflare gateway. Configuration alone establishes neither provider access nor request success. The guide checks service status and requires an explicit action before submission.'),
    )
    items=''.join(f'<dt>{h(a if fr else b)}</dt><dd>{h(c if fr else e)}</dd>' for a,b,c,e in modes)
    guide=h(local(d,lang)+'#oculus-guide')
    privacy=h(local(d,lang+'/privacy'))
    return (f'<section class="section"><h2>{"Modes d’OCULUS" if fr else "OCULUS modes"}</h2><dl>{items}</dl>'
            f'<p><a href="{guide}">{"Ouvrir OCULUS" if fr else "Open OCULUS"}</a> · '
            f'<a href="{privacy}">{"Flux de données et confidentialité" if fr else "Data flows and privacy"}</a></p></section>')

def filter_panel(l,parts,filters,label):
    fr=l=='fr'
    opts='<option value="">'+('Tout' if fr else 'All')+'</option>'+''.join(f'<option value="{h(k)}">{h(v)}</option>' for k,v in filters)
    return (
        '<section class="section" data-resource-search><div class="discovery-controls" data-resource-controls hidden>'
        f'<label>{"Recherche" if fr else "Search"}<input type="search" data-resource-query></label>'
        f'<label>{h(label)} <select data-resource-kind>{opts}</select></label>'
        f'<button class="button ghost" type="button" data-resource-reset>{"Réinitialiser" if fr else "Reset"}</button></div>'
        f'<p data-resource-count aria-live="polite" tabindex="-1">{len(parts)} {"résultats" if fr else "results"}</p>'
        f'<div data-resource-results>{"".join(parts)}</div>'
        '<div class="actions" data-resource-pagination hidden>'
        f'<button class="button ghost" type="button" data-resource-prev>{"Précédent" if fr else "Previous"}</button>'
        f'<button class="button ghost" type="button" data-resource-next>{"Suivant" if fr else "Next"}</button>'
        '</div></section>'
    )

def render_ccw(l,r,local,d):
    fr = l == 'fr'
    p = next(x for x in r['publications'] if x['id'] == 'civilizational-cognitive-war')
    rows = ''.join(
        f'<section class="history-part" id="ccw-note-{i}"><h2>{h(n["title"][l])}</h2><p>{h(n["body"][l])}</p>'
        f'<p class="muted">{"Page du manuscrit" if fr else "Manuscript page"} {n["page"]}</p></section>'
        for i,n in enumerate(p['notes'],1)
    )
    citation = 'Mathieu, François. '+p['title']+f' ({p["date"]}). DOI: '+p['doi']
    hosted = p['file_sha256'] in r.get('published_pdf_hashes', ())
    download = ''
    if hosted:
        href = local(d, 'technical-library/'+p['file_sha256']+'/original.pdf')
        download = f'<a class="button ghost" href="{h(href)}">{"Lire le PDF intégral" if fr else "Read the complete PDF"}</a>'
    scope = (
        'Cette notice rapproche le manuscrit de François Mathieu et les métadonnées SSRN disponibles. Le DOI SSRN est corroboré par Crossref et OpenAlex.'
        if fr else 'This record relates François Mathieu’s manuscript to the available SSRN metadata. Crossref and OpenAlex corroborate the SSRN DOI.'
    )
    version_scope = (
        'Le DOI Zenodo figure dans le manuscrit. La correspondance avec cette version reste à vérifier.'
        if fr else 'The Zenodo DOI appears in the manuscript. Its relationship to this version remains unconfirmed.'
    )
    hash_scope = (
        'L’empreinte identifie le fichier transmis par l’auteur. Elle ne permet pas de confirmer l’identité du fichier disponible sur SSRN.'
        if fr else 'This hash identifies the file supplied by the author. It does not verify that the SSRN copy is identical.'
    )
    review_scope = (
        'Le manuscrit a fait l’objet d’une relecture avec plusieurs IA. Aucune évaluation indépendante par les pairs n’est établie.'
        if fr else 'Multiple AI systems assisted with manuscript review. Independent peer review has not been established.'
    )
    rights = 'Tous droits réservés' if fr and p['rights'] == 'All rights reserved' else p['rights']
    return (
        f'<article class="section"><h2 lang="en">{h(p["title"])}</h2>'
        f'<p>François Mathieu · {h(p["version"])} · {p["pages"]} pages</p>'
        f'<p>{"Rédaction" if fr else "Written"} <time datetime="{h(p["date"])}">{h(p["date"])}</time> · '
        f'{"Mise en ligne SSRN" if fr else "SSRN posting"} <time datetime="{h(p["posted"])}">{h(p["posted"])}</time></p>'
        f'<p class="research-status">{h(p["status"][l])}</p><p>{h(p["description"][l])}</p>'
        f'<p class="scope-note">{h(review_scope)}</p><div class="actions">'
        f'<a class="button" href="{h(p["source"])}">{"Publication SSRN" if fr else "SSRN publication"} ↗</a>'
        f'<a class="button ghost" href="https://doi.org/{h(p["doi"])}">DOI SSRN ↗</a>{download}</div>'
        f'{rows}<h2>Citation</h2><p>{h(citation)}</p>'
        f'<p><a href="{h(local(d, l + "/about"))}">{"À propos de l’auteur" if fr else "About the author"}</a> · '
        f'<a href="https://api.crossref.org/works/{h(p["doi"])}">Crossref</a> · '
        f'<a href="https://openalex.org/W7171655015">OpenAlex</a></p>'
        f'<details><summary>{"Droits et provenance du manuscrit" if fr else "Manuscript rights and provenance"}</summary>'
        f'<p>{h(scope)}</p><p>{h(version_scope)} DOI {h(p["zenodo_doi"])}</p>'
        f'<p>{h(rights)} · {p["file_bytes"]} {"octets" if fr else "bytes"}</p>'
        f'<pre><code>SHA-256 {h(p["file_sha256"])}</code></pre><p>{h(hash_scope)}</p></details></article>'
    )
