import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.family']='Inter';plt.rcParams['font.size']=10
f=np.load('flags.npz');z=np.load('pk.npz');sel=f['sel']
e=f['err'][sel];rho=f['rho'][sel];tf=f['tf'][sel];gx=z['gx'][sel];gy=z['gy'][sel]
K=1.959964/1.644854;LO,HI=1/K,K
TEAL,GREY,ORA='#00897B','#BDBDBD','#E69F00'
s=np.where(rho>HI,'over',np.where(rho<LO,'under','cal'))
# ---- Fig 36: zeta histogram + sweep
fig,ax=plt.subplots(1,2,figsize=(14,5),dpi=100)
a=ax[0];a.hist(rho,bins=np.linspace(0.5,1.25,76),color=GREY,edgecolor='white')
for v,c,ls,lb in((0.85,'#555','--','previous 0.85 / 1.15'),(1.15,'#555','--',None),(LO,TEAL,'-','95% rule 0.84 / 1.19'),(HI,ORA,'-',None)):
    a.axvline(v,color=c,ls=ls,lw=2,label=lb)
a.axvspan(0.5,LO,color=TEAL,alpha=.12);a.axvspan(HI,1.25,color=ORA,alpha=.15)
a.set_xlabel(r'packet ratio $\zeta=\sigma_C/\sigma$');a.set_ylabel('number of estimates');a.set_title(r'Distribution of $\zeta$ and the two threshold pairs')
a.text(0.52,a.get_ylim()[1]*.92,'underconfident\n(%d)'%(s=='under').sum(),color=TEAL,va='top',fontsize=10)
a.text(1.245,a.get_ylim()[1]*.92,'overconfident\n(%d)'%(s=='over').sum(),color=ORA,va='top',ha='right',fontsize=10)
a.legend(loc='upper center',bbox_to_anchor=(0.63,1.0),frameon=True,facecolor='white',edgecolor='none',fontsize=9)
b=ax[1];t=np.linspace(0,0.19,120)
b.plot(t,[(rho>np.exp(v)).sum() for v in t],color=ORA,lw=2.5,label=r'overconfident: $\zeta>e^{t}$')
b.plot(t,[(rho<np.exp(-v)).sum() for v in t],color=TEAL,lw=2.5,label=r'underconfident: $\zeta<e^{-t}$')
b.set_yscale('symlog',linthresh=10);b.set_ylim(0,4000)
T=np.log(K);b.axvline(T,color='k',ls='-',lw=1.5);b.text(T+.002,2,'95% rule\nt=ln 1.19',fontsize=9,va='bottom')
T0=np.log(1.15);b.axvline(T0,color='#555',ls='--',lw=1.5);b.text(T0-.002,2,'previous\n(1.15; 0.85 is t=0.163)',fontsize=9,ha='right',va='bottom')
b.set_xlabel(r'threshold distance $t$ (upper $=e^{t}$, lower $=e^{-t}$)');b.set_ylabel('flagged estimates (symlog)')
b.set_title('How many packets each threshold flags');b.legend(frameon=False,loc='upper right')
for v in(np.log(1.15),np.log(1.17)):
    b.plot(v,(rho>np.exp(v)).sum(),'o',color=ORA);b.annotate('%d'%(rho>np.exp(v)).sum(),(v,(rho>np.exp(v)).sum()),xytext=(6,6),textcoords='offset points',fontsize=9)
for ax_ in ax:ax_.grid(alpha=.25)
fig.tight_layout();fig.savefig('fig36_zeta.png');plt.close(fig)
# ---- Fig 37: errors by flag at the new thresholds
fig,ax=plt.subplots(1,3,figsize=(15,5),dpi=100,gridspec_kw={'width_ratios':[1.1,1.1,1]})
a=ax[0];labs=[('trusted','trusted'),('unc','uncertain'),('dont','do not trust')];w=.27
for k,(g,c) in enumerate((('under',TEAL),('cal',GREY),('over',ORA))):
    for i,(t,_) in enumerate(labs):
        m=(tf==t)&(s==g)
        v=np.percentile(e[m],95) if m.sum()>=10 else 0
        a.bar(i+(k-1)*w,v,w,color=c,label={'under':'underconfident','cal':'calibrated','over':'overconfident'}[g] if i==0 else None)
        a.text(i+(k-1)*w,v+.04,('%.1f\nn=%d'%(v,m.sum())) if m.sum()>=10 else 'n=%d'%m.sum(),ha='center',fontsize=8.5)
a.set_xticks(range(3));a.set_xticklabels([l for _,l in labs]);a.set_ylabel('95th-percentile error (m)');a.set_ylim(0,3.7)
a.set_title(r'Error by trust flag and $\sigma$-EC flag');a.legend(title=r'$\sigma$-EC flag',frameon=False,loc='upper left')
a=ax[1];M={0:0.0,1:0.839,2:1.763};order=[(0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)]
fm=lambda v:'0' if v==0 else '%.3f'%v
bot=np.zeros(8)
for g,c in(('under',TEAL),('cal',GREY),('over',ORA)):
    v=np.array([100*((s==g)&(gx==p)&(gy==q)).sum()/((gx==p)&(gy==q)).sum() for p,q in order])
    a.bar(range(8),v,bottom=bot,color=c);bot+=v
a.set_xticks(range(8));a.set_xticklabels(['(%s, %s)'%(fm(M[p]),fm(M[q])) for p,q in order],rotation=30,ha='right',fontsize=8.5)
a.set_ylabel('% of estimates');a.set_title(r'$\sigma$-EC flag per tag position (m)')
a=ax[2]
for g,c,lb in(('under',TEAL,'underconfident'),('cal','#757575','calibrated')):
    m=s==g;x=np.sort(e[m]);a.plot(x,np.arange(1,len(x)+1)/len(x),color=c,lw=2.5,label='%s (n=%d)'%(lb,m.sum()))
a.axvline(1.2,color='k',ls=':');a.set_xlim(0,4);a.set_xlabel('position error (m)');a.set_ylabel('CDF');a.set_title(r'Error CDF by $\sigma$-EC flag');a.legend(frameon=False,loc='lower right')
for ax_ in ax:ax_.grid(alpha=.25)
fig.tight_layout();fig.savefig('fig37_flags.png');plt.close(fig)
print(LO,HI,[(g,(s==g).sum()) for g in('under','cal','over')])
