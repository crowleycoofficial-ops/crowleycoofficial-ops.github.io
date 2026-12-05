# DISCIPLINA I — adaptation scientifique expérimentale

Expérience LoRA sur le corpus pédagogique DISTILLATIO I, sans données privées ni corpus supplémentaires. Le modèle de base est Qwen2.5-0.5B-Instruct, révision `eaa56b503cc0a8a4d15de1dd8bd2a7e95a716be2`.

## Protocole fixé avant le lancement

- 32 exemples train, 16 exemples eval, séparation par famille et traductions appariées.
- Poids de base gelés ; LoRA rang 8, alpha 16, projections Q/V des huit derniers blocs. CPU FP32.
- Une époque, accumulation de quatre exemples, huit mises à jour AdamW, LR 0,0002.
- Les tokens du prompt sont masqués dans la perte. Séquence de 256 tokens au maximum, sans troncature silencieuse.
- NLL moyenne pondérée par tokens sur les 16 exemples réservés, avant/après ; quatre générations de contrôle avant/après.
- Aucune sélection d'hyperparamètres sur les exemples réservés. Si une nouvelle expérience optimise ces résultats, il faudra constituer un nouveau test final indépendant.
- Empreintes du corpus et de l'adaptateur ; journal des gradients et variation effective des paramètres.

## Livrable

Adaptateur safetensors et rapport JSON. La NLL ne mesure ni la vérité des réponses ni l'intelligence générale. Une baisse de perte n'autorise pas une promotion automatique. Les quatre générations doivent être examinées qualitativement. Le petit corpus initial mesure la faisabilité de l'adaptation ; il ne suffit pas pour garantir la généralisation.

Aucun modèle quantifié de navigateur n'est publié. La fusion des poids, la conversion ONNX et le contrôle de non-régression seront des étapes distinctes si l'expérience le justifie.

## Exécution

```sh
python3 artifex/distillatio/build_dataset.py distillatio-output
python3 artifex/disciplina/train_cpu.py distillatio-output disciplina-output
```

Dépendances du workflow : PyTorch CPU 2.6.0, Transformers 4.51.3, PEFT 0.15.2 et Accelerate 1.6.0. Aucun accès aux secrets, aucune API de génération.
