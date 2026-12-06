import json,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
pp=json.load(open('pup.json'))
def pose(K,i,vic=False,D=0):
    g=lambda k:np.array(K[k][i],float)
    def W(v):x=-v[0] if vic else v[0];z=-v[2] if vic else v[2];return np.array([x,v[1],z])
    def Pw(v):x=-v[0] if vic else v[0];z=D-v[2] if vic else v[2];return np.array([x,v[1],z])
    hp=Pw(g('hp'));pu=W(g('pu'));pf=W(g('pf'));pl=np.cross(pu,pf);pl/=np.linalg.norm(pl);tu=W(g('tu'));tf=W(g('tf'));tl=np.cross(tu,tf);tl/=np.linalg.norm(tl)
    tc=hp+pu*.1+tu*.23;J={'pel':hp,'neck':tc+tu*.24,'head':tc+tu*.24+W(g('hd'))*.2}
    for s,c in[(1,'l'),(-1,'r')]:
        hip=hp+pl*s*.1-pu*.08;kn=hip+W(g('t'+c))*.4;an=kn+W(g('s'+c))*.44;sh=tc+tl*s*.28+tu*.19;el=sh+W(g('a'+c))*.28;ha=el+W(g('f'+c))*.28
        J.update({'hi'+c:hip,'kn'+c:kn,'an'+c:an,'sh'+c:sh,'el'+c:el,'ha'+c:ha})
    return J
B=[('pel','neck'),('neck','head'),('shl','ell'),('ell','hal'),('shr','elr'),('elr','har'),('hil','knl'),('knl','anl'),('hir','knr'),('knr','anr'),('shl','shr'),('hil','hir')]
fig,ax=plt.subplots(2,8,figsize=(18,5.2))
H=pp['HS'];n=H['n'];idx=[int(round(i*(n-1)/7)) for i in range(8)]
for c,i in enumerate(idx):
    a=ax[0][c];a.axis('off');a.set_aspect('equal');a.set_xlim(-1,2.2);a.set_ylim(-.1,2)
    for K,vic,col in[(H['A'],False,'tab:red'),(H['V'],True,'tab:green')]:
        J=pose(K,i,vic,H['D'])
        for p,q in B:a.plot([J[p][2],J[q][2]],[J[p][1],J[q][1]],color=col,lw=2)
    a.set_title(f"HS img {i}"+(' IMPACT' if abs(i-H['slam'])<12 else ''),fontsize=8);a.axhline(0,color='#bbb',lw=.6)
M=pp['MARTELO'];n=M['n'];idx=[int(round(i*(n-1)/7)) for i in range(8)]
for c,i in enumerate(idx):
    a=ax[1][c];a.axis('off');a.set_aspect('equal');a.set_xlim(-1,1.6);a.set_ylim(-.1,2.1)
    J=pose(M,i)
    for p,q in B:a.plot([J[p][2],J[q][2]],[J[p][1],J[q][1]],color='tab:blue' if 'r' in p[-1:] else 'k',lw=2)
    a.set_title(f"Martelo img {i}"+(' coup' if M['h0']<=i<=M['h1'] else ''),fontsize=8);a.axhline(0,color='#bbb',lw=.6)
plt.tight_layout();plt.savefig('check2.png',dpi=55)
