# CERTITUDO I — audit de DISCIPLINA I

Source : [expérience DISCIPLINA I](https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/actions/runs/47527031445/artifacts/15935239172), rapport et adaptateur vérifiés par SHA-256.

## Constat sur les quatre générations originales

| Cas | Avant | Après |
|---|---|---|
| 016 FR calcul | Données pourtant fournies, réponse non calculée | Même défaut |
| 016 FR portée | Invention d'une mesure CO₂ et d'un organisme | Même invention |
| 016 EN calcul | Énumération inachevée, aucun résultat final | Énumération inachevée |
| 016 EN portée | Demande de contexte | Demande de contexte |

Aucune des quatre réponses de chaque modèle n'est une réponse complète conforme à la référence. Les demandes de contexte ne constituent pas une hallucination ; la question de portée, sans accès à la note, est sous-documentée. Les quatre sondes ne couvrent que LF-LAB-016 : elles ne permettent pas une conclusion générale.

Sur 16 exemples en teacher forcing, la NLL diminue de 3,811691569 à 3,671740307 ; les 16 pertes individuelles diminuent. La perplexité passe de 45,22688 à 39,32028. Cette amélioration n'établit pas l'exactitude des réponses.

## Nouvelle évaluation

Huit cas synthétiques bilingues, distincts des exemples d'entraînement, avec passage de référence explicitement fourni. Extraction numérique, portée épistémique et abstention quand une information est absente. Sorties JSON contrôlées strictement : format, réponse exacte, identifiant de source et succès conjoint. Les réponses brutes sont conservées.

L'évaluation mesure une tâche étroite de lecture sourcée et de formatage. Une citation d'identifiant valide ne constitue pas une preuve de raisonnement. Pas de score d'intelligence générale. Pas de correction automatique, pas de réentraînement et pas de promotion de l'adaptateur.

Décision actuelle : **ne pas remplacer le modèle public** avant une amélioration démontrée et revue.
