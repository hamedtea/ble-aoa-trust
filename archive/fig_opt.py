import sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.family']='Inter';plt.rcParams['font.size']=10
SUB=sys.argv[1];NM={'los':'LOS','nlos':'NLOS','mixed':'mixed LOS+NLOS'}[SUB]
S=[('rand5','Random 5-fold'),('time5','Time-block 5-fold'),('lopo','Leave-one-position-out')]
C={'A':'#0072B2','B':'#CC0066'};L={'A':'A: global scale','B':'B: learned'}
fig,ax=plt.subplots(3,3,figsize=(15,13.5),dpi=100)
for i,(k,nm) in enumerate(S):
    d=np.load('opt_%s_%s.npz'%(SUB,k));u=d['use'];e=d['ERR'][u];ql=d['QL'][u];good=e<=ql
    a=ax[0,i];a.plot([0,1],[0,1],'k--',lw=1)
    for m in 'AB':
        p=d['P_'+m][u];q=np.quantile(p,np.linspace(0,1,11));b=np.clip(np.searchsorted(q,p,side='right')-1,0,9)
        a.plot([p[b==j].mean() for j in range(10)],[good[b==j].mean() for j in range(10)],'o-',color=C[m],lw=2,label=L[m])
        th=d['th_'+m];a.axvspan(th.min(),th.max(),color=C[m],alpha=.12);a.axvline(np.median(th),color=C[m],lw=2,ls='--')
    a.axhline(good.mean(),color='gray',ls=':');a.set_xlim(0,1.02);a.set_ylim(0,1.05)
    a.set_title(nm+': reliability (good = error ≤ %.2f–%.2f m)'%(ql.min(),ql.max()),fontsize=9.5);a.set_xlabel('trust score P');a.set_ylabel('observed share good')
    a.legend(frameon=False,loc='lower right',title='dashed = selected threshold (median)\nband = range over folds',title_fontsize=8)
    a=ax[1,i]
    for m in 'AB':
        p=d['P_'+m][u];t_=d['T_'+m][u];grid=np.unique(np.quantile(p,np.linspace(0,.995,250)))
        a.plot([good[p>=t].sum()/good.sum() for t in grid],[good[p>=t].mean() for t in grid],color=C[m],lw=2,label=L[m])
        tr=p>=t_;a.plot(good[tr].sum()/good.sum(),good[tr].mean(),'*',color=C[m],ms=17,mec='k',label='%s selected: prec %.2f, recall %.2f'%(m,good[tr].mean(),good[tr].sum()/good.sum()))
    a.axhline(.9,color='k',ls=':',lw=1);a.axhline(good.mean(),color='gray',ls=':');a.set_ylim(.75,1.01);a.set_xlim(0,1.02)
    a.set_title('Precision–recall; target precision 0.90 (dotted)',fontsize=9.5);a.set_xlabel('recall');a.set_ylabel('precision');a.legend(frameon=False,loc='lower left',fontsize=8.5)
    a=ax[2,i];x=np.sort(e);a.plot(x,np.arange(1,len(x)+1)/len(x),'k--',lw=2,label='all %s (n=%d)'%(NM,len(x)))
    for m in 'AB':
        p=d['P_'+m][u];t_=d['T_'+m][u];tr=p>=t_
        for sel,ls,lab in((tr,'-','trusted'),(~tr,':','not trusted')):
            if sel.sum()>=30:
                x=np.sort(e[sel]);a.plot(np.r_[0,x],np.r_[0,np.arange(1,len(x)+1)/len(x)],color=C[m],ls=ls,lw=2 if ls=='-' else 1.6,label='%s %s (n=%d)'%(m,lab,sel.sum()))
    a.set_xlim(0,3.5);a.set_title('Error CDF by selected flag',fontsize=9.5);a.set_xlabel('position error (m)');a.set_ylabel('CDF');a.legend(frameon=False,loc='lower right',fontsize=8.5)
    for x_ in ax[:,i]:x_.grid(alpha=.25)
    for m in 'AB':print(k,m,'selected t median %.2f range %.2f–%.2f'%(np.median(d['th_'+m]),d['th_'+m].min(),d['th_'+m].max()))
fig.tight_layout();fig.savefig('fig_opt_%s.png'%SUB)
