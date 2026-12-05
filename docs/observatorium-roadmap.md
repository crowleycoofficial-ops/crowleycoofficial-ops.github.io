# OBSERVATORIUM — Cahier des charges v1.0

Périmètre fermé : huit campagnes, I à VIII. Cible : observatoire bilingue statique avec acquisition documentaire contrôlée, provenance, revue éditoriale et mémoire des corrections. Toute extension fonctionnelle substantielle relève d'une version ultérieure.

| Campagne | Livrable | Réception |
|---|---|---|
| I — FUNDAMENTA | Portail bilingue, 12 rubriques, RSS et SEO | CI et intégration du portail |
| II — FONTES | Registre documentaire, schéma et validateur | Identifiants uniques, catégories couvertes, parité FR/EN, tests négatifs |
| III — ACQUISITIO | Collecte pilote de publications et données ouvertes | Fixtures, quotas, reprises et erreurs explicites |
| IV — VERIFICATIO | Provenance et déduplication documentaire | Identifiants stables, historique et tests de doublons |
| V — ANALYTICA | Analyse scientifique, faits et incertitudes | Justification sourcée et séparation des hypothèses |
| VI — EDITORIA | Rédaction, traduction, validation et publication | Parité bilingue, contrôle éditorial et RSS |
| VII — CONVERGENTIA | Interopérabilité documentaire MINERS / OCULUS | Échange de références publiques, contrats versionnés |
| VIII — PERENNITAS | Intégration, exploitation et maintenance | Tests end-to-end, restauration, documentation et réception v1.0 |

## Exigences transversales

- FR/EN simultanés, accès clavier, liens canonicals et hreflang, publication statique compatible GitHub Pages.
- Documents publics, métadonnées minimales, conditions de réutilisation et attribution ; aucune collecte de données privées ou de dossiers individuels.
- Séparation des sources cataloguées, vérifiées et connecteurs testés ; pas de preuve fabriquée ni de publication automatique non revue.
- Pas de secrets dans le dépôt public ; aucune dépendance sur un dépôt privé ; validation de schéma, tests et CI avant fusion.
- Chaque campagne possède des artefacts versionnés, tests et limites explicites. Une campagne n'est reçue qu'après vérification de son intégration. Le passage à v1.0 requiert un rapport de recette final.

## État initial

I : PR 111 fusionnée, CI réussie ; disponibilité du site à vérifier séparément. II : PR 113 fusionnée, CI réussie. III : PR 115 fusionnée, CI réussie ; essai réseau réel à confirmer. IV : PR 118 fusionnée, CI réussie. V : PR 119 fusionnée, CI réussie. VI : PR 120 fusionnée, CI réussie ; publication réelle à confirmer. VII : PR 121 fusionnée, CI réussie ; intégration externe non certifiée. VIII : PR 123 fusionnée, 108 tests hors réseau réussis. OPERATIO : essai réseau et contrôle HTTP lancés sur branche ; résultats à confirmer. Voir [procédure](observatorium-operatio.md). Cible actuelle v1.0-rc1 ; recette de production ouverte. Voir [rapport de recette](observatorium-perennitas.md).
