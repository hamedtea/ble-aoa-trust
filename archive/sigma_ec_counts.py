# sigma-EC flags (Eqs. 70-72) under the nested protocol: kappa fitted on inner predictions of the subset, applied to the outer fold.
# usage: python3 sigma_ec_counts.py <rand5|time5|lopo>  -> sigma_ec_<strat>.json (counts per subset and method-A sigma)
import sys,json
src=open('flags_opt.py').read();src=src[:src.index("los=z['los'].astype(bool);SUB")]
sys.argv=[sys.argv[0],sys.argv[1],'mixed'];exec(src)
los=z['los'].astype(bool);out={}
for SUB in ('los','nlos','mixed'):
    use=sel&los if SUB=='los' else (sel&~los if SUB=='nlos' else sel)
    cnt={'over':0,'cal':0,'under':0};Zall=[];ZF=np.full(N,np.nan)
    for q in sorted(set(F)):
        I=INN[q];ii=I['idx'];b=build(ii,I['az'],I['el'],I['jaz'],I['jel'],I['v'],I['ve'],I['vA'],I['vB'])
        m=use[ii]
        if m.sum()<50:continue
        eaz=deg(I['az']-z['az'][ii])[m];eel=deg(I['el']-z['el'][ii])[m]
        kaz=isofit(b['sAa'][m],eaz);kel=isofit(b['sAe'][m],eel)
        te=np.where(F==q)[0];ms=use[te]
        if not ms.sum():continue
        o=build(te,pn['az'][te],pn['el'][te],pn['jaz'][te],pn['jel'][te],pn['v'][te],pn['ve'][te],pn['vA'][te],pn['vB'][te])
        sa,se=o['sAa'][ms],o['sAe'][ms]
        Z=np.sqrt(kaz(sa)**2+kel(se)**2)/np.sqrt(sa**2+se**2);Zall.append(Z);ZF[te[ms]]=Z
        cnt['over']+=int((Z>K).sum());cnt['under']+=int((Z<1/K).sum());cnt['cal']+=int(((Z>=1/K)&(Z<=K)).sum())
    Z=np.concatenate(Zall);n=sum(cnt.values())
    out[SUB]=dict(n=n,**cnt,zmin=float(Z.min()),zmed=float(np.median(Z)),zmax=float(Z.max()))
    np.save('zec_%s_%s.npy'%(SUB,STRAT),ZF);print(STRAT,SUB,out[SUB],flush=True)
json.dump(out,open('sigma_ec_%s.json'%STRAT,'w'))
