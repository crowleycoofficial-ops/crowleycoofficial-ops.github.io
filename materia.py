"""MATERIA: deterministic, tileable decorative SVG surfaces.
No external assets, no photographic claims. All drawings are original procedural
material studies; never apply them over documentary photographs or text.
"""
from pathlib import Path
from random import Random
from math import sin, cos, pi
from xml.etree import ElementTree as ET

SIZE = 256
SPECS = {
    "suie": ("#0F0E0C", "#080706", "#373027", 11),
    "fer-forge": ("#33302C", "#151412", "#6C6558", 23),
    "acier": ("#33302C", "#191817", "#7A7E80", 37),
    "bronze": ("#4A2E1A", "#2A1A0E", "#8A5A2E", 41),
    "or-ancien": ("#3A1E10", "#1F1008", "#A97E2F", 53),
    "cuir": ("#39271D", "#21160F", "#795638", 67),
    "parchemin": ("#B8A888", "#8F8468", "#E8DCC0", 79),
    "os": ("#CFC2A3", "#8F8468", "#E8DCC0", 83),
    "pierre": ("#5B5549", "#302D27", "#8C8372", 97),
    "membrane": ("#4D2B26", "#2E0809", "#B28A6B", 109),
}

def n(x):
    return f"{x:.2f}"

def line(x,y,dx,dy,color,width,opacity):
    return f'<path d="M{n(x)} {n(y)}l{n(dx)} {n(dy)}" fill="none" stroke="{color}" stroke-width="{n(width)}" stroke-linecap="round" opacity="{n(opacity)}"/>'

def ellipse(x,y,rx,ry,color,opacity):
    return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{color}" opacity="{n(opacity)}"/>'

def tilewrap(draw,x,y):
    # Repeat edge-crossing shapes onto the opposite edge.
    return ''.join(draw(x+dx,y+dy) for dx in (-SIZE,0,SIZE) for dy in (-SIZE,0,SIZE)
                   if -32 <= x+dx <= SIZE+32 and -32 <= y+dy <= SIZE+32)

