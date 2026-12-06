import json,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from conv import *
J=lambda n:json.load(open('tools/anim/raw/'+n+'.json'))
# nom dans le jeu : (fichier, effecteur, base, miroir, durée voulue en jeu)
LIB={
 'MJAB':('Punch_-_jab_right','hR','uaR',True,.42),      # jab main gauche (capture main droite, en miroir)
 'MCROSS':('Punch_-_cross_right','hR','uaR',False,.5),
 'MHOOKL':('Punch_-_hook_left','hL','uaL',False,.55),
 'MHOOKR':('Punch_-_hook_right','hR','uaR',False,.55),
 'MUPL':('Punch_-_uppercut_left','hL','uaL',False,.55),
 'MUPR':('Punch_-_uppercut_right','hR','uaR',False,.55),
 'MBODYL':('Punch_-_body_cross_left','hL','uaL',False,.5),
 'MBODYR':('Punch_-_body_cross_right','hR','uaR',False,.5),
 'MRHK':('Kick_-_body_roundhouse_right','fR','hips',False,.72),
 'MSIDE':('Kick_-_side_kick_left','fL','hips',False,.78),
 'MSPIN':('Kick_-_spinning_crescent_left','fL','hips',False,.95)}
out={};rep=[]
for k,(f,e,b,m,dur) in LIB.items():
    o,A,ang=convert(J(f),e,b,mirror=m);o['sp']=round(o['T']/dur,3);out[k]=o
    rep.append(f"{k:7s} {f:32s} {o['T']:.2f}s capture -> {dur:.2f}s jeu (x{o['sp']:.2f}) · touche entre {o['a0']:.2f} et {o['a1']:.2f} · {o['n']} images")
json.dump(out,open('lib.json','w'),separators=(',',':'))
print('\n'.join(rep));import os;print('taille',os.path.getsize('lib.json')//1024,'Ko')
