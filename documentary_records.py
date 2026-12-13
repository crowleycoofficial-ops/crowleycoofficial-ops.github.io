"""Canonical records shared by public documentary projections."""
import hashlib
import json

def history_records(craft, history):
    for trade in craft['trades']:
        slug = trade['slug']
        dossier = history['trades'][slug]
        for i, part in enumerate(dossier['sections'], 1):
            ident = f'history-{slug}-{i}'
            yield dict(id=ident, trade=slug, title=part['title'], body=part['body'],
                       route='craft/'+slug, anchor=ident, refs=part['refs'],
                       sources=[dossier['sources'][n-1] for n in part['refs']],
                       context=trade['title'])

def museum_id(slug, item):
    key = json.dumps([slug, item['institution'], item['inventory'], item['url']],
                     ensure_ascii=False, separators=(',', ':'))
    return 'museum-'+slug+'-'+hashlib.sha256(key.encode('utf-8')).hexdigest()[:20]

def museum_records(craft):
    seen = set()
    for trade in craft['trades']:
        slug = trade['slug']
        for item in trade['heritage']:
            ident = museum_id(slug, item)
            if ident in seen:
                raise ValueError('Duplicate museum identity: '+ident)
            seen.add(ident)
            yield dict(id=ident, trade=slug, item=item, route='craft/'+slug,
                       anchor=ident, context=trade['title'])

def document_metadata(passages, language_by_route):
    """Preserve each citation ID; identical evidence can share a retrieval key.
    Never collapse records across different source, status, route or language.
    """
    for p in passages:
        route = p['route']
        # The source record may be a notice, not the underlying publication.
        if route.startswith('notes/substack/'):
            language = language_by_route.get(route) or 'und'
            p['language_scope'] = 'bilingual-fields' if p['anchor'].startswith('erratum-') else language
            p['document_id'] = route
            p['text_scope'] = 'original-text' if p['kind']=='substack' else 'metadata'
        else:
            p['language_scope'] = 'bilingual-fields'
            p['document_id'] = route
            p['text_scope'] = 'metadata' if p['kind'] in ('museum','book','publication') and not p['id'].startswith('ccw-note-') else 'editorial-excerpt'
        key = {k:p.get(k) for k in ('route','kind','title','text','sources','status','language_scope','text_scope')}
        p['evidence_key'] = hashlib.sha256(json.dumps(key, sort_keys=True, ensure_ascii=False,
            separators=(',', ':')).encode('utf-8')).hexdigest()
    return passages
