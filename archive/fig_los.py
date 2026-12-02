import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.family']='Inter';plt.rcParams['font.size']=10
S=[('rand5','Random 5-fold'),('time5','Time-block 5-fold'),('lopo','Leave-one-position-out')]
C={'A':'#0072B2','B':'#CC0066'};L={'A':'A: global scale','B':'B: learned'}
fig,ax=plt.subplots(3,3,figsize=(15,13),dpi=100)
for i,(k,nm) in enumerate(S):
    d=np.load('los_%s.npz'%k);u=d['use'];e=d['ERR'][u];ok=e<=1.2;g=np.quantile(e,.79);good=e<=g
    a=ax[0,i];a.plot([0,1],[0,1],'k--',lw=1)
    for m in 'AB':
        p=d['P_'+m][u];q=np.quantile(p,np.linspace(0,1,9));b=np.clip(np.searchsorted(q,p,side='right')-1,0,7)
        xs=[p[b==j].mean() for j in range(8)];ys=[ok[b==j].mean() for j in range(8)]
        a.plot(xs,ys,'o-',color=C[m],lw=2,label=L[m])
    a.axhline(ok.mean(),color='gray',ls=':');a.text(.02,ok.mean()+.015,'all LOS: %.1f%%'%(100*ok.mean()),color='gray',fontsize=9)
    a.axvline(.9,color='green',ls=':');a.axvline(.5,color='red',ls=':');a.set_xlim(0,1.02);a.set_ylim(0,1.05)
    a.set_title(nm+': LOS reliability');a.set_xlabel('trust score P');a.set_ylabel('observed share within 1.2 m');a.legend(frameon=False,loc='lower right')
    a=ax[1,i]
    for m in 'AB':
        p=d['P_'+m][u];th=np.unique(np.quantile(p,np.linspace(0,.995,200)))
        pr=[good[p>=t].mean() for t in th];rc=[good[p>=t].sum()/good.sum() for t in th]
        a.plot(rc,pr,color=C[m],lw=2,label=L[m])
        for t,mk in((0.9,'o'),(0.5,'s')):
            if (p>=t).sum():a.plot(good[p>=t].sum()/good.sum(),good[p>=t].mean(),mk,color=C[m],ms=7,mfc='w' if mk=='s' else C[m])
    a.axhline(.79,color='gray',ls=':');a.set_ylim(.7,1.01);a.set_xlim(0,1.02)
    a.set_title('Precision–recall, good = error ≤ %.2f m (79%% quantile)'%g,fontsize=9.5);a.set_xlabel('recall');a.set_ylabel('precision');a.legend(frameon=False,loc='lower left',title='● P≥0.9   ○ P≥0.5',title_fontsize=8)
    a=ax[2,i];xs=np.sort(e);a.plot(xs,np.arange(1,len(xs)+1)/len(xs),'k--',lw=2,label='all LOS (n=%d)'%len(e))
    for m in 'AB':
        p=d['P_'+m][u];t=np.sort(e[p>=.9]);a.plot(t,np.arange(1,len(t)+1)/len(t),color=C[m],lw=2,label='%s trusted (n=%d)'%(m,len(t)))
        t=np.sort(e[p<.9]);a.plot(t,np.arange(1,len(t)+1)/len(t),color=C[m],lw=1.5,ls=':',label='%s not trusted (n=%d)'%(m,len(t)))
    a.axvline(1.2,color='k',ls=':',lw=1);a.set_xlim(0,3.5);a.set_title('Error CDF by flag (LOS)');a.set_xlabel('position error (m)');a.set_ylabel('CDF');a.legend(frameon=False,loc='lower right',fontsize=8.5)
    for x in ax[:,i]:x.grid(alpha=.25)
fig.tight_layout();fig.savefig('fig_los_AB.png');print('ok')
