# RFF angle estimator with Bayesian variance, LOPO, methods A and B (Ch.5-8), independent re-implementation
import numpy as np,sys,time
from scipy.linalg import cho_factor,cho_solve
z=np.load('pk.npz');Q=z['Q'];lam=z['lam'];anc=z['anc'];los=z['los'];az=z['az'];el=z['el']
STRAT=sys.argv[2];N=len(az);pos=np.load('folds.npz')[STRAT];P=sorted(set(pos))
d=0.037715;dy_=d*np.array([0,1,2,2,2,1,0,0.]);dz_=d*np.array([0,0,0,-1,-2,-2,-2,-1.])
yB=-np.cos(el)*np.sin(az);zB=np.sin(el);T=np.stack([yB,zB],1)
kap=2*np.pi/lam
A_true=np.exp(1j*kap[:,None]*(dy_[None,:]*yB[:,None]+dz_[None,:]*zB[:,None]))   # N x 8
D=1500;LAM=1e-2;S_MULT=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
rng=np.random.default_rng(0);Z0=rng.standard_normal((D,28));B0=rng.uniform(0,2*np.pi,D)
def calib(tr):
    off=np.zeros((5,2,8))   # index anchor id via map
    O={}
    for a in (2,3,4,6):
        m=tr&los&(anc==a)
        o=np.zeros((2,8))
        if m.sum()>0:
            for p in (0,1):o[p]=np.angle((Q[m,p,:]*np.conj(A_true[m])).mean(0))
        O[a]=o
    return O
def feats(idx,O):
    f=np.zeros((len(idx),28))
    for a in (2,3,4,6):
        m=anc[idx]==a
        if m.any():
            q=Q[idx[m]]*np.exp(-1j*O[a][None])
            ph=np.angle(q[:,:,1:]).reshape(m.sum(),14)
            f[m]=np.concatenate([np.cos(ph),np.sin(ph)],1)
    return f
def rff(f,s):return np.sqrt(2/D)*np.cos(f@(Z0.T/s)+B0)
def fit(tr_idx,te_idx,trmask):
    O=calib(trmask);ftr=feats(tr_idx,O);fte=feats(te_idx,O)
    sub=np.random.default_rng(1).choice(len(ftr),1500,replace=False)
    dd=np.sqrt(((ftr[sub,None]-ftr[None,sub])**2).sum(-1));s=np.median(dd[dd>0])*S_MULT
    Ph=rff(ftr,s);A=Ph.T@Ph+LAM*np.eye(D);cf=cho_factor(A)
    W=cho_solve(cf,Ph.T@T[tr_idx])
    res=T[tr_idx]-Ph@W;beta_inv=(res**2).mean()          # Eq 46: mean squared train residual over two outputs
    Pe=rff(fte,s);t=Pe@W
    ve=beta_inv*np.einsum('ij,ji->i',Pe,cho_solve(cf,Pe.T))
    return t,beta_inv+ve,ve,fte,s
def to_angles(t):
    y,zc=t[:,0],t[:,1];x=np.sqrt(np.clip(1-y**2-zc**2,1e-6,None))
    a=np.arctan2(-y,x);e=np.arcsin(np.clip(zc,-1,1))
    # delta method Eq 49
    Jaz=np.stack([-1/x,-y*zc/(x*(1-zc**2))],1);Jel=np.stack([np.zeros_like(y),1/np.sqrt(1-zc**2)],1)
    return a,e,np.linalg.norm(Jaz,axis=1),np.linalg.norm(Jel,axis=1)
out={k:np.zeros(N) for k in('az','el','jaz','jel','v','ve','vA','vB','eta')}
FE=np.zeros((N,28));SC=np.zeros(8);INN={}
t0=time.time()
for oi,pq in enumerate(P):
    te=np.where(pos==pq)[0];trm=pos!=pq;tr=np.where(trm)[0]
    t,v,ve,fte,s=fit(tr,te,trm);SC[oi]=s
    a,e,ja,je=to_angles(t)
    out['az'][te]=a;out['el'][te]=e;out['jaz'][te]=ja;out['jel'][te]=je;out['v'][te]=v;out['ve'][te]=ve;FE[te]=fte
    # inner loop: residuals at the other training positions
    R=[];V=[];VE=[];F=[];II=[];AZ=[];EL=[];JA=[];JE=[]
    for pi in P:
        if pi==pq:continue
        tei=np.where(pos==pi)[0];trmi=trm&(pos!=pi);tri=np.where(trmi)[0]
        ti,vi,vei,fi,_=fit(tri,tei,trmi)
        R.append(T[tei]-ti);V.append(vi);VE.append(vei);F.append(fi);II.append(tei);a_,e_,ja_,je_=to_angles(ti);AZ.append(a_);EL.append(e_);JA.append(ja_);JE.append(je_)
    R=np.concatenate(R);V=np.concatenate(V);VE=np.concatenate(VE);F=np.concatenate(F)
    rho2=0.5*(R**2).sum(1)
    eta2=np.mean(rho2/V);out['vA'][te]=eta2*v;out['eta'][te]=np.sqrt(eta2)
    psi=lambda v_,ve_,f_:np.column_stack([np.ones(len(v_)),np.log(v_),np.log(ve_),f_])
    Pi=psi(V,VE,F);th=np.linalg.solve(Pi.T@Pi+10*np.eye(Pi.shape[1]),Pi.T@np.log(rho2))
    gam=rho2.sum()/np.exp(Pi@th).sum()
    out['vB'][te]=gam*np.exp(psi(v,ve,fte)@th)
    INN[pq]=dict(idx=np.concatenate(II),az=np.concatenate(AZ),el=np.concatenate(EL),jaz=np.concatenate(JA),jel=np.concatenate(JE),v=V,ve=VE,vA=eta2*V,vB=gam*np.exp(psi(V,VE,F)@th),F=F)
    print(oi,pq,'s=%.2f eta=%.2f'%(s,np.sqrt(eta2)),'t=%.0fs'%(time.time()-t0),flush=True)
np.savez('pred_'+STRAT+'.npz',**out,SC=SC)
import pickle;pickle.dump(INN,open('inner_'+STRAT+'.pkl','wb'))
