# OPTIMIZATIO I

Préparation d'un index inversé local pour les seuls instantanés documentaires existants (36 et 54 passages). La tokenisation du titre, des mots-clés et du texte est effectuée une fois par page, après vérification de l'index. Le moteur de référence reste disponible. Aucun changement de pondération, de seuil, de contenu ou de modèle neuronal.

Le benchmark compare les identifiants, l'ordre, l'identité des objets et les résultats complets de SYNTHESIS pour deux éditions, deux langues, trois limites de résultats, et des requêtes issues des passages ainsi que des cas hors corpus. Il mesure ensuite 1 000 paires de recherches par édition et langue, après échauffement, avec alternance de l'ordre. Le coût de préparation est mesuré séparément. Les mesures CPU Node ne sont pas celles d'un Chromebook ou d'un navigateur ; consommation énergétique et impact mémoire isolé non mesurés. Pas d'extension de corpus, de connexion aux collecteurs ou d'optimisation neuronale.
