"""OCULUS — MASTER-only 3D viewport with neutral loading state."""
from html import escape
import json
from pathlib import Path

def render(l,motto=None,preview=True):
    if motto is None:
        motto=json.loads(Path(__file__).with_name('portal.json').read_text(encoding='utf-8'))['motto']
    parts=['<figure class="oculus-panel oculus-terminal" data-oculus data-optical-terminal="true" data-rendering="3d">',
      '<svg class="oculus-art" viewBox="0 0 720 565" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">',
      '<rect width="720" height="510" fill="#030405"/>',
      '<g class="oculus-loading" data-oculus-loading="">',
      '<image data-oculus-preview="" href="../master/oculus-preview.jpg" x="0" y="0" width="720" height="510" preserveAspectRatio="xMidYMid meet"/>' if preview else '',
      '<rect x="16" y="466" width="688" height="34" rx="4" fill="#030405" fill-opacity="0.88"/>',
      '<text x="360" y="488" text-anchor="middle" fill="#b5c7d0" font-family="system-ui,sans-serif" font-size="16" data-oculus-loading-text="">',
      'Aperçu fixe · 3D sur demande' if l=="fr" else 'Static preview · 3D on request',
      '</text></g>',
      '<foreignObject class="oculus-model" x="0" y="0" width="720" height="510" pointer-events="none"><canvas xmlns="http://www.w3.org/1999/xhtml" data-oculus-model="" width="720" height="510" style="display:block;width:100%;height:100%"></canvas></foreignObject>',
      '<text class="oculus-display-letter" x="26" y="33" fill="#F0EEE8" font-size="26">OCULUS / X</text>',
      '<rect x="0" y="510" width="720" height="55" fill="#08090B"/><text class="oculus-motto-letter" x="360" y="530" text-anchor="middle" fill="#FFFFFF" font-size="19">NI PRIÈRE, NI LIMITE.</text><text class="oculus-motto-letter" x="360" y="552" text-anchor="middle" fill="#FFFFFF" font-size="17">NOUS FORGEONS LES DIEUX QUE MARS REDOUTE.</text>',
      '</svg>',
      '<figcaption class="oculus-caption"><span data-oculus-render-status="" role="status">OCULUS · ANIMA</span>',
      '<button class="oculus-toggle" type="button" data-oculus-activate hidden>',
      'Activer la 3D (environ 63 à 85 Mo)' if l=="fr" else 'Enable 3D (about 63 to 85 MB)',
      '</button>',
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
      '<section class="oculus-dialogue" data-oculus-dialogue="" data-catalogue="../catalogue.json" data-manifest="../data-manifest.json" data-corpus="../assistant-corpus.json">',
      '<h3>'+('OCULUS · Guide du site' if l=='fr' else 'OCULUS · Site guide')+'</h3>',
      '<p class="oculus-dialogue-note">',
      'Posez une question sur le site, ses ouvrages ou ses projets. Ce guide local recherche dans les passages publics indexés et cite leurs sources ; ce n’est pas une IA générative autonome.' if l=="fr" else 'Ask about the site, books or projects. This local guide searches indexed public passages and cites their sources; it is not an autonomous generative AI.',
      '</p>',
      '<p data-limen-static class="oculus-dialogue-note">'+('Accès direct : utilisez les liens ci-dessous ou les rubriques du portail. Le dialogue nécessite JavaScript.' if l=='fr' else 'Direct access: use the links below or the site sections. Dialogue requires JavaScript.')+'</p>',
      '<form data-oculus-form="" hidden><label for="oculus-question">',
      'Votre question' if l=="fr" else 'Your question',
      '</label><div class="oculus-input-row"><input id="oculus-question" type="search" maxlength="1200" required autocomplete="off" placeholder="',
      'Qui est François Mathieu ?' if l=="fr" else 'Who is François Mathieu?',
      '"><button class="oculus-toggle" type="submit" disabled>',
      'Recherche locale' if l=="fr" else 'Local search',
      '</button></div></form>',
      '<section data-oculus-remote="" hidden class="oculus-dialogue-note"><h4>'+('OCULUS CORE · GPT-OSS-120B' if l=='fr' else 'OCULUS CORE · GPT-OSS-120B')+'</h4>',
      '<p>'+('Mode général : connaissances du modèle, sans corpus. Mode documentaire : notes scientifiques sélectionnées par le serveur. Le clic autorise l’envoi de la question à Cloudflare et Groq ; aucun historique ni extrait local transmis par défaut. Le mode automatique peut utiliser deux échanges précédents (600 caractères au total) uniquement avec l’option mémoire activée. La mémoire reste en RAM et peut être effacée ; les extraits consentis sont transmis à Cloudflare et Groq. Turnstile et un identifiant pseudonymisé quotidien protègent le quota gratuit. Ne transmettez pas de données confidentielles.' if l=='fr' else 'General mode: model knowledge, no corpus. Documentary mode: scientific notes selected by the server. Clicking authorizes sending the question to Cloudflare and Groq; no history or local excerpts are sent by default. Automatic mode can use two previous exchanges (600 characters total) only with memory enabled. Memory stays in RAM and can be cleared; opted-in excerpts are sent to Cloudflare and Groq. Turnstile and a daily pseudonymous identifier protect the free quota. Do not send confidential data.')+'</p>',
      '<p><strong>'+('Question transmise : ' if l=='fr' else 'Question sent: ')+'</strong><span data-remote-question=""></span></p>',
      '<p><a href="https://www.cloudflare.com/privacypolicy/" rel="noopener noreferrer">Cloudflare</a> · <a href="https://console.groq.com/docs/your-data" rel="noopener noreferrer">Groq</a> · <a href="privacy/">'+('Confidentialité' if l=='fr' else 'Privacy')+'</a></p>',
      '<label><input type="checkbox" data-remote-memory=""> '+('Mémoire facultative du mode automatique (2 échanges)' if l=='fr' else 'Optional automatic-mode memory (2 exchanges)')+'</label>',
      '<pre data-remote-history-preview="" hidden></pre>',
      '<button class="oculus-toggle" type="button" data-remote-auto="">'+('GPT-OSS-120B · Automatique' if l=='fr' else 'GPT-OSS-120B · Automatic')+'</button>',
      '<button class="oculus-toggle" type="button" data-remote-general="">'+('GPT-OSS-120B · Général' if l=='fr' else 'GPT-OSS-120B · General')+'</button>',
      '<button class="oculus-toggle" type="button" data-remote-run="">'+('GPT-OSS-120B · Documentaire' if l=='fr' else 'GPT-OSS-120B · Documentary')+'</button>',
      '<div data-remote-challenge=""></div><p data-remote-status="" role="status"></p><details data-remote-debug="" hidden><summary>'+('Diagnostic technique' if l=='fr' else 'Technical diagnostic')+'</summary><code></code></details><div data-remote-result="" aria-live="polite"></div><button class="oculus-toggle" type="button" data-remote-read="" hidden>'+('Écouter la réponse neuronale' if l=='fr' else 'Listen to neural answer')+'</button><p data-remote-voice-status="" role="status"></p></section>',
      '<p data-oculus-guide-state="" role="status">',
      'Guide interactif non chargé.' if l=="fr" else 'Interactive guide not loaded.',
      '</p><div data-oculus-answer="" role="region" aria-label="'+('Réponse documentaire' if l=='fr' else 'Documentary answer')+'" aria-live="polite" aria-busy="false"></div>',
      '<div class="oculus-cognitive-controls"><button type="button" class="button ghost" data-oculus-clear="" hidden>',
      'Effacer le contexte' if l=="fr" else 'Clear context',
      '</button><button type="button" class="button ghost" data-oculus-dense="" hidden>',
      'Explorer par similarité (modèle local, téléchargement)' if l=="fr" else 'Explore by similarity (local model download)',
      '</button></div><div data-oculus-dense-result="" aria-live="polite"></div>',
      '<button class="oculus-toggle" type="button" data-oculus-read-answer="" hidden>',
      'Écouter la réponse' if l=="fr" else 'Listen to answer',
      '</button>',
      '<p><a href="books/">',
      'Catalogue des ouvrages' if l=="fr" else 'Book catalogue',
      '</a> · <a href="library/">',
      'Bibliothèque' if l=="fr" else 'Library',
      '</a> · <a href="archives/publica/">'+('Archives publiques (notices)' if l=='fr' else 'Public archives (records)')+'</a>',
      ' · <a href="research/">'+('Recherche' if l=='fr' else 'Research')+'</a> · <a href="technology/">'+('Projets' if l=='fr' else 'Projects')+'</a></p><p><a href="../orchestratio/',l,'.html">',
      'Laboratoires et outils documentaires (ORCHESTRATIO)' if l=="fr" else 'Labs and documentary tools (ORCHESTRATIO)',
      '</a></p><p><a href="../consummatio/',l,'.html">',
      'OCULUS v1.0 / Inventaire et limites' if l=="fr" else 'OCULUS v1.0 / Inventory and limitations',
      '</a></p></section></figure>']

    return "".join(parts)

