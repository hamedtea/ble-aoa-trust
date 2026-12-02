import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Inter','font.size':13})
z=np.load('pk.npz');d=np.load('opt_mixed_lopo.npz');u=d['use'];P=d['P_A'];T=d['T_A'];err=d['ERR'];ql=d['QL'];xh=d['XH_A'];yh=d['YH_A']
los=z['los'].astype(bool);gx,gy=z['gx'],z['gy'];good=err<=ql;trusted=P>=T
M={0:0.0,1:0.839,2:1.763}
fm=lambda v:('0' if v==0 else '%.3f'%v)
AX={'.102':(1.763,0),'.103':(0,0),'.104':(0,1.763),'.106':(1.763,1.763)};anc=z['anc'];AN={2:'.102',3:'.103',4:'.104',6:'.106'}
fig,axs=plt.subplots(4,4,figsize=(14.4,14.4),dpi=100)
for r,(grp,lo) in enumerate((([(0,0),(0,1),(0,2),(1,0)],True),([(0,0),(0,1),(0,2),(1,0)],False),([(1,2),(2,0),(2,1),(2,2)],True),([(1,2),(2,0),(2,1),(2,2)],False))):
    for c,(a,b) in enumerate(grp):
        ax=axs[r,c];m=u&(gx==a)&(gy==b)&(los==lo)
        ax.set_xlim(-1.2,3.2);ax.set_ylim(-1.2,3.2);ax.set_aspect('equal');ax.grid(alpha=.25);ax.set_xticks([-1,0,1,2,3]);ax.set_yticks([-1,0,1,2,3])
        ax.plot([0,1.763,1.763,0,0],[0,0,1.763,1.763,0],'k-',lw=1.6)
        t='(%s, %s) m, %s'%(fm(M[a]),fm(M[b]),'LOS' if lo else 'NLOS')
        if m.sum()==0:ax.set_title(t+'\nno data',fontsize=12.5);continue
        for tr,col in((False,'#D32F2F'),(True,'#2E7D32')):
            mm=m&(trusted==tr);ax.scatter(xh[mm],yh[mm],s=16,c=col,alpha=.7,edgecolors='none')
        for ca in set(anc[m]):ax.plot(*AX[AN[ca]],'^',color='#1F6F78',ms=12)
        ax.plot(z['tx'][m][0],z['ty'][m][0],'k*',ms=18)
        ax.set_title('%s\nmedian %.2f m, trusted %.0f%%, precision %.0f%%'%(t,np.median(err[m]),100*trusted[m].mean(),100*good[m&trusted].mean() if (m&trusted).sum() else 0),fontsize=11.5)
leg=[Line2D([],[],marker='o',ls='',color='#2E7D32',label='trusted'),Line2D([],[],marker='o',ls='',color='#D32F2F',label='not trusted'),Line2D([],[],marker='*',ls='',color='k',ms=14,label='true tag position'),Line2D([],[],marker='^',ls='',color='#1F6F78',ms=11,label='anchor foot')]
fig.legend(handles=leg,loc='upper center',ncol=4,bbox_to_anchor=(0.5,0.975),fontsize=14,frameon=True)
plt.tight_layout(rect=(0,0,1,0.95));plt.savefig('fig38_map.png',dpi=100);plt.close();print('ok')
