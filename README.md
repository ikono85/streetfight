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

## Maps

Onglet **Maps** du menu : Rue des Lilas, Parking souterrain (niveau -2, luminaires grillagés, piliers, camionnettes, pas de pluie), Sous le pont (baril en feu, fresque, la pluie tombe autour) et Cage d'escalier (palier de HLM, ascenseur en panne, minuterie qui coupe, scooter ; à la fin du temps la police arrive à pied, décision aux points). La map choisie est gardée dans le navigateur.

## Manette et touches

Manette prise en charge (disposition standard Xbox / PlayStation), y compris dans les menus. Toutes les touches se changent dans **Commandes** (2 touches clavier + 1 bouton manette par action), sauvegardées dans le navigateur.

## Jojo

Personnage secondaire : un SDF qui fume contre le mur, regarde le combat quelques secondes, puis jette sa cigarette et balance les bouteilles de ses caisses de bière sur les deux combattants (projectiles physiques, dégâts, chutes) jusqu'à la fin du combat. Options : Jojo oui/non, bouteilles illimitées ou 2 caisses (24). À l'entraînement, G l'énerve ou le calme.

Assets réutilisés : modèle + animation « cigarette » (UE4), 3 lancers Mixamo (Throw Object, jeter violant, Throw) transférés sur son squelette, caisse de bière et ses bouteilles, cigarette du kit fumeur.

## Shop

Onglet **Shop** du menu : cosmétiques achetés avec les billets gagnés en combat (40 par manche gagnée, 150 par victoire, 40 en cas de défaite ; 100 au départ), équipables sur Kévin ou Dédé. Achats et tenues gardés dans le navigateur. Pour ajouter un objet : le modèle allégé va dans `assets/cos_<id>.txt` (GLB compressé) et une ligne dans le catalogue `COS` (catégorie, emplacement, prix, réglage taille/position).

## Qualité graphique et FPS

Dans **Options → Qualité graphique** :
- **Auto** (par défaut) : commence en Haut (Moyen sur téléphone). Si un combat tourne sous 45 images/s pendant 4 s, la qualité baisse d'un cran ; le jeu s'en souvient. Recliquer sur Auto relance la détection.
- **Bas** : pas d'ombres, image un peu moins nette, moins de pluie.
- **Moyen** : ombres de la lune + d'une seule lampe (la plus proche), cartes d'ombre moitié moins grandes.
- **Haut** : tout.

**Options → Compteur FPS** affiche les images/s et le niveau de qualité en haut à gauche.

Chargement : la voiture de police n'est téléchargée qu'une fois un combat lancé (pas sur la Cage d'escalier, où elle ne sert pas), et l'animation de Jojo a été allégée (1,1 Mo → 450 Ko, mouvement identique à l'œil).

## Tutoriel et écran de fin

- **Tutoriel** (menu principal) : 5 étapes avec le mannequin — bouger, frapper, garder (le mannequin frappe), esquiver, takedown. Une barre montre la progression ; 100 💵 la première fois. Tant qu'il n'est pas fini, le menu le met en avant.
- **Barre d'aide** réduite à l'essentiel ; toutes les touches restent dans Commandes.
- **Écran de fin de match** : score, stats des deux combattants (coups touchés, dégâts, coups bloqués, takedowns, temps au sol), billets gagnés, et les boutons Revanche / Changer de map / Shop / Menu principal. Échap ramène au menu.

## 2 joueurs en local

Menu → **2 joueurs**. Le joueur 1 joue Kévin, le joueur 2 joue Dédé. Chaque joueur choisit Clavier, Manette 1 ou Manette 2 :

- **Clavier + manette** : le joueur au clavier garde ses touches habituelles (celles de Commandes), l'autre joue à la manette.
- **Deux manettes** : appuie sur un bouton d'une manette dans le panneau pour voir si c'est la 1 ou la 2.
- **Deux sur un clavier** : dispositions fixes, une de chaque côté.

| Action | J1 (gauche) | J2 (droite) |
|---|---|---|
| Bouger | Z Q S D (W A S D en QWERTY) | flèches |
| Poings | F G | K L (pavé 1 2) |
| Crochets | R T | I O (pavé 4 5) |
| Pied · high kick | V B | , . (pavé 3 6) |
| Genou · tête | C X | M / (pavé 7 8) |
| Takedown | E | U (pavé 9) |
| Garde | A (Q en QWERTY) | J (pavé 0) |
| Esquive | Maj gauche | Maj droite (pavé .) |
| Saut | Espace | Entrée |

Certains claviers ne prennent que 3 ou 4 touches à la fois ; si une touche ne répond pas, passez sur une manette. Les billets gagnés vont dans le porte-monnaie commun.

## Menus

- **Menu principal** : Jouer · Shop · Réglages.
- **Jouer** (sous-menu) : Combat · 2 joueurs · Entraînement · Tutoriel · Map · ← Retour.
- **Réglages** : un panneau à onglets — Partie · Image & son · Commandes · Crédits (← → sur les onglets, ou LB / RB à la manette).
- **Pause** : Reprendre · Recommencer · Réglages · Menu principal.
- Échap (ou B à la manette) revient en arrière partout.

## En ligne (avec un ami, par code)

Menu → Jouer → **En ligne**.

- **Créer une partie** : le jeu affiche un code de 5 caractères (et un bouton « Copier le lien »). Tu joues Kévin.
- **Rejoindre** : ton ami tape le code (ou ouvre le lien `…/streetfight/?join=CODE`). Il joue Dédé.
- Quand il est connecté, l'hôte clique **Lancer le combat**. La map, les manches et la durée sont celles de l'hôte.

Comment ça marche : connexion directe entre les deux navigateurs (WebRTC). Le service gratuit PeerJS sert seulement à mettre les deux joueurs en relation, puis ses serveurs relais prennent le relais si une box bloque la connexion directe. L'hôte fait tourner le combat ; l'invité envoie ses touches et reçoit ~30 fois par seconde la position des ragdolls, affichée en douceur. Le ping s'affiche en haut à gauche.

En ligne : pas de Jojo ni de voiture de police (à la fin du temps, sirène puis décision aux points), la pause n'arrête pas le jeu, seul l'hôte peut lancer une revanche ou changer de map.

## Coups en capture de mouvement

Les poings et les coups de pied utilisent de vraies animations (KinemIQ), converties en directions de segments que le ragdoll suit avec ses muscles. Pendant l'impact, le poing ou le pied est guidé vers la cible pour que le coup touche.

| Touche | Normal | En garde (garde maintenue) |
|---|---|---|
| Poing gauche | jab | coup au corps gauche |
| Poing droit | direct | coup au corps droit |
| Crochet gauche / droit | crochet | uppercut |
| Coup de pied | roundhouse au corps | side kick (repousse) |
| High kick | high kick | coup de pied retourné |
| Coup de genou | genou | **Armada** (capoeira, coup tournant) |
| Coup de tête | coup de tête | **Martelo** (capoeira, passe tête en bas) |
| Takedown (collé à lui) | takedown | **Hell Slammer** (tu l'agrippes, le retournes et l'écrases, 22 dégâts) |

Enchaînement : **direct puis crochet droit** (dans la seconde) = crochet balancé.

Le Martelo et le Hell Slammer sont joués en « marionnette » (comme le takedown) : tout le corps suit la capture, même tête en bas.

Réglages → Partie → **Coups** : « Capture » (par défaut) ou « Classiques » pour revenir aux anciens coups. L'IA utilise aussi les nouveaux coups.
