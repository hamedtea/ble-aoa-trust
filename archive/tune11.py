import numpy as np
exec(open('flags11.py').read().split("print('trust AUROC")[0].replace("print(","(lambda *a,**k:None)("))
from sklearn.ensemble import GradientBoostingClassifier
def lopo(model_fn,Uu):
    Pp=np.zeros(N)
    for q in set(pos[sel]):
        te=sel&(pos==q);tr=sel&(pos!=q);mu=Uu[tr].mean(0);sd=Uu[tr].std(0)+1e-9
        Pp[te]=model_fn().fit((Uu[tr]-mu)/sd,y[tr]).predict_proba((Uu[te]-mu)/sd)[:,1]
    return Pp
res={}
for Cc in (0.01,0.05,0.2,1,5):
    res['LR C=%g'%Cc]=roc_auc_score(y[sel],lopo(lambda:LogisticRegression(C=Cc,max_iter=3000),U)[sel])
for dpt in (2,3):
    res['GB depth %d'%dpt]=roc_auc_score(y[sel],lopo(lambda:GradientBoostingClassifier(max_depth=dpt,n_estimators=100,random_state=0),U)[sel])
# sigma-EC radii as extra features
def radC(nm):
    sa,se=np.radians(sgC[nm,'az']),np.radians(sgC[nm,'el']);return np.sqrt((dxa**2+dya**2)*sa**2+dye**2*se**2)
Ux=np.column_stack([U,np.log(radC('A')),np.log(radC('B'))])
res['LR C=0.05 + sigmaEC radii']=roc_auc_score(y[sel],lopo(lambda:LogisticRegression(C=0.05,max_iter=3000),Ux)[sel])
for k,v in res.items():print('%-28s %.3f'%(k,v))
for lo,hi in((0.7,0.4),(0.9,0.5)):
    m=sel&(P>=lo);print('thresholds %.1f/%.1f trusted n=%d truly OK %.1f%%'%(lo,hi,m.sum(),100*y[m].mean()))
print('radius rA AUROC %.3f'%roc_auc_score(y[sel],-rA[sel]))
