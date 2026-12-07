# Conversion des animations (capture → ragdoll)

1. `extract.py` (Blender / bpy) : lit un FBX ou GLB et sort la position de chaque articulation, image par image (`raw/*.json`).
   `python -c "import bpy,sys;sys.argv=['x','--','fichier.fbx','raw/nom.json'];exec(open('extract.py').read())"`
2. `conv.py` : remet l'animation dans le repère « face à l'adversaire » (x = gauche du perso, y = haut, z = avant),
   garde seulement le coup, détecte la fenêtre d'impact, et produit les directions de segments que le jeu lit (format `KICK`, `MV.*`).
3. `build3.py` : postures et réactions (garde au repos, chute, K.O., relevé, esquive de jambe) -> `CAP`.
   `build4.py` : provocations (Viens !, Rage, Salut poli, Danse hip-hop, Salsa, Frime) -> `PROV` (réutilise `clip` de build3).
   `build.py` : coups simples (bibliothèque `MV` dans index.html). `build2.py` : crochet balancé, Armada, et marionnettes
   (Martelo, Hell Slammer, format des takedowns `hp/pu/pf/...`, partie A et victime V).
4. `sheet.py`, `check.py`, `check2.py` : planches en bonhomme fil de fer pour vérifier côté, direction et timing.

Tests en plus dans `tests/extra/` (Playwright, jeu servi depuis la copie préparée par `tests/quick.py`) :
coups au mannequin (`moves2.py`), coups spéciaux (`special.py`), retournement du Hell Slammer (`hsflip.py`),
2 joueurs avec fausses manettes (`duo.py`), en ligne avec serveur PeerJS local (`online.py`), menus (`nav.py`), postures et réactions (`capture2.py`), écran Combattants (`perso.py`, options d'apparence `perso2.py`), nouveaux persos (`look.py`, images de contrôle avec `portrait.py`), tremblement des gardes (`tremble.py`), provocations (`prov.py`).
