import numpy as np,pickle
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
z=np.load('pk.npz');pn=np.load('pred_n.npz');INN=pickle.load(open('inner.pkl','rb'));deg=np.degrees;h=2.6
los=z['los'];gx,gy=z['gx'],z['gy'];pos=gx*3+gy;N=len(los);Q=z['Q'];lam=z['lam']
ASG={(0,0):3,(0,1):3,(0,2):3,(1,0):2,(2,0):2,(1,2):4,(2,1):6,(2,2):6}
sel=np.array([ASG.get((a,b))==c for a,b,c in zip(gx,gy,z['anc'])])
d=0.037715;dy_=d*np.array([0,1,2,2,2,1,0,0.]);dz_=d*np.array([0,0,0,-1,-2,-2,-2,-1.])
cen=np.array([0.8815,0.8815]);K=1.959964/1.644854
def geom(idx,az,el):
    a=np.clip(az,-np.radians(70),np.radians(70));e=np.clip(el,-np.radians(70),np.radians(70))
    xh=z['ax'][idx]-h*np.tan(a);yh=z['ay'][idx]-h*np.tan(e)/np.cos(a)
    err=np.hypot(xh-z['tx'][idx],yh-z['ty'][idx])
    return a,e,xh,yh,err
def radius(a,e,sa,se):
    dxa=-h/np.cos(a)**2;dya=-h*np.tan(e)*np.tan(a)/np.cos(a);dye=-h/(np.cos(a)*np.cos(e)**2)
    sa,se=np.radians(sa),np.radians(se);return np.sqrt((dxa**2+dya**2)*sa**2+dye**2*se**2)
def sig(v,vN,jaz,jel):
    f=np.sqrt(vN/v);return deg(np.sqrt(v)*jaz)*f,deg(np.sqrt(v)*jel)*f
def build(idx,az,el,jaz,jel,v,ve,vA,vB):
    a,e,xh,yh,err=geom(idx,az,el)
    sAa,sAe=sig(v,vA,jaz,jel);sBa,sBe=sig(v,vB,jaz,jel);rA=radius(a,e,sAa,sAe);rB=radius(a,e,sBa,sBe)
    yh_=-np.cos(el)*np.sin(az);zh_=np.sin(el);Ah=np.exp(1j*2*np.pi/lam[idx][:,None]*(dy_[None]*yh_[:,None]+dz_[None]*zh_[:,None]))
    Qi=Q[idx];cost=np.mean(np.abs(Qi-Ah[:,None,:])**2,axis=(1,2));C=np.einsum('npk,npl->nkl',Qi,np.conj(Qi));ev=np.linalg.eigvalsh(C)[:,::-1];lr=np.log(ev[:,0]/np.maximum(ev[:,1],1e-9))
    outside=((xh<0)|(xh>1.763)|(yh<0)|(yh>1.763)).astype(float)
    U=np.column_stack([np.log(rA),np.log(rB),np.log(ve),np.abs(deg(a)),np.abs(deg(e)),z['rssi'][idx],lr,np.log(cost),np.hypot(xh-cen[0],yh-cen[1]),outside,np.hypot(xh-z['ax'][idx],yh-z['ay'][idx])])
    return dict(U=U,err=err,sAa=sAa,sAe=sAe,az=az,el=el,xh=xh,yh=yh)
def isofit(s,e):
    q=np.quantile(s,np.linspace(0,1,11));b=np.clip(np.searchsorted(q,s,side='right')-1,0,9)
    sm=np.array([np.median(s[b==k]) for k in range(10)]);p90=np.array([np.quantile(np.abs(e[b==k]),0.9) for k in range(10)])
    ir=IsotonicRegression(increasing=True,out_of_bounds='clip').fit(sm,p90);return lambda x:ir.predict(x)/1.645
