"""OCULUS — original interactive biomorphic SVG, decorative, not an AGI."""
from math import sin,cos,pi
from random import Random

def render(l):
    r=Random(1701)
    cx,cy=360,241
    parts=['<figure class="oculus-panel" data-oculus>',
      '<svg class="oculus-art" viewBox="0 0 720 510" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">',
      '<defs>',
      '<radialGradient id="oculus-ground"><stop stop-color="#33302C"/><stop offset="1" stop-color="#0F0E0C"/></radialGradient>',
      '<linearGradient id="oculus-frame" x2="0.8" y2="1"><stop stop-color="#8F8468"/><stop offset=".18" stop-color="#33302C"/><stop offset=".52" stop-color="#191714"/><stop offset=".82" stop-color="#65351E"/><stop offset="1" stop-color="#0F0E0C"/></linearGradient>',
      '<radialGradient id="oculus-sclera"><stop stop-color="#E8DCC0"/><stop offset=".65" stop-color="#B28A6B"/><stop offset="1" stop-color="#571114"/></radialGradient>',
      '<radialGradient id="oculus-iris"><stop stop-color="#0F0E0C"/><stop offset=".33" stop-color="#2E0809"/><stop offset=".52" stop-color="#A97E2F"/><stop offset=".83" stop-color="#65351E"/><stop offset="1" stop-color="#191714"/></radialGradient>',
      '<clipPath id="oculus-aperture"><path d="M157 242Q360 92 563 242Q360 390 157 242Z"/></clipPath>',
      '<filter id="oculus-grain"><feTurbulence type="fractalNoise" baseFrequency=".67" numOctaves="3" seed="41" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>',
      '</defs>',
      '<rect width="720" height="510" fill="url(#oculus-ground)"/>',
      '<path d="M360 31L666 443H54Z" fill="#191714" stroke="#3A1E10" stroke-width="12"/>',
      '<path d="M360 42L651 434H69Z" fill="none" stroke="url(#oculus-frame)" stroke-width="6"/>']
    # Asymmetric engraved ribs and a constellation of circuit-like connections.
    for i in range(72):
        t=i*2*pi/72
        rr=190+r.uniform(-11,11)
        x,y=cx+rr*cos(t),cy+rr*sin(t)
        x2,y2=cx+(rr+12+r.uniform(0,30))*cos(t),cy+(rr+12+r.uniform(0,30))*sin(t)
        parts.append(f'<path d="M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}" stroke="{["#524B40","#8F8468","#65351E"][i%3]}" stroke-width="{1+i%3*.45}" opacity=".72"/>')
        if i%4==0:
            parts.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.3" fill="#A97E2F" opacity=".8"/>')
    for radius in (158,176,205,214):
        parts.append(f'<circle cx="360" cy="241" r="{radius}" fill="none" stroke="#8F8468" stroke-opacity=".35" stroke-width="1" stroke-dasharray="3 7 28 11"/>')
    for i in range(15):
        offset=i*6
        for sign in (-1,1):
            parts.append(f'<path d="M{360+sign*(25+offset)} {65+offset*.55} Q{360+sign*(215+offset*.5)} {114+offset} {360+sign*(238-offset*.42)} {235+offset*.9}" fill="none" stroke="#0F0E0C" stroke-width="4"/>')
            parts.append(f'<path d="M{360+sign*(25+offset)} {64+offset*.55} Q{360+sign*(215+offset*.5)} {113+offset} {360+sign*(238-offset*.42)} {234+offset*.9}" fill="none" stroke="#8F8468" stroke-width=".8" opacity=".45"/>')
    parts+=['<path d="M140 242Q360 76 580 242Q360 409 140 242Z" fill="url(#oculus-frame)" stroke="#0F0E0C" stroke-width="9"/>',
      '<path d="M151 242Q360 85 569 242Q360 397 151 242Z" fill="#2E0809" stroke="#8F8468" stroke-width="2"/>',
      '<g clip-path="url(#oculus-aperture)">',
      '<rect x="150" y="115" width="420" height="250" fill="url(#oculus-sclera)"/>']
    for i in range(34):
        side=-1 if i%2 else 1
        x=cx+side*r.uniform(130,210)
        y=r.uniform(164,320)
        parts.append(f'<path d="M{x:.1f} {y:.1f}Q{cx+side*100:.1f} {y+r.uniform(-35,35):.1f} {cx+side*r.uniform(61,95):.1f} {cy+r.uniform(-40,40):.1f}" fill="none" stroke="#571114" stroke-width=".7" opacity=".38"/>')
    parts+=['<g data-oculus-iris="">','<circle cx="360" cy="241" r="85" fill="url(#oculus-iris)" stroke="#191714" stroke-width="4"/>']
    for i in range(190):
        t=2*pi*i/190
        a=r.uniform(38,57); b=r.uniform(65,83); twist=r.uniform(-.1,.1)
        parts.append(f'<path d="M{cx+a*cos(t):.2f} {cy+a*sin(t):.2f}Q{cx+66*cos(t+twist):.2f} {cy+66*sin(t+twist):.2f} {cx+b*cos(t):.2f} {cy+b*sin(t):.2f}" fill="none" stroke="{["#D9B45A","#571114","#B28A6B","#33302C","#E8DCC0"][i%5]}" stroke-width="{r.uniform(.35,1.3):.2f}" opacity="{r.uniform(.2,.8):.2f}"/>')
    parts+=['<circle cx="360" cy="241" r="35" fill="#080706" stroke="#2E0809" stroke-width="3"/>',
      '<ellipse cx="339" cy="219" rx="8" ry="3" fill="#E8DCC0" opacity=".72" transform="rotate(-32 339 219)"/>',
      '</g></g>',
      '<path d="M157 242Q360 92 563 242Q360 390 157 242Z" fill="none" stroke="#191714" stroke-width="5"/>',
      '<rect width="720" height="510" filter="url(#oculus-grain)" opacity=".07" pointer-events="none"/>',
      '<text x="26" y="33" fill="#B28A6B" font-size="12" font-family="monospace" letter-spacing="3">OCULUS / I</text>',
      '<text x="360" y="476" text-anchor="middle" fill="#CFC2A3" font-family="Georgia,serif" font-size="17" letter-spacing="5">INTELLIGENTIA ARTIFICIALIS</text>',
      '</svg>',
      '<figcaption class="oculus-caption"><span>OCULUS · AGI / SINGULARITAS</span>',
      '<button class="oculus-toggle" type="button" data-oculus-toggle hidden aria-pressed="false">',
      'Immobiliser le regard' if l=="fr" else 'Freeze gaze',
      '</button></figcaption>',
      '<p class="oculus-note">',
      'Étude interactive symbolique de la perception artificielle.' if l=="fr" else 'Symbolic interactive study of artificial perception.',
      '</p></figure>']
    return "".join(parts)

def selftest():
    from xml.etree import ElementTree as ET
    for l in ("fr","en"):
        html=render(l)
        svg=html[html.index("<svg"):html.index("</svg>")+6]
        root=ET.fromstring(svg)
        assert len([e for e in root.iter() if "data-oculus-iris" in e.attrib])==1
        assert html==render(l)
        assert "data-oculus-toggle" in html
    print("PASS: OCULUS deterministic SVG, single movable iris, bilingual control.")
