"""ANATOMIA: fictional biomorphic engraving plates, not anatomical evidence.

Original abstract silhouettes. No engineering dimensions, functional schematics
or biological claims. The six-stage SANCTUM finishing order is retained.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
from random import Random
from html import escape

# Hand-drawn path studies in a 280 by 260 field.
# Paths distinguish surfaces from filaments and structural ribs.
STUDIES={
 "osteologia": (
  "M144 20Q105 30 104 67Q106 99 129 116L120 147Q104 167 119 191L144 239Q177 202 171 181L158 147L169 115Q198 77 179 44Z",
  ["M140 47Q111 71 140 95Q176 66 140 47Z","M129 115Q145 135 169 115","M120 147Q140 160 158 147","M128 181Q148 196 170 181","M144 209L144 232"],
  ["M108 68Q78 96 87 134L116 153","M181 76Q207 110 194 147L171 171"],
  "OSSIS / FIG. I"),
 "myologia": (
  "M120 18Q175 36 181 79Q188 126 163 174L149 239L131 222Q134 183 103 151Q70 110 91 62Z",
  ["M121 40Q98 111 139 175L145 223","M134 39Q117 91 154 157L148 219","M146 44Q136 108 164 138L157 181","M111 49Q77 102 121 152","M158 51Q180 98 170 125"],
  ["M99 62L77 43M103 151L72 174","M174 95L211 71M150 239L166 250"],
  "FIBRA / FIG. II"),
 "articulatio": (
  "M60 32Q102 11 130 54L139 91Q170 82 191 108Q223 145 185 178L159 188L149 235L115 221L118 180Q76 165 83 126L90 106L65 83Z",
  ["M97 111Q124 90 155 108Q191 131 166 157Q129 179 105 145Z","M116 117Q146 100 163 128Q175 148 145 157Q119 160 116 117Z","M119 45L137 84","M148 188L134 220"],
  ["M75 41Q40 108 83 126","M177 169Q208 202 170 230"],
  "NEXUS / FIG. III"),
 "tegumentum": (
  "M139 20Q84 47 67 92Q61 164 113 209L154 237Q218 205 214 137Q207 75 174 49Z",
  ["M92 75L139 45L175 82L140 107Z","M79 120L111 95L140 130L111 162Z","M145 115L183 93L203 131L174 163Z","M112 175L145 147L175 185L148 217Z"],
  ["M139 20Q123 102 148 217","M67 92Q135 95 214 137","M96 191L78 214M205 160L232 188"],
  "TEGUMEN / FIG. IV"),
 "membrana": (
  "M42 97Q92 20 154 32Q216 28 244 112Q229 194 166 221Q94 248 47 170Z",
  ["M50 133Q105 95 143 129T230 119","M94 61Q91 123 143 129T157 211","M184 48Q176 102 143 129T82 197","M53 173Q88 140 105 146","M206 180Q180 146 168 144"],
  ["M67 88L103 108M105 146L130 187M143 129L147 66M168 144L216 153","M94 61L72 43M184 48L205 23"],
  "MEMBRANA / FIG. V"),
 "machina": (
  "M138 22Q192 26 207 79L191 114Q221 160 185 200L142 235Q83 219 67 177L83 134Q55 95 92 56Z",
  ["M140 60Q178 70 180 104Q171 137 138 139Q103 124 105 93Z","M140 79Q162 90 155 110Q136 127 119 103Z","M84 135L111 145L107 185L84 173","M178 144L195 155L180 191L154 207","M137 151L149 191L134 218"],
  ["M93 57L68 42M207 79L231 57M67 177L45 191","M138 22Q119 5 103 21"],
  "MACHINA / FIG. VI"),
 "reticulum": (
  "M139 22Q191 42 204 91Q237 140 192 192L140 237Q80 210 69 168Q47 107 85 61Z",
  ["M139 42L103 87L145 116L181 77Z","M103 87L79 142L122 170L145 116","M145 116L190 145L173 190L122 170Z","M122 170L140 221L173 190","M181 77L204 114L190 145"],
  ["M139 42L139 22M79 142L53 125M190 145L228 159","M173 190L202 217M103 87L66 59"],
  "RETICULUM / FIG. VII"),
 "vestigium": (
  "M72 38L164 25Q207 28 218 75L207 178L171 224L80 233Q53 209 58 170L44 86Z",
  ["M83 64L161 52L193 77L186 177L155 199L85 210Z","M100 78L176 70M94 100L172 94M90 123L168 117M91 146L162 140M94 170L143 164"],
  ["M73 38L45 20M218 75L242 89M171 224L191 249","M62 181L36 196"],
  "VESTIGIUM / FIG. VIII"),
 "radix": (
  "M141 22Q177 41 181 81L171 113Q191 141 170 166L160 208L140 238L116 201L106 163Q82 132 108 111L99 72Q104 37 141 22Z",
  ["M141 43Q112 74 140 99Q167 72 141 43Z","M108 111Q140 139 171 113","M106 163Q137 180 170 166","M116 201L140 217L160 208"],
  ["M99 72L74 57M181 81L208 53M108 111L63 121M171 113L227 137","M106 163L66 193M170 166L214 197"],
  "RADIX / FIG. IX"),
}

def path(d,fill="none",stroke="none",w=1,opacity=1,extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'

def make(name):
    outline,ribs,fibres,label=STUDIES[name]
    r=Random(170+list(STUDIES).index(name))
    organic=name in ("myologia","membrana")
    base="#4D2B26" if organic else "#33302C"
    shade="#2E0809" if organic else "#191714"
    layer="#B28A6B" if organic else "#8F8468"
    dry="#C6A88A" if organic else "#CFC2A3"
    edge="#E8DCC0"
    a=['<svg xmlns="http://www.w3.org/2000/svg" width="360" height="320" viewBox="0 0 360 320">',
       f'<title>{escape(label)} - fictional biomorphic study</title>',
       '<defs>',
       f'<clipPath id="mass">{path(outline,"white")}</clipPath>',
       '<linearGradient id="pigment" x1="0" y1="0" x2="1" y2="1">',
       f'<stop stop-color="{layer}"/><stop offset=".46" stop-color="{base}"/><stop offset="1" stop-color="{shade}"/></linearGradient>',
       '</defs>',
       '<g transform="translate(40 14)">',
       '<g id="base">',path(outline,base,"#0F0E0C",4),'</g>',
       '<g id="shade">',path(outline,shade,"none",1,.55,'transform="translate(2 3)" clip-path="url(#mass)"'),
       ''.join(path(d,"none",shade,8,.95) for d in ribs),'</g>',
       '<g id="layer">',path(outline,"url(#pigment)","#524B40",1,.92),
       ''.join(path(d,"none",shade,5,.96) for d in ribs),
       ''.join(path(d,"none",layer,2.1,.75,'transform="translate(-.6 -.8)"') for d in ribs),
       ''.join(path(d,"none","#65351E",2,.70) for d in fibres),'</g>',
       '<g id="drybrush" clip-path="url(#mass)">']
    for i in range(260):
        x,y=r.uniform(35,245),r.uniform(20,240)
        # Sparse short hatching, biased toward the upper left.
        if r.random()<.30+.55*(1-x/280):
            a.append(path(f"M{x:.2f} {y:.2f}l{r.uniform(1,4):.2f} -1","none",dry,.48,r.uniform(.10,.31)))
    a+=['</g>','<g id="edge">',
        path(outline,"none",edge,.8,.60,'stroke-dasharray="2 19 5 33"'),
        ''.join(path(d,"none",edge,.6,.46,'stroke-dasharray="1 13 3 19"') for d in ribs),'</g>',
        '<g id="weathering" clip-path="url(#mass)">']
    for i in range(32):
        x,y=r.uniform(65,210),r.uniform(140,238)
        a.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{r.uniform(.6,2):.2f}" ry=".6" fill="#65351E" opacity=".27"/>')
    a+=['</g>','</g>',
        '<g id="annotations" font-family="Georgia,serif" font-style="italic" font-size="10" fill="#B28A6B">',
        path("M21 75H75L126 104","none","#8F8468",.65,.7),
        path("M339 189H292L247 168","none","#8F8468",.65,.7),
        '<text x="15" y="68">I</text><text x="328" y="181">II</text>',
        f'<text x="18" y="299" letter-spacing="2">{escape(label)}</text>',
        path("M18 281H142L153 285H342","none","#65351E",.8),'</g>','</svg>']
    return "\n".join(a)

# Neutral visual assignments to existing portal domains.
PORTAL={
 "books":"vestigium","notes":"myologia","library":"vestigium",
 "research":"reticulum","technology":"articulatio","archives":"osteologia",
 "ai":"machina","about":"radix",
}
def illustration(slug):
    name=PORTAL.get(slug)
    return ("assets/anatomia/"+name+".svg") if name else None

def publish(out):
    target=Path(out)/"assets"/"anatomia"
    target.mkdir(parents=True,exist_ok=True)
    total=0
    expected=["base","shade","layer","drybrush","edge","weathering"]
    for name in STUDIES:
        data=make(name).encode()
        root=ET.fromstring(data)
        ns="{http://www.w3.org/2000/svg}"
        assert root.tag==ns+"svg"
        layers=root.find(ns+"g")
        assert [x.attrib["id"] for x in layers if x.tag==ns+"g"]==expected,name
        assert data==make(name).encode(),name
        assert len(data)<70_000,name
        assert not any(token in data for token in (b"<script",b"<image",b"href=")),name
        (target/(name+".svg")).write_bytes(data)
        total+=len(data)
    assert total<550_000,total
    assert set(PORTAL.values())<=STUDIES.keys()
    print(f"PASS: {len(STUDIES)} ANATOMIA fictional plates, six ordered layers, {total} bytes.")
