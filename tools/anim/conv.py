import json,numpy as np,sys
U=np.array([0,0,1.])
def P(q,k):return np.array(q[k],float)
def nrm(v):n=np.linalg.norm(v);return v/n if n>1e-9 else v
def basis_from_guard(q):
    # direction des mains en garde (vers l'adversaire), à l'horizontale
    h=(P(q,'hL')+P(q,'hR'))/2-P(q,'neck');h[2]=0;F=nrm(h);L=np.cross(U,F);return L,F
def basis_hips_to(q,eff):
    h=P(q,eff)-P(q,'hips');h[2]=0;F=nrm(h);L=np.cross(U,F);return L,F
def loc(v,L,F):return [round(float(np.dot(v,L)),3),round(float(np.dot(v,U)),3),round(float(np.dot(v,F)),3)]
def seg(q,a,b,L,F):return loc(nrm(P(q,b)-P(q,a)),L,F)
def resample(frames,fps,t0,t1,rate=30):
    n=max(2,int(round((t1-t0)*rate))+1);out=[]
    for i in range(n):
        t=t0+(t1-t0)*i/(n-1);x=t*fps;i0=int(np.floor(x));i1=min(len(frames)-1,i0+1);u=x-i0;i0=min(i0,len(frames)-1)
        a,b=frames[i0],frames[i1];out.append({k:list(np.array(a[k])*(1-u)+np.array(b[k])*u) for k in a})
    return out
def analyse(d,eff,base):
    fr=d['frames'];fps=d['fps'];n=len(fr)
    pos=np.array([P(q,eff)-P(q,'hips') for q in fr])
    disp=np.linalg.norm(pos-pos[0],axis=1);sp=np.r_[0,np.linalg.norm(np.diff(pos,axis=0),axis=1)*fps]
    pk=int(np.argmax(disp));mx=sp.max();dpk=disp[pk]
    on=pk
    while on>0 and disp[on]>.06*dpk:on-=1
    fast=on
    while fast<pk and sp[fast]<.45*mx:fast+=1
    end=pk;lim=.12 if eff[0]=='f' else .33
    while end<n-1 and disp[end]>lim*dpk:end+=1
    if eff[0]=='h':end=min(end,pk+2*(pk-on)+2)
    on=max(on,fast-5);on=max(0,on-1);end=min(n-1,end+2)
    return dict(on=on,fast=fast,pk=pk,end=end,ext=float(dpk),vmax=float(mx))
def convert(d,eff,base,mirror=False,crop=None,basis='guard'):
    fr=d['frames'];fps=d['fps'];r=d['rest']
    A=analyse(d,eff,base)
    on,end=(crop if crop else (A['on'],A['end']))
    L,F=basis_from_guard(fr[0]) if basis=='guard' else basis_hips_to(fr[A['pk']],eff)
    Lp,Fp=basis_hips_to(fr[A['pk']],eff);ang=float(np.degrees(np.arctan2(np.dot(Fp,L),np.dot(Fp,F))))
    t0,t1=on/fps,end/fps;rs=resample(fr,fps,t0,t1)
    footz=min(P(r,'fL')[2],P(r,'fR')[2]);k=.97/(P(r,'hips')[2]-footz)
    h0=P(rs[0],'hips')
    o={x:[] for x in ['tl','tr','sl','sr','al','ar','fl','fr','tu','tf','pu','pf','hd','ph','pd']}
    for q in rs:
        o['tl'].append(seg(q,'tL','cL',L,F));o['tr'].append(seg(q,'tR','cR',L,F))
        o['sl'].append(seg(q,'cL','fL',L,F));o['sr'].append(seg(q,'cR','fR',L,F))
        o['al'].append(seg(q,'uaL','laL',L,F));o['ar'].append(seg(q,'uaR','laR',L,F))
        o['fl'].append(seg(q,'laL','hL',L,F));o['fr'].append(seg(q,'laR','hR',L,F))
        tu=nrm(P(q,'neck')-P(q,'sp1'));o['tu'].append(loc(tu,L,F))
        o['tf'].append(loc(nrm(np.cross(P(q,'uaL')-P(q,'uaR'),tu)),L,F))
        pu=nrm(P(q,'sp1')-(P(q,'tL')+P(q,'tR'))/2);o['pu'].append(loc(pu,L,F))
        o['pf'].append(loc(nrm(np.cross(P(q,'tL')-P(q,'tR'),pu)),L,F))
        o['hd'].append(loc(nrm(np.array(q['head_y'])),L,F))
        dh=P(q,'hips')-h0;o['ph'].append(round(float(dh[2]*k),3));o['pd'].append(round(float(np.dot(dh,F)*k),3))
    if mirror:
        for a,b in [('tl','tr'),('sl','sr'),('al','ar'),('fl','fr')]:o[a],o[b]=o[b],o[a]
        for key in ['tl','tr','sl','sr','al','ar','fl','fr','tu','tf','pu','pf','hd']:o[key]=[[-v[0],v[1],v[2]] for v in o[key]]
    nn=len(rs);T=round(t1-t0,4)
    o.update(n=nn,T=T,a0=round((A['fast']-on)/max(1,end-on),3),a1=round(min(1,(A['pk']-on+1)/max(1,end-on)),3))
    return o,A,ang
