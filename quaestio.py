"""QUAESTIO: a derived search index of the already-public French portal.
No acquisition, remote inference, or private files. Existing textual passages
remain excerpts, not full book/PDF contents or new scientific assertions.
"""
import json,re
from html import escape as h
from html.parser import HTMLParser

ROUTE=re.compile(r'(?:[a-z0-9][a-z0-9_-]*(?:/[a-z0-9][a-z0-9_-]*)*)?')
ANCHOR=re.compile(r'[A-Za-z0-9_-]*')
def fr(x):
    return str(x.get('fr') or '') if isinstance(x,dict) else str(x or '')

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title='';self.description='';self.in_title=False
        self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='title':self.in_title=True
        if tag=='meta' and a.get('name')=='description':
            self.description=a.get('content','')
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
    def handle_data(self,data):
        if self.in_title:self.title+=data

def render(link):
    return (
        f'<section class="quaestio" data-quaestio data-index="{h(link("quaestio-fr.json"))}" data-root="{h(link("fr"))}" aria-label="Recherche globale">'
        '<form data-quaestio-form role="search" hidden><label for="quaestio-query">Rechercher dans Lux Ferox</label>'
        '<div class="quaestio-controls"><input id="quaestio-query" name="q" type="search" maxlength="160" required autocomplete="off" placeholder="Livre, auteur, dossier, sujet, ISBN…">'
        '<button type="submit" class="button">Rechercher</button><button type="button" class="button ghost" data-quaestio-clear>Effacer</button></div></form>'
        '<p class="quaestio-scope">Pages, notices et passages publics indexés · recherche locale, sans IA générative.</p>'
        '<p class="quaestio-fallback"><a href="'+h(link("fr/ai/explorer"))+'">Explorateur documentaire</a> · <a href="'+h(link("fr/library"))+'">Bibliothèque</a></p>'
        '<p data-quaestio-status role="status" aria-live="polite"></p>'
        '<ol data-quaestio-results aria-label="Résultats de recherche" hidden></ol>'
        '<button type="button" class="button ghost" data-quaestio-more hidden>Afficher plus de résultats</button></section>'
    )

def publish(out,urls,base,public,corpus,library,archives):
    prefix=base+'fr/'
    routes=sorted({u[len(prefix):].rstrip('/') for u in urls if u.startswith(prefix)})
    pages={}
    for route in routes:
        assert ROUTE.fullmatch(route),(route,'QUAESTIO route')
        file=out/'fr'/route/'index.html'
        assert file.is_file(),route
        parser=Metadata();parser.feed(file.read_text(encoding='utf-8'))
        assert parser.title.strip(),route
        pages[route]=parser
    rows=[];seen=set()
    def add(kind,title,body,route,anchor='',context='',status='',keywords=''):
        title=fr(title).strip();body=fr(body).strip()
        anchor=anchor or ''
        assert route in pages,(route,'QUAESTIO target')
        assert ANCHOR.fullmatch(anchor) and (not anchor or anchor in pages[route].ids),(route,anchor)
        assert title,(route,kind)
        row=dict(kind=kind,title=title,text=body,route=route,anchor=anchor,context=fr(context),status=fr(status),keywords=fr(keywords))
        key=tuple(row.values())
        if key not in seen:seen.add(key);rows.append(row)
    for route,p in pages.items():
        add('page',p.title.removesuffix(' | Lux Ferox').strip(),p.description,route)
    for x in public['entries']:
        add(x['kind'],x['title'],x['description'],x['route'],x.get('anchor',''))
    for x in corpus['passages']:
        add(x['kind'],x['title'],x['text'],x['route'],x.get('anchor',''),x.get('context'),x.get('status'))
    for x in library['entries']:
        if x['kind']=='history':continue
        ids=[x.get('doi') or '',x.get('version') or '',x.get('date') or '']
        for edition in x.get('editions',{}).values():
            ids.extend(str(edition.get(k) or '') for k in ('isbn','asin'))
        add('book' if x['kind']=='book' else 'publication',x['title'],x['description'],x['route'],x.get('anchor',''),status=x.get('status'),keywords=' '.join(ids))
    for x in archives['records']:
        add('archive',x['title'],' · '.join(str(x[k] or '') for k in ('institution','country','edition','accession','release_date','status')),
            'archives/publica',context='Notice du catalogue des archives publiques')
    payload=dict(schema='lf.quaestio.v1',language='fr',pages=len(pages),entries=rows)
    raw=json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    assert 0<len(raw)<=12_000_000 and len(rows)>=len(pages)
    (out/'quaestio-fr.json').write_bytes(raw)
    print(f'QUAESTIO_PASS {len(pages)} French pages, {len(rows)} public search entries, {len(raw)} bytes.')
