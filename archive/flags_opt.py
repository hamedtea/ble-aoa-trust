import numpy as np,pickle
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
import sys
STRAT=sys.argv[1];VAR='S2';z=np.load('pk.npz');F=np.load('folds.npz')[STRAT]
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



los=z['los'].astype(bool);SUB=sys.argv[2];use=sel&los if SUB=='los' else (sel&~los if SUB=='nlos' else sel);TARGET=0.90;QLAB=0.79;MINN=30
METH={'A':[1],'B':[0]}
res={}
for mname,drop in METH.items():
    keep=[i for i in range(11) if i not in drop]
    P=np.full(N,np.nan);T=np.full(N,np.nan);XH=np.full(N,np.nan);YH=np.full(N,np.nan);ERR=np.full(N,np.nan);QL=np.full(N,np.nan);th_list=[];fb=0
    for q in sorted(set(F)):
        I=INN[q];ii=I['idx'];b=build(ii,I['az'],I['el'],I['jaz'],I['jel'],I['v'],I['ve'],I['vA'],I['vB'])
        m=use[ii];U=b['U'][m][:,keep];e=b['err'][m];g=F[ii][m]
        ql=np.quantile(e,QLAB);y=e<=ql
        oof=np.zeros(len(y))
        for gg in np.unique(g):
            t_=g==gg;oof[t_]=lr_fit(U[~t_],y[~t_])(U[t_])
        grid=np.linspace(0.05,0.995,190);ok=[t for t in grid if (oof>=t).sum()>=MINN and y[oof>=t].mean()>=TARGET]
        if ok:thr=min(ok)
        else:thr=max(t for t in grid if (oof>=t).sum()>=MINN);fb+=1
        th_list.append(thr)
        fn=lr_fit(U,y);te=np.where(F==q)[0];o=build(te,pn['az'][te],pn['el'][te],pn['jaz'][te],pn['jel'][te],pn['v'][te],pn['ve'][te],pn['vA'][te],pn['vB'][te])
        ms=use[te]
        if ms.sum():P[te[ms]]=fn(o['U'][ms][:,keep])
        else:print('  fold',q,'has no test packets in this subset')
        T[te]=thr;ERR[te]=o['err'];QL[te]=ql;XH[te]=o['xh'];YH[te]=o['yh']
    u=use;good=ERR[u]<=QL[u];tr=P[u]>=T[u]
    print(STRAT,mname,'thr per fold',np.round(th_list,3),'fallback',fb,'| label q',np.round(np.unique(np.round(QL[u],2)),2))
    print('   trusted %d/%d  precision %.3f  recall %.3f  base %.3f  AUROC %.3f'%(tr.sum(),len(tr),good[tr].mean(),good[tr].sum()/good.sum(),good.mean(),roc_auc_score(good,P[u])))
    res['P_'+mname]=P;res['T_'+mname]=T;res['th_'+mname]=np.array(th_list)
    res['ERR']=ERR;res['QL']=QL;res['XH_'+mname]=XH;res['YH_'+mname]=YH
np.savez('opt_'+SUB+'_'+STRAT+'.npz',use=use,**res)
