import json,sys,numpy as np;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from conv import *
J=lambda n:json.load(open('tools/anim/raw/'+n+'.json'))
lib=json.load(open('lib.json'))
# 1) coups « simples » (contrôle par équilibre)
o,A,_=convert(J('crochet droit'),'hR','uaR');o['sp']=round(o['T']/.62,3);o['lw']=.5;lib['MHAY']=o;print('MHAY',A,o['T'],o['a0'],o['a1'])
o,A,_=convert(J('Armada'),'fL','hips',basis='hips');o['sp']=round(o['T']/.85,3);lib['MARM']=o;print('MARM',A,o['T'],o['a0'],o['a1'])
json.dump(lib,open('lib.json','w'),separators=(',',':'))
# 2) pistes « marionnette » (format des takedowns : hp = position du bassin [côté, hauteur, avant])
def track(fr,L,F,org,k,lat0=False):
    t={x:[] for x in ['hp','pu','pf','tu','tf','hd','tl','tr','sl','sr','al','ar','fl','fr']}
    for q in fr:
        d=P(q,'hips')-org;x=float(np.dot(d,L))*k;z=float(np.dot(d,F))*k
        t['hp'].append([0.0 if lat0 else round(x,3),round(float(P(q,'hips')[2])*k,3),round(z,3)])
        t['tl'].append(seg(q,'tL','cL',L,F));t['tr'].append(seg(q,'tR','cR',L,F));t['sl'].append(seg(q,'cL','fL',L,F));t['sr'].append(seg(q,'cR','fR',L,F))
        t['al'].append(seg(q,'uaL','laL',L,F));t['ar'].append(seg(q,'uaR','laR',L,F));t['fl'].append(seg(q,'laL','hL',L,F));t['fr'].append(seg(q,'laR','hR',L,F))
        tu=nrm(P(q,'neck')-P(q,'sp1'));t['tu'].append(loc(tu,L,F));t['tf'].append(loc(nrm(np.cross(P(q,'uaL')-P(q,'uaR'),tu)),L,F))
        pu=nrm(P(q,'sp1')-(P(q,'tL')+P(q,'tR'))/2);t['pu'].append(loc(pu,L,F));t['pf'].append(loc(nrm(np.cross(P(q,'tL')-P(q,'tR'),pu)),L,F))
        t['hd'].append(loc(nrm(np.array(q['head_y'])),L,F))
    return t
def kof(d):r=d['rest'];return 1/(P(r,'hips')[2]-min(P(r,'fL')[2],P(r,'fR')[2]))
# Martelo : de 0,53 s à la fin, vers le pied droit au sommet du coup
d=J('Martelo Do Chau Sem Mao');fr=d['frames'];c0=16;fr=fr[c0:]
fh=[P(q,'fR')[2] for q in fr];pk=int(np.argmax(fh))
h=P(fr[pk],'fR')-P(fr[0],'hips');h[2]=0;F=nrm(h);L=np.cross(U,F)
tm=track(fr,L,F,P(fr[0],'hips'),kof(d),lat0=True)
hit=[i for i,v in enumerate(fh) if v>.45];tm.update(n=len(fr),h0=hit[0],h1=hit[-1],sp=1.4)
print('MARTELO n',len(fr),'pic',pk,'fenêtre',hit[0],hit[-1],'hauteur max',round(max(fh),2))
# Hell Slammer : A (toi) et B (l'adversaire), depuis l'agrippement jusqu'à B au sol
a=J('Hell Slammer A');b=J('Hell Slammer B');fa,fb=a['frames'],b['frames'];c0,c1=32,200
ha0,hb0=P(fa[c0],'hips'),P(fb[c0],'hips');h=hb0-ha0;h[2]=0;D=float(np.linalg.norm(h));F=nrm(h);L=np.cross(U,F);k=kof(a)
TA=track(fa[c0:c1],L,F,ha0,k);TV=track(fb[c0:c1],-L,-F,hb0,kof(b))
bz=np.array([P(q,'hips')[2] for q in fb[c0:c1]]);dz=np.diff(bz);slam=int(np.argmin(dz))+1
while slam<len(bz)-1 and bz[slam]>.3:slam+=1
HS={'A':TA,'V':TV,'n':c1-c0,'D':round(D*k,3),'slam':slam,'fixD':1,'sp':1.47,'dmg':22,'name':'HELL SLAMMER !'}
print('HS n',c1-c0,'D',HS['D'],'impact image',slam,'(t=',round((c0+slam)/30,2),'s) B bassin',round(bz[slam],2))
json.dump({'MARTELO':tm,'HS':HS},open('pup.json','w'),separators=(',',':'))
import os;print('taille lib',os.path.getsize('lib.json')//1024,'Ko · pup',os.path.getsize('pup.json')//1024,'Ko')
