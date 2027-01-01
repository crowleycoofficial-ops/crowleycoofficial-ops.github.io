"""Bilingual editorial catalogue; identifiers are never inferred from unknown editions."""
import museum_ui
import acquisitio
import conversio
import re
import hashlib
from zipfile import ZipFile
from datetime import date
from html import escape as h

CATALOGUE_FILTER_THRESHOLD = 8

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

def publish_covers(root,out,books):
    for book in books:
        spec=book.get('covers')
        if not spec:
            continue
        pack=root/spec['pack']
        if not pack.is_file():
            continue
        if pack.stat().st_size>10_000_000:
            raise ValueError('Cover pack exceeds size limit')
        languages=[lang for lang in ('fr','en') if lang in spec]
        if not languages:
            raise ValueError('Cover pack has no languages')
        expected={spec[lang]['file'] for lang in languages}
        with ZipFile(pack) as archive:
            entries=archive.infolist()
            if len(entries)!=len(expected) or {i.filename for i in entries}!=expected or sum(i.file_size for i in entries)>10_000_000:
                raise ValueError('Unexpected cover pack inventory')
            images={}
            for lang in languages:
                item=spec[lang]; name=item['file']
                if not re.fullmatch(r'[a-z0-9-]+[.]webp',name):
                    raise ValueError('Invalid cover filename')
                raw=archive.read(name)
                if len(raw)<12 or raw[:4]!=b'RIFF' or raw[8:12]!=b'WEBP' or hashlib.sha256(raw).hexdigest()!=item['sha256']:
                    raise ValueError('Cover integrity check failed: '+name)
                images[lang]=raw
        paths={}
        for lang,raw in images.items():
            path='assets/books/'+spec[lang]['file']
            target=out/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
            paths[lang]=path
        book['_published_covers']=paths

def cover_markup(l,book,lang,d,local):
    path=book.get('_published_covers',{}).get(lang)
    if not path:
        return ''
    src=h(local(d,path))
    name=book['title'][lang]
    if book.get('subtitle'):
        name+=' — '+book['subtitle'][lang]
    item=book['covers'][lang]
    label=(('Couverture Kindle : ' if l=='fr' else 'Kindle cover: ') if item.get('format')=='kindle' else ('Couverture : ' if l=='fr' else 'Cover: '))+name
    image=f'<img src="{src}" alt="{h(label)}" width="{int(item["width"])}" height="{int(item["height"])}" loading="lazy" decoding="async">'
    return '<figure class="book-cover museum-book-display">'+image+'</figure>'

def render_catalogue(l,books,d,local):
    fr=l=='fr'; cards=[]
    for b in books:
        name=b['title'][l]
        if b.get('subtitle'): name+=' — '+b['subtitle'][l]
        target=h(local(d,l+'/books/'+b['slug']))
        themes=' · '.join(b.get('themes',{}).get(l,[]))
        label = display_date(l, b['release']['date']) if b.get('release') else ''
        cover=cover_markup(l,b,l,d,local)
        date_markup = f'<p class="kicker">{h(label)}</p>' if label else ''
        action = conversio.purchase(l, b, "catalogue", limit=1)
        if not action:
            action = f'<a class="button ghost" href="{target}">{"Voir les éditions" if fr else "View editions"}</a>'
        if b.get('editorial_notes'):
            preview = "Lire l’aperçu" if fr else "Read the preview"
            action += f'<p><a href="{target}#reading-guide" aria-label="{preview} · {h(name)}">{preview}</a></p>'
        cards.append(
            f'<article class="card book-card">{cover}{date_markup}'
            f'<h3><a href="{target}">{h(name)}</a></h3>'
            f'<p>{h(b["description"][l])}</p><p class="muted">{h(themes)}</p>{action}</article>'
        )
    controls = ''
    if len(books) >= CATALOGUE_FILTER_THRESHOLD:
        controls = (
            f'<div data-book-controls hidden><label for="book-query">{"Filtrer les ouvrages" if fr else "Filter books"}</label>'
            f'<input id="book-query" type="search" placeholder="{"Titre ou thème" if fr else "Title or subject"}" aria-controls="book-results" data-book-query>'
            f'<button type="button" class="button ghost" data-book-reset>{"Effacer le filtre" if fr else "Clear filter"}</button>'
            f'<p role="status" aria-atomic="true" data-book-count>{len(books)} {"ouvrages affichés" if fr else "books displayed"}</p></div>'
        )
    return (
        f'<section class="section" data-book-catalogue><h2>{"Catalogue éditorial" if fr else "Editorial catalogue"}</h2>'
        f'<p>{"Éditions en français et en anglais" if fr else "French and English editions"}</p>'
        f'{controls}<div class="grid book-grid" id="book-results">{"".join(cards)}</div></section>'
    )

