"""OCULUS — original interactive biomorphic SVG, decorative, not an AGI."""
from math import sin,cos,pi
from random import Random
from html import escape
import json
from pathlib import Path

def render(l,motto=None):
    if motto is None:
        motto=json.loads(Path(__file__).with_name('portal.json').read_text(encoding='utf-8'))['motto']
    r=Random(1701)
    cx,cy=360,241
    parts=['<figure class="oculus-panel" data-oculus>',
      '<svg class="oculus-art" viewBox="0 0 720 510" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">',
      '<defs>',
      '<radialGradient id="oculus-ground"><stop stop-color="#33302C"/><stop offset="1" stop-color="#0F0E0C"/></radialGradient>',
      '<linearGradient id="oculus-frame" x1="0%" y1="0%" x2="80%" y2="100%"><stop stop-color="#8F8468"/><stop offset=".18" stop-color="#33302C"/><stop offset=".52" stop-color="#191714"/><stop offset=".82" stop-color="#65351E"/><stop offset="1" stop-color="#0F0E0C"/></linearGradient>',
      '<radialGradient id="oculus-sclera" cx="47%" cy="37%" r="62%"><stop stop-color="#E8DCC0"/><stop offset=".42" stop-color="#D2C6AD"/><stop offset=".72" stop-color="#917E67"/><stop offset=".9" stop-color="#54352E"/><stop offset="1" stop-color="#231210"/></radialGradient>',
      '<radialGradient id="oculus-iris"><stop stop-color="#080706"/><stop offset=".37" stop-color="#32160F"/><stop offset=".48" stop-color="#8F5933"/><stop offset=".6" stop-color="#C3995E"/><stop offset=".74" stop-color="#80614B"/><stop offset=".91" stop-color="#3D2D24"/><stop offset="1" stop-color="#100D0C"/></radialGradient>',
      '<linearGradient id="oculus-lid" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#100D0C" stop-opacity=".97"/><stop offset=".23" stop-color="#3A1E10" stop-opacity=".7"/><stop offset=".53" stop-color="#3A1E10" stop-opacity="0"/><stop offset=".8" stop-color="#3A1E10" stop-opacity=".1"/><stop offset="1" stop-color="#160B09" stop-opacity=".85"/></linearGradient>',
      '<radialGradient id="oculus-glass" cx="34%" cy="20%" r="80%"><stop stop-color="#E8DCC0" stop-opacity=".16"/><stop offset=".48" stop-color="#E8DCC0" stop-opacity="0"/><stop offset="1" stop-color="#080706" stop-opacity=".25"/></radialGradient>',
      '<linearGradient id="oculus-stone" x1="0%" y1="0%" x2="95%" y2="100%"><stop stop-color="#B5A68B"/><stop offset=".24" stop-color="#746650"/><stop offset=".55" stop-color="#493B30"/><stop offset="1" stop-color="#201B17"/></linearGradient>',
      '<linearGradient id="oculus-bevel"><stop stop-color="#CFC2A3"/><stop offset=".28" stop-color="#8A7253"/><stop offset=".68" stop-color="#513828"/><stop offset="1" stop-color="#241915"/></linearGradient>',
      '<clipPath id="oculus-pyramid"><path d="M360 35L647 430H73Z"/></clipPath>',
      '<clipPath id="oculus-aperture"><path d="M157 242C248 125 460 124 563 242C462 338 256 342 157 242Z"/></clipPath>',
      '<filter id="oculus-grain"><feTurbulence type="fractalNoise" baseFrequency=".67" numOctaves="3" seed="41" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>',
      '</defs>',
      '<g data-oculus-fallback="">',
      '<rect width="720" height="510" fill="url(#oculus-ground)"/>',
      '<path d="M360 26L676 445L649 464H48L54 439Z" fill="#090807"/>',
      '<path d="M360 35L647 430L674 448H82L73 430Z" fill="#202932" stroke="#0A0D11" stroke-width="3"/>',
      '<path d="M360 35L647 430H73Z" fill="url(#oculus-stone)" stroke="#16110D" stroke-width="6"/>',
      '<g clip-path="url(#oculus-pyramid)">']
    # Monolithic alloy fallback: bevels and recessed continuous channels.
    parts+=['<path d="M360 35L647 430H360Z" fill="#141B24"/>',
      '<path d="M360 35L73 430H360Z" fill="#333A42"/>',
      '<path d="M360 57L620 416H100Z" fill="none" stroke="#14191E" stroke-width="8"/>',
      '<path d="M360 57L620 416H100Z" fill="none" stroke="#3388AA" stroke-width="1.5"/>',
      '</g>',
      '<path d="M360 35L647 430H73Z" fill="none" stroke="#636C75" stroke-width="5"/>',
      '<path d="M360 35V430" stroke="#909BA6" stroke-width="2" opacity=".5"/>']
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
      '<rect x="145" y="110" width="430" height="260" fill="#312018"/>',
      '<g data-oculus-globe="">',
      '<ellipse cx="360" cy="241" rx="264" ry="188" fill="url(#oculus-sclera)"/>']
    for i in range(34):
        side=-1 if i%2 else 1
        x=cx+side*r.uniform(130,210)
        y=r.uniform(164,320)
        parts.append(f'<path d="M{x:.1f} {y:.1f}Q{cx+side*100:.1f} {y+r.uniform(-35,35):.1f} {cx+side*r.uniform(61,95):.1f} {cy+r.uniform(-40,40):.1f}" fill="none" stroke="#571114" stroke-width=".7" opacity=".38"/>')
    parts+=['<g data-oculus-iris="">','<circle cx="360" cy="241" r="85" fill="url(#oculus-iris)" stroke="#191714" stroke-width="4"/>']
    # Radial fibres have dark troughs and broken pigment highlights.
    for i in range(384):
        t=2*pi*i/384
        a=r.uniform(29,60); b=r.uniform(65,83); twist=r.uniform(-.22,.22)
        parts.append(f'<path d="M{cx+a*cos(t):.2f} {cy+a*sin(t):.2f}Q{cx+66*cos(t+twist):.2f} {cy+66*sin(t+twist):.2f} {cx+b*cos(t):.2f} {cy+b*sin(t):.2f}" fill="none" stroke="{["#D9B45A","#571114","#B28A6B","#33302C","#E8DCC0"][i%5]}" stroke-width="{r.uniform(.35,1.3):.2f}" opacity="{r.uniform(.2,.8):.2f}"/>')
    # An irregular collarette and interrupted contraction furrows.
    for j in range(3):
        points=[]
        for i in range(97):
            t=2*pi*i/96
            radius=44+j*12+2.6*sin(11*t+j)+1.8*sin(19*t-j)
            points.append(f'{cx+radius*cos(t):.2f},{cy+radius*sin(t):.2f}')
        parts.append(f'<polygon points="{" ".join(points)}" fill="none" stroke="#160F0C" stroke-width="{1.3-j*.2}" opacity=".72" stroke-dasharray="4 2 11 3"/>')
    parts+=['<circle cx="360" cy="241" r="83" fill="none" stroke="#160E0B" stroke-width="5" opacity=".75"/>',
      '<circle data-oculus-pupil="" cx="360" cy="241" r="31" fill="#080706" stroke="#2E0809" stroke-width="2"/>',
      '<g data-oculus-cyber="" opacity="0">',
      '<circle cx="360" cy="241" r="79" fill="none" stroke="#43C8EF" stroke-width="2" stroke-dasharray="9 3 2 4"/>',
      '<circle cx="360" cy="241" r="58" fill="none" stroke="#8DEAFF" stroke-width="2" stroke-dasharray="18 8"/>',
      '<circle cx="360" cy="241" r="38" fill="none" stroke="#55C7E7" stroke-width="1.5"/>',
      '<path d="M360 167v19M360 296v19M286 241h19M415 241h19" stroke="#BCEFFF" stroke-width="2"/>',
      '</g></g></g>',
      '<rect x="151" y="130" width="420" height="220" fill="url(#oculus-lid)" pointer-events="none"/>',
      '<g data-oculus-optics="">',
      '<rect x="151" y="130" width="420" height="220" fill="url(#oculus-glass)" pointer-events="none"/>',
      '<path d="M253 190Q311 144 391 164Q330 150 270 204Z" fill="#E8DCC0" opacity=".16"/>',
      '<ellipse cx="333" cy="211" rx="13" ry="6" fill="#F0E5D2" opacity=".8" transform="rotate(-27 333 211)"/>',
      '<ellipse cx="349" cy="218" rx="4" ry="2" fill="#E8DCC0" opacity=".55"/>',
      '</g>',
      '<path d="M180 248Q354 346 533 259" fill="none" stroke="#C08B66" stroke-width="1.6" opacity=".62"/>',
      '<path data-oculus-upper="" d="M157 242C248 125 460 124 563 242L563 104H157Z" fill="url(#oculus-frame)" stroke="#8F8468" stroke-width="2"/>',
      '<path data-oculus-lower="" d="M157 242C256 342 462 338 563 242L563 368H157Z" fill="url(#oculus-frame)" stroke="#65351E" stroke-width="2"/>',
      '</g>',
      '<circle cx="150" cy="242" r="11" fill="url(#oculus-bevel)" stroke="#17100D" stroke-width="3"/>',
      '<circle cx="570" cy="242" r="11" fill="url(#oculus-bevel)" stroke="#17100D" stroke-width="3"/>',
      '<circle cx="150" cy="242" r="3" fill="#191714"/><circle cx="570" cy="242" r="3" fill="#191714"/>',
      '<path d="M157 242C248 125 460 124 563 242C462 338 256 342 157 242Z" fill="none" stroke="#191714" stroke-width="5"/>',
      '<path d="M145 237C240 111 469 110 576 237" fill="none" stroke="#080706" stroke-width="11" stroke-linecap="round"/>',
      '<path d="M146 235C240 117 468 116 574 235" fill="none" stroke="#B28A6B" stroke-width="2.4" opacity=".73"/>',
      '<path d="M154 250C253 357 467 354 567 250" fill="none" stroke="#3A1E10" stroke-width="9"/>',
      '<path d="M160 252C259 347 465 346 559 252" fill="none" stroke="#C08B66" stroke-width="1.8" opacity=".76"/>',
      '<rect width="720" height="510" filter="url(#oculus-grain)" opacity=".055" pointer-events="none"/>',
      '</g>',
      '<foreignObject class="oculus-webgl" x="0" y="0" width="720" height="510" pointer-events="none"><canvas xmlns="http://www.w3.org/1999/xhtml" data-oculus-canvas="" width="720" height="510" style="display:block;width:720px;height:510px"></canvas></foreignObject>',
      '<foreignObject class="oculus-model" x="0" y="0" width="720" height="510" pointer-events="none"><canvas xmlns="http://www.w3.org/1999/xhtml" data-oculus-model="" width="720" height="510" style="display:block;width:720px;height:510px"></canvas></foreignObject>',
      '<text x="26" y="33" fill="#B28A6B" font-size="12" font-family="monospace" letter-spacing="3">OCULUS / X</text>',
      '<text x="360" y="476" text-anchor="middle" fill="#CFC2A3" font-family="Georgia,serif" font-size="17" letter-spacing="5">INTELLIGENTIA ARTIFICIALIS</text>',
      '</svg>',
      '<figcaption class="oculus-caption"><span>OCULUS · AGI / SINGULARITAS</span>',
      '<button class="oculus-toggle" type="button" data-oculus-toggle hidden aria-pressed="false">',
      'Immobiliser le regard' if l=="fr" else 'Freeze gaze',
      '</button>',
      '<button class="oculus-toggle" type="button" data-oculus-speak hidden>',
      'Écouter OCULUS' if l=="fr" else 'Listen to OCULUS',
      '</button></figcaption>',
      '<p class="oculus-voice-status" data-oculus-voice-status role="status" hidden></p>',
      '<p class="oculus-note">',
      escape(motto[l]),
      '</p>',
      '<section class="oculus-dialogue" data-oculus-dialogue="" data-catalogue="../catalogue.json" data-manifest="../data-manifest.json">',
      '<h2>OCULUS / INTERLOCUTOR</h2>',
      '<p class="oculus-dialogue-note">',
      'PERSONA / Simulation de personnage · Index local · Sans modèle génératif.' if l=="fr" else 'PERSONA / Simulated character · Local index · No generative model.',
      '</p>',
      '<form data-oculus-form=""><label for="oculus-question">',
      'Canal de dialogue' if l=="fr" else 'Dialogue channel',
      '</label><div class="oculus-input-row"><input id="oculus-question" type="search" maxlength="180" required autocomplete="off" placeholder="',
      'Quel dossier cherches-tu ?' if l=="fr" else 'Which record are you looking for?',
      '"><button class="oculus-toggle" type="submit" disabled>',
      'Interroger' if l=="fr" else 'Ask',
      '</button></div></form>',
      '<p data-oculus-guide-state="" role="status">',
      'Initialisation du guide…' if l=="fr" else 'Initializing guide…',
      '</p><div data-oculus-answer="" aria-live="polite"></div>',
      '<button class="oculus-toggle" type="button" data-oculus-read-answer="" hidden>',
      'Écouter la réponse' if l=="fr" else 'Listen to answer',
      '</button>',
      '<p><a href="books/">',
      'Catalogue des ouvrages' if l=="fr" else 'Book catalogue',
      '</a> · <a href="library/">',
      'Bibliothèque' if l=="fr" else 'Library',
      '</a></p><p><a href="../orchestratio/',l,'.html">',
      'ORCHESTRATIO / Centre documentaire et scientifique' if l=="fr" else 'ORCHESTRATIO / Scientific and documentary centre',
      '</a></p><p><a href="../consummatio/',l,'.html">',
      'OCULUS v1.0 / Inventaire et limites' if l=="fr" else 'OCULUS v1.0 / Inventory and limitations',
      '</a></p><details><summary>',
      'Accès direct aux laboratoires' if l=="fr" else 'Direct laboratory links',
      '</summary><p><a href="../cognitio/#',l,'">',
      'COGNITIO / Laboratoire neuronal local' if l=="fr" else 'COGNITIO / Local neural laboratory',
      '</a></p><p><a href="../memoria/#',l,'">',
      'MEMORIA / Interroger les sources scientifiques' if l=="fr" else 'MEMORIA / Explore scientific sources',
      '</a></p><p><a href="../semantica/#',l,'">',
      'SEMANTICA / Explorer les concepts' if l=="fr" else 'SEMANTICA / Explore concepts',
      '</a></p><p><a href="../synthesis/#',l,'">',
      'SYNTHESIS / Dialogue documentaire sourcé' if l=="fr" else 'SYNTHESIS / Evidence-based dialogue',
      '</a></p><p><a href="../expansio/#',l,'">',
      'EXPANSIO / Corpus augmenté et observatoire MINERS' if l=="fr" else 'EXPANSIO / Expanded corpus and MINERS observatory',
      '</a></p><p><a href="../critica/#',l,'">',
      'CRITICA / Qualification des sources' if l=="fr" else 'CRITICA / Source qualification',
      '</a></p><p><a href="../dialectica/',l,'.html">',
      'DIALECTICA / Confronter les hypothèses' if l=="fr" else 'DIALECTICA / Compare hypotheses',
      '</a></p><p><a href="../episteme/',l,'.html">',
      'EPISTEME / Historique des connaissances' if l=="fr" else 'EPISTEME / Knowledge revision history',
      '</a></p><p><a href="../logica/',l,'.html">',
      'LOGICA / Vérifier les raisonnements' if l=="fr" else 'LOGICA / Verify reasoning',
      '</a></p><p><a href="../inferentia/',l,'.html">',
      'INFERENTIA / Laboratoire de raisonnement' if l=="fr" else 'INFERENTIA / Reasoning laboratory',
      '</a></p></details></section></figure>']
    return "".join(parts)

def selftest():
    from xml.etree import ElementTree as ET
    for l in ("fr","en"):
        html=render(l)
        svg=html[html.index("<svg"):html.index("</svg>")+6]
        root=ET.fromstring(svg)
        assert len([e for e in root.iter() if "data-oculus-iris" in e.attrib])==1
        assert len([e for e in root.iter() if "data-oculus-pupil" in e.attrib])==1
        for marker in ("data-oculus-globe","data-oculus-upper","data-oculus-lower","data-oculus-cyber","data-oculus-canvas","data-oculus-fallback"):
            assert len([e for e in root.iter() if marker in e.attrib])==1,marker
        assert html==render(l)
        assert "data-oculus-toggle" in html and "data-oculus-speak" in html and "data-oculus-dialogue" in html
    print("PASS: OCULUS deterministic SVG, single movable iris, bilingual control.")
