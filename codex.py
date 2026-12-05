"""CODEX: layout metadata and a conservative static reading index.

The original HTML is preserved byte for byte except for newly inserted heading
IDs. Existing citation fragments, headings, links and structured data are not
rewritten. The index is limited to selected editorial pages.
"""
from html.parser import HTMLParser
from html import escape
import re

VOID={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
CHAPTERS={"craft":"01","books":"02","research":"03","technology":"04",
          "archives":"05","ai":"06","about":"07","library":"08","notes":"09"}
INDEX_ROUTES={"books","notes","about"}

class Headings(HTMLParser):
    def __init__(self,body):
        super().__init__(convert_charrefs=True)
        self.stack=[]
        self.ids=set()
        self.headings=[]
        self.current=None
        self.offsets=[0]
        for m in re.finditer("\n",body):
            self.offsets.append(m.end())
        self.feed(body)
        self.close()

    def handle_starttag(self,tag,attrs):
        attr=dict(attrs)
        if attr.get("id"):
            self.ids.add(attr["id"])
        # Only a heading at the document level or directly within a top-level
        # section/article. Exclude cards, menus, filters, individual records.
        if tag=="h2" and (not self.stack or
             (len(self.stack)==1 and self.stack[0] in ("section","article"))):
            line,col=self.getpos()
            self.current={"at":self.offsets[line-1]+col,"id":attr.get("id"),"text":[]}
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_data(self,data):
        if self.current is not None:
            self.current["text"].append(data)

    def handle_endtag(self,tag):
        if tag=="h2" and self.current is not None:
            self.headings.append(self.current)
            self.current=None
        if tag in self.stack:
            while self.stack:
                if self.stack.pop()==tag:
                    break

def h(value):
    return escape(str(value),quote=True)

def folio(l,s):
    if not s:
        return ""
    chapter=CHAPTERS.get(s.split("/")[0])
    if not chapter:
        return ""
    # No fabricated printed page number. Label the actual route as the folio.
    leaf=s.split("/")[-1]
    mark="CH. "+chapter+" / "+("INDEX" if "/" not in s else leaf.upper().replace("-"," "))
    return f'<div class="codex-folio"><span>{h(mark)}</span><span>{h(l.upper())}</span></div>'

def reading(l,s,body):
    if s not in INDEX_ROUTES:
        return body
    parser=Headings(body)
    if not 2<=len(parser.headings)<=16:
        return body
    items=[]
    edits=[]
    used=set()
    for i,entry in enumerate(parser.headings,1):
        label=" ".join("".join(entry["text"]).split())
        if not label:
            continue
        anchor=entry["id"]
        if not anchor:
            anchor=f"codex-section-{i}"
            while anchor in parser.ids:
                anchor+="-x"
            parser.ids.add(anchor)
            edits.append((entry["at"]+3,f' id="{anchor}"'))
        if anchor in used:
            continue
        used.add(anchor)
        items.append(f'<li><a href="#{h(anchor)}">{h(label)}</a></li>')
    if len(items)<2:
        return body
    for pos,value in reversed(edits):
        body=body[:pos]+value+body[pos:]
    title="Dans ce folio" if l=="fr" else "In this folio"
    nav=f'<aside class="codex-margin"><nav class="codex-index" aria-label="{title}"><p class="kicker">{title}</p><ol>{"".join(items)}</ol></nav></aside>'
    # Put the index after the introductory title, before the document sections.
    start=body.find("</section>")
    if not body.startswith('<section class="intro">') or start<0:
        return body
    start+=len("</section>")
    return body[:start]+f'<div class="codex-spread">{nav}<div class="codex-reading">'+body[start:]+'</div></div>'

def selftest():
    body='<section class="intro"><h1>Test</h1></section><section><h2>One &amp; two</h2><p>Text</p></section><section><h2 id="keep">Three</h2><div class="card"><h2>Not indexed</h2></div></section>'
    result=reading("en","about",body)
    assert 'href="#codex-section-1"' in result and 'id="codex-section-1"' in result
    assert 'href="#keep"' in result and result.count('id="keep"')==1
    assert 'One &amp; two' in result and 'href="#codex-section-3"' not in result
    assert reading("en","craft",body)==body
    assert 'CH. 02 / INDEX' in folio("en","books")
    print("PASS: CODEX heading anchors, preserved citation IDs and static reading index.")