def render_book(l,b,d,local,url,identity):
    fr=l=='fr'; s='books/'+b['slug']; workid=url('fr',s)+'#work'
    title=b['title'][l]
    if b.get('subtitle'): title+=' — '+b['subtitle'][l]
    body=''
    if any(e.get('amazon') for _,e in edition_rows(b)) or b.get('unassigned_amazon'):
        label = "Voir les éditions sur Amazon" if fr else "View editions on Amazon"
        guide = ('<a class="button ghost" href="#reading-guide">'+("Lire un aperçu" if fr else "Read a preview")+'</a>') if b.get('editorial_notes') else ''
        body = f'<section class="section" data-book-purchase><div class="actions"><a class="button" href="#editions">{h(label)}</a>{guide}</div></section>'
    body+=f'<section class="section"><h2>{"Présentation" if fr else "Overview"}</h2><p>{h(b.get("overview",b["description"])[l])}</p>'
    if b.get('themes'):
        body+=f'<h3>{"Thèmes" if fr else "Subjects"}</h3><ul>'+''.join(f'<li>{h(t)}</li>' for t in b['themes'][l])+'</ul>'
    if b.get('release'):
        body+=f'<p><strong>{h(b["release"]["format"][l])}</strong> · {h(display_date(l,b["release"]["date"]))}</p>'
    if b.get('audience'):
        body+=f'<h3>{"À qui s’adresse cet ouvrage ?" if fr else "Who is this book for?"}</h3><p>{h(b["audience"][l])}</p>'
    body+='</section>'
    body+=f'<section class="section" id="editions"><h2>{"Éditions et liens de lecture" if fr else "Editions and reading links"}</h2><p>{"Prix et disponibilité sur Amazon." if fr else "Prices and availability on Amazon."}</p><div class="grid">'
    eds=[]
    for el,e in sorted(edition_rows(b), key=lambda row: row[0]!=l):
        isbn=e.get('isbn'); asin=e.get('asin'); fmt=e.get('format')
        fmt_label={'paperback':('Broché' if fr else 'Paperback'),'kindle':'Kindle'}.get(fmt,'')
        edition_id='edition'+('-'+fmt if fmt and (b['slug']=='daemon' or fmt!='paperback') else '')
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
            action=({'paperback':'Commander le broché sur Amazon','kindle':'Lire sur Kindle via Amazon'} if fr else {'paperback':'Order paperback on Amazon','kindle':'Read on Kindle via Amazon'}).get(fmt,'Voir sur Amazon' if fr else 'View on Amazon')
            links.append(conversio.purchase_link(el, b, "book", fmt or "edition", e["amazon"], f"{action} ({el.upper()})", "button"))
            if e.get('isbn_evidence',{}).get('commercial_listing_verified') is True:
                record['sameAs']=[e['amazon']]
        for i,g in enumerate(e.get('goodreads',[]),1):
            links.append(f'<a class="button ghost" href="{h(g)}">Goodreads{(" "+str(i)) if len(e["goodreads"])>1 else ""} ↗</a>')
        if not links:
            links.append('<p class="muted">'+('Liens par langue à confirmer.' if fr else 'Language-specific links pending confirmation.')+'</p>')
        details=(f'<p>ISBN-13&nbsp;: {h(isbn)}</p>' if isbn else '')+(f'<p>ASIN&nbsp;: {h(asin)}</p>' if asin else '')
        if isbn and e.get('isbn_status'):
            evidence=e.get('isbn_evidence',{})
            confirmed=e['isbn_status']=='isbn_verified_commercial'
            label=(('ISBN corroboré par un catalogue tiers.' if fr else 'ISBN corroborated by a third-party catalogue.') if confirmed else ('Source de l’ISBN : données bibliographiques de François Mathieu.' if fr else 'ISBN source: François Mathieu’s bibliographic records.'))
            provenance=f'<p class="muted">{h(label)}</p>'
            if confirmed and evidence.get('evidence_url'):
                provenance+=f'<p><a href="{h(evidence["evidence_url"])}">{"Notice bibliographique" if fr else "Bibliographic record"} ↗</a></p>'
            details+=f'<details><summary>{"Source de l’identifiant" if fr else "Identifier source"}</summary>{provenance}</details>'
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
        cover=''
        cover_format=b.get('covers',{}).get(el,{}).get('format')
        if el in b.get('_published_covers',{}) and (fmt==cover_format if cover_format else fmt!='kindle'):
            cover=cover_markup(l,b,el,d,local)
            path=b.get('_published_covers',{}).get(el)
            if path:
                record['image']=url('fr').removesuffix('fr/')+path
        eds.append(record)
        body+=f'<article class="card edition-card">{cover}<span class="kicker">{h(el.upper()+(" / "+fmt_label if fmt_label else ""))}</span><h3 lang="{el}">{h(name)}</h3><div class="actions">{"".join(links)}</div>{details}</article>'
    body+='</div>'
    if b.get('unassigned_amazon'):
        body+=f'<h3>{"Brochés : fiches Amazon confirmées par KDP" if fr else "Paperbacks: Amazon listings confirmed by KDP"}</h3><p class="muted">'+('Les deux liens sont confirmés ; leur correspondance avec les langues et les ISBN reste à vérifier. Les fiches Kindle ne sont pas encore référencées ici.' if fr else 'Both links are confirmed; their language and ISBN mapping remains to be verified. Kindle listing identifiers are not yet included.')+'</p><div class="actions">'
        for a in b['unassigned_amazon']:
            assert re.fullmatch(r'[A-Z0-9]{10}',a['asin'])
            body+=f'<a class="button" href="{h(a["url"])}">Amazon · {h(a["asin"])} ↗</a>'
        body+='</div>'
    sources = [b[key][l] for key in ('cover_note', 'metadata_source') if b.get(key)]
    if sources:
        label = "Sources bibliographiques et iconographiques" if fr else "Bibliographic and cover sources"
        body += f'<details><summary>{h(label)}</summary>' + ''.join(f'<p>{h(source)}</p>' for source in sources) + '</details>'
    body+='</section>'
    if b.get('editorial_notes'):
        body+=f'<section class="section" id="reading-guide"><h2>{"Aperçu de lecture" if fr else "Reading preview"}</h2><p class="muted">{"Ces notes présentent les idées du livre ; elles ne reproduisent pas un chapitre." if fr else "These notes introduce the book’s ideas; they are not a chapter excerpt."}</p>'
        for note in b['editorial_notes']:
            body+=f'<h3>{h(note["title"][l])}</h3><p>{h(note["text"][l])}</p>'
        body+='</section>'
    body+=acquisitio.reading(l,b,d,local)
    if b.get('related') or b.get('internal'):
        body+=f'<section class="section"><h2>{"Pour approfondir" if fr else "Further reading"}</h2><ul>'
        for a in b.get('related',[]):
            body+=f'<li><a href="{h(a["url"])}">{h(a["title"][l])} ↗</a></li>'
        for a in b.get('internal',[]):
            body+=f'<li><a href="{h(local(d,l+"/"+a["route"]))}">{h(a["title"][l])}</a></li>'
        body+='</ul></section>'
    body+=f'<p><a class="button ghost" href="{h(local(d,l+"/books"))}">{"Retour au catalogue" if fr else "Back to catalogue"}</a></p>'
    schema={'@type':'Book','@id':workid,'name':b['title']['fr'],'alternateName':b['title']['en'],'author':{'@id':identity},'description':b['description'][l],'workExample':eds}
    schema['url']=url(l,s)
    if l in b.get('_published_covers',{}):
        schema['image']=url(l).removesuffix(l+'/')+b['_published_covers'][l]
    schema['name']=title
    other='en' if fr else 'fr'
    schema['alternateName']=b['title'][other]+(' — '+b['subtitle'][other] if b.get('subtitle') else '')
    if b.get('release'):
        schema['datePublished']=b['release']['date']
    return body,schema
