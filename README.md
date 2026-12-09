# LUX FEROX — portail public / REMEDIATIO

Portail documentaire bilingue de François Mathieu : patrimoine artisanal, ouvrages, recherche indépendante et logiciels expérimentaux. La galerie documente des réalisations antérieures ; aucune production commerciale pour clients ni transaction directe n'est annoncée.

## Source de vérité et déploiement

GitHub Pages doit utiliser **GitHub Actions**. Le workflow `pages.yml` reconstruit `site/` avec `build.py`, vérifie les PDF autorisés, les liens, les données et le modèle OCULUS avant publication. Les pages à la racine du dépôt sont des sources/instantanés, pas une alternative de déploiement : ne pas exposer la racine, notamment `library-input/`.

- `portal.json`, `catalogue.json`, `research.json`, `notes.json` : registres éditoriaux.
- `craft*.json`, `craft_pages.py` : dossiers techniques, patrimoine, galerie de 174 dérivés documentés.
- `technical_library.py` : approbation explicite liée à SHA-256 avant publication des PDF et index. Voir [LIBRARY.md](LIBRARY.md). Le dépôt Git reste public : une suspension dans Pages ne retire pas les octets de Git ou de son historique.
- `oculus.py`, `app.js`, `artifex/` : aperçu statique par défaut, MASTER 3D optionnel, voix optionnelle, dialogue documentaire local ; mode génératif distant facultatif (Cloudflare et Groq), explicitement déclenché par le visiteur. La mémoire distante facultative conserve localement au plus deux échanges en RAM ; voir la notice de confidentialité.
- `observatorium_pages.py` : pages et flux de l'Observatory.
- `docs/REMEDIATIO-*.md` : décisions, limites et bilan des campagnes.

Le domaine canonique est **https://www.luxferox.eu/**. L’ancien domaine GitHub Pages est un alias ou un miroir à vérifier, pas une deuxième source canonique. Les contrôles après publication comparent les octets du manifeste de version, des pages d’accueil, des scripts et des ressources vocales sélectionnées. Un miroir indisponible est signalé, non certifié.

L’index vectoriel E5 est facultatif. Seul un artefact évalué et explicitement approuvé, lié au corpus exact par SHA-256, peut être promu en production. En cas de divergence, il reste désactivé ; le workflow REALIS génère et évalue un candidat dans un site de test isolé, sans modifier l’autorisation de production.

## Vérification locale

Installer Python 3, Pillow, Poppler, Tesseract (français/anglais) et Node.js.

```sh
python3 -m unittest -v technical_library_test.py
python3 build.py --base https://crowleycoofficial-ops.github.io/
node --test assistant.test.js
node --test artifex/motus.test.cjs artifex/quiescentia.test.cjs
python3 -m http.server 8000 --directory site
```

Le build sans aperçu vérifié ne produit pas les ressources 3D/audio complètes : elles sont préparées par CI. Voir les [workflows](https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/actions). Le manifeste SHA-256 atteste l'intégrité, non l'identité ni la vérité scientifique. Les contrôles logiciels et calculs pédagogiques ne remplacent pas une validation externe. MINERS dispose de sa propre distribution et de sa propre CI.

## Droits et maintenance

Aucune licence globale n'est octroyée par ce README. Les droits restent ceux de leurs titulaires ; consulter les notices par document. Une licence de code distincte requiert la décision du titulaire des droits. Les données administratives privées ne font pas partie du portail. Les mentions légales et de confidentialité sont partielles ; aucune conformité juridique intégrale n'est certifiée.

Les quatre workflows critiques de publication et validation OCULUS épinglent leurs actions directes par SHA de commit. Les autres workflows, dépendances transitives et ressources externes doivent être examinés séparément. Ne pas publier de secrets, de PDF non autorisés ni de coordonnées privées dans ce dépôt public.
