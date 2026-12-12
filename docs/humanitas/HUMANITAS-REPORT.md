# HUMANITAS — Rapport de réception

Candidat bilingue pour Lux Ferox, préparé à partir de `a80ec5f39369744d32032ab329aca693c30a14e3`, même révision que l’audit Claude. La base de comparaison est un build local configuré pour `https://www.luxferox.eu/`. Les PR ouvertes de diagnostic sitemap (#236) et de rendu Markdown OCULUS (#235), entre autres, suivent leur propre cycle. Les workflows de cette campagne sont ceux de Pages et d’OCULUS. La PR HUMANITAS sert à la revue avant publication.

## Matrice des recommandations

Les identifiants `C-P…` reprennent le plan Claude. `G-1` à `G-6` renvoient à la feuille de route Gemini. Les suffixes distinguent les vérifications d’une même recommandation.

| ID et source | Priorité | Vérification et correction | Sources principales | Réception | Statut |
| --- | --- | --- | --- | --- | --- |
| C-P0-1 / G-6 · disponibilité | P0 | Le parcours atelier présente l’état vérifié des commandes et oriente vers les œuvres et les demandes documentaires. | `commercia.py`, `craft_seo.py`, `craft_pages.py` | Atelier et contact FR/EN, disponibilité avant prise de contact | APPLIQUÉE ET TESTÉE |
| C-P0-1b · commandes et liste d’attente | P0 | Les sources annoncent des commandes fermées. Une liste d’attente exigerait un circuit de gestion et l’accord du propriétaire. | `commercia.py` | Vérification de l’offre actuelle | BLOQUÉE |
| C-P0-2 · œuvres à l’Atelier | P0 | Quatre réalisations documentées donnent accès aux galeries. Les six disciplines pratiquées restent présentes. Les sujets documentaires sont distingués. | `craft_pages.py`, `craft_seo.py`, `taxonomia.py` | Rendu FR/EN, intégrité des originaux et des notices | APPLIQUÉE ET TESTÉE |
| C-P1-1 / G-6a · ton et provenance | P1 | Voix personnelle pour le parcours, légendes prudentes, citations, réserves et provenance consultables. Certains corpus et dossiers longs gardent leur formulation d’origine. | `editorial_language.py`, `craft_profile.py`, `craft_heritage.py`, `book_pages.py`, `research_pages.py` | Comparaison des liens et des empreintes, audit sémantique | APPLIQUÉE PARTIELLEMENT |
| C-P1-2 / G-1a · accueil | P1 | Retrait des encadrés de chantier. Quatre parcours, ouvrages, réalisations, guide facultatif, articles et contact. | `public_facade.py`, `substack_propagatio.py` | Deux langues, quatre cartes, nombre d’actions, sélections locales, captures | APPLIQUÉE ET TESTÉE |
| C-P1-3 / G-1b · recherche et guide | P1 | Recherche dans un volet commun. OCULUS dans son propre volet, après les œuvres. | `build.py`, `navigatio.py`, `oculus.py`, `app.js` | Échap, recherche par ISBN, repli et activation | APPLIQUÉE ET TESTÉE |
| C-P1-4 / G-2a · langue, marque, titres | P1 | Libellé accessible cohérent avec FR/EN, marque textuelle et emblème décoratif, corrections de hiérarchie. | `build.py`, `public_facade.py`, `book_pages.py`, `oculus.py`, `observatorium_pages.py` | Chromium et axe-core au repos, parcours clavier ciblés | APPLIQUÉE ET TESTÉE |
| C-P1-5 / G-1c · Recherche | P1 | Publications et références datées en tête avec lien de source et contact. Le billet satirique reste dans sa rubrique. | `research_pages.py`, `build.py`, `substack_propagatio.py` | Catalogue, sources, statuts, liens directs | APPLIQUÉE ET TESTÉE |
| C-P1-6 · domaine de messagerie | P1 | Réutilisation de l’adresse publiée, avec copie au clavier et retour d’état. Adresse sur domaine à confirmer. | `commercia.py`, `app.js` | Copie et `mailto:` | APPLIQUÉE PARTIELLEMENT |
| C-P2-1 · direction artistique | P2 | En-tête compact, emblème redimensionné et bandeaux thématiques pour les principales rubriques, système de boutons existant et étiquettes ajustées. Gabarits spécialisés hors mise en page principale à examiner au cas par cas. | `style.css`, `build.py`, `public_facade.py` | Captures et reflow des pages échantillonnées | APPLIQUÉE PARTIELLEMENT |
| C-P2-2 / G-1d · À propos | P2 | Trois angles biographiques, identités publiques, liens de profil et anecdote « Une aquila égarée » avec références. | `humanitas_identity.py`, `build.py` | À propos en FR/EN et liens de contact | APPLIQUÉE ET TESTÉE |
| C-P2-2b · portrait | P2 | Aucun portrait authentique avec autorisation vérifiée dans les sources examinées. | `humanitas_identity.py` | Décision du propriétaire | BLOQUÉE |
| C-P2-3 / G-2b · terminologie | P2 | Devise et traduction une seule fois. Suppression des numéros CH. et libellés lisibles dans les pages éditoriales et la navigation. Les corpus historiques gardent leurs titres originaux. | `build.py`, `codex.py`, `living_heritage.py`, `note_pages.py`, `public_facade.py` | Vérification FR/EN et liens d’ancre | APPLIQUÉE ET TESTÉE |
| C-P2-4 / G-4a · navigation | P2 | Quatre piliers et ressources secondaires, données au pied de page, numérotation retirée, navigation et pieds de page communs dans Observatory. | `navigatio.py`, `build.py`, `observatorium_pages.py`, `fr/news/index.html`, `en/news/index.html` | 22 pages dans l’audit de navigation, 36 pages Observatory et navigation clavier | APPLIQUÉE ET TESTÉE |
| G-4b · domaines en veille | P2 | Les rubriques avec contenu ont la priorité. Les rubriques vides sont signalées, avec leurs routes publiques préservées. | `fr/news/index.html`, `en/news/index.html`, `observatorium_pages.py` | 36 URLs, titres de rubriques et liens | APPLIQUÉE ET TESTÉE |
| G-4c · racine | P2 | Sélecteur de langue allégé et indexable, optimisé pour `x-default` suivant le mandat. | `public_facade.py` | Aucune redirection automatique, alternatives et canonical | APPLIQUÉE ET TESTÉE |
| C-P3-1 · catalogue | P3 | Filtre retiré pour quatre titres. CTA principal aligné. Tous les formats confirmés restent sur les fiches. | `book_pages.py`, `conversio.py` | Audit des dix destinations de formats et parcours clavier | APPLIQUÉE ET TESTÉE |
| C-P3-1b / G-6b · extraits autorisés | P3 | Les guides de lecture existants restent accessibles. Aucun extrait source dont la publication est établie n’a été identifié. | `book_pages.py` | Autorisation et extrait à fournir | BLOQUÉE |
| C-P3-2 / G-4d · collections | P3 | Pagination progressive de la galerie, de l’explorateur, des références d’archives et du fonds technique. Les index statiques restent disponibles en HTML. Les notes conservent leurs liens et leur classement. | `app.js`, `archiva_publica.py`, `research_pages.py`, `technical-library.js`, `craft_pages.py`, `library_pages.py` | Pages 24 par 24, recherche et ancre directe, accès sans JavaScript | APPLIQUÉE ET TESTÉE |
| G-2c · outil de préparation de PDF | P2 | Contrôle d’intégrité local déplacé de la Bibliothèque vers l’interface de données. Le dépôt de fichiers externe relève des permissions GitHub. | `technical_library.py`, `technical-library.js`, `build.py` | Absence sur Bibliothèque, présence dans l’espace de données | APPLIQUÉE ET TESTÉE |
| G-2d · doublon DÆMON | P3 | `book-daemon` et `project-daemon` documentent des objets distincts et dirigent vers deux destinations existantes. | `research_pages.py`, `public-index.json` généré | Identifiants et chemins distincts | NON RETENUE AVEC JUSTIFICATION |
| G-2e · coquilles et chaînes concaténées | P3 | Corrections des liens exposant un slug et des libellés rencontrés sur les gabarits traités. Le corpus entier n’a pas fait l’objet d’une relecture typographique. | `note_pages.py`, `living_heritage.py`, `substack_propagatio.py`, `oculus.py` | Contrôles sur routes échantillonnées | APPLIQUÉE PARTIELLEMENT |
| G-2f / G-5a · téléchargements facultatifs | P1 | Affichage du coût du modèle d’embeddings et du GLB avant activation. Recherche documentaire locale distincte de la génération distante et de la voix. | `oculus.py`, `oculus-guide.js` | Chromium et mesures sur actifs existants | APPLIQUÉE ET TESTÉE |
| G-3a · transparence IA | P1 | Génération distante annoncée avant envoi et distinguée dans les états visibles. Révision du consentement limitée à la présentation. Le marquage machine et la qualification de l’intégration nécessitent un examen dédié. | `oculus.py`, `oculus-remote.js`, `commercia.py` | Tests de consentement et contrats | APPLIQUÉE PARTIELLEMENT |
| G-3b · confidentialité et LCEN | P1 | Contacts, hébergement, flux connus et politiques accessibles. Durées contractuelles, garanties de transfert et statut juridique de l’éditeur à confirmer. | `commercia.py` | Relecture des flux client et des textes officiels | APPLIQUÉE PARTIELLEMENT |
| G-3c · canonical et miroir | P1 | Canonical du domaine officiel et alternatives vérifiés sur le build configuré. Miroir public en 301 vers le domaine officiel et sitemap public en 200. | `build.py`, `audit_generated_inventory.py` | Inventaires, HTML local et requêtes HTTP en lecture seule | DÉJÀ CORRECTE |
| G-5b · modèle 3D léger | P2 | Modèle réel profilé et testé. 69,45 Mo de données de maillage, 15,37 Mo de textures. Redimensionner les textures laisse le budget de 5 Mo hors d’atteinte avec cette géométrie. | `artifex/assemble_master.py`, `artifex/oculus-master.js` | WebGL, transport gzip, rendu, morphs, cache et mise à l’échelle | APPLIQUÉE PARTIELLEMENT |
| G-5c / G-6c · accessibilité | P1 | Notice publique, corrections des libellés et contrôles clavier. Le test avec une technologie d’assistance et sur matériel réel reste à effectuer. | `commercia.py`, `style.css`, `artifex/ergonomie-browser.cjs` | Axe-core, Chromium, focus et parcours sans JavaScript | APPLIQUÉE PARTIELLEMENT |
| G-6d · statuts et traçabilité | P1 | Statuts localisés et méthode accessible. Empreintes artisanales et PDF consultables en volet. Douze pièces enrichies à partir de leurs légendes documentées. | `research_pages.py`, `craft_heritage.py`, `technical-library.js` | Empreintes et références comparées au build de départ | APPLIQUÉE ET TESTÉE |
| G-6e · presse | P2 | Les sections À propos et Contact donnent une synthèse et un itinéraire presse. Une page séparée ferait doublon tant qu’aucun dossier de presse autorisé n’est fourni. | `humanitas_identity.py`, `commercia.py` | Accès au motif presse dans les deux langues | NON RETENUE AVEC JUSTIFICATION |

## Mesures, intégrité et tests

### Tests de réception

| Statut | Contrôle | Résultat |
| --- | --- | --- |
| PASS | Build avec aperçu OCULUS vérifié et base canonique | 893 fichiers HTML, 729 URL dans le sitemap, aucune anomalie à l’audit d’inventaire et à l’audit sémantique. |
| PASS | Tests Python | 90 tests. Le test du répertoire d’archives contrôle désormais la présence de toutes les références et du registre dans les deux langues. |
| PASS | Tests Node | 92 tests, dont 5 contrats avec le checkout OCULUS CORE et des prestataires simulés. |
| PASS | Chromium | 110 configurations par version, dont 35 routes à 390, 820 et 1440 px, avec cinq contrôles à 320 px. Aucun débordement horizontal, aucune erreur JavaScript et aucune réponse HTTP locale en erreur sur le candidat dans cet échantillon. |
| PASS | Axe-core, règles WCAG sélectionnées | À 390 px, les 32 pages touchées par un décalage entre libellé et nom accessible passent. Aucune violation détectée à l’état initial sur les 35 routes testées. |
| PASS | Parcours FR et EN | Recherche par ISBN, accès aux éditions et aux publications, navigation sans JavaScript et au clavier, copie de l’adresse, consultation des photos par lots de 24 et des fiches de traçabilité. |
| PASS | OCULUS Chromium | 52 assertions Proof, 39 contrôles VALIDATIO et tests du GLB réel lors de l’intégration. Contrôles de consentement avec zéro appel distant avant consentement. Lecture SIREN sur un échantillon audio de test. |
| FAIL | Objectif Lighthouse LCP ≤ 2,5 s | 4,13 s sur l’accueil FR en simulation mobile, contre 5,33 s avant. |
| BLOCKED | Réception réglementaire | Qualification de l’éditeur et garanties contractuelles des prestataires à confirmer. |
| NOT TESTED | Production et technologies d’assistance | Appels réels au fournisseur IA, qualité de la banque vocale Kokoro, lecteur d’écran, GPU sur appareil mobile physique, INP terrain et Search Console. |

### Mesures avant et après

Chromium local, viewport de 390 px à DPR 1, requêtes externes bloquées. Le volume correspond aux octets transférés sur le serveur local en début de parcours. Les mesures Lighthouse sont une simulation mobile 13.8.0 distincte, sur la page française. Les captures JPEG, journaux et mesures JSON sont réunis dans `HUMANITAS-captures-et-tests.zip`.

| Page | Hauteur avant → après | Transfert initial avant → après | Requêtes initiales avant → après |
| --- | --- | --- | --- |
| Racine | 1 105 → 844 px | 123 → 87 ko | 3 → 3 |
| Accueil FR | 6 977 → 3 446 px (−51 %) | 1 791 → 586 ko (−67 %) | 27 → 26 |
| Accueil EN | 6 995 → 3 426 px (−51 %) | 1 790 → 579 ko (−68 %) | 27 → 26 |
| Atelier FR | 5 681 → 5 550 px | 198 → 449 ko | 7 → 15 |
| Atelier EN | 5 365 → 5 347 px | 198 → 449 ko | 7 → 15 |

L’Atelier transfère davantage après l’ajout de quatre œuvres photographiées et l’harmonisation du gabarit. Lighthouse FR passe de 74 à 85 en performance, avec un CLS de 0,115 à 0,000 et un TBT de 0 ms pour les deux versions. Le LCP mobile simulé demeure au-dessus de l’objectif. Sur la base locale, les appels initiaux au manifeste SIREN donnaient une 404 en l’absence de la banque vocale de CI. Le candidat attend l’ouverture des commandes média. Les journaux Chromium et de CI couvrent des périmètres différents.

### Intégrité SEO et documentaire

- Les 727 URL historiques du sitemap et tous les chemins HTML de référence restent générés. Les deux notices d’accessibilité sont les seules nouvelles URL du sitemap. Les ancres documentaires examinées sont préservées. Les identifiants internes des contrôles de filtre et des blocs retirés ont évolué.
- Treize fichiers de référence et cinq PDF originaux comparés à l’identique. Les 174 fichiers source du portfolio et leurs empreintes sont vérifiés par le build. Les 142 pages à canonical externe restent dans leur catégorie d’origine.
- Le miroir public répond en 301 vers `https://www.luxferox.eu/`. Le sitemap public répond en 200 et contient 727 URL du domaine officiel. Le candidat conserve les canonical et les alternatives réciproques. Ce contrôle HTTP ne mesure pas l’indexation Google.
- [PR brouillon #251](https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/pull/251) · [Refonte des parcours](https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/commit/fb01d6a3b781be20bf1476adb28d7631bf1ca4f8) · [Stabilité du menu et contrôle des archives](https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/commit/7ddec4885fd0f0b98d28cb85576b8adee419f085)

## Confidentialité et décisions du propriétaire

- L’article 50 du règlement (UE) 2024/1689 distingue l’information sur l’interaction avec une IA, le marquage des sorties synthétiques et les obligations propres à certains usages. L’applicabilité de chaque disposition et la qualification de l’intégration doivent être confirmées. La notice visible et le consentement peuvent être examinés indépendamment d’un mécanisme de marquage. [Règlement sur l’IA](https://eur-lex.europa.eu/eli/reg/2024/1689)
- Le RGPD prévoit l’information sur les destinataires, les durées ou leurs critères et, le cas échéant, les transferts et garanties. Le code confirme les flux client. La configuration des comptes et les engagements contractuels de GitHub, Cloudflare et Groq demandent une vérification par le propriétaire. [RGPD, article 13](https://www.cnil.fr/fr/reglement-europeen-protection-donnees/chapitre3) · [Notice CNIL](https://www.cnil.fr/fr/conformite-rgpd-information-des-personnes-et-transparence)
- Confirmer le statut d’édition du portail et les mentions qui en découlent avec les bonnes coordonnées professionnelles. [Service Public Entreprendre](https://entreprendre.service-public.gouv.fr/vosdroits/F37351)
- Fournir les extraits autorisés et un portrait publiable si souhaités. Confirmer l’existence et le fonctionnement d’une adresse sur le domaine avant affichage. Les sources actuelles indiquent des commandes fermées.

## Déploiement et retour arrière

1. Examiner le diff et les captures, faire passer le workflow Pages et les contrats OCULUS. Examiner l’intégration avec les PR concurrentes avant mise à jour de la branche.
2. Après validation du propriétaire, fusionner la PR. Le workflow Pages publie depuis `main`, prépare le modèle 3D et les ressources SIREN, puis vérifie les octets et les origines.
3. Contrôler le domaine officiel, la réponse XML du sitemap, canonical et alternatives, les liens d’édition, les galeries et les modes OCULUS local et distant. Contrôler Search Console séparément au besoin.
4. En cas de régression, ouvrir une PR de revert du commit de fusion puis laisser Pages republier. Contrôler `site-release.json` et refaire la vérification des parcours et du sitemap après la publication du revert.

La réception sur matériel réel, le test des services distants en production et la validation du propriétaire conditionnent la déclaration de la version 1.0. Les scores Claude et Gemini n’ont pas été réattribués.
