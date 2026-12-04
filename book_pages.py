"""Bilingual editorial catalogue; identifiers are never inferred from unknown editions."""
import re
from datetime import date
from html import escape as h

def valid_isbn(isbn):
    return len(isbn)==13 and isbn.isdigit() and sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(isbn))%10==0

def display_date(l,value):
    dt=date.fromisoformat(value)
    months=('janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre') if l=='fr' else ('January','February','March','April','May','June','July','August','September','October','November','December')
    return f'{dt.day} {months[dt.month-1]} {dt.year}'

def edition_rows(book):
    for lang, entry in book['editions'].items():
        yield lang, entry
        for extra in entry.get('additional_formats',[]):
            yield lang, extra

def render_catalogue(l,books,d,local):
    fr=l=='fr'; cards=[]
    for b in books:
        name=b['title'][l]
        if b.get('subtitle'): name+=' — '+b['subtitle'][l]
        target=h(local(d,l+'/books/'+b['slug']))
        themes=' · '.join(b.get('themes',{}).get(l,[]))
        label=(('Publication · ' if fr else 'Published · ')+display_date(l,b['release']['date'])) if b.get('release') else 'FR / EN'
        cards.append(f'<article class="card"><span class="kicker">{h(label)}</span><h2><a href="{target}">{h(name)}</a></h2><p>{h(b["description"][l])}</p><p class="muted">{h(themes)}</p><a class="button ghost" href="{target}">{"Découvrir le livre" if fr else "Explore the book"} ↗</a></article>')
    return f'<section class="section"><h2>{"Catalogue éditorial" if fr else "Editorial catalogue"}</h2><p>{len(books)} {"ouvrages · éditions françaises et anglaises" if fr else "works · French and English editions"}</p><label for="filter">{"Filtrer les ouvrages" if fr else "Filter books"}</label><input id="filter" type="search" placeholder="{"Titre ou thème" if fr else "Title or subject"}" data-filter><div class="grid">{"".join(cards)}</div></section>'

