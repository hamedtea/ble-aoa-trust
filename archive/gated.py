# Gated best-case scenario (Section 11.8.1): tau_req = 15 dm at the 90% level.
# usage: python3 gated.py <rand5|time5|lopo>   -> gated_<sub>_<strat>.npz and gated_<strat>.json
# Training phase per outer fold (inner folds only): trust model + t*, kappa of sigma-EC, conformal bound qhat of the gated inner packets.
# Test phase: gate 1 (claimed 90% radius b <= tau_req), gate 2 (P >= t_eff), gate 3 (sigma-EC not overconfident).
import sys,json
src=open('flags_opt.py').read();src=src[:src.index("los=z['los'].astype(bool);SUB")]
STR=sys.argv[1];sys.argv=[sys.argv[0],STR,'mixed'];exec(src)
from scipy.stats import chi2
C90=np.sqrt(chi2.ppf(0.9,2));TZ=np.sqrt(chi2.ppf(0.95,2)/chi2.ppf(0.9,2))
TAU=1.5;ALPHA=0.10;MINN=30;TARGET=0.90;QLAB=0.79
los=z['los'].astype(bool);out={}
def iso2(s,r):
    q=np.quantile(s,np.linspace(0,1,11));b=np.clip(np.searchsorted(q,s,side='right')-1,0,9)
    sm=np.array([np.median(s[b==k]) for k in range(10)]);p90=np.array([np.quantile(r[b==k],0.9) for k in range(10)])
    ir=IsotonicRegression(increasing=True,out_of_bounds='clip').fit(sm,p90);return lambda x:ir.predict(x)/C90
def conf_q(e):
    n=len(e);k=min(1.0,np.ceil((n+1)*(1-ALPHA))/n);return float(np.quantile(e,k,method='higher'))
keep=[i for i in range(11) if i!=1]   # method A (drops column 1 = log rB)
for SUB in('los','nlos','mixed'):
    use=sel&los if SUB=='los' else (sel&~los if SUB=='nlos' else sel)
    NB=lambda a:a
    P=np.full(N,np.nan);ZT=np.full(N,np.nan);BT=np.full(N,np.nan);ERR=np.full(N,np.nan);THR=np.full(N,np.nan);TEFF=np.full(N,np.nan);QH=np.full(N,np.nan);QH0=np.full(N,np.nan);FEAS=np.zeros(N,bool)
    grid=np.linspace(0.05,0.995,190)
    for q in sorted(set(F)):
        I=INN[q];ii=I['idx'];b=build(ii,I['az'],I['el'],I['jaz'],I['jel'],I['v'],I['ve'],I['vA'],I['vB'])
        m=use[ii];U=b['U'][m][:,keep];e=b['err'][m];g=F[ii][m]
        ql=np.quantile(e,QLAB);y=e<=ql;oof=np.zeros(len(y))
        for gg in np.unique(g):
            t_=g==gg;oof[t_]=lr_fit(U[~t_],y[~t_])(U[t_])
        ok=[t for t in grid if (oof>=t).sum()>=MINN and y[oof>=t].mean()>=TARGET]
        thr=min(ok) if ok else max(t for t in grid if (oof>=t).sum()>=MINN)
        # sigma-EC (chi2, tau_zeta) fitted on the inner predictions
        eaz=deg(I['az']-z['az'][ii])[m];eel=deg(I['el']-z['el'][ii])[m]
        sr=np.sqrt((b['sAa'][m]**2+b['sAe'][m]**2)/2);k2=iso2(sr,np.hypot(eaz,eel))
        zin=k2(sr)/sr;bin_=C90*np.exp(U[:,0])/np.sqrt(2)     # claimed 90% position radius (m), U[:,0]=log rA
        g1=bin_<=TAU;g3=zin<=TZ
        def qh(t):
            S=g1&g3&(oof>=t)
            return (conf_q(e[S]) if S.sum()>=MINN else np.nan)
        q0=qh(thr);teff=np.nan
        for t in grid[grid>=thr]:
            qq=qh(t)
            if not np.isnan(qq) and qq<=TAU:teff=t;qhat=qq;break
        fn=lr_fit(U,y);te=np.where(F==q)[0];o=build(te,pn['az'][te],pn['el'][te],pn['jaz'][te],pn['jel'][te],pn['v'][te],pn['ve'][te],pn['vA'][te],pn['vB'][te]);ms=use[te]
        if not ms.sum():continue
        ti=te[ms];Uo=o['U'][ms][:,keep]
        sro=np.sqrt((o['sAa'][ms]**2+o['sAe'][ms]**2)/2)
        P[ti]=fn(Uo);ZT[ti]=k2(sro)/sro;BT[ti]=C90*np.exp(Uo[:,0])/np.sqrt(2);ERR[ti]=o['err'][ms];THR[ti]=thr;TEFF[ti]=teff;QH0[ti]=q0
        QH[ti]=qhat if not np.isnan(teff) else np.nan;FEAS[ti]=not np.isnan(teff)
    u=use
    G1=BT<=TAU;G2=P>=THR;G3=ZT<=TZ;V0=G1&G2&G3;V=G1&(P>=TEFF)&G3&FEAS
    good=ERR<=TAU
    np.savez('gated_%s_%s.npz'%(SUB,STR),use=u,ERR=ERR,P=P,Z=ZT,B=BT,THR=THR,TEFF=TEFF,QH=QH,QH0=QH0,FEAS=FEAS,G1=G1,G2=G2,G3=G3,V0=V0,V=V,gx=gx,gy=gy,fold=F)
    def st(M):
        M=M&u;n=int(M.sum())
        return dict(n=n,yield_=float(n/u.sum()),prec=float(good[M].mean()) if n else None,med=float(10*np.median(ERR[M])) if n else None,p95=float(10*np.quantile(ERR[M],0.95)) if n else None)
    r=dict(N=int(u.sum()),base_prec=float(good[u].mean()),med_all=float(10*np.median(ERR[u])),p95_all=float(10*np.quantile(ERR[u],0.95)),
           final=st(V),base_rule=st(V0),G1=st(G1),G2=st(G2),G3=st(G3),G12=st(G1&G2),G13=st(G1&G3),G23=st(G2&G3),
           cov_qhat=float(np.mean(ERR[V]<=QH[V])) if V.sum() else None,qhat_dm=float(10*np.nanmean(np.unique(QH[V]))) if V.sum() else None,
           feas_folds=int(len(set(F[u&FEAS]))),n_folds=int(len(set(F[u]))))
    out[SUB]=r;print(STR,SUB,'valid %d (%.0f%%) prec %.3f | cov@qhat %s | qhat %s dm | feasible folds %d/%d | base_rule yield %.0f%% prec %s'%(r['final']['n'],100*r['final']['yield_'],r['final']['prec'] or float('nan'),r['cov_qhat'],r['qhat_dm'],r['feas_folds'],r['n_folds'],100*r['base_rule']['yield_'],r['base_rule']['prec']),flush=True)
json.dump(out,open('gated_%s.json'%STR,'w'),indent=1)
