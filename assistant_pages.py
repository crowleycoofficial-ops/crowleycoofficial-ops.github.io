"""Build the public, extractive documentary assistant corpus."""
import json,re
import substack_index
import documentary_records as canonical
from html import escape as h

def write_corpus(out,craft,history,research,data,profile=None):
    passages=[]
    def add(id,kind,title,body,route,anchor='',sources=None,status=None,context=None):
        assert re.fullmatch(r'[a-z0-9-]+',id)
        assert re.fullmatch(r'[a-z0-9/-]+',route)
        assert all(title[l] and body[l] for l in ('fr','en'))
        sources=sources or []
        assert all(x['url'].startswith('https://') for x in sources)
        passages.append(dict(id=id,kind=kind,title=title,text=body,route=route,anchor=anchor,sources=sources,status=status,context=context))
    if profile:
        status={'fr':'Parcours déclaré par l’auteur, non vérifié indépendamment','en':'Author-reported background, not independently verified'}
        context={'fr':'François Mathieu · auteur, créateur de Lux Ferox · parcours professionnel','en':'François Mathieu · author, creator of Lux Ferox · professional background'}
        add('author-profile','profile',{'fr':'Qui est François Mathieu ?','en':'Who is François Mathieu?'},profile['summary'],'craft/profile',status=status,context=context)
        add('author-education','profile',{'fr':'Formation de François Mathieu','en':'Education of François Mathieu'},profile['education'],'craft/profile',status=status,context=context)
        for e in profile['experience']:
            body={l:e['organization']+' : '+e['role'][l]+' ('+e['start']+' – '+(e['end'] or ('présent' if l=='fr' else 'present'))+'). '+' '.join(x[l] for x in e['details']) for l in ('fr','en')}
            add('author-career-'+e['id'],'profile',e['role'],body,'craft/profile','career-'+e['id'],status=status,context=context)
        for skill in profile['expertise']:
            add('author-skill-'+skill['id'],'profile',skill['title'],skill['description'],'craft/profile',status=status,context=context)
    for p in canonical.history_records(craft,history):
        add(p['id'],'history',p['title'],p['body'],p['route'],p['anchor'],p['sources'],context=p['context'])
    for p in research['publications']:
        add('publication-'+p['id'],'publication',{'fr':p['title'],'en':p['title']},p['description'],'research/publications',p['id'],[dict(title='Public repository index',url=p['source'])],status=p['status'],context={'fr':'Notice éditoriale ; DOI communiqué' if p.get('doi') else 'Notice éditoriale ; DOI non confirmé','en':'Editorial record; supplied DOI' if p.get('doi') else 'Editorial record; DOI not confirmed'})
        for i,n in enumerate(p.get('notes',[]),1):
            add(f'ccw-note-{i}','publication',n['title'],n['body'],p['detail_route'],f'ccw-note-{i}',[dict(title=f'Manuscript, p. {n["page"]} — SSRN record',url=p['source'])],status=p['status'],context={'fr':'Civilizational Cognitive War · synthèse éditoriale','en':'Civilizational Cognitive War · editorial summary'})
    for p in research['projects']:
        for i,part in enumerate(p['details'],1):
            add(f'project-{p["id"]}-{i}','project',part['title'],part['body'],'technology/'+p['id'],f'detail-{i}',[dict(title=s['label'],url=s['url']) for s in p['sources']],status=p['status'],context={'fr':p['name'],'en':p['name']})
    for i,p in enumerate(research['method'],1):
        add(f'method-{i}','method',p['title'],p['body'],'research/methodology',f'method-{i}',[dict(title='Public repository index',url=research['source'])])
    for p in data['books']:
        add('book-'+p['slug'],'book',p['title'],p['description'],'books/'+p['slug'],context={'fr':'Notice de catalogue, pas le texte du livre','en':'Catalogue description, not the book text'})
    for n in data.get('notes',[]):
        for i,s in enumerate(n['sections'],1):
            add(n['id'].lower()+'-'+str(i),'note',s['title'],s['text'],'notes/'+n['slug'],'part-'+str(i),[n['sources'][j-1] for j in s['refs']],status={'fr':'Synthèse éditoriale','en':'Editorial synthesis'},context=n['title'])
    for x in data.get('substack',[]):
        if erratum:=x.get('erratum'):
            add(x['id'],'note',erratum['title'],erratum['text'],'notes/substack/'+x['id'],
                anchor='erratum-'+erratum['id'],sources=erratum['sources'],
                status={'fr':'Correction documentaire datée','en':'Dated editorial correction'},
                context={'fr':'Texte original archivé dans la notice','en':'Original text archived in the record'})
            continue
        add(x['id'],'note',{'fr':x['title'],'en':x['title']},{'fr':x['description'] or x['title'],'en':x['description'] or x['title']},'notes/substack/'+x['id'],sources=[{'title':'Substack — original','url':x['url']}],status={'fr':'Notice éditoriale Substack ; non vérifiée indépendamment','en':'Substack editorial record; not independently verified'},context={'fr':'François Mathieu · extrait original','en':'François Mathieu · original-language excerpt'})
    # Full-text passages preserve original language; no translation is asserted.
    for x in data.get('substack_rows',[]):
        if x.get('erratum'):
            continue
        for i,chunk in enumerate(substack_index.chunks(x['text']),1):
            add(x['id']+'-body-'+str(i),'substack',{'fr':x['title'],'en':x['title']},{'fr':chunk,'en':chunk},x['route'],sources=[{'title':'Substack — original','url':x['url']}],status={'fr':'Texte éditorial original ; non vérifié indépendamment','en':'Original editorial text; not independently verified'},context={'fr':'François Mathieu · texte dans sa langue originale','en':'François Mathieu · original-language text'})
    for r in canonical.museum_records(craft):
        x=r['item']
        body={l:' '.join([x['creator']+' · '+(x['date'] or ('Date à confirmer' if l=='fr' else 'Date pending')),x['institution']+' · '+x['inventory'],x['rights']]) for l in ('fr','en')}
        add(r['id'],'museum',{l:x['title'] for l in ('fr','en')},body,r['route'],r['anchor'],[{'title':x['institution'],'url':x['url']}],status={'fr':'Notice de catalogue institutionnel reprise dans le portail ; non revérifiée en direct','en':'Institutional catalogue metadata reproduced on the portal; not reverified live'},context=r['context'])
        passages[-1]['inventory']=x['inventory']
    canonical.document_metadata(passages,{x['route']:x.get('language','und') for x in data.get('substack_rows',[])})
    assert len({p['id'] for p in passages})==len(passages)
    payload=dict(schema_version='1.0',corpus_version=history['version'],mode='extractive',passages=passages)
    (out/'assistant-corpus.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    return payload

def render(l,local,d):
    fr=l=='fr'
    title='Assistant documentaire' if fr else 'Documentary assistant'
    examples=['Que documente le dossier Carter 333 ?','Comment la taillanderie de Sheffield était-elle organisée ?','Quelle est la portée de la borne de Landauer dans AGI Lux Ferox ?','Que sait-on du Sutra du Diamant ?'] if fr else ['What does Carter file 333 document?','How was the Sheffield tool industry organised?','What is the scope of the Landauer bound in AGI Lux Ferox?','What is known about the Diamond Sutra?']
    chips=''.join(f'<button type="button" class="button ghost" data-example="{h(x)}">{h(x)}</button>' for x in examples)
    labels=[('','Tous les domaines' if fr else 'All domains'),('profile','Parcours de l’auteur' if fr else 'Author background'),('history','Histoire des métiers' if fr else 'Craft history'),('museum','Notices muséales' if fr else 'Museum records'),('publication','Publications' if fr else 'Publications'),('project','Projets' if fr else 'Projects'),('method','Méthode' if fr else 'Method'),('book','Livres (notices)' if fr else 'Books (records)'),('note','Notes éditoriales' if fr else 'Editorial notes'),('substack','Articles Substack' if fr else 'Substack articles')]
    opts=''.join(f'<option value="{h(k)}">{h(v)}</option>' for k,v in labels)
    note='Mode documentaire extractif : recherche classée et extraits textuels exacts, sans modèle génératif. Corpus public uniquement. Les sources citées sont celles du dossier ; elles ne sont pas consultées en direct.' if fr else 'Extractive documentary mode: ranked retrieval and exact text excerpts, without a generative model. Public corpus only. Cited sources come from the dossier; they are not retrieved live.'
    return f'''<section class="section assistant-shell" data-assistant data-corpus="{h(local(d,'assistant-corpus.json'))}" data-manifest="{h(local(d,'data-manifest.json'))}" data-root="{h(local(d,l))}">
    <p class="scope-note">{h(note)}</p><p><a href="{h(local(d,l+'/archives/publica'))}">{"Rechercher dans les notices des archives publiques" if fr else "Search public archive records"}</a></p>
    <div class="assistant-toolbar"><span class="kicker">LF / DOCUMENTARY RETRIEVAL</span><span data-assistant-state role="status">{"Chargement du corpus…" if fr else "Loading corpus…"}</span></div>
    <div class="assistant-examples">{chips}</div>
    <form data-assistant-form><label for="assistant-question">{h(title)} · {"Votre question" if fr else "Your question"}</label>
    <textarea id="assistant-question" rows="3" maxlength="400" required placeholder="{"Posez une question sur le corpus public" if fr else "Ask a question about the public corpus"}"></textarea>
    <div class="assistant-options"><label>{"Domaine" if fr else "Domain"}<select data-assistant-kind>{opts}</select></label><button class="button" type="submit" disabled>{"Interroger" if fr else "Ask"}</button><button type="button" class="button ghost" data-assistant-clear>{"Effacer" if fr else "Clear"}</button></div></form>
    <p class="muted">{"Questions traitées uniquement dans votre navigateur, sans historique persistant." if fr else "Questions processed only in your browser, without persistent history."}</p>
    <div data-assistant-results aria-live="polite"></div><button type="button" class="button ghost" data-assistant-export hidden>{"Exporter les réponses et citations" if fr else "Export answers and citations"}</button>
    <noscript><p>{"JavaScript est requis pour interroger le corpus. Le catalogue reste accessible." if fr else "JavaScript is required to query the corpus. The catalogue remains accessible."} <a href="{h(local(d,l+'/ai/explorer'))}">{"Explorateur" if fr else "Explorer"}</a></p></noscript>
    </section><script defer src="{h(local(d,'oculus-proof.js'))}"></script><script defer src="{h(local(d,'assistant-engine.js'))}"></script><script defer src="{h(local(d,'assistant-ui.js'))}"></script>'''
