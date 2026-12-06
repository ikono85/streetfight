import json,glob,os,math,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
B=[('hips','sp3'),('sp3','neck'),('neck','head'),('sp3','uaL'),('uaL','laL'),('laL','hL'),('sp3','uaR'),('uaR','laR'),('laR','hR'),('hips','tL'),('tL','cL'),('cL','fL'),('fL','bL'),('hips','tR'),('tR','cR'),('cR','fR'),('fR','bR')]
def frame_basis(r):
    up=np.array([0,0,1.]);L=np.array(r['tL'])-np.array(r['tR']);L[2]=0;L/=np.linalg.norm(L)
    F=np.cross(L,up);
    toe=(np.array(r['bL'])-np.array(r['fL'])+np.array(r['bR'])-np.array(r['fR']));toe[2]=0
    if np.dot(F,toe)<0:F=-F;L=-L  # garde la gauche à gauche
    return L,up,F
info={}
for f in sorted(glob.glob('raw/*.json')):
    d=json.load(open(f));r=d['rest'];L,U,F=frame_basis(r)
    fr=d['frames'];n=len(fr);fps=d['fps'];idx=[int(round(i*(n-1)/7)) for i in range(8)]
    P=lambda q,k:np.array(q[k]);h0=P(fr[0],'hips');s=1/ (P(r,'head')[2]-min(P(r,'fL')[2],P(r,'fR')[2]))*1.7
    fig,ax=plt.subplots(2,8,figsize=(16,4.6));fig.suptitle(f"{d['src']}  ·  {n} images à {fps:g} i/s = {n/fps:.2f} s",fontsize=11)
    for c,i in enumerate(idx):
        q=fr[i]
        for row,(hx,lab) in enumerate([(F,'côté (avant →)'),(L,'face (gauche →)')]):
            a=ax[row][c];a.set_aspect('equal');a.axis('off')
            for (p1,p2) in B:
                A=P(q,p1)-h0;Bp=P(q,p2)-h0;col='tab:red' if ('L' in p2 and p2[-1]=='L') else 'tab:blue' if p2[-1]=='R' else 'k'
                a.plot([np.dot(A,hx)*s,np.dot(Bp,hx)*s],[np.dot(A,U)*s,np.dot(Bp,U)*s],'-',color=col,lw=2)
            a.plot([-1.2,1.6],[-np.dot(h0,U)*s+ (0) ,-np.dot(h0,U)*s],color='#aaa',lw=1)
            a.set_xlim(-1.3,1.7);a.set_ylim(-1.2,1.0)
            if row==0:a.set_title(f"t={i/fps:.2f}s",fontsize=8)
    ax[0][0].text(-1.3,1.0,'côté',fontsize=8);ax[1][0].text(-1.3,1.0,'face',fontsize=8)
    plt.tight_layout();out='sheets/'+os.path.basename(f)[:-5]+'.png';os.makedirs('sheets',exist_ok=True);plt.savefig(out,dpi=60);plt.close()
    hp=[P(q,'hips') for q in fr];dz=[np.dot(h-hp[0],U) for h in hp];dfw=[np.dot(h-hp[0],F) for h in hp];dl=[np.dot(h-hp[0],L) for h in hp]
    info[d['src']]=dict(dur=round(n/fps,2),hipsUp=[round(min(dz),2),round(max(dz),2)],avance=round(dfw[-1],2),cote=round(dl[-1],2),fwmax=round(max(dfw,key=abs),2),bones=d['nb'])
json.dump(info,open('info.json','w'),indent=0,ensure_ascii=False)
for k,v in info.items():print(k,v)
