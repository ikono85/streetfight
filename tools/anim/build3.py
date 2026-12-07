"""Postures et réactions (garde au repos, chute, K.O., relevé, esquive de jambe) -> cap.json (constante CAP du jeu).
Usage : python3 tools/anim/build3.py <dossier des raw/*.json>   (raw produits par extract.py)"""
import json,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from conv import *
RAW=sys.argv[1] if len(sys.argv)>1 else 'raw'
J=lambda n:json.load(open(os.path.join(RAW,n+'.json')))
def kof(d):r=d['rest'];return 1/(P(r,'hips')[2]-min(P(r,'fL')[2],P(r,'fR')[2]))
def facing(q):
    tu=nrm(P(q,'neck')-P(q,'sp1'));tf=np.cross(P(q,'uaL')-P(q,'uaR'),tu);tf[2]=0;F=nrm(tf);return np.cross(U,F),F
def r3(v):return [round(float(x),3) for x in v]
def track(fr,L,F,org,k):
    t={x:[] for x in ['hp','pu','pf','tu','tf','hd','tl','tr','sl','sr','al','ar','fl','fr']}
    for q in fr:
        d=P(q,'hips')-org
        t['hp'].append([round(float(np.dot(d,L))*k,3),round(float(P(q,'hips')[2])*k,3),round(float(np.dot(d,F))*k,3)])
        t['tl'].append(seg(q,'tL','cL',L,F));t['tr'].append(seg(q,'tR','cR',L,F));t['sl'].append(seg(q,'cL','fL',L,F));t['sr'].append(seg(q,'cR','fR',L,F))
        t['al'].append(seg(q,'uaL','laL',L,F));t['ar'].append(seg(q,'uaR','laR',L,F));t['fl'].append(seg(q,'laL','hL',L,F));t['fr'].append(seg(q,'laR','hR',L,F))
        tu=nrm(P(q,'neck')-P(q,'sp1'));t['tu'].append(loc(tu,L,F));t['tf'].append(loc(nrm(np.cross(P(q,'uaL')-P(q,'uaR'),tu)),L,F))
        pu=nrm(P(q,'sp1')-(P(q,'tL')+P(q,'tR'))/2);t['pu'].append(loc(pu,L,F));t['pf'].append(loc(nrm(np.cross(P(q,'tL')-P(q,'tR'),pu)),L,F))
        t['hd'].append(loc(nrm(np.array(q['head_y'])),L,F))
    return t
def clip(name,c0,c1,dur,basis_at='start',extra=None):
    d=J(name);fr=d['frames'][c0:c1+1];k=kof(d)
    L,F=facing(fr[0] if basis_at=='start' else fr[-1])
    t=track(fr,L,F,P(fr[0],'hips'),k);n=len(fr);T=n/d['fps']
    t.update(n=n,sp=round(T/dur*d['fps']/30,3))
    h=P(fr[0],'head')-P(fr[0],'hips');t['hd0']=[round(float(np.dot(h,L)),3),round(float(np.dot(h,F)),3)]
    if extra:t.update(extra)
    return t
if __name__=='__main__':
  out={}
  # garde au repos : bras + buste en boucle (format des coups : directions de segments)
  o,_,_=convert(J('idle'),'hL','uaL',crop=(0,99));out['IDLE']={k:o[k] for k in ['al','ar','fl','fr','tu']};out['IDLE']['n']=o['n'];out['IDLE']['T']=o['T']
  out['GETUP']=clip('getup',0,54,1.2,'end')                 # sur le dos -> debout, face à la fin
  out['FALL']=clip('fall',8,46,1.0)                          # chute en arrière (sans K.O.)
  out['KOH1']=clip('koh1',30,84,1.35)                        # K.O. à la tête, part en arrière
  out['KOH2']=clip('koh2',34,112,1.9)                        # K.O. à la tête, tourne et s'écroule en avant
  out['KOB']=clip('kob',0,46,1.15)                           # K.O. au ventre, plié en deux puis sur le dos
  out['DLEG']=clip('dleg',14,46,.62,extra={'w0':4,'w1':26})  # esquive de la jambe avant (fenêtre où la jambe est retirée)
  json.dump(out,open('cap.json','w'),separators=(',',':'))
  for k,v in out.items():print(k,'images',v['n'],'vitesse',v.get('sp'),'hd0',v.get('hd0'))
  print('taille',os.path.getsize('cap.json')//1024,'Ko')

