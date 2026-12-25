# Mannequin 3D Moovclip

Le fichier `mannequin.json` centralise la direction artistique et les 12 exercices prioritaires.

## Direction artistique

- Personnage masculin noir, visage et morphologie constants d'un exercice à l'autre.
- Torse nu, short noir, chaussettes blanches et chaussures gris clair.
- Rendu 3D réaliste sur fond `#0D0D0D`.
- Muscles sollicités teintés rouge orangé (`#F04432`) en suivant le relief de la peau, sans effet radiographie.
- Cadrage vertical 1080 × 1920 et caméra fixe pour chaque exercice.
- Huit images PNG indépendantes par exercice (`01.png` à `08.png`).

## État actuel

Cette modification ajoute la spécification et associe chaque exercice à un clip source déjà présent dans `clips/`. Elle ne prétend pas avoir créé le personnage ni remplacé les clips existants : le dépôt ne contient pas encore le modèle 3D commun `assets/mannequin/moovclip-athlete.glb`, ses matériaux, ni les animations dédiées.

## Étape nécessaire pour obtenir le rendu final

Fournir ou créer le modèle GLB riggé (avec matériaux de peau et zones musculaires pilotables), puis ses animations pour les 12 mouvements. Une fois ces ressources disponibles, le pipeline pourra rendre les huit poses de chaque mouvement avec le même personnage. Les clips CC0 actuels restent utilisés par le générateur de reels tant que cette intégration n'est pas faite.

## Contrôle

Le manifeste est en JSON standard. Vérification recommandée : parser `mannequin.json`, vérifier les 12 slugs, les 8 frames par exercice et l'existence de chaque `clips/<source_clip>.mp4`.