def lr_fit(U,y):
    mu=U.mean(0);sd=U.std(0)+1e-9;m=LogisticRegression(C=0.05,max_iter=3000).fit((U-mu)/sd,y);return lambda X:m.predict_proba((X-mu)/sd)[:,1]
P=np.full(N,np.nan);Z=np.full(N,np.nan);TS=np.full(N,np.nan);ERR=np.full(N,np.nan)
TARGET=0.90;grid=np.round(np.arange(0.5,0.9995,0.005),3);tstar={}
for q in sorted(set(pos)):
    I=INN[q];ii=I['idx'];b=build(ii,I['az'],I['el'],I['jaz'],I['jel'],I['v'],I['ve'],I['vA'],I['vB'])
    # sigma-EC kappa on all inner packets (other 7 positions)
    saz,sel_=b['sAa'],b['sAe'];eaz=deg(I['az']-z['az'][ii]);eel=deg(I['el']-z['el'][ii])
    kaz=isofit(saz,eaz);kel=isofit(sel_,eel)
    # trust model on inner single-anchor packets
    m=sel[ii];U=b['U'][m];y=b['err'][m]<=1.2;pp=pos[ii][m]
    fn=lr_fit(U,y)
    # outer fold q (model trained on the 7 positions)
    te=np.where((pos==q)&sel)[0];te_all=np.where(pos==q)[0]
    o=build(te_all,pn['az'][te_all],pn['el'][te_all],pn['jaz'][te_all],pn['jel'][te_all],pn['v'][te_all],pn['ve'][te_all],pn['vA'][te_all],pn['vB'][te_all])
    ms=sel[te_all];P[te_all[ms]]=fn(o['U'][ms]);ERR[te_all]=o['err']
    sc2=np.sqrt(kaz(o['sAa'])**2+kel(o['sAe'])**2)/np.sqrt(o['sAa']**2+o['sAe']**2);Z[te_all]=sc2
    # nested threshold: LOPO among the inner positions on inner single-anchor packets
    oof=np.zeros(len(y))
    for r in set(pp):
        mm=pp==r;oof[mm]=lr_fit(U[~mm],y[~mm])(U[mm])
    t=None
    for g in grid:
        k=oof>=g
        if k.sum()>=100 and y[k].mean()>=TARGET:t=g;break
    tstar[q]=t if t is not None else 1.0
    TS[te_all]=tstar[q]
    print(q,'t*=%s'%tstar[q],'inner prec at 0.9 %.3f'%y[oof>=0.9].mean(),flush=True)
np.savez('flags_nested.npz',P=P,Z=Z,TS=TS,ERR=ERR,sel=sel)
s_=sel;e=ERR[s_];Pn=P[s_];ok=e<=1.2;zz=Z[s_];ts=TS[s_]
print('AUROC nested %.3f'%roc_auc_score(ok,Pn))
print('base',ok.mean().round(3))
def q_(m):return (int(m.sum()),round(100*ok[m].mean()) if m.sum() else None,round(float(np.median(e[m])),2) if m.sum() else None,round(float(np.percentile(e[m],95)),2) if m.sum() else None)
for lo,hi,nm in((0.5,0.9,'0.9/0.5'),):
    tr=Pn>=hi;un=(Pn>=lo)&(Pn<hi);dn=Pn<lo
    print(nm,'trusted',q_(tr),'unc',q_(un),'dont',q_(dn))
tn=Pn>=ts;print('nested t*: trusted',q_(tn),'rest',q_(~tn),'recall %.2f'%(ok[tn].sum()/ok.sum()),'t* values',sorted(set(ts)))
s=np.where(zz>K,'over',np.where(zz<1/K,'under','cal'))
print('zeta range',zz.min().round(2),zz.max().round(2),'sEC',{g:int((s==g).sum()) for g in('under','cal','over')})
T=Pn>=0.9
for g in('under','cal','over'):print('trusted(0.9)&',g,q_(T&(s==g)))
for g in('under','cal','over'):print('trusted(t*)&',g,q_(tn&(s==g)))
