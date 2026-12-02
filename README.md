# Bagarre de Rue

Jeu de bagarre de rue en 3D dans le navigateur, avec des ragdolls actifs (physique réaliste) : coups de poing, crochets, high kick, genou, coup de tête, takedown double leg et coups au sol, garde, esquive du buste, saut chargé, sang, K.O. variés, pluie, boombox et police en fin de chrono.

- Moteur 3D : [three.js](https://threejs.org) 0.160 · Physique : [cannon-es](https://github.com/pmndrs/cannon-es) 0.20 (chargés depuis jsDelivr)
- Tout le jeu est dans `index.html`, les textures et modèles dans `assets/`.

## Jouer

Ouvre `index.html` via un petit serveur web (les navigateurs bloquent les fichiers locaux) :

```bash
python3 -m http.server 8000
# puis http://localhost:8000
```

## Commandes

| Touche | Action |
|---|---|
| ZQSD / flèches | se déplacer |
| J / K | poing gauche / droit |
| U / O | crochet gauche / droit |
| L · I | coup de pied · high kick |
| Y · T | coup de genou · coup de tête |
| G | takedown (élan visible, peut rater), puis J / K pour frapper au sol (5 coups max), G pour se relever. Pendant l'élan de l'adversaire : sprawl. Au sol en dessous : marteler G pour se dégager |
| B | en entraînement : le mannequin te fait un takedown (pour t'entraîner au sprawl et au dégagement) |
| H | garde |
| Shift + direction | esquive du buste |
| Espace (maintenir) | saut, plus haut si on maintient |
| E / F / X / C | boombox : lecture-pause / suivante / précédente / charger ses musiques |
| V | entraînement : faire passer la voiture de police |
| R · P · N · Échap | recommencer · pluie · musique · pause |

## Tests rapides

`?test` dans l'adresse active un rendu minuscule sans ombres pour les tests automatiques.

```bash
pip install playwright && npm i three@0.160.0 cannon-es@0.20.0 --prefix /tmp/sf_test
python3 tests/quick.py all      # ou fight / takedown / tdrisk / police
```
