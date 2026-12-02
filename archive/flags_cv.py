import numpy as np,pickle
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
import sys
STRAT=sys.argv[1];VAR=sys.argv[2] if len(sys.argv)>2 else 'S1';z=np.load('pk.npz');F=np.load('folds.npz')[STRAT]
if STRAT=='lopo':pn=np.load('pred_n.npz');INN=pickle.load(open('inner.pkl','rb'))
else:pn=np.load('pred_'+STRAT+'.npz');INN=pickle.load(open('inner_'+STRAT+'.pkl','rb'))
deg=np.degrees;h=2.6
los=z['los'];gx,gy=z['gx'],z['gy'];pos=gx*3+gy;N=len(los);Q=z['Q'];lam=z['lam']
ASG={(0,0):3,(0,1):3,(0,2):3,(1,0):2,(2,0):2,(1,2):4,(2,1):6,(2,2):6}
sel=np.array([ASG.get((a,b))==c for a,b,c in zip(gx,gy,z['anc'])])
if VAR=='S2':sel=sel|((gx==2)&(gy==2)&(z['anc']==4))
if VAR=='S3':sel=np.ones(N,bool)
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

P=np.full(N,np.nan);ERR=np.full(N,np.nan);RA=np.full(N,np.nan);Z=np.full(N,np.nan)
for q in sorted(set(F)):
    I=INN[q];ii=I['idx'];b=build(ii,I['az'],I['el'],I['jaz'],I['jel'],I['v'],I['ve'],I['vA'],I['vB'])
    m=sel[ii];U=b['U'][m];y=b['err'][m]<=1.2;fn=lr_fit(U,y)
    te_all=np.where(F==q)[0]
    o=build(te_all,pn['az'][te_all],pn['el'][te_all],pn['jaz'][te_all],pn['jel'][te_all],pn['v'][te_all],pn['ve'][te_all],pn['vA'][te_all],pn['vB'][te_all])
    ms=sel[te_all];P[te_all[ms]]=fn(o['U'][ms]);ERR[te_all]=o['err'];RA[te_all]=np.exp(o['U'][:,0])
    saz,sel_=b['sAa'],b['sAe'];kaz=isofit(saz,deg(I['az']-z['az'][ii]));kel=isofit(sel_,deg(I['el']-z['el'][ii]))
    Z[te_all]=np.sqrt(kaz(o['sAa'])**2+kel(o['sAe'])**2)/np.sqrt(o['sAa']**2+o['sAe']**2)
    print(q,flush=True)
np.savez('cv_'+STRAT+'_'+VAR+'.npz',P=P,ERR=ERR,RA=RA,Z=Z,sel=sel)
s_=sel;e=ERR[s_];Pn=P[s_];ok=e<=1.2
print(STRAT,'n',len(ok),'base %.3f'%ok.mean(),'AUROC %.3f'%roc_auc_score(ok,Pn),'radius %.3f'%roc_auc_score(ok,-RA[s_]))
for g,m in(('trusted',Pn>=0.9),('unc',(Pn>=0.5)&(Pn<0.9)),('dont',Pn<0.5)):print(' ',g,int(m.sum()),'%.0f%%'%(100*ok[m].mean()),'med %.2f p95 %.2f'%(np.median(e[m]),np.percentile(e[m],95)),'recall %.2f'%(ok[m].sum()/ok.sum()))
