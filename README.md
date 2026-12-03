# LUX FEROX — portail public v0.2

Prototype statique bilingue, sans dépendance d’exécution externe. Design original de forge cybernétique. Aucun service d’IA distant ni collecte de données.

## Publication
Dans Settings → Pages, sélectionner GitHub Actions comme source. Dans Actions, lancer « Publish author catalogue » si nécessaire. Le workflow exécute build.py et publie le dossier site/. Les fichiers HTML à la racine sont un instantané initial de secours ; pour les utiliser, choisir plutôt Deploy from a branch → main → /(root), sans reconstruction automatique. URL cible : https://crowleycoofficial-ops.github.io/

## Craft heritage
Seven bilingual trades, a history section and a portfolio placeholder. `craft.json` stores museum metadata and sourced directory entries; `craft_pages.py` renders them. No rankings or paid placement. Three remote image URLs are recorded; browser loading and local archival copies remain to be verified. No generated historical images. Whipmaking entries are historical/documentary. Contemporary artisan entries are a non-exhaustive editorial selection, not an endorsement. Gallery photos pending.

## Structure
- portal.json : devise, traductions, navigation, projets.
- catalogue.json : auteur, ouvrages, éditions, métadonnées.
- style.css, forge.svg, app.js : présentation et filtre local par titre.
- fr/, en/ : instantané initial des pages statiques.
- build.py : générateur et validation des liens internes, JSON-LD et ISBN.
- .github/workflows/pages.yml : construction et déploiement GitHub Pages.

## Build local
`python3 build.py --base https://crowleycoofficial-ops.github.io/`
`python3 -m http.server 8000 --directory site`
- sitemap.xml, robots.txt, llms.txt : découverte des ressources.

## Limites
ISBN FR issus du diagnostic, clés vérifiées mais attribution indépendante à confirmer. ISBN EN et liens directs Amazon à compléter. Descriptions à valider. Goodreads : demande de dissociation envoyée, résolution non vérifiée. Aucune couverture ni photo d’atelier authentique incluse. Aucune validation scientifique des projets revendiquée. Ressources publiques uniquement. MCP, API dynamique et RAG non opérationnels. Workflow de reconstruction installé ; exécution et publication à vérifier.
