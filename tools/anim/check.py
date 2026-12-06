import json,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
L=json.load(open('lib.json'))
def pose(o,i):
    g=lambda k:np.array(o[k][i]);pel=np.array([0,.97+o['ph'][i],o['pd'][i]])
    J={'pel':pel};tu=g('tu');J['neck']=pel+tu*.5;J['head']=J['neck']+g('hd')*.2
    tf=g('tf');left=np.cross(tu,tf) # gauche = haut x avant
    left/=np.linalg.norm(left)
    for s,S in[(1,'l'),(-1,'r')]:
        sh=J['neck']-tu*.05+left*s*.2;J['sh'+S]=sh;J['el'+S]=sh+g('a'+S)*.28;J['ha'+S]=J['el'+S]+g('f'+S)*.28
        pu=g('pu');pf=g('pf');pl=np.cross(pu,pf);pl/=np.linalg.norm(pl);hip=pel+pl*s*.1;J['hi'+S]=hip;J['kn'+S]=hip+g('t'+S)*.42;J['an'+S]=J['kn'+S]+g('s'+S)*.44
    return J
B=[('pel','neck','k'),('neck','head','k'),('shl','ell','r'),('ell','hal','r'),('shr','elr','b'),('elr','har','b'),('hil','knl','r'),('knl','anl','r'),('hir','knr','b'),('knr','anr','b'),('shl','shr','k'),('hil','hir','k')]
ks=list(L);fig,ax=plt.subplots(len(ks),12,figsize=(18,1.6*len(ks)))
for r,k in enumerate(ks):
    o=L[k];n=o['n'];idx=[int(round(i*(n-1)/5)) for i in range(6)]
    for c,i in enumerate(idx):
        J=pose(o,i)
        for v,(axis,name) in enumerate([(2,'côté'),(0,'face')]):
            a=ax[r][c*2+v];a.axis('off');a.set_aspect('equal');a.set_xlim(-1,1.2);a.set_ylim(-.1,1.9)
            for p,q,col in B:a.plot([J[p][axis],J[q][axis]],[J[p][1],J[q][1]],color={'k':'k','r':'tab:red','b':'tab:blue'}[col],lw=2)
            a.axvline(0,color='#ddd',lw=.5)
            if c==0 and v==0:a.text(-1,1.75,k,fontsize=9,weight='bold')
            if r==0:a.set_title(('côté ' if v==0 else 'face ')+f'{i/(n-1):.0%}',fontsize=7)
    # marque la fenêtre d'impact
plt.tight_layout();plt.savefig('check.png',dpi=55)
