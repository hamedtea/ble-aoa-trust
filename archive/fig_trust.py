import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.family']='Inter';plt.rcParams['font.size']=10
f=np.load('flags.npz');z=np.load('pk.npz');sel=f['sel']
e=f['err'][sel];P=f['P'][sel];tf=f['tf'][sel];rho=f['rho'][sel];gx=z['gx'][sel];gy=z['gy'][sel]
K=1.959964/1.644854;s=np.where(rho>K,'over',np.where(rho<1/K,'under','cal'));ok=e<=1.2
GR,OR,RD='#2E7D32','#E8A317','#D32F2F';TEAL,GREY,ORA='#00897B','#9E9E9E','#E69F00'
M={0:0.0,1:0.839,2:1.763};order=[(0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)]
fm=lambda v:'0' if v==0 else '%.3f'%v;plab=['(%s, %s)'%(fm(M[a]),fm(M[b])) for a,b in order]
def cdf(a,ax,**k):
    x=np.sort(a);ax.plot(x,np.arange(1,len(x)+1)/len(x),**k)
# ---------- Fig A: trust flag
fig,ax=plt.subplots(1,3,figsize=(15.5,5),dpi=100,gridspec_kw={'width_ratios':[1,1.05,1.1]})
a=ax[0];b=np.quantile(P,np.linspace(0,1,9));k=np.clip(np.searchsorted(b,P,side='right')-1,0,7)
xs=np.array([P[k==i].mean() for i in range(8)]);ys=np.array([ok[k==i].mean() for i in range(8)])
a.plot([0,1],[0,1],'k--',lw=1.2,label='ideal');a.plot(xs,ys,'o-',color='#C2185B',lw=2.5,ms=7,label='observed (8 equal-count bins)')
a.axhline(ok.mean(),color='#555',ls=':',lw=1.2);a.text(0.02,ok.mean()+.015,'all estimates: %.0f%%'%(100*ok.mean()),fontsize=9,color='#555')
a.axvline(0.5,color=RD,ls=':');a.axvline(0.9,color=GR,ls=':')
a.set_xlim(0,1.02);a.set_ylim(0,1.02);a.set_xlabel('trust score P');a.set_ylabel('observed share within 1.2 m');a.set_title('Reliability of the trust score');a.legend(frameon=False,loc='lower right')
a=ax[1];cdf(e,a,color='k',ls='--',lw=2,label='all estimates (n=%d)'%len(e))
for g,c,l in(('trusted',GR,'trusted'),('unc',OR,'uncertain'),('dont',RD,'do not trust')):
    m=tf==g;cdf(e[m],a,color=c,lw=2.5,label='%s (n=%d)'%(l,m.sum()))
