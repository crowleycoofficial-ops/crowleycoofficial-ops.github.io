"""Public research and technology pages, provenance-aware static indexes."""
from html import escape as h
import json, hashlib, re
import assistant_pages
ROUTES={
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
                assert p['source'].startswith('https://') and p['doi'] is None
            else:
                assert all(s['url'].startswith('https://') for s in p['sources'])
    return r
def routes(r):
    return [*ROUTES,*['technology/'+p['id'] for p in r['projects']]]
def hub(l,section,r,local,d):
    fr=l=='fr'; opts=[]
    for slug,m in ROUTES.items():
        if slug.startswith(section+'/'):opts.append((slug,m[0 if fr else 1],m[2 if fr else 3]))
    if section=='technology':
        opts.extend(('technology/'+p['id'],p['name'],p['description'][l]) for p in r['projects'])
    return '<div class="grid research-hub">'+''.join(f'<article class="card"><span class="kicker">{h(section.upper())}</span><h2><a href="{h(local(d,l+"/"+slug))}">{h(t)}</a></h2><p>{h(desc)}</p></article>' for slug,t,desc in opts)+'</div>'
def project_status(l,p):
    return h(p['status'][l])
def metrics(l,r,idx):
    fr=l=='fr'
    vals=[(len(r['publications']),'Notices sélectionnées' if fr else 'Selected records'),(len(r['projects']),'Projets' if fr else 'Projects'),(sum(p['kind']=='article' for p in idx['records']),'Sections historiques' if fr else 'History sections')]
    return '<div class="research-metrics">'+''.join(f'<div><strong>{n}</strong><span>{h(t)}</span></div>' for n,t in vals)+'</div>'
def make_public_index(out,r,idx,data):
    entries=[]
    for p in r['publications']:
        entries.append(dict(id='publication-'+p['id'],kind='publication',title={'fr':p['title'],'en':p['title']},description=p['description'],route='research/publications',anchor=p['id'],source=p['source']))
    for p in r['projects']:
        entries.append(dict(id='project-'+p['id'],kind='project',title={'fr':p['name'],'en':p['name']},description=p['description'],route='technology/'+p['id'],anchor=''))
    for p in data['books']:
        entries.append(dict(id='book-'+p['slug'],kind='book',title=p['title'],description=p['description'],route='books/'+p['slug'],anchor=''))
    for p in idx['records']:
        if p['kind']=='article':
            entries.append(dict(id=p['anchor'],kind='history',title=p['title'],description=p['body'],route='craft/'+p['trade'],anchor=p['anchor']))
    public=dict(schema_version='1.0',corpus_version=idx['corpus_version'],entries=entries)
    (out/'public-index.json').write_text(json.dumps(public,ensure_ascii=False,indent=2),encoding='utf-8')
    return public
def manifest(out,version):
    names=['catalogue.json','portal.json','craft.json','craft-history.json','discovery.json','research.json','public-index.json','assistant-corpus.json','llms.txt']
    files=[]
    for name in names:
        b=(out/name).read_bytes()
        files.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    payload=dict(version=version,algorithm='SHA-256',scope='Public data files; this manifest is excluded. Integrity only, no signature.',files=files)
    (out/'data-manifest.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
def render(l,s,r,public,local,d):
    fr=l=='fr'
    if s=='ai/assistant':return assistant_pages.render(l,local,d)
    if s=='research/publications':
        parts=[]
        for p in sorted(r['publications'],key=lambda x:x['date'],reverse=True):
            citation='François Mathieu. '+p['title']+'. '+p['version']+' ('+p['date']+'). '+p['source']
            parts.append(f'<article class="discovery-record" id="{h(p["id"])}" data-kind="{h(p["layer"])}"><span class="kicker">{h(p["layer"])} · {h(p["version"])} · {h(p["date"])}</span><h2>{h(p["title"])}</h2><p>{h(p["description"][l])}</p><p class="research-status">{h(p["status"][l])} · {"Déclaré par l’auteur" if fr else "Author-reported"}</p><p class="muted">{"DOI non confirmé" if fr else "DOI not confirmed"}</p><a href="{h(p["source"])}">{"Index source" if fr else "Source index"} ↗</a><details><summary>{"Citation indicative" if fr else "Indicative citation"}</summary><p>{h(citation)}</p></details></article>')
        filters=sorted({p['layer'] for p in r['publications']})
        return f'<p class="scope-note">{h(r["publication_scope"][l])}</p><p><a href="{h(r["community"])}">{"Communauté Zenodo" if fr else "Zenodo community"} ↗</a></p>'+filter_panel(l,parts,[(x,x) for x in filters],"Couche" if fr else "Layer")
    if s=='research/methodology':
        return '<article class="section">'+''.join(f'<section class="history-part" id="method-{i}"><h2>{h(p["title"][l])}</h2><p>{h(p["body"][l])}</p></section>' for i,p in enumerate(r['method'],1))+f'<p><a href="{h(r["source"])}">{"Index de référence" if fr else "Reference index"} ↗</a></p></article>'
    if s.startswith('technology/'):
        p=next(x for x in r['projects'] if s.endswith('/'+x['id']))
        src=''.join(f'<li><a href="{h(x["url"])}">{h(x["label"])}</a></li>' for x in p['sources'])
        return f'<article class="section"><span class="research-status">{project_status(l,p)}</span>'+''.join(f'<section class="history-part" id="detail-{i}"><h2>{h(x["title"][l])}</h2><p>{h(x["body"][l])}</p></section>' for i,x in enumerate(p['details'],1))+(f'<h2>{"Sources publiques" if fr else "Public sources"}</h2><ul>{src}</ul>' if src else f'<p class="muted">{"Présentation éditoriale ; aucun dépôt public associé dans ce registre." if fr else "Editorial overview; no associated public repository in this registry."}</p>')+'</article>'
    if s=='ai/explorer':
        labels={'publication':('Recherche','Research'),'project':('Projet','Project'),'book':('Livre','Book'),'history':('Histoire','History')}
        parts=[]
        for p in public['entries']:
            target=h(local(d,l+'/'+p['route'])+('#'+p['anchor'] if p['anchor'] else ''))
            desc=p['description'][l]
            parts.append(f'<article class="discovery-record" data-kind="{h(p["kind"])}"><span class="kicker">{h(labels[p["kind"]][0 if fr else 1])}</span><h2><a href="{target}">{h(p["title"][l])}</a></h2><p>{h(desc)}</p></article>')
        return filter_panel(l,parts,[(k,v[0 if fr else 1]) for k,v in labels.items()],"Type" if fr else "Type")
    if s=='ai/data':
        files=['catalogue.json','portal.json','craft.json','craft-history.json','discovery.json','research.json','public-index.json','assistant-corpus.json','data-manifest.json','llms.txt']
        rows=''.join(f'<li><a href="{h(local(d,x))}">{h(x)}</a></li>' for x in files)
        msg=('Le portail expose des fichiers statiques en lecture seule. Le manifeste SHA-256 permet de comparer les octets téléchargés à ceux du registre publié ; il ne constitue pas une signature ni une attestation d’identité. Aucun MCP, modèle hébergé ou service d’exécution distant n’est disponible.' if fr else 'The portal exposes read-only static files. The SHA-256 manifest compares downloaded bytes with published records; it is neither a signature nor an identity attestation. No MCP, hosted model or remote execution service is available.')
        return f'<section class="section"><p class="scope-note">{h(msg)}</p><ul>{rows}</ul><h2>{"Vérification locale" if fr else "Local verification"}</h2><pre><code>sha256sum research.json</code></pre><p>{"Comparer le résultat au champ sha256 dans data-manifest.json." if fr else "Compare the result with the sha256 field in data-manifest.json."}</p></section>'
    raise ValueError(s)
def filter_panel(l,parts,filters,label):
    fr=l=='fr'
    opts='<option value="">'+('Tout' if fr else 'All')+'</option>'+''.join(f'<option value="{h(k)}">{h(v)}</option>' for k,v in filters)
    return f'<section class="section" data-resource-search><div class="discovery-controls"><label>{"Recherche" if fr else "Search"}<input type="search" data-resource-query></label><label>{h(label)}<select data-resource-kind>{opts}</select></label><button class="button ghost" type="button" data-resource-reset>{"Réinitialiser" if fr else "Reset"}</button></div><p data-resource-count aria-live="polite">{len(parts)} {"résultats" if fr else "results"}</p>{"".join(parts)}</section>'
