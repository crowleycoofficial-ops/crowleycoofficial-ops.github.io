# LUX FEROX — portail public v0.1

Prototype statique bilingue, sans dépendance d’exécution externe. Design original de forge cybernétique. Aucun service d’IA distant ni collecte de données.

## Publication
Dans Settings → Pages, sélectionner Deploy from a branch → main → /(root). Le site statique est fourni à la racine. URL cible : https://crowleycoofficial-ops.github.io/

## Structure
- portal.json : devise, traductions, navigation, projets.
- catalogue.json : auteur, ouvrages, éditions, métadonnées.
- style.css, forge.svg, app.js : présentation et filtre local par titre.
- fr/, en/ : pages statiques.
- sitemap.xml, robots.txt, llms.txt : découverte des ressources.

## Limites
ISBN FR issus du diagnostic, clés vérifiées mais attribution indépendante à confirmer. ISBN EN et liens directs Amazon à compléter. Descriptions à valider. Goodreads : demande de dissociation envoyée, résolution non vérifiée. Aucune couverture ni photo d’atelier authentique incluse. Aucune validation scientifique des projets revendiquée. Ressources publiques uniquement. MCP, API dynamique, RAG et automatisation de reconstruction non opérationnels dans ce premier commit statique.
