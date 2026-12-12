"""OCULUS guide, optional remote modes and on-demand MASTER viewport."""

def render(l,preview=True):
    def tr(fr,en):
        return fr if l=="fr" else en

    parts=['<div class="oculus-panel oculus-terminal" data-oculus data-optical-terminal="true" data-rendering="3d">',
      '<section class="oculus-dialogue" data-oculus-dialogue="" data-catalogue="../catalogue.json" data-manifest="../data-manifest.json" data-corpus="../assistant-corpus.json">',

      '<p class="oculus-dialogue-note">',
      'Posez une question sur le site, ses ouvrages ou ses projets. Le guide cherche des passages dans les documents publics et indique leurs sources.' if l=="fr" else 'Ask about the site, books or projects. The guide finds passages in public documents and cites their sources.',
      '</p>',
      '<p class="scope-note" data-local-disclosure>'+('Recherche locale : votre question reste dans ce navigateur. Les modes distants sont facultatifs et nécessitent une action distincte. ' if l=='fr' else 'Local search: your question stays in this browser. Remote modes are optional and require a separate action. ')+'<a href="privacy/">'+('Données et confidentialité' if l=='fr' else 'Data and privacy')+'</a></p>',
      '<p data-limen-static class="oculus-dialogue-note">'+('Accès direct : utilisez les liens ci-dessous ou les rubriques du portail. Le dialogue nécessite JavaScript.' if l=='fr' else 'Direct access: use the links below or the site sections. Dialogue requires JavaScript.')+'</p>',
      '<form data-oculus-form="" hidden><label for="oculus-question">',
      'Votre question' if l=="fr" else 'Your question',
      '</label><div class="oculus-input-row"><input id="oculus-question" type="search" maxlength="1200" required autocomplete="off" placeholder="',
      'Qui est François Mathieu ?' if l=="fr" else 'Who is François Mathieu?',
      '"><button class="oculus-toggle" type="submit" disabled>',
      'Recherche locale' if l=="fr" else 'Local search',
      '</button></div></form>',
      '<p data-oculus-guide-state="" role="status"></p><div data-oculus-answer="" role="region" aria-label="'+('Réponse documentaire' if l=='fr' else 'Documentary answer')+'" aria-live="polite" aria-busy="false"></div>',
      '<div class="oculus-cognitive-controls"><button type="button" class="button ghost" data-oculus-clear="" hidden>',
      'Réinitialiser la conversation et sa mémoire' if l=="fr" else 'Reset conversation and memory',
      '</button><button type="button" class="button ghost" data-oculus-dense="" aria-describedby="oculus-dense-disclosure" hidden>',
      'Explorer par similarité (modèle de 118 Mo, hors index et moteur)' if l=="fr" else 'Explore by similarity (118 MB model, excluding index and runtime)',
      '</button><p id="oculus-dense-disclosure" hidden>'+tr("Le modèle est téléchargé depuis Hugging Face. Votre question est traitée dans ce navigateur.", "The model is downloaded from Hugging Face. Your question is processed in this browser.")+'</p></div><div data-oculus-dense-result="" aria-live="polite"></div>',
      '<button class="oculus-toggle" type="button" data-oculus-read-answer="" hidden>',
      'Écouter la réponse' if l=="fr" else 'Listen to answer',
      '</button>',
      '<details class="oculus-options" data-remote-options hidden><summary>'+tr("Poser la question à l’IA à distance","Ask remote AI")+'</summary>',
      '<p data-remote-help role="status">'+tr("Les modes distants s’ouvrent pour les questions admissibles. La recherche locale reste disponible.","Remote modes are available for eligible questions. You can still search locally.")+'</p>',
      '<section data-oculus-remote="" hidden class="oculus-dialogue-note">',
      '<p id="oculus-remote-disclosure" class="scope-note">'+('En cliquant sur un bouton Envoyer, vous autorisez Cloudflare et Groq à traiter votre question affichée ci-dessous. Aucun historique ni extrait local par défaut. Turnstile et un identifiant réseau pseudonymisé quotidien protègent le quota. Les durées de conservation chez les prestataires ne sont pas établies ici. Évitez les données confidentielles.' if l=='fr' else 'By clicking a Send button, you authorize Cloudflare and Groq to process the question shown below. No history or local excerpts by default. Turnstile and a daily pseudonymous network identifier protect the quota. Provider retention periods are not established here. Avoid confidential data.')+'</p>',
      '<p>'+('Général : connaissances du modèle. Documentaire : notes sélectionnées par le serveur. Automatique : choix du mode par le serveur.' if l=='fr' else 'General: model knowledge. Documentary: notes selected by the server. Automatic: server selects the mode.')+'</p>',
      '<p><strong>'+('Question à envoyer : ' if l=='fr' else 'Question to send: ')+'</strong><span data-remote-question=""></span></p>',
      '<p><a href="https://www.cloudflare.com/privacypolicy/" rel="noopener noreferrer">Cloudflare</a> · <a href="https://console.groq.com/docs/your-data" rel="noopener noreferrer">Groq</a> · <a href="privacy/">'+('Confidentialité' if l=='fr' else 'Privacy')+'</a></p>',
      '<label><input type="checkbox" data-remote-memory="" aria-describedby="oculus-memory-disclosure"> '+('Mémoire facultative du mode automatique' if l=='fr' else 'Optional automatic-mode memory')+'</label>',
      '<p id="oculus-memory-disclosure">'+('Deux échanges précédents au maximum, 600 caractères au total, peuvent être envoyés à Cloudflare et Groq avec votre prochaine demande automatique. Les données locales restent en mémoire vive jusqu’à effacement, désactivation ou rechargement. Effacer ici ne supprime pas les données déjà transmises aux prestataires.' if l=='fr' else 'Up to two previous exchanges, 600 characters total, may be sent to Cloudflare and Groq with your next automatic request. Local data stays in RAM until cleared, disabled or reloaded. Clearing here does not delete data already sent to providers.')+'</p>',
      '<button class="oculus-toggle" type="button" data-remote-memory-clear="" hidden>'+('Effacer la mémoire locale' if l=='fr' else 'Clear local memory')+'</button>',
      '<pre data-remote-history-preview="" hidden></pre>',
      '<button class="oculus-toggle" type="button" data-remote-auto="" aria-describedby="oculus-remote-disclosure oculus-memory-disclosure">'+('Envoyer en mode automatique' if l=='fr' else 'Send in automatic mode')+'</button>',
      '<button class="oculus-toggle" type="button" data-remote-general="" aria-describedby="oculus-remote-disclosure">'+('Envoyer en mode général' if l=='fr' else 'Send in general mode')+'</button>',
      '<button class="oculus-toggle" type="button" data-remote-run="" aria-describedby="oculus-remote-disclosure">'+('Envoyer en mode documentaire' if l=='fr' else 'Send in documentary mode')+'</button>',
      '<div data-remote-challenge=""></div><p data-remote-status="" role="status"></p><details data-remote-debug="" hidden><summary>'+('Diagnostic technique' if l=='fr' else 'Technical diagnostic')+'</summary><code></code></details><div data-remote-result="" aria-live="polite"></div><button class="oculus-toggle" type="button" data-remote-read="" hidden>'+('Écouter la réponse générée' if l=='fr' else 'Listen to generated answer')+'</button><p data-remote-voice-status="" role="status"></p></section></details>',
      '<p><a href="books/">',
      'Catalogue des ouvrages' if l=="fr" else 'Book catalogue',
      '</a> · <a href="library/">',
      'Bibliothèque' if l=="fr" else 'Library',
      '</a> · <a href="archives/publica/">'+('Archives publiques (notices)' if l=='fr' else 'Public archives (records)')+'</a>',
      ' · <a href="research/">'+('Recherche' if l=='fr' else 'Research')+'</a> · <a href="technology/">'+('Projets' if l=='fr' else 'Projects')+'</a></p><p><a href="../orchestratio/',l,'.html">',
      'Laboratoires et outils documentaires (ORCHESTRATIO)' if l=="fr" else 'Labs and documentary tools (ORCHESTRATIO)',
      '</a></p><p><a href="../consummatio/',l,'.html">',
      'OCULUS v1.0 / Inventaire et limites' if l=="fr" else 'OCULUS v1.0 / Inventory and limitations',
      '</a></p></section><details class="oculus-options" data-oculus-media><summary>'+tr("Sculpture 3D et voix enregistrée","3D sculpture and recorded voice")+'</summary><figure>',
      '<svg class="oculus-art" viewBox="0 0 720 510" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">',
      '<rect width="720" height="510" fill="#030405"/>',
      '<g class="oculus-loading" data-oculus-loading="">',
      '<image data-oculus-preview="../master/oculus-preview.jpg" x="0" y="0" width="720" height="510" preserveAspectRatio="xMidYMid meet"/>' if preview else '',
      '<rect x="16" y="466" width="688" height="34" rx="4" fill="#030405" fill-opacity="0.88"/>',
      '<text x="360" y="488" text-anchor="middle" fill="#b5c7d0" font-family="system-ui,sans-serif" font-size="16" data-oculus-loading-text="">',
      'Aperçu fixe · 3D sur demande' if l=="fr" else 'Static preview · 3D on request',
      '</text></g>',
      '<foreignObject class="oculus-model" x="0" y="0" width="720" height="510" pointer-events="none"><canvas xmlns="http://www.w3.org/1999/xhtml" data-oculus-model="" width="720" height="510" style="display:block;width:100%;height:100%"></canvas></foreignObject>',
      '</svg>',
      '<figcaption class="oculus-caption"><span data-oculus-render-status="" role="status" tabindex="-1">OCULUS · ANIMA</span>',
      '<button class="oculus-toggle" type="button" data-oculus-activate hidden>',
      'Activer la 3D (63,2 Mo compressés, 85 Mo en secours)' if l=="fr" else 'Enable 3D (63.2 MB compressed, 85 MB fallback)',
      '</button>',
      '<button class="oculus-toggle" type="button" data-oculus-toggle hidden aria-pressed="false">',
      'Immobiliser le regard' if l=="fr" else 'Freeze gaze',
      '</button>',
      '<button class="oculus-toggle" type="button" data-oculus-speak hidden>',
      'Écouter le guide (voix enregistrée)' if l=="fr" else 'Listen to the guide (recorded voice)',
      '</button></figcaption>',
      '<p class="oculus-voice-status" data-oculus-voice-status role="status" hidden></p>',
      '</figure></details></div>']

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
        assert preview.get('data-oculus-preview')=='../master/oculus-preview.jpg'
        assert preview.get('width')=='720' and preview.get('height')=='510'
        assert any(preview in list(e) for e in root.iter() if 'data-oculus-loading' in e.attrib)
        assert 'data-oculus-preview' not in render(l,preview=False)
        assert html==render(l)
        assert "data-oculus-model" in svg and 'data-rendering="3d"' in html
        assert "INTELLIGENTIA ARTIFICIALIS" not in svg
        assert "data-oculus-activate" in html and "data-oculus-toggle" in html and "data-oculus-speak" in html and "data-oculus-dialogue" in html
    print("PASS: OCULUS master viewport, verified-render preview, bilingual control.")
