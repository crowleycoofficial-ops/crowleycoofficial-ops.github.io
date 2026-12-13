# NEXUS — Exploitation et restauration

## Contrôle documentaire

Le workflow Pages exécute le même contrôle documentaire après ses builds de revue et avant la publication de l'artefact. Pour le rejouer hors ligne depuis la racine du dépôt :

    python3 build.py --base https://www.luxferox.eu
    python3 -m artifex.cybernetica.regulation check-build site

La commande vérifie la présence et les empreintes des fonds documentaires dans le manifeste de diffusion, les notices SYNCHRONIA dans la recherche et les index FR/EN, la conservation de leur provenance et la chaîne EPISTEME. Une incohérence arrête le job avant publication.

Le workflow existant conserve ses déclencheurs. Chaque exécution planifiée rejoue le contrôle et, en cas de déploiement, son vérificateur de diffusion compare les octets publics au manifeste de ce build. Celui-ci couvre aussi les miroirs FR/EN des notices corrigées et les deux artefacts EPISTEME. La surveillance utilise stdout et le statut du workflow existant. Elle n'ajoute aucun service, aucun déclencheur et aucun appel génératif.

## Sauvegarde locale

Le chemin de stockage doit être privé, extérieur à la sortie du site et accessible à l'opérateur. Conserver la tête rendue par chaque écriture dans une référence séparée, avec une copie cohérente de l'ensemble du dépôt MEMORIA. Suspendre les écrivains pendant une copie de sauvegarde. Toujours vérifier la copie contre sa tête connue. Une chaîne d'empreintes valide contrôle l'intégrité, pas l'identité de son auteur.

    python3 -m artifex.cybernetica.regulation --store /chemin/prive/memoria capture site
    python3 -m artifex.cybernetica.regulation --store /chemin/prive/memoria verify HEAD_CONNU

Les captures ultérieures demandent --expect-head HEAD_CONNU. Un fichier ONTOLOGIA local et vérifié peut être associé au moment de la capture avec --shadow. Le dépôt MEMORIA conserve les objets par empreinte. Les copies identiques réutilisent leurs objets. La chaîne conserve chaque changement de tête.

## Simuler, restaurer, revenir

    python3 -m artifex.cybernetica.regulation --store /chemin/prive/memoria simulate /chemin/candidat --expect-head HEAD_CONNU
    python3 -m artifex.cybernetica.regulation --store /chemin/prive/memoria restore SHA_CAPTURE /chemin/restauration-neuve
    python3 -m artifex.cybernetica.regulation --store /chemin/prive/memoria rollback SHA_CAPTURE --expect-head HEAD_CONNU

La simulation isole les routes touchées et prépare en mémoire le remplacement par des lignes déjà approuvées. Elle donne les dépendances CONVERGENTIA et les points nécessitant une décision humaine. L'option --record garde le rapport dans le journal sans appliquer le changement. Une restauration écrit dans un nouveau dossier et produit le reçu MEMORIA-RESTORE.json après les données. Le retour MEMORIA réoriente la tête du dépôt documentaire local et préserve le reste de l'historique. Il n'effectue aucune publication.

Pour un incident après une future fusion autorisée, conserver le SHA de la fusion et son manifeste, puis ouvrir un revert de la PR de consolidation via le flux normal du dépôt. Relancer Pages sur le revert, vérifier le manifeste, les contrôles d'intégrité et les URL avant de considérer le retour public terminé. Le revert restaure la fenêtre d'extraction précédente et retire les contrôles CONSUMMATIO. Les dépôts MEMORIA privés ne sont pas affectés par ce revert et peuvent être restaurés séparément.

## Limites d'exploitation

Seules les captures enregistrées peuvent être restaurées par ce module. Les sauvegardes sont locales et leur réplication reste une responsabilité d'exploitation. La surveillance objective les signatures et routes connues. Elle ne tranche ni les paraphrases nouvelles ni une contradiction factuelle. Le contrôle automatique ne remplace jamais la revue éditoriale. La qualification générative de COGNITIO demeure ouverte. Les preuves et journaux expérimentaux privés sont conservés à part.