def render_book(l,b,d,local,url,identity):
    fr=l=='fr'; s='books/'+b['slug']; workid=url('fr',s)+'#work'
    title=b['title'][l]
    if b.get('subtitle'): title+=' — '+b['subtitle'][l]
    body=f'<section class="section"><h2>{"Présentation" if fr else "Overview"}</h2><p>{h(b.get("overview",b["description"])[l])}</p>'
    if b.get('themes'):
        body+=f'<h3>{"Thèmes" if fr else "Subjects"}</h3><ul>'+''.join(f'<li>{h(t)}</li>' for t in b['themes'][l])+'</ul>'
    if b.get('release'):
        body+=f'<p><strong>{h(b["release"]["format"][l])}</strong> · {h(display_date(l,b["release"]["date"]))}</p>'
    body+='</section>'
    body+=f'<section class="section"><h2>{"Éditions et liens de lecture" if fr else "Editions and reading links"}</h2><div class="grid">'
    eds=[]
    for el,e in edition_rows(b):
        isbn=e.get('isbn'); asin=e.get('asin'); fmt=e.get('format')
        fmt_label={'paperback':('Broché' if fr else 'Paperback'),'kindle':'Kindle'}.get(fmt,'')
        edition_id='edition'+('-'+fmt if fmt else '')
        name=b['title'][el]+(' — '+b['subtitle'][el] if b.get('subtitle') else '')
        record={'@type':'Book','@id':url(el,s)+'#'+edition_id,'name':name,'inLanguage':el,'author':{'@id':identity},'url':url(el,s),'exampleOfWork':{'@id':workid}}
        if isbn:
            assert valid_isbn(isbn), isbn
            record['isbn']=isbn
        if asin:
            assert re.fullmatch(r'[A-Z0-9]{10}',asin)
            record['identifier']={'@type':'PropertyValue','propertyID':'ASIN','value':asin}
        if fmt:
            record['bookFormat']='https://schema.org/'+{'paperback':'Paperback','kindle':'EBook'}[fmt]
        if e.get('publication_date'):
            record['datePublished']=e['publication_date']
        if e.get('publisher'):
            record['publisher']={'@type':'Organization','name':e['publisher']}
        if e.get('pages') and fmt!='kindle':
            record['numberOfPages']=e['pages']
        links=[]
        if e.get('amazon'):
            links.append(f'<a class="button" href="{h(e["amazon"])}">Amazon ↗</a>')
            record['sameAs']=[e['amazon']]
        for i,g in enumerate(e.get('goodreads',[]),1):
            links.append(f'<a class="button ghost" href="{h(g)}">Goodreads{(" "+str(i)) if len(e["goodreads"])>1 else ""} ↗</a>')
        if not links:
            links.append('<p class="muted">'+('Liens par langue à confirmer.' if fr else 'Language-specific links pending confirmation.')+'</p>')
        details=(f'<p>ISBN-13 : {h(isbn)}</p>' if isbn else '')+(f'<p>ASIN : {h(asin)}</p>' if asin else '')
        if e.get('publication_date'):
            details+=f'<p>{h(display_date(l,e["publication_date"]))}</p>'
        if e.get('pages'):
            label=('Pagination indiquée par Amazon pour Kindle' if fr else 'Amazon-listed Kindle page count') if fmt=='kindle' else ('Pages du broché' if fr else 'Paperback pages')
            details+=f'<p>{h(label)} : {e["pages"]}</p>'
        if e.get('publisher'):
            details+=f'<p>{h(e["publisher"])}</p>'
        if e.get('file_size_mb'):
            size=str(e['file_size_mb']).replace('.',',') if fr else str(e['file_size_mb'])
            details+=f'<p>{size} {"Mo" if fr else "MB"} · {"Lecteur d’écran pris en charge" if fr else "Screen reader supported"}</p>'
        eds.append(record)
        body+=f'<article class="card"><span class="kicker">{h(el.upper()+(" / "+fmt_label if fmt_label else ""))}</span><h3>{h(name)}</h3>{details}<div class="actions">{"".join(links)}</div></article>'
    body+='</div>'
    if b.get('unassigned_amazon'):
        body+=f'<h3>{"Brochés : fiches Amazon confirmées par KDP" if fr else "Paperbacks: Amazon listings confirmed by KDP"}</h3><p class="muted">'+('Les deux liens sont confirmés ; leur correspondance avec les langues et les ISBN reste à vérifier. Les fiches Kindle ne sont pas encore référencées ici.' if fr else 'Both links are confirmed; their language and ISBN mapping remains to be verified. Kindle listing identifiers are not yet included.')+'</p><div class="actions">'
        for a in b['unassigned_amazon']:
            assert re.fullmatch(r'[A-Z0-9]{10}',a['asin'])
            body+=f'<a class="button" href="{h(a["url"])}">Amazon · {h(a["asin"])} ↗</a>'
        body+='</div>'
    if b.get('metadata_source'):
        body+=f'<p class="muted">{h(b["metadata_source"][l])}</p>'
    body+='</section>'
    if b.get('related') or b.get('internal'):
        body+=f'<section class="section"><h2>{"Pour approfondir" if fr else "Further reading"}</h2><ul>'
        for a in b.get('related',[]):
            body+=f'<li><a href="{h(a["url"])}">{h(a["title"][l])} ↗</a></li>'
        for a in b.get('internal',[]):
            body+=f'<li><a href="{h(local(d,l+"/"+a["route"]))}">{h(a["title"][l])} ↗</a></li>'
        body+='</ul></section>'
    body+=f'<p><a class="button ghost" href="{h(local(d,l+"/books"))}">{"Retour au catalogue" if fr else "Back to catalogue"}</a></p>'
    schema={'@type':'Book','@id':workid,'name':b['title']['fr'],'alternateName':b['title']['en'],'author':{'@id':identity},'description':b['description'][l],'workExample':eds}
    return body,schema
