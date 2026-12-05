# Visual documentary layer v0.5.0

- Atlas: locally generated vector land outlines from Natural Earth 1:110m, source https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson (blob 04811d72fff2701ec67587e30ad8942675b511e3), public domain https://www.naturalearthdata.com/about/terms-of-use/. Equirectangular view; regional markers are approximate, not historic boundaries or findspots.
- Museum additions: six Metropolitan Museum of Art records, all with museum-supplied Public Domain images; image URLs remain externally hosted. No fabricated reconstructions.
- Seven-node craft relationship graph links to dossiers, with textual equivalent. Relations are editorial thematic links, not proven historical transmission.
- Accessible local filters and reset. No remote map service, analytics or model calls.


## SANCTUM — protocole permanent de finition des matières

Référentiel de direction artistique fourni par l'auteur le 5 décembre 2026.
Les codes hexadécimaux sont des approximations numériques inspirées des peintures
de figurines Citadel, et non des mesures ou des correspondances officielles.

### Ordre de composition obligatoire

1. **Base** : poser le pigment sombre.
2. **Shade** : assombrir les creux et conserver la profondeur.
3. **Layer** : restaurer le pigment des surfaces surélevées, sans recouvrir les creux.
4. **Drybrush** : ajouter des marques clairsemées de brossage à sec sur les reliefs.
5. **Edge highlight** : éclaircir seulement les segments d'arêtes exposés.
6. **Weathering / verdigris** : déposer la patine finale dans les creux pertinents,
   sans masquer les éclaircissements.

**Le drybrush ne remplace jamais le layer.** Chaque opération reste une couche
distincte. Une correction de finition ne doit pas supprimer les couches précédentes.

| Matière | Base | Shade | Layer | Drybrush | Edge |
|---|---|---|---|---|---|
| Or | #3A1E10 | #1F1008 | #6B4A1F | #A97E2F | #D9B45A |
| Fer | #33302C | #1A1917 | #524B40 | #7A7E80 | #C0C4C6 |
| Bronze | #4A2E1A | #2A1A0E | #684425 | #8A5A2E | #C08A4A |

Le vert-de-gris #7FA99A est réservé à la finition des alliages cuivreux.
Les valeurs intermédiaires de layer sont des choix numériques de conception.
L'or vise une dominante de masse sombre (environ 70 %), du pigment sur les
reliefs (environ 25 %) et quelques arêtes claires (environ 5 %). Ces proportions
sont une intention artistique, pas une mesure de couverture pixel par pixel.

### Mise en œuvre

Les classes `.or-brosse`, `.fer-brosse`, `.bronze-brosse` et
`.cuivre-verdigris` composent des fonds CSS à couches indépendantes.
La première image CSS se trouve au-dessus des suivantes : le code liste donc
les couches dans l'ordre visuel inverse, sans inverser la séquence de fabrication.
Le brossage est un motif SVG transparent et localisé, l'arête une bande
discontinue d'un pixel, les lavis et le layer des zones de pigment distinctes.
Le grain final reste translucide.

Les boutons principaux, secondaires, le sélecteur de langue et les cartouches
techniques utilisent ces finitions. La patine verte est opt-in, jamais généralisée.
Le survol ne doit pas réinitialiser le fond multicouche. Les règles d'impression
demeurent distinctes. Ne jamais appliquer de texture opaque sur les textes,
de filtre sur les photographies d'archives, ni de finition chromée ou de lueur
jaune saturée.

### Critères d'acceptation

- Le layer reste visible entre les zones ombrées et les marques de drybrush.
- Les accents métalliques sont localisés ; aucune surface entière n'est argentée
  ou dorée de manière uniforme.
- L'état de survol conserve toutes les couches.
- Les légendes, liens, états de focus, contenus et images documentaires restent lisibles.
- Vérification visuelle sur navigateur aux formats mobile et bureau, en plus de la CI.


## Campagne II — MATERIA

Le module `materia.py` produit dix tuiles SVG originales de 256 × 256 :
suie (dépôts), fer-forge (creux et martelage), acier (stries et rayures),
bronze (pigment restauré et patine), or-ancien (pigment sombre et marques
discontinues), cuir (pores et plis), parchemin (fibres), os (porosité),
pierre (inclusions et fissures), membrane (réseau abstrait).