def make(name):
    base,shade,light,seed=SPECS[name]
    r=Random(seed)
    q=lambda:r.uniform(0,SIZE)
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">',
       f'<title>Materia - {name}</title>',
       '<defs><filter id="wash" x="0%" y="0%" width="100%" height="100%">',
       f'<feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="{seed}" stitchTiles="stitch"/>',
       '<feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .42 .42 .42 0 -.36"/>',
       '</filter><filter id="tooth" x="0%" y="0%" width="100%" height="100%">',
       f'<feTurbulence type="fractalNoise" baseFrequency=".73" numOctaves="2" seed="{seed+1}" stitchTiles="stitch"/>',
       '<feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .28 .28 .28 0 -.26"/>',
       '</filter></defs>',
       f'<rect width="256" height="256" fill="{base}"/>',
       '<rect width="256" height="256" filter="url(#wash)"/>']
    # Each material has distinct geometry; layer is not a recolor of one noise map.
    if name=="suie":
        for i in range(160):
            x,y=q(),q();rx=r.uniform(2,17);ry=r.uniform(1,9);op=r.uniform(.06,.27)
            c=shade if i%4 else light
            a.append(tilewrap(lambda X,Y:ellipse(X,Y,rx,ry,c,op),x,y))
    elif name=="fer-forge":
        for i in range(150):
            x,y=q(),q();rx=r.uniform(2,10);ry=r.uniform(1.5,6)
            a.append(tilewrap(lambda X,Y:ellipse(X,Y,rx,ry,shade,.35)+
                        ellipse(X+1,Y+1,rx*.74,ry*.55,base,.65)+
                        line(X-rx*.6,Y+ry*.75,rx*.8,-.4,light,.7,.27),x,y))
        for i in range(80):
            x,y=q(),q();a.append(tilewrap(lambda X,Y:ellipse(X,Y,1.3,.7,"#65351E",.30),x,y))
    elif name=="acier":
        for i in range(300):
            x,y=q(),q();dx=r.uniform(3,29);dy=dx*.13
            c=shade if i%3 else light;op=r.uniform(.08,.30)
            a.append(tilewrap(lambda X,Y:line(X,Y,dx,dy,c,.45,op),x,y))
        for i in range(14):
            x,y=q(),q();dx=r.uniform(3,19)
            a.append(tilewrap(lambda X,Y:line(X,Y,dx,-dx*.32,shade,.8,.55)+
                        line(X,Y+1,dx,-dx*.32,"#C0C4C6",.35,.20),x,y))
    elif name in ("bronze","or-ancien"):
        layer="#684425" if name=="bronze" else "#6B4A1F"
        # Restore raised pigment after wash, then small sparse dry marks.
        for i in range(115):
            x,y=q(),q();rx=r.uniform(2,12);ry=r.uniform(1,6)
            a.append(tilewrap(lambda X,Y:ellipse(X,Y,rx,ry,layer,.46),x,y))
        for i in range(170):
            x,y=q(),q();dx=r.uniform(1,4)
            a.append(tilewrap(lambda X,Y:line(X,Y,dx,-.3,light,.6,.36),x,y))
        for i in range(25):
            x,y=q(),q()
            a.append(tilewrap(lambda X,Y:line(X,Y,1.3,-.4,"#D9B45A" if name=="or-ancien" else "#C08A4A",.45,.24),x,y))
        if name=="bronze":
            for i in range(22):
                x,y=q(),q()
                a.append(tilewrap(lambda X,Y:ellipse(X,Y,2.1,1.4,"#7FA99A",.14),x,y))
    elif name=="cuir":
        for i in range(370):
            x,y=q(),q();rx=r.uniform(.5,2.5);ry=rx*r.uniform(.35,.8)
            a.append(tilewrap(lambda X,Y:ellipse(X,Y,rx,ry,shade,.46)+
                        line(X-rx*.4,Y+ry,rx*.8,.2,light,.35,.21),x,y))
        for i in range(45):
            x,y=q(),q();dx=r.uniform(4,12)
            a.append(tilewrap(lambda X,Y:line(X,Y,dx*.45,-1,shade,.7,.30)+
                        line(X+dx*.45,Y-1,dx*.55,2,shade,.65,.26),x,y))
    elif name=="parchemin":
        for i in range(340):
            x,y=q(),q();dx=r.uniform(1,12);dy=r.uniform(-4,4);c=shade if i%2 else light
            a.append(tilewrap(lambda X,Y:line(X,Y,dx,dy,c,.4,.22),x,y))
        for i in range(28):
            x,y=q(),q();rx=r.uniform(3,13);ry=r.uniform(2,9)
            a.append(tilewrap(lambda X,Y:ellipse(X,Y,rx,ry,"#795638",.065),x,y))
    elif name=="os":
        for i in range(260):
            x,y=q(),q();rx=r.uniform(.3,1.6);ry=rx*r.uniform(.6,1.2)
            a.append(tilewrap(lambda X,Y:ellipse(X,Y,rx,ry,shade,.28)+
                        line(X-.4,Y+ry,.9,.1,light,.3,.38),x,y))
        for i in range(90):
            x,y=q(),q();dy=r.uniform(2,14)
            a.append(tilewrap(lambda X,Y:line(X,Y,dy*.16,dy,shade,.45,.12),x,y))
    elif name=="pierre":
        for i in range(220):
            x,y=q(),q();rx=r.uniform(.5,4);ry=r.uniform(.5,3)
            a.append(tilewrap(lambda X,Y:ellipse(X,Y,rx,ry,shade,.26)+
                        ellipse(X+.6,Y-.6,rx*.5,ry*.5,light,.23),x,y))
        for i in range(13):
            x,y=q(),q();dx=r.uniform(4,15);dy=r.uniform(-6,6)
            a.append(tilewrap(lambda X,Y:line(X,Y,dx,dy,shade,.85,.58)+
                        line(X+dx,Y+dy,dx*.6,-dy*.5,shade,.65,.35),x,y))
    elif name=="membrane":
        # Abstract vein network, not medical imagery; no highlights over crevices.
        for i in range(22):
            x,y=q(),q();dx=r.uniform(-15,15);dy=r.uniform(5,19)
            a.append(tilewrap(lambda X,Y:f'<path d="M{n(X)} {n(Y)}q{n(dx)} {n(dy*.4)} {n(dx*.6)} {n(dy)}" fill="none" stroke="#571114" stroke-width="1.3" opacity=".58"/>'
                        +line(X+dx*.6,Y+dy,dx*.28,-dy*.25,light,.45,.17),x,y))
        for i in range(70):
            x,y=q(),q();a.append(tilewrap(lambda X,Y:ellipse(X,Y,1.5,.7,light,.12),x,y))
    a.append('<rect width="256" height="256" filter="url(#tooth)" opacity=".55"/>')
    a.append('</svg>')
    return '\n'.join(a)

def publish(out):
    target=Path(out)/"assets"/"materia"
    target.mkdir(parents=True,exist_ok=True)
    total=0
    for name in SPECS:
        data=make(name).encode("utf-8")
        root=ET.fromstring(data)
        assert root.tag=="{http://www.w3.org/2000/svg}svg"
        assert len(data)<160_000,(name,len(data))
        assert not any(token in data for token in (b"<script",b"<image",b"href=")),name
        (target/(name+".svg")).write_bytes(data)
        total+=len(data)
    assert total<1_100_000,total
    print(f"PASS: {len(SPECS)} original deterministic MATERIA tiles ({total} bytes).")
