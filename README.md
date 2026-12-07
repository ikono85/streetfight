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
| Y | provocation (choisie dans Combattants) ; en duo Z (gauche) / P (droite), croix bas à la manette |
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

- **Menu principal** : Jouer · Combattants · Shop · Réglages.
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

Le Hell Slammer peut être évité : tant que la victime n'est pas retournée (environ 2 s), elle martèle **Takedown** (ou Saut, ou un coup) pour se dégager. La jauge s'affiche à l'écran ; si elle se remplit, l'attaquant est repoussé et sonné. L'IA se dégage parfois, plus souvent dans les manches difficiles.

## Styles de garde

Menu principal → **Combattants** : un studio à part (la map et l'autre perso sont cachés), le combattant choisi pose seul sur une estrade éclairée. Choisis Kévin ou Dédé, sa **couleur de peau** (10 teintes ou celle d'origine, visage, cou et mains ; gardée aussi en ligne), puis sa garde (description, barres Tête / Ventre / Vitesse) ; il te la montre sur l'estrade. Cet écran accueillera d'autres réglages plus tard. Les mêmes choix existent aussi dans Réglages → Partie → **Garde de Kévin** et **Garde de Dédé** (Dédé peut aussi être « Au hasard », changé à chaque manche). En ligne, l'invité joue Dédé avec sa propre « Garde de Kévin ».

| Style | Pose | Effet quand un coup est bloqué | Déplacement en garde |
|---|---|---|---|
| Haute | poings au visage, coudes rentrés | 25 % des dégâts (tête et bras) | normal |
| Peek-a-boo | poings serrés devant le visage, buste penché | 12 % à la tête | un peu plus rapide |
| Philly shell | bras avant bas sur le ventre, main arrière au menton | 40 % tête, 35 % ventre (bloque aussi le ventre) ; le coup suivant est un contre (+30 %) | un peu plus rapide |
| Longue | bras avant tendu | 30 % ; l'attaquant est repoussé | normal |
| Croisée | avant-bras croisés devant soi | 15 % tête et bras, 30 % ventre | lent |
| Mains basses | mains à la ceinture | 60 % tête, bloque peu | très rapide |

## Postures et réactions en capture

Tes animations de `nouvelle anim`, converties par `tools/anim/build3.py` (constante `CAP`, version allégée aussi rangée dans `streetfight fame\02_Animations\Reactions\optimise_jeu`) :

- **Fighting Idle** : garde au repos (immobile, hors garde), en boucle.
- **Falling Down** : quand un combattant est trop sonné, il part en arrière, puis se relève.
- **Getting Up** : relevé depuis le dos, après une chute, un takedown ou un Hell Slammer (environ 1,2 s). Temps au sol raccourcis (chute ≈ 1 s, après takedown 0,5 à 0,65 s).
- **ko a la tete 1 et 2**, **ko ventre** : K.O. joués en capture (tête ou ventre selon le coup final), puis le corps se relâche en ragdoll. À l'entraînement : touches 8 (tête) et 9 (ventre).
- **defense jambe** : en garde, quand un coup de pied bas ou au corps arrive, la jambe avant recule ; le coup ne fait presque rien.

Jojo est mieux équilibré : salves de 2 à 4 bouteilles puis 3 à 5 s de pause, dégâts réduits (une bouteille au ventre fait vaciller, à la tête elle peut faire tomber), et il vise plutôt celui qui mène.

Tests : `python3 tests/extra/capture2.py` (chute + relevé, K.O., esquive de jambe, Hell Slammer évité, styles de garde, Jojo).

## Provocations

Six provocations en capture de mouvement, converties par `tools/anim/build4.py` (constante `PROV`, version allégée rangée dans `streetfight fame\02_Animations\Provocations\optimise_jeu`) : **Viens !**, **Rage**, **Salut poli**, **Danse hip-hop**, **Salsa**, **Frime**.

- Touche **Y** en combat (Z / P en duo, croix bas à la manette). Impossible au sol, en déséquilibre ou pendant un coup.
- **Risque** : pendant la provocation tu prends **+25 %** de dégâts, et un coup l'interrompt.
- **Récompense** : si elle va jusqu'au bout, tes coups font **+20 %** pendant 4 s.
- Choix dans **Combattants → Provocation** (D'origine : Viens ! pour Kévin, Rage pour Dédé ; ou Au hasard). Un clic la joue sur l'estrade. Gardée en ligne.
- L'IA te nargue parfois quand tu es au sol.

## Écran Combattants : apparence

En plus de la garde, chaque combattant (Kévin et Dédé séparément) peut changer :
- **Peau** : 10 teintes.
- **Cheveux** : coupe courte, rasée ou chauve, et 12 couleurs (noir, bruns, châtain, blonds, roux, gris, blanc, bleu, rose, vert).
- **Barbe** : sans ou barbe courte.
- **Yeux** : 6 couleurs.
- **Haut**, **Bas**, **Chaussures** : 15 couleurs chacun.

Chaque réglage a un bouton « D'origine », et « Tout remettre d'origine » remet tout le perso comme avant. Les boutons **Corps / Visage** changent la vue ; la caméra zoome toute seule sur le visage quand on règle la peau, les cheveux, la barbe ou les yeux. Les choix sont gardés, servent en combat et sont envoyés à l'autre joueur en ligne. Test : `tests/extra/perso2.py`.

## Apparence des persos

Kévin et Dédé restent faits de formes simples (la physique et les coups ne changent pas), mais beaucoup plus travaillées (`makeLook` dans `index.html`) :

- **Visage** : crâne sculpté (pommettes, arcades, orbites, menton, mâchoire), ombres douces peintes dans le creux des yeux et sous le menton, joues un peu rosées ; nez avec arête, bout et narines ; lèvres galbées qui suivent la couleur de peau ; vraies oreilles (bord roulé, lobe).
- **Yeux vivants** : iris et pupille, paupières avec cils, petit reflet de lumière ; ils **clignent**, **suivent l'adversaire** (ou la caméra dans l'écran Combattants) et se **ferment au K.O.**
- **Cheveux** : Kévin a une coupe courte en couches de « fourrure » (comme dans les jeux récents), affichées seulement de près ; Dédé a le crâne rasé et une barbe courte (poils ras).
- **Mains** : vrais poings fermés (doigts repliés, articulations, pouce).
- **Corps et vêtements** : buste galbé, épaules tombantes, sweat avec capuche posée sur les épaules et cordons, bas côtelé ; veste de survêtement avec col montant et fermeture éclair, bandes qui suivent les manches ; jean avec poches arrière et plis à la cheville ; baskets galbées (bout arrondi, col rembourré, languette, lacets).
- Les bleus et le sang se posent sur la vraie surface du visage ; la casquette du shop cache le volume des cheveux.
- Moins d'appels de dessin qu'avant (les morceaux sont fusionnés par matière), formes lourdes calculées une seule fois et partagées.

Sauvegarde de l'ancienne version : branche `sauvegarde-avant-persos`. Tests : `tests/extra/look.py` (yeux, K.O., bleus, peau, casquette) et `tests/extra/portrait.py` (images de contrôle).
