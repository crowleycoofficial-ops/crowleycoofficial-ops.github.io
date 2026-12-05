# OCULUS v1.2 — MATERIALIA / maquette de contrôle

Correction de la géométrie des anneaux : échelle 1 au repos, rayon des anneaux calculé sur une coque extérieure, secteur mécanique distinct, joint matérialisé. Carte de normales tangentielle dérivée d'un champ de hauteur non périodique ; texture d'albédo séparée. Contraste directionnel chaud/froid. Les poids de déformation des paupières et de la pupille, le pivot de regard, la voix et le dialogue restent en place.

Ce correctif ne constitue pas un sculpt high-poly suivi d'une retopologie et d'un bake. Les reliefs restent procéduraux. Le véritable jalon artistique nécessite un asset sculpté, une topologie de déformation vérifiée, une projection des normales/AO depuis la haute définition, des textures PBR et une inspection des rendus avant publication. Aucun résultat visuel photoréaliste n'est revendiqué.

Contrôle : vérifier l'export GLB, la présence du secteur mécanique et de normalTexture, les morph targets et le smoke test WebGL. Inspecter le rendu réel de l'artefact ANIMA, distinct du fallback SVG. Ne pas fusionner sur la seule base d'une impression esthétique supposée.
