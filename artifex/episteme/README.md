# EPISTEME I — états de connaissance

Registre pédagogique de cinq affirmations dérivées des quatre cas DIALECTICA. Dix événements de révision, sept états possibles : unknown, hypothesis, supported, refuted, uncertain, underdetermined, superseded. Les conclusions sont locales aux données et à la définition de chaque exercice.

Les étapes sont des numéros logiques de démonstration ; elles ne représentent pas des dates historiques d'observation ni un journal capturé pendant les expériences. L'édition est datée du 5 décembre 2026. La fonction replay reconstruit un état à une étape donnée, après validation du journal entier. Chaque révision conserve le précédent état, le motif bilingue, les identifiants de preuve et l'empreinte de l'événement précédent.

Le chaînage et le manifeste détectent des altérations par comparaison à une référence conservée ; ils ne sont ni une signature ni un mécanisme d'immuabilité externe. La fonction append ajoute en mémoire ; aucune écriture persistante en production, aucun mécanisme automatique de révision de la vérité, aucun import externe, aucune modification MINERS/SkyWatch. Les règles contrôlent la cohérence structurelle et les cas déterministes, pas la validité scientifique de toute affirmation arbitraire.

Exécution : `python3 -m unittest discover -s artifex/episteme -v`, puis `python3 build.py`. Les pages bilingues présentent l'état actuel et les étapes précédentes.