Les tuiles sont générées avec des graines déterministes et publiées par
`build.py` dans `site/assets/materia/`. Aucun fichier distant ni image
photographique n'est utilisé. Les formes proches des bords sont répétées
pour faciliter le raccord. Les tuiles sont validées comme XML, limitées
en taille et ne contiennent ni script ni image externe.

Les classes `materia-surface materia-<nom>` permettent d'utiliser un substrat
sur des blocs décoratifs. Noms disponibles : suie, fer, acier, bronze, or, cuir,
parchemin, os, pierre, membrane. Les surfaces claires sont réservées aux
supports explicitement identifiés. Ne pas combiner ces classes avec les
boutons métalliques à six couches. Ne pas superposer sur les photographies
documentaires.

Application initiale : suie pour le fond, fer pour le cadre, cuir pour les
cartes et la lecture, pierre pour les présentoirs. Les six autres tuiles
restent disponibles pour les prochaines compositions. Ces études sont
procédurales, et ne constituent pas des scans physiques de matériaux.
La CI contrôle la génération, non la qualité picturale ni les raccords
perçus ; une inspection navigateur reste nécessaire.


## Campagne III — ORNAMENTUM

`ornamentum.py` produit six gravures SVG transparentes originales :
ferrure-angle, frise-acanthe, separateur-cisele, sceau-vegetal,
cartouche-anatomique et lettrine-filigrane. Leurs silhouettes diffèrent ;
les métaux reprennent les pigments SANCTUM. Aucun emblème historique,
reconstitution archéologique ou objet physique n'est revendiqué.

Chaque fichier comporte six groupes SVG, dans l'ordre vérifié par la
construction : base, shade, layer, drybrush, edge, weathering.
Le layer est restauré après le shade ; les traits de drybrush sont
clairsemés et masqués sur le relief. Les éclaircissements sont discontinus
et les dépôts de patine sont localisés. La génération est déterministe,
les fichiers sont validés comme XML et publiés localement dans
`site/assets/ornamentum/`.

Application : ferrures dans les marges réservées, frises à l'accueil et
au pied de page, séparateurs sous les titres, lettrines dans les dossiers
de lecture. Le sceau végétal et le cartouche anatomique disposent de
classes optionnelles pour les compositions ultérieures. Aucun ornement
ne remplace les textures MATERIA ou les couches des boutons métalliques.
Les styles sont limités à l'écran ; les éléments décoratifs n'interceptent
pas les interactions. Vérifier visuellement les lettrines, espacements
et détails de relief aux différentes résolutions avant publication.


## Campagne IV — ANATOMIA

Neuf études vectorielles biomorphiques originales, produites par `anatomia.py` :
osteologia, myologia, articulatio, tegumentum, membrana, machina, reticulum,
vestigium et radix. Il s'agit de créations décoratives imaginaires, sans
valeur de représentation anatomique vérifiée, de modèle médical ou de plan
d'ingénierie. Aucun dessin documentaire ou original de l'auteur n'est modifié.

Chaque silhouette est dessinée séparément ; les traits, fibres, cavités et
annotations sont propres à chaque composition. Les six groupes SVG SANCTUM
sont ordonnés et contrôlés. Les hachures de brossage sont masquées dans la
silhouette, les éclaircissements discontinus et le vieillissement localisé.
Les fichiers sont déterministes, validés en XML et publiés localement dans
`site/assets/anatomia/`.

Application : vignettes décoratives sur les domaines éditoriaux, scientifiques
et documentaires de l'accueil FR/EN, dans une colonne réservée, sans modifier
leurs titres ni leurs liens. Une mention bilingue distingue ces études des
planches scientifiques. Les autres motifs restent disponibles. Les vignettes
sont masquées à l'impression et ne sont pas annoncées comme contenu par les
lecteurs d'écran. Contrôler le rendu réel, la lisibilité et la composition
aux résolutions bureau et mobile avant fusion.


## Campagne V — CODEX

`codex.py` produit des repères de chapitre et de folio à partir des routes
existantes, sans inventer de pagination imprimée. Le sommaire de lecture
statique est limité aux pages éditoriales d'index books, notes et about.
Il apparaît lorsqu'au moins deux titres de section de premier niveau
sont disponibles. Les titres internes aux cartes et les fiches
individuelles ne sont pas indexés.

Les ancres existantes sont conservées ; les nouvelles ancres sont
déterministes et contrôlées contre les identifiants présents. Le texte,
les liens, les citations et les métadonnées de la page ne sont pas réécrits.
Le sommaire fonctionne sans JavaScript. Un autotest vérifie les ancres,
les entités HTML et les exclusions de routes.

