# conditional precision/recall of the Section 11.6 trust flag inside the sigma-EC classes (method A, nested); writes sigma_ec_cond.json
import numpy as np,json
K=1.959964/1.644854;out={}
for sub in ('los','nlos','mixed'):
  for st in ('rand5','time5','lopo'):
    d=np.load('opt_%s_%s.npz'%(sub,st));Z=np.load('zec_%s_%s.npy'%(sub,st));u=d['use'];err=10*d['ERR'];ql=10*d['QL'];tr=d['P_A']>=d['T_A'];good=err<=ql
    cl=np.where(Z>K,'over',np.where(Z<1/K,'under','cal'));r={}
    for c in ('under','cal','over'):
        m=u&(cl==c);t=m&tr;g=m&good
        r[c]=dict(n=int(m.sum()),tr=int(t.sum()),good=int(g.sum()),prec=float(good[t].mean()) if t.sum()>=10 else None,rec=float(tr[g].mean()) if g.sum()>=10 else None,share_tr=float(tr[m].mean()) if m.sum() else None)
    out[sub+'_'+st]=r
json.dump(out,open('sigma_ec_cond.json','w'),indent=1)
for k,r in out.items():print(k,{c:(v['n'],v['tr'],None if v['prec'] is None else round(100*v['prec']),None if v['rec'] is None else round(100*v['rec'])) for c,v in r.items()})