a.axvline(1.2,color='k',ls=':',lw=1);a.set_xlim(0,3.5);a.set_xlabel('position error (m)');a.set_ylabel('CDF');a.set_title('Error CDF by trust flag against the raw error');a.legend(frameon=False,loc='lower right')
a=ax[2];w=.38
va=[ok[(gx==p)&(gy==q)].mean()*100 for p,q in order];vt=[ok[(gx==p)&(gy==q)&(tf=='trusted')].mean()*100 for p,q in order]
nt=[((gx==p)&(gy==q)&(tf=='trusted')).sum() for p,q in order]
a.bar(np.arange(8)-w/2,va,w,color='#BDBDBD',label='all estimates');a.bar(np.arange(8)+w/2,vt,w,color=GR,label='trusted estimates')
for i in range(8):a.text(i+w/2,vt[i]+1.5,'n=%d'%nt[i],ha='center',fontsize=7.5,rotation=90)
a.set_xticks(range(8));a.set_xticklabels(plab,rotation=30,ha='right',fontsize=8.5);a.set_ylim(0,150);a.set_ylabel('share within 1.2 m (%)');a.set_title('Share within 1.2 m per tag position (m)');a.legend(frameon=False,loc='upper left',ncol=2,fontsize=9)
for x in ax:x.grid(alpha=.25)
for x in (ax[2],):x.set_yticks([0,20,40,60,80,100])
fig.tight_layout();fig.savefig('fig34t.png');plt.close(fig)
# ---------- Fig B: sigma-EC on trusted
T=tf=='trusted';fig,ax=plt.subplots(1,3,figsize=(15.5,5),dpi=100,gridspec_kw={'width_ratios':[1,1.05,1.1]})
a=ax[0];a.hist(rho[T],bins=np.linspace(0.5,1.25,76),color='#BDBDBD',edgecolor='white')
a.axvspan(0.5,1/K,color=TEAL,alpha=.14);a.axvspan(K,1.25,color=ORA,alpha=.18);a.axvline(1/K,color=TEAL,lw=2);a.axvline(K,color=ORA,lw=2)
yt=a.get_ylim()[1];a.text(0.52,yt*.93,'underconfident\n(%d)'%(T&(s=='under')).sum(),color=TEAL,va='top');a.text(1.245,yt*.93,'overconfident\n(%d)'%(T&(s=='over')).sum(),color='#B26B00',va='top',ha='right')
a.text(0.97,yt*.62,'calibrated\n(%d)'%(T&(s=='cal')).sum(),color='#555',ha='center')
a.set_xlabel(r'packet ratio $\zeta=\sigma_C/\sigma$');a.set_ylabel('trusted estimates');a.set_title(r'$\sigma$-EC flag of the trusted estimates')
a=ax[1];cdf(e[T],a,color='k',ls='--',lw=2,label='all trusted (n=%d)'%T.sum())
for g,c,l in(('under',TEAL,'trusted, σ-EC underconfident'),('cal','#757575','trusted, σ-EC calibrated')):
    m=T&(s==g);cdf(e[m],a,color=c,lw=2.5,label='%s (n=%d)'%(l,m.sum()))
a.axvline(1.2,color='k',ls=':',lw=1);a.set_xlim(0,3.5);a.set_xlabel('position error (m)');a.set_ylabel('CDF');a.set_title('Error CDF of the trusted estimates by σ-EC flag');a.legend(frameon=False,loc='lower right',fontsize=9)
a=ax[2]
va=[ok[(gx==p)&(gy==q)&T].mean()*100 for p,q in order]
mu=[(gx==p)&(gy==q)&T&(s=='under') for p,q in order]
vu=[ok[m].mean()*100 if m.sum()>=10 else 0 for m in mu]
a.bar(np.arange(8)-w/2,va,w,color=GR,label='trusted');a.bar(np.arange(8)+w/2,vu,w,color=TEAL,label='trusted and σ-EC underconfident')
for i,m in enumerate(mu):a.text(i+w/2,vu[i]+1.5,('n=%d'%m.sum()) if m.sum()>=10 else 'n=%d'%m.sum(),ha='center',fontsize=7.5,rotation=90)
a.set_xticks(range(8));a.set_xticklabels(plab,rotation=30,ha='right',fontsize=8.5);a.set_ylim(0,150);a.set_ylabel('share within 1.2 m (%)');a.set_title('Precision per tag position (m)');a.legend(frameon=False,loc='upper left',fontsize=9,ncol=1)
for x in ax:x.grid(alpha=.25)
for x in (ax[2],):x.set_yticks([0,20,40,60,80,100])
fig.tight_layout();fig.savefig('fig36t.png');plt.close(fig)
q=lambda m:(m.sum(),round(100*ok[m].mean()),round(np.median(e[m]),2),round(np.percentile(e[m],95),2))
print('all',q(np.ones(len(e),bool)))
for g in('trusted','unc','dont'):print(g,q(tf==g))
for g in('under','cal'):print('trusted&',g,q(T&(s==g)))
print('trusted over',(T&(s=='over')).sum())
for (p_,q_),m in zip(order,mu):print((p_,q_),m.sum(),round(100*ok[m].mean()) if m.sum() else None)
