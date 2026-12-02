import numpy as np,json
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from scipy.stats import spearmanr
z=np.load('pk.npz');p=np.load('pred.npz');deg=np.degrees;h=2.6
los=z['los'];gx,gy=z['gx'],z['gy'];pos=gx*3+gy;N=len(los)
ASG={(0,0):3,(0,1):3,(0,2):3,(1,0):2,(2,0):2,(1,2):4,(2,1):6,(2,2):6}
sel=np.array([ASG.get((a,b))==c for a,b,c in zip(gx,gy,z['anc'])]);print('single-anchor estimates',sel.sum(),'LOS',(sel&los).sum(),'NLOS',(sel&~los).sum())
eaz=deg(p['az']-z['az']);eel=deg(p['el']-z['el'])
sg={}
for nm in('A','B'):
    f=np.sqrt(p['v'+nm]/p['v']);sg[nm]=(deg(np.sqrt(p['v'])*p['jaz'])*f,deg(np.sqrt(p['v'])*p['jel'])*f)
# ---- sigma-EC (per axis, per method), LOPO over positions
def rho_dec(s,e,m=None):
    q=np.quantile(s,np.linspace(0,1,11));b=np.clip(np.searchsorted(q,s,side='right')-1,0,9)
    sm=np.array([np.median(s[b==k]) for k in range(10)]);p90=np.array([np.quantile(np.abs(e[b==k]),0.9) for k in range(10)]);return sm,p90/(1.645*sm)
def isofit(s,e):
    q=np.quantile(s,np.linspace(0,1,11));b=np.clip(np.searchsorted(q,s,side='right')-1,0,9)
    sm=np.array([np.median(s[b==k]) for k in range(10)]);p90=np.array([np.quantile(np.abs(e[b==k]),0.9) for k in range(10)])
    ir=IsotonicRegression(increasing=True,out_of_bounds='clip').fit(sm,p90);return lambda x:ir.predict(x)/1.645
sgC={}
for nm in('A','B'):
    for ax,(s,e) in {'az':(sg[nm][0],eaz),'el':(sg[nm][1],eel)}.items():
        sc=np.zeros(N)
        for q in set(pos):
            m=pos==q;fn=isofit(s[~m],e[~m]);sc[m]=fn(s[m])
        sgC[nm,ax]=sc
        r0=rho_dec(s,e)[1];r1=rho_dec(sc,e)[1]
        cov0=(np.abs(e)<=1.645*s).mean();cov1=(np.abs(e)<=1.645*sc).mean()
        print('sigmaEC',nm,ax,'ratio range %.2f..%.2f'%(r0[0],r0[-1]),'mean|rho-1| %.2f -> %.2f'%(np.abs(r0-1).mean(),np.abs(r1-1).mean()),'cov90 %.2f -> %.2f'%(cov0,cov1))
print('report: A az 0.54..1.18, gap .19->.06, cov .92->.86; B az 1.65 lowest, .13->.02 .87->.86; A el .18->.11 .91->.86; B el .20->.02 .86->.87')
rho=np.sqrt((sgC['A','az']**2+sgC['A','el']**2)/(sg['A'][0]**2+sg['A'][1]**2))
sflag=np.where(rho>1.15,'over',np.where(rho<0.85,'under','cal'))
# ---- plane-constrained position, radius
a=np.clip(p['az'],-np.radians(70),np.radians(70));e=np.clip(p['el'],-np.radians(70),np.radians(70))
xh=z['ax']-h*np.tan(a);yh=z['ay']-h*np.tan(e)/np.cos(a)
err=np.hypot(xh-z['tx'],yh-z['ty'])
dxa=-h/np.cos(a)**2;dya=-h*np.tan(e)*np.tan(a)/np.cos(a);dye=-h/(np.cos(a)*np.cos(e)**2)
def rad(nm):
    sa,se=np.radians(sg[nm][0]),np.radians(sg[nm][1]);return np.sqrt((dxa**2+dya**2)*sa**2+dye**2*se**2)
