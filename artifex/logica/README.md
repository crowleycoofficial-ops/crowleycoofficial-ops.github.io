# LOGICA I

Calcul propositionnel fini sur des formules abstraites. Syntaxe AST : variable majuscule, listes `["not","P"]`, `["and","P","Q"]`, `or`, `implies`, `iff`. Aucun interpréteur de texte libre ni exécution de code fourni par un utilisateur. Huit variables et huit prémisses au maximum ; profondeur maximale 12.

Le moteur examine toutes les valuations classiques, produit les contre-modèles et distingue satisfaisabilité des prémisses, conséquence classique et conséquence utilisable dans ce protocole. Les prémisses incompatibles impliquent classiquement toute formule par vacuité ; LOGICA signale cette situation au lieu de présenter une conclusion utilisable.

K3 : négation 1−x, conjonction min, disjonction max. L'implication matérielle est définie par ¬P∨Q, et l'équivalence par la conjonction des deux implications matérielles. Les valeurs 0, 0.5 et 1 sont des symboles de vérité, non des probabilités. Le tableau K3 ne constitue pas un calcul de conséquence paraconsistant.

Huit exercices fixes, 36 valuations classiques et neuf lignes K3. L'empreinte du registre EPISTEME est conservée comme provenance de l'édition ; aucune affirmation de ce registre n'est automatiquement traduite en formule. La validité formelle ne prouve pas la vérité empirique des prémisses, ni une relation causale.

Exécution : `python3 -m unittest discover -s artifex/logica -v` puis `python3 build.py`. Aucun LLM, aucune collecte externe, aucune modification MINERS/SkyWatch.
