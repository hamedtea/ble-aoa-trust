# check: sigma-EC with chi-square_2 radius (2.146 sigma) on the 2D error norm instead of per-axis 1.645 sigma. usage: python3 sigma_ec_chi2.py <strat>
import sys,json
src=open('flags_opt.py').read();src=src[:src.index("los=z['los'].astype(bool);SUB")]
sys.argv=[sys.argv[0],sys.argv[1],'mixed'];exec(src)
from scipy.stats import chi2
QC=np.sqrt(chi2.ppf(0.9,2));print('QC',QC)
def iso2(s,r):
    q=np.quantile(s,np.linspace(0,1,11));b=np.clip(np.searchsorted(q,s,side='right')-1,0,9)
    sm=np.array([np.median(s[b==k]) for k in range(10)]);p90=np.array([np.quantile(r[b==k],0.9) for k in range(10)])
    ir=IsotonicRegression(increasing=True,out_of_bounds='clip').fit(sm,p90);return lambda x:ir.predict(x)/QC
los=z['los'].astype(bool);out={}
for SUB in ('los','nlos','mixed'):
    use=sel&los if SUB=='los' else (sel&~los if SUB=='nlos' else sel)
    ZF=np.full(N,np.nan);covl=[];covl2=[]
    for q in sorted(set(F)):
        I=INN[q];ii=I['idx'];b=build(ii,I['az'],I['el'],I['jaz'],I['jel'],I['v'],I['ve'],I['vA'],I['vB'])
        m=use[ii]
        if m.sum()<50:continue
        eaz=deg(I['az']-z['az'][ii])[m];eel=deg(I['el']-z['el'][ii])[m]
        sr=np.sqrt((b['sAa'][m]**2+b['sAe'][m]**2)/2);r=np.hypot(eaz,eel)
        k2=iso2(sr,r)
        te=np.where(F==q)[0];ms=use[te]
        if not ms.sum():continue
        o=build(te,pn['az'][te],pn['el'][te],pn['jaz'][te],pn['jel'][te],pn['v'][te],pn['ve'][te],pn['vA'][te],pn['vB'][te])
        s2=np.sqrt((o['sAa'][ms]**2+o['sAe'][ms]**2)/2)
        ZF[te[ms]]=k2(s2)/s2
        # raw chi2 coverage of method-A sigma at 2.146 (no isotonic)
        e2=np.hypot(deg(pn['az'][te]-z['az'][te])[ms],deg(pn['el'][te]-z['el'][te])[ms]);covl.append(np.mean(e2<=QC*s2))
    Z=ZF[use];KK=1.959964/1.644854
    out[SUB]=dict(n=int(use.sum()),over=int((Z>KK).sum()),under=int((Z<1/KK).sum()),zmed=float(np.nanmedian(Z)),cov_rawA=float(np.mean(covl)))
    np.save('zec2_%s_%s.npy'%(SUB,STRAT),ZF);print(STRAT,SUB,out[SUB],flush=True)
json.dump(out,open('sigma_ec_chi2_%s.json'%STRAT,'w'))
