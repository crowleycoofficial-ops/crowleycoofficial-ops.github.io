"""Five primary navigation entries, accessible progressive enhancement."""
from html import escape as h
from html.parser import HTMLParser

PRIMARY = (
    ('craft', 'Atelier', 'Workshop'),
    ('books', 'Livres', 'Books'),
    ('library', 'Bibliothèque', 'Library'),
)
GROUPS = (
    ('Recherche', 'Research', (
        ('research','Publications et recherche','Publications and research'),
        ('notes','Notes scientifiques','Research notes'),
        ('news','Actualités / Observatory','News / Observatory'),
    )),
    ('Technologies & plus','Technology & more', (
        ('technology','Technologies et IA','Technology and AI'),
        ('miners','MINERS','MINERS'),
        ('ai','Ressources IA','AI resources'),
        ('archives','Archives','Archives'),
        ('about','À propos','About'),
    )),
)

def render(l,s,link):
    fr=l=='fr'
    def active(route):
        return s==route or s.startswith(route+'/')
    def item(record):
        route,a,b=record
        current=(' aria-current="page"' if s==route else ' aria-current="location"') if active(route) else ''
        return f'<a href="{h(link(l+"/"+route))}"{current}>{h(a if fr else b)}</a>'
    parts=[item(r) for r in PRIMARY]
    for a,b,children in GROUPS:
        current=' data-current="true"' if any(active(r[0]) for r in children) else ''
        parts.append(f'<details class="lf-nav-group"{current}><summary>{h(a if fr else b)}</summary><div class="lf-nav-sub">{"".join(item(r) for r in children)}</div></details>')
    return f'<button type="button" class="lf-nav-toggle" aria-controls="lf-primary-navigation" aria-expanded="true" hidden>{("Menu" if fr else "Menu")}</button><nav class="lf-primary-nav" id="lf-primary-navigation" aria-label="{("Navigation principale" if fr else "Main navigation")}">{"".join(parts)}</nav>'

class NavigationParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_nav=False
        self.depth=0
        self.entries=0
        self.hrefs=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='nav' and attrs.get('id')=='lf-primary-navigation':
            self.in_nav=True
            self.depth=0
            return
        if not self.in_nav:
            return
        if self.depth==0 and tag in ('a','details'):
            self.entries+=1
        if tag=='a':
            self.hrefs.append(attrs.get('href'))
        if tag in ('details','div','summary','a'):
            self.depth+=1
    def handle_endtag(self,tag):
        if not self.in_nav:return
        if tag=='nav':
            self.in_nav=False
        elif tag in ('details','div','summary','a'):
            self.depth-=1

def audit(out,urls,base):
    import os
    targets=[r[0] for r in PRIMARY]+[r[0] for _,_,g in GROUPS for r in g]
    count=0
    for l in ('fr','en'):
        for route in ('','craft','craft/contact','craft/whipmaking','craft/whipmaking/atelier','research','technology','news','miners','legal','privacy'):
            page=out/l/route/'index.html'
            # Observatory may have an independent template: checked in its own audit.
            if route=='news':continue
            p=NavigationParser();p.feed(page.read_text(encoding='utf-8'))
            assert p.entries==5,(l,route,p.entries)
            assert len(p.hrefs)==len(targets)==11,(l,route,p.hrefs)
            for target in targets:
                expected=os.path.relpath(out/l/target,page.parent)+'/'
                assert expected in p.hrefs,(l,route,target,expected)
            count+=1
    print(f'PASS: NAVIGATIO five entries, 11 destinations, {count} representative bilingual pages.')
