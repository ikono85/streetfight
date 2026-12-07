"""Provocations (taunts) -> prov.json (constante PROV du jeu).
Usage : python3 tools/anim/build4.py <dossier des raw/*.json>   (raw produits par extract.py)
Chaque provocation garde la partie utile de l'animation (2 à 3,5 s) ; elle est jouée sur tout le corps, face à l'adversaire."""
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build3
build3.RAW=sys.argv[1] if len(sys.argv)>1 else 'raw'
# nom dans le jeu, fichier raw, première et dernière image gardées, durée en jeu (s)
P=[('Viens !','beckon',18,82,2.1),('Rage','stomp',8,100,3.0),('Salut poli','bow',12,98,2.8),('Danse hip-hop','hiphop',12,120,3.6),('Salsa','salsa',14,118,3.5),('Frime','taunt2',0,100,3.4)]
out=[]
for name,raw,c0,c1,dur in P:
    t=build3.clip(raw,c0,c1,dur);t['name']=name;out.append(t)
    print(name,'images',t['n'],'vitesse',t['sp'])
json.dump(out,open('prov.json','w'),separators=(',',':'))
print('taille',os.path.getsize('prov.json')//1024,'Ko')
