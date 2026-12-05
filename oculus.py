"""OCULUS v1.1 — compact procedural optical terminal."""
from math import sin,cos,pi
from html import escape
import json
from pathlib import Path

def render(l,motto=None,artwork=None):
    if artwork is None:
        artwork=(Path(__file__).with_name('oculus-art.png')).is_file()
    if motto is None:
        motto=json.loads(Path(__file__).with_name('portal.json').read_text(encoding='utf-8'))['motto']
    parts=['<figure class="oculus-panel oculus-terminal" data-oculus data-optical-terminal="true">',
      '<svg class="oculus-art" viewBox="0 70 720 342" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">',
      '<defs>',
      '<radialGradient id="terminal-bg"><stop stop-color="#172734"/><stop offset="1" stop-color="#080D12"/></radialGradient>',
      '<linearGradient id="terminal-metal" x1="0%" y1="0%" x2="95%" y2="100%"><stop stop-color="#71838E"/><stop offset=".18" stop-color="#29343F"/><stop offset=".48" stop-color="#10181E"/><stop offset=".8" stop-color="#35444E"/><stop offset="1" stop-color="#090E13"/></linearGradient>',
      '<radialGradient id="terminal-lens" cx="38%" cy="30%" r="75%"><stop stop-color="#527E96"/><stop offset=".36" stop-color="#183449"/><stop offset=".64" stop-color="#0B1C28"/><stop offset=".91" stop-color="#070E16"/><stop offset="1" stop-color="#172E3C"/></radialGradient>',
      '<radialGradient id="terminal-iris"><stop stop-color="#08131B"/><stop offset=".43" stop-color="#153647"/><stop offset=".65" stop-color="#397E99"/><stop offset=".85" stop-color="#1C4258"/><stop offset="1" stop-color="#07111A"/></radialGradient>',
      '<clipPath id="terminal-aperture"><circle cx="360" cy="241" r="112"/></clipPath>',
      '</defs>',
      '<g data-oculus-fallback="">',
      '<rect x="0" y="70" width="720" height="342" fill="url(#terminal-bg)"/>',
      '<path d="M22 104H137L171 138H213 M698 104H583L549 138H507 M22 378H137L171 344H213 M698 378H583L549 344H507" fill="none" stroke="#30434E" stroke-width="2"/>',
      '<path d="M22 119V91H75 M698 119V91H645 M22 363V391H75 M698 363V391H645" stroke="#658596" fill="none" stroke-width="2"/>',
      '<path d="M78 207H175L202 180H223 M78 275H175L202 302H223 M642 207H545L518 180H497 M642 275H545L518 302H497" fill="none" stroke="#192932" stroke-width="16"/>',
      '<path d="M78 207H175L202 180H223 M78 275H175L202 302H223 M642 207H545L518 180H497 M642 275H545L518 302H497" fill="none" stroke="#4E6573" stroke-width="2"/>',
      '<circle cx="360" cy="241" r="151" fill="#060B10" stroke="#425662" stroke-width="2"/>',
      '<circle cx="360" cy="241" r="144" fill="url(#terminal-metal)" stroke="#0A0F14" stroke-width="7"/>',
      '<circle cx="360" cy="241" r="131" fill="none" stroke="#6B7E89" stroke-width="1" stroke-dasharray="27 5 2 5"/>',
      '<circle cx="360" cy="241" r="120" fill="#060B10" stroke="#69808C" stroke-width="3"/>',
      '<circle cx="360" cy="241" r="112" fill="url(#terminal-lens)"/>']
    for i in range(72):
        t=i*2*pi/72
        r1=134 if i%6==0 else 138
        parts.append(f'<path d="M{360+r1*cos(t):.2f} {241+r1*sin(t):.2f}L{360+141*cos(t):.2f} {241+141*sin(t):.2f}" stroke="{ "#74C7E4" if i%6==0 else "#4C626F"}" stroke-width="{2 if i%6==0 else 1}"/>')
    parts+=['<g clip-path="url(#terminal-aperture)"><g data-oculus-globe=""><g data-oculus-iris="">',
      '<circle cx="360" cy="241" r="78" fill="url(#terminal-iris)" stroke="#193C50" stroke-width="3"/>']
    for i in range(96):
        t=i*2*pi/96
        a=43+(i%4)*2
        parts.append(f'<path d="M{360+a*cos(t):.2f} {241+a*sin(t):.2f}L{360+74*cos(t+.05):.2f} {241+74*sin(t+.05):.2f}" stroke="#78BDD4" stroke-opacity="{.23+(i%5)*.09:.2f}" stroke-width="1.1"/>')
    parts+=['<circle cx="360" cy="241" r="65" fill="none" stroke="#6EAEC3" stroke-opacity=".5" stroke-width="1.5"/>',
      '<circle cx="360" cy="241" r="42" fill="#07121B" stroke="#2F6E8A" stroke-width="2"/>',
      '<circle data-oculus-pupil="" cx="360" cy="241" r="31" fill="#03070B"/>',
      '<g data-oculus-cyber="" opacity=".55"><circle cx="360" cy="241" r="83" fill="none" stroke="#8ADAF2" stroke-width="2" stroke-dasharray="29 9 2 9"/><circle cx="360" cy="241" r="37" fill="none" stroke="#5AB6D7" stroke-width="1.2"/></g>',
      '</g></g><path d="M292 172Q337 137 397 159" fill="none" stroke="#CBECF2" stroke-opacity=".3" stroke-width="6" stroke-linecap="round"/>',
      '<rect data-oculus-upper="" x="248" y="129" width="224" height="112" fill="url(#terminal-metal)" transform="translate(0 -112)"/>',
      '<rect data-oculus-lower="" x="248" y="241" width="224" height="112" fill="url(#terminal-metal)" transform="translate(0 112)"/>',
      '</g><circle cx="360" cy="241" r="112" fill="none" stroke="#5D8699" stroke-width="1.5"/>',
      '<text x="30" y="158" fill="#83A6B8" font-family="monospace" font-size="12" letter-spacing="2">OCULUS / 1.1</text>',
      '<text x="30" y="174" fill="#627784" font-family="monospace" font-size="10">OPTICAL TERMINAL</text>',
      '<text x="690" y="158" text-anchor="end" fill="#83A6B8" font-family="monospace" font-size="12" letter-spacing="2">LF / 001</text>',
      '<text x="690" y="174" text-anchor="end" fill="#627784" font-family="monospace" font-size="10">LOCAL INTERFACE</text>',
      '</g></svg>',
      '<figcaption class="oculus-caption"><span>OCULUS · TERMINAL</span>',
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
      'Consultation locale · réponses documentaires et statut de version.' if l=="fr" else 'Local consultation · documentary responses and release status.',
      '</p>',
      '<form data-oculus-form=""><label for="oculus-question">',
      'Canal de dialogue' if l=="fr" else 'Dialogue channel',
      '</label><div class="oculus-input-row"><input id="oculus-question" type="search" maxlength="180" required autocomplete="off" placeholder="',
      'Les labs fonctionnent ?' if l=="fr" else 'Do the labs work?',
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
      '</a></p></section></figure>']

    html="".join(parts)
    if artwork:
        start=html.index('<svg')
        end=html.index('</svg>',start)+6
        alt='Œil biomécanique inscrit dans une pyramide sur fond noir' if l=='fr' else 'Biomechanical eye within a pyramid on a black background'
        html=html[:start]+'<img class="oculus-art oculus-illustration" src="../oculus-art.png" alt="'+escape(alt,quote=True)+'" decoding="async">'+html[end:]
        html=html.replace('data-optical-terminal="true"','data-optical-terminal="true" data-oculus-art="static"',1)
    return html

def selftest():
    from xml.etree import ElementTree as ET
    for l in ("fr","en"):
        html=render(l,artwork=False)
        svg=html[html.index("<svg"):html.index("</svg>")+6]
        root=ET.fromstring(svg)
        assert len([e for e in root.iter() if "data-oculus-iris" in e.attrib])==1
        assert len([e for e in root.iter() if "data-oculus-pupil" in e.attrib])==1
        for marker in ("data-oculus-globe","data-oculus-upper","data-oculus-lower","data-oculus-cyber","data-oculus-fallback"):
            assert len([e for e in root.iter() if marker in e.attrib])==1,marker
        assert html==render(l,artwork=False)
        assert 'oculus-pyramid' not in svg and 'data-oculus-model' not in svg
        assert "data-oculus-toggle" in html and "data-oculus-speak" in html and "data-oculus-dialogue" in html
        art=render(l,artwork=True)
        assert 'src="../oculus-art.png"' in art and 'data-oculus-art="static"' in art and '<svg' not in art
        assert 'data-oculus-dialogue' in art and 'data-oculus-speak' in art
    print("PASS: OCULUS deterministic SVG, single movable iris, bilingual control.")
