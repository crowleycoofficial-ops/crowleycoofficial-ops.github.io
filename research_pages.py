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
    for key in ('publications','projects'):
        ids=set()
        for p in r[key]:
            assert re.fullmatch(r'[a-z0-9-]+',p['id']) and p['id'] not in ids
            ids.add(p['id'])
            assert all(p['description'][l] for l in ('fr','en'))
            if key=='publications':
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
def metrics(l,r,idx):
    fr=l=='fr'
    vals=[(len(r['publications']),'Notices sélectionnées' if fr else 'Selected records'),(len(r['projects']),'Projets' if fr else 'Projects'),(sum(p['kind']=='article' for p in idx['records']),'Sections historiques' if fr else 'History sections')]
    return '<div class="research-metrics">'+''.join(f'<div><strong>{n}</strong><span>{h(t)}</span></div>' for n,t in vals)+'</div>'
def make_public_index(out,r,idx,data):
    entries=[]
    for p in r['publications']:
        entries.append(dict(id='publication-'+p['id'],kind='publication',title={'fr':p['title'],'en':p['title']},description=p['description'],route='research/publications',anchor=p['id'],source=p['source'],provenance={k:p[k] for k in ('register','register_basis','evaluation','existence','identification','integrity','archival_status','external_notice','contained_in_record') if k in p}))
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
        entries.append(dict(id=x['id'],kind='note',title={'fr':x['title'],'en':x['title']},description={'fr':x['description'] or x['title'],'en':x['description'] or x['title']},route='notes/substack/'+x['id'],anchor='',source=x['url']))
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
        for p in sorted(r['publications'],key=lambda x:x['date'],reverse=True):
            citation='François Mathieu. '+p['title']+'. '+p['version']+' ('+p['date']+'). '+p['source']
            doi_note=('DOI : '+p['doi']) if p.get('doi') else ('DOI non confirmé' if fr else 'DOI not confirmed')
            detail=f'<p><a href="{h(local(d,l+"/"+p["detail_route"]))}">{"Dossier dédié" if fr else "Dedicated record"} ↗</a></p>' if p.get('detail_route') else ''
            parts.append(f'<article class="discovery-record" id="{h(p["id"])}" data-kind="{h(p["layer"])}"><span class="kicker">{h(p["layer"])} · {h(p["version"])} · {h(p["date"])}</span><h2>{h(p["title"])}</h2><p>{h(p["description"][l])}</p><p class="research-status">{h(p["status"][l])} · {"Déclaré par l’auteur" if fr else "Author-reported"}</p><p class="muted">{h(doi_note)}</p>{external_notice_link(l,p)}{contained_record_links(l,p)}<p class="scope-note">{"Évaluation indépendante par les pairs non établie. La notice ne vaut pas validation empirique." if fr else "Independent peer review not established. This record is not empirical validation."}</p><p class="muted">{("Provenance du registre : index bibliographique uniquement" if fr else "Registry provenance: bibliographic index only") if p.get("evidence_scope")=="bibliographic-index-only" else ("Document et métadonnées fournis par l’auteur" if fr else "Author-supplied document and metadata")}</p>{detail}<a href="{h(p["source"])}">{"Index source" if fr else "Source index"} ↗</a><details><summary>{"Citation indicative" if fr else "Indicative citation"}</summary><p>{h(citation)}</p></details></article>')
        extra=r.get('index_only_references',[])
        references=''.join(f'<li id="{h(p["id"])}"><span>{h(p["title"])}</span> · {h(p["version"])} · {h(p["date"])} · <a href="{h(p["source"])}">{"Index source" if fr else "Source index"}</a>{external_notice_link(l,p)}</li>' for p in extra)
        supplementary=(f'<section class="section"><h2>{"Références complémentaires de l’index" if fr else "Additional index references"}</h2><p class="muted">{h(r["index_concordance"]["note"][l])}</p><ul>{references}</ul></section>' if extra else '')
        review_policy=r.get('editorial_review_policy',{}).get(l,'')
        filters=sorted({p['layer'] for p in r['publications']})
        return f'<p class="scope-note">{h(r["publication_scope"][l])}</p><p><a href="{h(r["community"])}">{"Communauté Zenodo" if fr else "Zenodo community"} ↗</a></p>'+filter_panel(l,parts,[(x,x) for x in filters],"Couche" if fr else "Layer")+supplementary+(f'<p class="scope-note">{h(review_policy)}</p>' if review_policy else '')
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
        msg=('Le portail expose des fichiers statiques en lecture seule. Le manifeste SHA-256 permet de comparer les octets téléchargés à ceux du registre publié ; il ne constitue pas une signature ni une attestation d’identité. Aucun MCP, modèle hébergé ou service d’exécution distant n’est disponible.' if fr else 'The portal exposes read-only static files. The SHA-256 manifest compares downloaded bytes with published records; it is neither a signature nor an identity attestation. No MCP, hosted model or remote execution service is available.')
        return f'<section class="section"><p class="scope-note">{h(msg)}</p><ul>{rows}</ul><h2>{"Vérification locale" if fr else "Local verification"}</h2><pre><code>sha256sum research.json</code></pre><p>{"Comparer le résultat au champ sha256 dans data-manifest.json." if fr else "Compare the result with the sha256 field in data-manifest.json."}</p></section>'
    raise ValueError(s)
