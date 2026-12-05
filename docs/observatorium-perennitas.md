# OBSERVATORIUM VIII — PERENNITAS / v1.0-rc1

## Exploitation et restauration

Traitement local, Python 3, bibliothèque standard. Le portail public existant est distinct de la chaîne scientifique pilote. Aucune nouvelle ingestion externe ni publication automatique n'est introduite. Les sauvegardes contenant des dossiers de travail doivent rester hors du dépôt public.

1. Conserver les lots originaux ACQUISITIO dans un répertoire local. Les artefacts Actions expirent après 7 jours ; les télécharger avant expiration si nécessaire.
2. Préparer le draft ANALYTICA, l'article bilingue et son attestation de revue EDITORIA, après lecture humaine des documents. Ne jamais utiliser les fixtures synthétiques comme publications.
3. Générer et vérifier une sauvegarde dans un nouveau fichier :

```sh
python3 scripts/observatorium_perennitas.py backup --batch batch.json --draft draft.json --article article.json --review review.json --output backup.json
python3 scripts/observatorium_perennitas.py verify backup.json
python3 scripts/observatorium_perennitas.py restore backup.json --output restored
```

Répéter --batch pour plusieurs lots. La sauvegarde contient les entrées nécessaires au rejeu, pas une copie arbitraire du système de fichiers. Le manifeste conserve les SHA-256 des octets exacts et leurs tailles. La restauration reconstruit registre, dossier, échange et édition en prépublication dans un répertoire neuf ; elle refuse les différences. Aucune écriture dans le site actif. Conserver plusieurs copies indépendantes, une hors ligne, et conserver l'empreinte du manifeste séparément ; tester les restaurations. Les empreintes sans ancrage de confiance ne prouvent pas l'authenticité. Le code de la version utilisée doit être conservé avec les sauvegardes. Aucun stockage permanent hébergé n'est installé par cette campagne.

## Rapport de recette initial (avant CI de VIII)

| Campagne | État observé |
|---|---|
| I FUNDAMENTA | PR 111 fusionnée, CI réussie ; disponibilité HTTP actuelle non contrôlée ici |
| II FONTES | PR 113 fusionnée, CI réussie ; catalogue 36 sources, connecteurs non tous testés |
| III ACQUISITIO | PR 115 fusionnée, CI réussie sur fixtures ; exécution réseau réelle non certifiée |
| IV VERIFICATIO | PR 118 fusionnée, CI réussie ; intégrité et déduplication documentaire, pas vérification du fond |
| V ANALYTICA | PR 119 fusionnée, CI réussie ; dossiers structurés non évalués automatiquement |
| VI EDITORIA | PR 120 fusionnée, CI réussie ; génération de prépublication, aucun nouvel article réel publié par cette chaîne |
| VII CONVERGENTIA | PR 121 fusionnée, CI réussie ; contrat local, intégration effective avec MINERS et OCULUS non certifiée |
| VIII PERENNITAS | Implémentation de la restauration et tests de bout en bout ; CI et fusion à confirmer |

Recette hors réseau : 12 nouveaux tests d'intégration/restauration, 88 tests amont III–VII et 8 tests FONTES, soit 108 tests attendus. Les données de tests sont synthétiques. Le passage de rc1 à v1.0 opérationnelle exige : CI finale réussie, contrôle des pages publiées, essai réel des trois connecteurs, revue éditoriale réelle et publication vérifiée, intégration effective des consommateurs scientifiques si elle est revendiquée, procédure de sauvegarde réellement exécutée dans le stockage choisi. Le statut de chaque exigence doit être documenté sans extrapoler des tests synthétiques. Aucune neuvième campagne : ces vérifications constituent la recette du périmètre déjà fixé.
