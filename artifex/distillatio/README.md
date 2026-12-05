# DISTILLATIO I — Registre de sélection

## Sources effectivement examinées

- `lab_cases.py` : 24 calculs pédagogiques déterministes. 12 cas sélectionnés, pour 48 exemples bilingues.
- `notes.json` : titres, identifiants, liens et limites épistémiques des 12 notes associées.
- [MINERS / README public](https://github.com/crowleycoofficial-ops/Lux-Ferox-MINERS/blob/main/README.md), blob Git `c4aedfc4e4b319555a3c9c78bb1dea3ce728ba33` : décrit la distribution MAGNUM OPUS v22.0 et le contrôle de l'archive, du manifeste, de 36 benchmarks et des tests historiques. Déclaration documentaire du projet, non rejeu indépendant dans DISTILLATIO.
- [Page MINERS](https://crowleycoofficial-ops.github.io/fr/miners/) : registre public de métadonnées et de résultats rapportés.

Les deux sources MINERS sont recensées comme candidates pour une prochaine sélection thématique. Aucun benchmark MINERS n'a été exécuté dans ce lot ; aucun exemple du corpus ne prétend le contraire.

Les PDF intégraux et les corpus privés ne sont pas importés automatiquement. Leur provenance, les droits de réutilisation, le contenu exact et la pertinence pour le périmètre documentaire doivent être vérifiés avant une sélection. Les thèmes historiques de la guerre cognitive pourront être abordés sous l'angle de l'histoire, de la critique des sources et de l'éducation aux médias.

## Contrat

- 32 exemples train, 16 exemples eval ; français/anglais équilibrés.
- Aucune famille commune entre train et eval ; les traductions restent ensemble.
- Chaque exemple conserve l'identifiant du test, de la note et le SHA-256 du résultat.
- Les JSONL messages seuls servent au futur entraînement. Le registre de provenance est conservé séparément.
- Les cas eval restent hors entraînement. Aucun résultat de performance du modèle n'est inféré de la validation des données.
- Ce corpus initial est un banc de faisabilité, pas un volume d'entraînement suffisant pour un modèle scientifique généraliste.
- Aucun téléchargement de poids, changement du modèle, ni publication du corpus dans le site public à ce stade.

## Reproduction

```sh
python3 artifex/distillatio/build_dataset.py distillatio-output
```
