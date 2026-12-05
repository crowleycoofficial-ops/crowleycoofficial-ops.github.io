# OCULUS XVIII — METROLOGIA I

Mesures distinctes de trois composants : entraînement LoRA (rapport DISCIPLINA existant), génération sourcée FP32 (CERTITUDO), recherche lexicale MEMORIA et résolution d'alias SEMANTICA (Node.js).

- 24 requêtes documentaires bilingues, top-1 et top-3 des passages.
- 12 alias bilingues et six requêtes hors corpus.
- 1 000 mesures chronométrées par moteur, après 100 appels de chauffe ; médiane, p95, maximum.
- Taille exacte des index JSON et empreintes, RSS du processus Node et environnement.
- Temps par génération et exactitude structurée sur les huit cas CERTITUDO pour chaque modèle.
- Rapport agrégé lié aux empreintes des trois rapports.

Les requêtes sont éditoriales et adaptées au corpus : ce ne sont pas un test sémantique aveugle. Le benchmark Node n'inclut ni téléchargement, ni DOM, ni GPU. Les tâches de recherche et de génération ne sont pas équivalentes. Pas de score composite arbitraire, pas de mesure d'énergie, pas de prétention à des performances sur Chromebook. Aucun raccordement RAG génératif ni promotion automatique du modèle adapté.

Exécution dans le workflow CERTITUDO/METROLOGIA ; les rapports restent des artefacts de CI.
