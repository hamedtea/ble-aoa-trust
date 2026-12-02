import sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Inter','font.size':15,'axes.labelsize':15,'axes.titlesize':16,'xtick.labelsize':13.5,'ytick.labelsize':13.5,'legend.fontsize':12.5,'axes.linewidth':1.1})
SUB=sys.argv[1];NM={'los':'LOS','nlos':'NLOS','mixed':'mixed'}[SUB]
S=[('rand5','Random 5-fold'),('time5','Time-block 5-fold'),('lopo','LOPO')]
C={'A':'#0072B2','B':'#CC0066'}
fig,ax=plt.subplots(3,3,figsize=(12,9.0),dpi=100)
for i,(k,nm) in enumerate(S):
    d=np.load('opt_%s_%s.npz'%(SUB,k));u=d['use'];e=10*d['ERR'][u];ql=10*d['QL'][u];good=e<=ql
    a=ax[0,i];a.plot([0,1],[0,1],'k--',lw=1.2)
    for m in 'AB':
        p=d['P_'+m][u];q=np.quantile(p,np.linspace(0,1,11));b=np.clip(np.searchsorted(q,p,side='right')-1,0,9)
        a.plot([p[b==j].mean() for j in range(10)],[good[b==j].mean() for j in range(10)],'o-',color=C[m],lw=2.4,ms=6,label=m)
        th=d['th_'+m];a.axvspan(th.min(),th.max(),color=C[m],alpha=.13);a.axvline(np.median(th),color=C[m],lw=2.4,ls='--')
    a.axhline(good.mean(),color='gray',ls=':',lw=1.5);a.axhline(.9,color='k',ls='--',lw=1.2);a.set_xlim(0,1.02);a.set_ylim(0,1.02)
    a.set_title(nm);a.set_xlabel('trust score $P$');a.legend(frameon=False,loc='lower right',handlelength=1.6)
    if i==0:a.set_ylabel('observed share good')
    a=ax[1,i]
    for m in 'AB':
        p=d['P_'+m][u];t_=d['T_'+m][u];grid=np.unique(np.quantile(p,np.linspace(0,.995,250)))
        a.plot([good[p>=t].sum()/good.sum() for t in grid],[good[p>=t].mean() for t in grid],color=C[m],lw=2.4,label=m)
        tr=p>=t_;a.plot(good[tr].sum()/good.sum(),good[tr].mean(),'*',color=C[m],ms=20,mec='k',mew=1.1)
    a.plot([],[],'*',color='w',mec='k',ms=15,label='selected')
    a.axhline(.9,color='k',ls='--',lw=1.2);a.axhline(good.mean(),color='gray',ls=':',lw=1.5);a.set_ylim(0.8,1.03);a.set_xlim(0,1.02)
    a.text(0.03,0.08,'good: error ≤ %.1f–%.1f dm'%(ql.min(),ql.max()),transform=a.transAxes,va='bottom',ha='left',fontsize=12);a.set_xlabel('recall');a.legend(frameon=False,loc='lower left',bbox_to_anchor=(0.0,0.17),ncol=3,handlelength=1.3,fontsize=11.5,columnspacing=0.9,handletextpad=0.5,borderaxespad=0.2)
    if i==0:a.set_ylabel('precision')
    a=ax[2,i];x=np.sort(e);a.plot(x,np.arange(1,len(x)+1)/len(x),'k--',lw=2.2,label='all')
    for m in 'AB':
        p=d['P_'+m][u];t_=d['T_'+m][u];tr=p>=t_
        for sel,ls,lab in((tr,'-','trusted'),(~tr,':','not trusted')):
            if sel.sum()>=30:
                x=np.sort(e[sel]);a.plot(np.r_[0,x],np.r_[0,np.arange(1,len(x)+1)/len(x)],color=C[m],ls=ls,lw=2.4,label='%s %s'%(m,lab))
    a.axvline(np.median(ql),color='gray',ls=':',lw=1.5);a.axhline(.9,color='k',ls='--',lw=1.2);a.set_ylim(0,1.02);a.set_xlim(0,40);a.set_xticks([0,10,20,30,40]);a.set_xlabel('position error (dm)');a.legend(frameon=False,loc='lower right',handlelength=1.8)
    if i==0:a.set_ylabel('CDF')
    for r_ in (0,1):ax[r_,i].set_xticks([0,.2,.4,.6,.8,1]);ax[r_,i].set_xticklabels(['0','.2','.4','.6','.8','1'])
    for r_ in (0,2):ax[r_,i].set_yticks([0,.2,.4,.6,.8,1]);ax[r_,i].set_yticklabels(['0','0.2','0.4','0.6','0.8','1'])
    ax[1,i].set_yticks([.8,.85,.9,.95,1]);ax[1,i].set_yticklabels(['0.8','','0.9','','1'])
    for x_ in ax[:,i]:x_.grid(alpha=.25)
    if i>0:
        for r in range(3):ax[r,i].tick_params(labelleft=False)
fig.tight_layout(w_pad=0.6,h_pad=1.2);fig.savefig('fig_opt_%s.png'%SUB)
