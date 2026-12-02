import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.stats import spearmanr
plt.rcParams['font.family']='Inter';plt.rcParams['font.size']=10
z=np.load('pk.npz');deg=np.degrees;gx,gy=z['gx'],z['gy'];posn=gx*3+gy;los=z['los']
S=[('rand5','pred_rand5.npz','Random 5-fold'),('time5','pred_time5.npz','Time-block 5-fold'),('lopo','pred_n.npz','Leave-one-position-out')]
COL={'raw':'#9E9E9E','A':'#0072B2','B':'#CC0066'};LAB={'raw':'Bayesian (raw)','A':'A: global scale','B':'B: learned'}
levels=np.linspace(0.05,0.98,24);qp=-2*np.log(1-levels)
fig,ax=plt.subplots(3,3,figsize=(15,13),dpi=100);rows=[]
for j,(k,fn,nm) in enumerate(S):
    p=np.load(fn);eaz=deg(p['az']-z['az']);eel=deg(p['el']-z['el']);e2=np.hypot(eaz,eel)
    sg={}
    for m in('raw','A','B'):
        f=1.0 if m=='raw' else np.sqrt(p['v'+m]/p['v'])
        sg[m]=(deg(np.sqrt(p['v'])*p['jaz'])*f,deg(np.sqrt(p['v'])*p['jel'])*f)
    a=ax[0,j];a.plot([0,1],[0,1],'k--',lw=1.2)
    for m in sg:
        z2=(eaz/sg[m][0])**2+(eel/sg[m][1])**2;cov=[(z2<=q).mean() for q in qp]
        a.plot(levels,cov,'.-',color=COL[m],lw=2,ms=4,label=LAB[m])
    a.set_title(nm+': reliability (all packets)');a.set_xlabel('nominal coverage (χ², 2 dof)');a.set_ylabel('observed coverage');a.legend(frameon=False,loc='upper left')
    a=ax[1,j];order=sorted(set(posn));w=.27
    for i,m in enumerate(sg):
        z2=(eaz/sg[m][0])**2+(eel/sg[m][1])**2;v=[(z2[posn==q]<=-2*np.log(0.1)).mean() for q in order]
        a.bar(np.arange(len(order))+(i-1)*w,v,w,color=COL[m],label=LAB[m])
    a.axhline(.9,color='k',ls='--');M={0:'0',1:'.839',2:'1.763'};a.set_xticks(range(len(order)));a.set_xticklabels(['(%s,%s)'%(M[q//3],M[q%3]) for q in order],rotation=30,ha='right',fontsize=8.5)
    a.set_ylim(0,1.05);a.set_title('90% coverage per tag position (m)');a.set_ylabel('observed coverage')
    a=ax[2,j]
    for m in sg:
        s2=np.hypot(*sg[m]);o=np.argsort(s2);b=np.array_split(o,10)
        a.plot([np.median(s2[i]) for i in b],[np.median(e2[i]) for i in b],'o-',color=COL[m],lw=2,ms=5,label=LAB[m])
    a.plot([0,50],[0,50*1.18],'k--',lw=1);a.set_xlim(0,45);a.set_ylim(0,40);a.set_xlabel('predicted σ₂D, decile median (deg)');a.set_ylabel('median 2D error (deg)');a.set_title('σ against actual error');a.legend(frameon=False,loc='upper left')
    for x in ax[:,j]:x.grid(alpha=.25)
    for m in sg:
        z2=(eaz/sg[m][0])**2+(eel/sg[m][1])**2;s2=np.hypot(*sg[m])
        cov90=(z2<=-2*np.log(.1)).mean();pc=[(z2[posn==q]<=-2*np.log(.1)).mean() for q in sorted(set(posn))]
        within=np.mean([spearmanr(s2[posn==q],e2[posn==q])[0] for q in sorted(set(posn))])
        rows.append((nm,m,np.median(s2),np.median(e2),cov90,min(pc),max(pc),spearmanr(s2,e2)[0],within))
    print(nm,'eta A',np.unique(np.round(p['eta'],2))[:8])
fig.tight_layout();fig.savefig('fig_AB_cv.png')
print('%-24s %-4s %6s %6s %6s %6s %6s %7s %7s'%('protocol','meth','med σ','med e','cov90','min/pos','max/pos','Spearm','within-pos'))
for r in rows:print('%-24s %-4s %6.1f %6.1f %6.3f %6.2f %6.2f %7.3f %7.3f'%r)