def filter_panel(l,parts,filters,label):
    fr=l=='fr'
    opts='<option value="">'+('Tout' if fr else 'All')+'</option>'+''.join(f'<option value="{h(k)}">{h(v)}</option>' for k,v in filters)
    return f'<section class="section" data-resource-search><div class="discovery-controls"><label>{"Recherche" if fr else "Search"}<input type="search" data-resource-query></label><label>{h(label)}<select data-resource-kind>{opts}</select></label><button class="button ghost" type="button" data-resource-reset>{"Réinitialiser" if fr else "Reset"}</button></div><p data-resource-count aria-live="polite">{len(parts)} {"résultats" if fr else "results"}</p>{"".join(parts)}</section>'

def render_ccw(l,r,local,d):
    fr=l=='fr'; p=next(x for x in r['publications'] if x['id']=='civilizational-cognitive-war')
    rows=''.join(f'<section class="history-part" id="ccw-note-{i}"><h2>{h(n["title"][l])}</h2><p>{h(n["body"][l])}</p><p class="muted">{"Page du manuscrit" if fr else "Manuscript page"} {n["page"]}</p></section>' for i,n in enumerate(p['notes'],1))
    citation='Mathieu, François. '+p['title']+' (March 30, 2026). DOI: '+p['doi']
    hosted = p['file_sha256'] in r.get('published_pdf_hashes', ())
    scope=('Notice éditoriale établie à partir du PDF communiqué par l’auteur et des métadonnées SSRN fournies. ' if fr else 'Editorial record based on the author-supplied PDF and SSRN metadata. ')
    scope += (('Le PDF intégral fourni par l’auteur est hébergé dans la bibliothèque technique. ' if hosted else 'Le PDF intégral n’est pas publié dans la bibliothèque technique. ') if fr else ('The complete author-supplied PDF is hosted in the technical library. ' if hosted else 'The complete PDF is not published in the technical library. '))
    scope += 'La résolution des DOI n’a pas été vérifiée en direct.' if fr else 'DOI resolution has not been verified live.'
    download = f'<a class="button ghost" href="{h(local(d, "technical-library/"+p["file_sha256"]+"/original.pdf"))}">{"PDF intégral fourni par l’auteur" if fr else "Complete author-supplied PDF"} ↗</a>' if hosted else ''
    return f'<article class="section"><span class="kicker">LUX FEROX INDEPENDENT RESEARCH / HWE</span><h2>{h(p["title"])}</h2><p>François Mathieu · {h(p["version"])} · {p["pages"]} pages</p><p>{"Rédigé" if fr else "Written"} : {p["date"]} · {"Mise en ligne SSRN (date communiquée)" if fr else "SSRN posting (supplied date)"} : {p["posted"]}</p><p class="research-status">{h(p["status"][l])}</p><p class="muted">{"Revue indépendante par les pairs non établie ; revue multi-IA distincte d’une validation scientifique externe." if fr else "Independent peer review not established; multi-AI review is distinct from external scientific validation."}</p><p>{h(p["description"][l])}</p><p class="scope-note">{h(scope)}</p><p><a class="button" href="{h(p["source"])}">{"Publication SSRN" if fr else "SSRN publication"} ↗</a> <a class="button ghost" href="https://doi.org/{h(p["doi"])}">DOI SSRN ↗</a> {download}</p><p class="muted">Zenodo DOI ({"déclaré dans le manuscrit, correspondance de version non confirmée" if fr else "reported in the manuscript, version mapping unconfirmed"}) : {h(p["zenodo_doi"])}</p>{rows}<h2>{"Citation" if fr else "Citation"}</h2><p>{h(citation)}</p><h2>{"Droits et identification du fichier fourni" if fr else "Rights and identification of supplied file"}</h2><p>{h(p["rights"])} · {p["file_bytes"]} bytes</p><pre><code>SHA-256 {h(p["file_sha256"])}</code></pre><p class="muted">{"Empreinte du fichier fourni, non d’un téléchargement vérifié depuis SSRN." if fr else "Hash of the supplied file, not a verified download from SSRN."}</p></article>'