Sur grand écran, la marge de lecture est latérale et reste visible au
défilement ; sur écran étroit, le sommaire précède le texte. Les repères,
ornements et sommaires sont masqués à l'impression. Les colonnes de lecture
préservent les substrats et finitions SANCTUM. Aucun changement de route,
de contenu documentaire ou d'indexation des moteurs de recherche.
La CI ne remplace pas l'inspection visuelle en navigateur.


## Campagne VI — MUSEUM

Scénographie des galeries artistiques sélectionnées : joaillerie, sculpture,
peinture, gravure et numismatique. Les photographies gardent leurs attributs,
leurs fichiers et leurs ancres de provenance. Le cadre utilise MATERIA ;
le champ photographique est neutre, sans filtre, mélange chromatique ou
recadrage volontaire. Les cartels existants sont conservés sans extrapolation.

Le module `museum_ui.py` produit un lien direct vers l'image publiée, utilisable
sans JavaScript. `app.js` améliore ce lien avec un dialogue natif, fermeture
clavier, bouton Fermer et restitution du focus. La taille disponible s'adapte
à la fenêtre ; l'image publiée n'est pas remplacée par un fichier supposé
être de résolution supérieure. Les couvertures de livres reçoivent un
présentoir neutre sans filtre. Les galeries de pratique martiale ne sont pas
modifiées spécifiquement.

Le générateur exécute un autotest de préservation du balisage image et du
lien de repli. La grille asymétrique s'applique aux galeries sélectionnées
sur grand écran. Les liens, crédits, identifiants, légendes, empreintes et
métadonnées existants demeurent inchangés. La validation navigateur reste
nécessaire pour le dialogue, le clavier, les proportions et la scénographie.


## Campagne VII — SCIENTIA

Le module `scientia.py` produit quatre visualisations à partir des cas
pédagogiques existants du laboratoire : distribution chronologique
(LF-LAB-011), matrice d'adjacence (LF-LAB-012), modules DFT arrondis
(LF-LAB-013) et série fictive d'humidité relative (LF-LAB-016).
Les valeurs proviennent directement du rapport ou de ses entrées.
Axes linéaires, origine zéro pour les barres, légendes bilingues et
tableaux textuels. Les valeurs manquantes sont distinguées du zéro.
Aucune mesure physique, incertitude expérimentale ou validation
scientifique supplémentaire n'est revendiquée.

Les atlas et graphes existants reçoivent uniquement un champ graphique
neutre sans grain décoratif, des traits lisibles et une typographie
fonctionnelle. Le contenu, les relations, coordonnées, références et
modes de recherche ne sont pas modifiés. Les ornements restent hors
du champ des données. Les interfaces documentaires conservent leurs
fonctions et leur portée existantes. Les tests de calcul du laboratoire
restent distincts des tests de rendu SCIENTIA.

Le générateur intègre un autotest pour les valeurs nulles, les valeurs
manquantes et l'exclusion des autres cas. Le script de calcul distribué
reste exécutable seul : le module de présentation n'est importé que par
la fonction de rendu HTML. Contrôle du navigateur et des formats
d'impression requis avant publication.


## Campagne VIII — INTEGRATIO

Les trois motifs de brossage SVG ont été externalisés sans changement de
leur géométrie, pour réduire le CSS et permettre leur mise en cache.
La taille source du CSS passe de 71 348 à 53 164 caractères (environ -25 %).
Cela ne représente pas une mesure de trafic réseau ni de vitesse de rendu.
Corrections de débordement des titres, positionnement des flèches des
vignettes et consolidation de la palette d'impression.

`integratio.py` contrôle les 28 SVG produits (10 textures, 6 gravures,
9 études biomorphiques, 3 motifs de brossage), les références locales du
CSS, le budget de 2 Mo de ces ressources, les ancres CODEX, les liens
directs MUSEUM et les quatre visualisations SCIENTIA dans chaque langue.
Ces contrôles s'ajoutent aux audits existants du générateur : liens
relatifs, données structurées, référencement et provenance.

La validation statique ne certifie pas la qualité visuelle. Avant
validation esthétique finale, inspecter l'accueil, les livres, les
galeries, les folios et le laboratoire sur écran étroit et large ; tester
la visionneuse au clavier et l'impression. Les captures doivent venir du
site réellement rendu, pas de maquettes de substitution. Les sources et
les fichiers publiés ne sont pas modifiés par l'audit.