def selftest():
    from xml.etree import ElementTree as ET
    for l in ("fr","en"):
        html=render(l)
        svg=html[html.index("<svg"):html.index("</svg>")+6]
        root=ET.fromstring(svg)
        for marker in ("data-oculus-loading","data-oculus-loading-text","data-oculus-model","data-oculus-preview"):
            assert len([e for e in root.iter() if marker in e.attrib])==1,marker
        for marker in ("data-oculus-fallback","data-oculus-canvas","oculus-pyramid"):
            assert marker not in html,marker
        preview=next(e for e in root.iter() if 'data-oculus-preview' in e.attrib)
        assert preview.get('href')=='../master/oculus-preview.jpg'
        assert preview.get('width')=='720' and preview.get('height')=='510'
        assert any(preview in list(e) for e in root.iter() if 'data-oculus-loading' in e.attrib)
        assert 'data-oculus-preview' not in render(l,preview=False)
        assert html==render(l)
        assert "data-oculus-model" in svg and 'data-rendering="3d"' in html
        assert "INTELLIGENTIA ARTIFICIALIS" not in svg
        assert "data-oculus-activate" in html and "data-oculus-toggle" in html and "data-oculus-speak" in html and "data-oculus-dialogue" in html
    print("PASS: OCULUS master viewport, verified-render preview, bilingual control.")
