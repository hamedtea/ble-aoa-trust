import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score
plt.rcParams['font.family']='Inter';plt.rcParams['font.size']=10
import sys
VAR=sys.argv[1]
S=[('rand5','Random 5-fold'),('time5','Time-block 5-fold'),('lopo','Leave-one-position-out')]
GR,OR,RD='#2E7D32','#E8A317','#D32F2F'
fig,ax=plt.subplots(3,3,figsize=(15,13),dpi=100)
tab=[]
for j,(k,nm) in enumerate(S):
    f=np.load('cv_%s_%s.npz'%(k,VAR));sel=f['sel'];e=f['ERR'][sel];P=f['P'][sel];ok=e<=1.2
    tau=np.quantile(e,0.79);okr=e<=tau
    a=ax[0,j];b=np.quantile(P,np.linspace(0,1,9));kk=np.clip(np.searchsorted(b,P,side='right')-1,0,7)
    xs=[P[kk==i].mean() for i in range(8)];ys=[ok[kk==i].mean() for i in range(8)]
    a.plot([0,1],[0,1],'k--',lw=1.2);a.plot(xs,ys,'o-',color='#C2185B',lw=2.5,ms=7);a.axhline(ok.mean(),color='#555',ls=':');a.text(0.02,min(ok.mean()+.02,.93),'all estimates: %.0f%%'%(100*ok.mean()),fontsize=9,color='#555')
    a.axvline(.5,color=RD,ls=':');a.axvline(.9,color=GR,ls=':');a.set_xlim(0,1.02);a.set_ylim(0,1.02);a.set_title(nm+': reliability');a.set_xlabel('trust score P');a.set_ylabel('observed share within 1.2 m')
    a=ax[1,j]
    for g,c,l,m in(('trusted',GR,'trusted',P>=.9),('unc',OR,'uncertain',(P>=.5)&(P<.9)),('dont',RD,'do not trust',P<.5)):
        if m.sum()<5:continue
        x=np.sort(e[m]);a.plot(x,np.arange(1,len(x)+1)/len(x),color=c,lw=2.5,label='%s (n=%d)'%(l,m.sum()))
    x=np.sort(e);a.plot(x,np.arange(1,len(x)+1)/len(x),'k--',lw=2,label='all (n=%d)'%len(e));a.axvline(1.2,color='k',ls=':');a.set_xlim(0,3.5);a.set_xlabel('position error (m)');a.set_ylabel('CDF');a.set_title('Error CDF by trust flag');a.legend(frameon=False,loc='lower right',fontsize=9)
    a=ax[2,j];ts=np.linspace(0.3,0.999,300);pr=[];rc=[];nk=[]
    for t in ts:
        m=P>=t
        if m.sum()<30:continue
        pr.append(okr[m].mean());rc.append(okr[m].sum()/okr.sum());nk.append(t)
    a.plot(rc,pr,color='#1565C0',lw=2.5);a.axhline(okr.mean(),color='#555',ls=':');a.set_ylim(0.7,1.01);a.set_xlim(0,1.02)
    a.set_xlabel('recall (share of good estimates kept)');a.set_ylabel('precision');a.set_title('Precision–recall, good = error ≤ %.2f m (79%% quantile)'%tau,fontsize=10)
    for t in(.5,.9,.99):
        m=P>=t
        if m.sum()>=30:a.plot(okr[m].sum()/okr.sum(),okr[m].mean(),'o',color='#1565C0');a.annotate('P≥%g'%t,(okr[m].sum()/okr.sum(),okr[m].mean()),xytext=(4,-12),textcoords='offset points',fontsize=8.5)
    tab.append((nm,len(e),ok.mean(),np.median(e),np.percentile(e,95),roc_auc_score(ok,P),roc_auc_score(okr,P),roc_auc_score(ok,-f['RA'][sel]),roc_auc_score(okr,-f['RA'][sel]),tau,(P>=.9).sum(),ok[P>=.9].mean(),(P>=.5).sum()-(P>=.9).sum()))
    for x in ax[:,j]:x.grid(alpha=.25)
fig.tight_layout();fig.savefig('fig_cv_trust_%s.png'%VAR)
print('%-24s %5s %6s %6s %6s | %6s %6s | %6s %6s | %5s %6s %6s'%('protocol','n','ok1.2','med','p95','AUCP','AUCPr','AUCr','AUCrr','tau','nTrust','precT'))
for t in tab:print('%-24s %5d %6.3f %6.2f %6.2f | %6.3f %6.3f | %6.3f %6.3f | %5.2f %6d %6.3f'%t[:12])
