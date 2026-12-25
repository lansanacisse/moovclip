# moovclip

Fabrique des reels de musculation verticaux (1080 x 1920) à partir de 139 animations 3D libres de droits. Le programme contient 1000 reels, soit 139 fiches d'un seul exercice et 861 séances de 3 à 5 exercices. Chaque vidéo est livrée avec sa légende Instagram dans un fichier texte.

## Fabriquer les vidéos sur GitHub

1. Ouvrir l'onglet **Actions**, puis **Fabriquer des reels**.
2. Cliquer sur **Run workflow** et indiquer les numéros voulus, par exemple `1-50`.
3. Une fois le travail terminé, télécharger le fichier `reels` en bas de la page. Il est supprimé au bout de 7 jours.

## Fabriquer les vidéos sur son ordinateur

Il faut Python 3 et ffmpeg.

```
pip install -r requirements.txt
python reel.py 1-10
python reel.py 1-10 --apercu
```

Les vidéos arrivent dans le dossier `sortie`. L'option `--apercu` crée une image de contrôle par reel, sans vidéo. Un reel déjà présent dans `sortie` n'est pas refait.

## Modifier

| Pour changer | Fichier |
|---|---|
| Un titre, un exercice ou une série dans un reel précis | `programme.json` |
| Le nom français d'un exercice | `exercices.json` |
| Les règles, les titres types, les séries et les repos | `programme.py` |
| Les couleurs, la taille des textes et le nom de compte | `reel.py` |

`python programme.py` recrée `programme.json` et efface les corrections faites à la main dans ce fichier. Le travail lancé depuis GitHub utilise `programme.json` tel quel.

## À savoir

Les séances sont composées automatiquement et les animations n'ont été validées par aucun coach. Relire chaque reel avant de le publier. Les vidéos n'ont pas de son, la musique s'ajoute dans Instagram.

## Origine

Les clips viennent de [free-exercise-3d](https://github.com/webmatehq/free-exercise-3d), publié dans le domaine public (CC0, voir `clips/LICENSE`). La police Poppins est sous licence OFL (voir `polices/OFL.txt`).
