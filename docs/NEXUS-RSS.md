# NEXUS — Collecte RSS et reprise

Le flux amont configuré est https://francoismathieu.substack.com/feed, conformément à la documentation Substack. L'environnement de développement renvoie HTTP 403 avec `x-openai-site-blocked: true`, depuis Envoy. Cette réponse n'établit pas un refus de Substack. Le HTTP 403 constaté dans GitHub Actions lors du déploiement CONSUMMATIO ne fournit pas, à lui seul, de cause certaine.

## Vérification de l'amont

```sh
python3 substack_pages.py --refresh --strict
```

Le mode strict sort avec le code 1 si la collecte ne réussit pas. La commande ordinaire du workflow garde le dernier fonds éditorial et distingue une collecte réussie de la reprise à partir de l'archive dans `.substack-cache/substack-rss-status.json`. Le reçu contient la provenance, l'état, le code HTTP si disponible, et, pour une collecte réussie, l'empreinte du RSS et ses notices candidates. Un échec remplace le reçu précédent et ne laisse pas remonter de candidates périmées.

## Import d'une capture publique

```sh
python3 substack_pages.py --refresh --feed-file /chemin/vers/capture-rss-publique.xml
```

Utiliser le flux amont public obtenu par un opérateur disposant d'un accès. Le reçu indique `operator_capture`. L'import applique le plafond de taille et les contrôles d'attribution et d'URL du parseur existant. Les textes bruts RSS et les candidates ne sont pas publiés. Le build continue de lire l'archive éditoriale approuvée. Pour introduire une nouvelle notice, faire valider sa présence dans l'archive comme auparavant.

Le flux publié par Lux Ferox est un flux dérivé. Il sert à vérifier les corrections après reconstruction et ne remplace pas le flux amont.
