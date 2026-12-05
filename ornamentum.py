"""ORNAMENTUM: original decorative engravings for SANCTUM.

All paths are nonfigurative, botanical or mechanical abstractions.
The composition order is base, shade, layer, drybrush, edge, weathering.
SVG geometry and colors are original digital studies, not historical replicas.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
from random import Random

# Each engraving has a different silhouette, not a rotated copy of one motif.
# (width, height, paths, material, seed)
DESIGNS = {
    "ferrure-angle": (144, 144, (
        "M7 132V10H137 M14 120V21H122",
        "M16 93Q51 76 41 45Q34 25 61 24Q94 29 107 13",
        "M20 64Q38 58 26 40Q22 26 44 19",
        "M34 79Q59 69 70 42L88 31",
        "M9 112L17 106M95 10L89 19",
    ), "fer", 17),
    "frise-acanthe": (600, 56, (
        "M3 42Q75 49 130 25T244 28T368 23T476 33T597 14",
        "M36 43Q66 1 101 19Q71 22 63 42",
        "M133 27Q176 48 195 12Q158 17 155 32",
        "M243 30Q260 3 294 11Q267 20 268 30",
        "M368 23Q397 51 438 17Q405 21 399 32",
        "M475 34Q521 9 564 12Q536 22 531 30",
    ), "bronze", 31),
    "separateur-cisele": (480, 38, (
        "M3 25H113L140 19H173Q195 19 211 9",
        "M211 9L223 20L211 31L199 20Z",
        "M223 20Q242 26 258 13L281 18H477",
        "M145 21L159 32M279 18L291 7",
    ), "or", 47),
    "sceau-vegetal": (112, 124, (
        "M53 8Q89 12 103 43Q110 82 75 110Q38 128 12 92Q-1 48 24 22",
        "M51 23Q24 35 26 66Q32 92 59 99Q85 81 83 55Q75 28 51 23Z",
        "M54 91Q45 57 59 31",
        "M52 72Q24 63 34 48Q48 52 54 62",
        "M54 54Q76 40 77 57Q67 65 54 66",
        "M30 14L37 10M98 92L92 99",
    ), "bronze", 61),
    "cartouche-anatomique": (420, 72, (
        "M3 62V12L56 5H139L154 13H395L416 26V58L377 67H290",
        "M13 57V22L66 13H130 M302 58H372L407 48",
        "M13 31Q25 32 28 49Q30 62 47 62",
        "M383 22Q399 28 392 43Q386 51 369 55",
    ), "fer", 79),
    "lettrine-filigrane": (104, 120, (
        "M9 110V10H92 M16 101V18H83",
        "M9 35Q38 13 40 37Q37 61 18 52",
        "M15 76Q41 64 35 46",
        "M18 101Q41 86 55 107Q67 117 89 101",
        "M72 12L84 26L94 12",
    ), "bronze", 97),
}

# Dark substrate, recessed shade, restored raised layer, drybrush, edge.
METALS = {
    "fer": ("#33302C","#1A1917","#524B40","#7A7E80","#C0C4C6"),
    "or": ("#3A1E10","#1F1008","#6B4A1F","#A97E2F","#D9B45A"),
    "bronze": ("#4A2E1A","#2A1A0E","#684425","#8A5A2E","#C08A4A"),
}

def strokes(paths,color,width,opacity=1,extra=""):
    return "".join(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round" {extra}/>' for d in paths)

def make(name):
    w,h,paths,material,seed=DESIGNS[name]
    base,shade,layer,dry,edge=METALS[material]
    r=Random(seed)
    # Restrict brush and patina to the relief silhouette, never the surrounding page.
    mask=strokes(paths,"white",4.4)
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
       f'<title>Ornamentum - {name}</title>',
       f'<defs><mask id="relief">{mask}</mask></defs>',
       '<g id="base">',strokes(paths,base,6),'</g>',
       '<g id="shade" transform="translate(.65 1)">',strokes(paths,shade,5,.95),'</g>',
       '<g id="layer" transform="translate(-.3 -.5)">',strokes(paths,layer,3.8,.92),'</g>',
       '<g id="drybrush" mask="url(#relief)">']
    for _ in range(max(60,int(w*h/175))):
        x,y=r.uniform(0,w),r.uniform(0,h)
        a.append(f'<path d="M{x:.2f} {y:.2f}l{r.uniform(.6,3):.2f} -.3" stroke="{dry}" stroke-width=".65" opacity="{r.uniform(.18,.48):.2f}"/>')
    a+=['</g>','<g id="edge" transform="translate(-.5 -.8)">',
        strokes(paths,edge,.55,.42,'stroke-dasharray="2 13 1 27"'),'</g>',
        '<g id="weathering" mask="url(#relief)">']
    # Last-stage patina deposits, localized away from the top edge.
    for _ in range(24):
        x,y=r.uniform(0,w),r.uniform(h*.64,h)
        color="#7FA99A" if material=="bronze" else shade
        a.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="1.3" ry=".7" fill="{color}" opacity=".17"/>')
    a+=['</g>','</svg>']
    return "\n".join(a)

def publish(out):
    target=Path(out)/"assets"/"ornamentum"
    target.mkdir(parents=True,exist_ok=True)
    total=0
    expected=["base","shade","layer","drybrush","edge","weathering"]
    for name in DESIGNS:
        data=make(name).encode()
        root=ET.fromstring(data)
        assert root.tag=="{http://www.w3.org/2000/svg}svg"
        assert [node.attrib["id"] for node in root if node.tag.endswith("}g")]==expected,name
        assert data==make(name).encode(),name
        assert len(data)<70_000,name
        assert not any(token in data for token in (b"<script",b"<image",b"href=")),name
        (target/(name+".svg")).write_bytes(data)
        total+=len(data)
    assert total<300_000,total
    print(f"PASS: {len(DESIGNS)} ORNAMENTUM engravings, six ordered layers, {total} bytes.")
