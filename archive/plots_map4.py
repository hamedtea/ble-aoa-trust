import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Inter','font.size':19,'axes.labelsize':19,'axes.titlesize':21,'xtick.labelsize':17,'ytick.labelsize':17})
z=np.load('pk.npz');d=np.load('opt_mixed_lopo.npz');u=d['use'];P=d['P_A'];T=d['T_A'];xh=d['XH_A'];yh=d['YH_A']
los=z['los'].astype(bool);gx,gy=z['gx'],z['gy'];tr=P>=T;tx,ty=z['tx'],z['ty']
GT='#2E7D32';RD='#D32F2F';TL='#1F6F78'
AX={'.102':(1.763,0),'.103':(0,0),'.104':(0,1.763),'.106':(1.763,1.763)}
fig,axs=plt.subplots(1,2,figsize=(14.4,8.3),dpi=100)
for ax,(ch,nm) in zip(axs,((True,'LOS'),(False,'NLOS'))):
    m=u&(los==ch)
    ax.plot([0,1.763,1.763,0,0],[0,0,1.763,1.763,0],'-',color='k',lw=1.8,zorder=1)
    for t,col,zo in((False,RD,2),(True,GT,3)):
        mm=m&(tr==t);ax.scatter(xh[mm],yh[mm],s=15,c=col,alpha=.5,edgecolors='none',zorder=zo)
    for k,(a,b) in AX.items():
        ax.plot(a,b,'^',color=TL,ms=34,mec='w',mew=1.2,zorder=5);ax.text(a+(0.12 if a>0 else -0.12),b+(0.12 if b>0 else -0.2),k,fontsize=15,color=TL,ha='left' if a>0 else 'right',zorder=6)
    pos=sorted({(round(a,3),round(b,3)) for a,b in zip(tx[m],ty[m])})
    for (a,b) in pos:
        mp=m&(np.abs(tx-a)<1e-3)&(np.abs(ty-b)<1e-3)
        ax.plot(a,b,'*',color='k',ms=22,mec='w',mew=1.2,zorder=7)
        ax.text(a,b-0.26,'%.0f%%'%(100*tr[mp].mean()),fontsize=16,ha='center',va='top',fontweight='bold',bbox=dict(fc='w',ec='none',alpha=.8,pad=1),zorder=8)
    ax.set_xlim(-1.4,3.3);ax.set_ylim(-1.4,3.3);ax.set_aspect('equal');ax.grid(alpha=.25);ax.set_xticks([-1,0,1,2,3]);ax.set_yticks([-1,0,1,2,3]);ax.set_xlabel('x (m)')
    ax.set_title('%s: %d estimates, %.0f%% trusted'%(nm,m.sum(),100*tr[m].mean()))
axs[0].set_ylabel('y (m)');axs[1].tick_params(labelleft=False)
leg=[Line2D([],[],marker='o',ls='',color=GT,label='trusted'),Line2D([],[],marker='o',ls='',color=RD,label='not trusted'),Line2D([],[],marker='*',ls='',color='k',ms=15,label='true tag position (% trusted)'),Line2D([],[],marker='^',ls='',color=TL,ms=12,label='anchor')]
fig.legend(handles=leg,loc='lower center',ncol=4,frameon=False,fontsize=16.5,bbox_to_anchor=(0.5,0.005),columnspacing=1.4,handletextpad=.3)
fig.tight_layout(rect=(0,0.095,1,1),w_pad=0.5);fig.savefig('fig38_map.png',dpi=100);print('ok')