rA,rB=rad('A'),rad('B')
print('position error (single-anchor) median %.2f p95 %.2f; share<=1.2: %.3f (report 0.785)'%(np.median(err[sel]),np.percentile(err[sel],95),(err[sel]<=1.2).mean()))
y=(err<=1.2)
print('AUROC radius rA alone %.3f (report 0.784)'%roc_auc_score(y[sel],-rA[sel]),' rB %.3f'%roc_auc_score(y[sel],-rB[sel]))
# ---- trust features
Q=z['Q'];lam=z['lam'];d=0.037715;dy_=d*np.array([0,1,2,2,2,1,0,0.]);dz_=d*np.array([0,0,0,-1,-2,-2,-2,-1.])
yh_=-np.cos(p['el'])*np.sin(p['az']);zh_=np.sin(p['el'])
Ah=np.exp(1j*2*np.pi/lam[:,None]*(dy_[None]*yh_[:,None]+dz_[None]*zh_[:,None]))
cost=np.mean(np.abs(Q-Ah[:,None,:])**2,axis=(1,2))
C=np.einsum('npk,npl->nkl',Q,np.conj(Q));ev=np.linalg.eigvalsh(C)[:,::-1];lr=np.log(ev[:,0]/np.maximum(ev[:,1],1e-9))
cen=np.array([0.8815,0.8815]);outside=((xh<0)|(xh>1.763)|(yh<0)|(yh>1.763)).astype(float)
U=np.column_stack([np.log(rA),np.log(rB),np.log(p['ve']),np.abs(deg(a)),np.abs(deg(e)),z['rssi'],lr,np.log(cost),np.hypot(xh-cen[0],yh-cen[1]),outside,np.hypot(xh-z['ax'],yh-z['ay'])])
P=np.zeros(N)
for q in set(pos[sel]):
    te=sel&(pos==q);tr=sel&(pos!=q);mu=U[tr].mean(0);sd=U[tr].std(0)+1e-9
    lr_=LogisticRegression(C=0.05,max_iter=2000).fit((U[tr]-mu)/sd,y[tr]);P[te]=lr_.predict_proba((U[te]-mu)/sd)[:,1]
print('trust AUROC %.3f (report 0.685)'%roc_auc_score(y[sel],P[sel]))
Un=np.delete(U,5,1)
Pn=np.zeros(N)
for q in set(pos[sel]):
    te=sel&(pos==q);tr=sel&(pos!=q);mu=Un[tr].mean(0);sd=Un[tr].std(0)+1e-9
    Pn[te]=LogisticRegression(C=0.05,max_iter=2000).fit((Un[tr]-mu)/sd,y[tr]).predict_proba((Un[te]-mu)/sd)[:,1]
print('trust AUROC without RSSI %.3f (report 0.682)'%roc_auc_score(y[sel],Pn[sel]))
tf=np.where(P>=0.9,'trusted',np.where(P<0.5,'dont','unc'))
print('\nTable 27 (mine | report)')
rep={'trusted':(2393,86,.64,1.69),'unc':(2035,79,.74,2.06),'dont':(582,49,1.23,2.35)}
for k,lab in(('trusted','Trusted'),('unc','Uncertain'),('dont','Do not trust')):
    m=sel&(tf==k);print('%-14s n=%4d ok=%3.0f%% med=%.2f p95=%.2f | %s'%(lab,m.sum(),100*y[m].mean(),np.median(err[m]),np.percentile(err[m],95),rep[k]))
rep2={'under':(1677,97,.50,1.10),'cal':(3327,69,.85,2.09),'over':(6,0,2.20,2.75)}
for k,lab in(('under','sEC under'),('cal','sEC calibrated'),('over','sEC over')):
    m=sel&(sflag==k)
    if m.sum():print('%-14s n=%4d ok=%3.0f%% med=%.2f p95=%.2f | %s'%(lab,m.sum(),100*y[m].mean(),np.median(err[m]),np.percentile(err[m],95),rep2[k]))
m=sel&(tf=='trusted')&(sflag=='under');print('best group n=%d ok=%.1f%% p95=%.2f (report 1413, 97.6, 1.06)'%(m.sum(),100*y[m].mean(),np.percentile(err[m],95)))
print('\nper position (LOS/NLOS): n, within1.2, median, trusted share, precision, sEC cal share')
for (gx_,gy_) in sorted(ASG):
  for lbl,lm in(('LOS',True),('NLOS',False)):
    m=sel&(gx==gx_)&(gy==gy_)&(los==lm)
    if m.sum()==0:continue
    t=m&(tf=='trusted')
    print((gx_,gy_),lbl,m.sum(),'ok %.0f%%'%(100*y[m].mean()),'med %.2f'%np.median(err[m]),'trusted %.0f%%'%(100*t.sum()/m.sum()),'prec %.0f%%'%(100*y[t].mean() if t.sum() else float('nan')),'sEC cal %.0f%%'%(100*(sflag[m]=='cal').mean()))
np.savez('flags.npz',sel=sel,err=err,P=P,sflag=sflag,rA=rA,rB=rB,xh=xh,yh=yh,rho=rho,tf=tf)
