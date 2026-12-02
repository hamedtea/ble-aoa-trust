import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Inter','font.size':12,'axes.titlesize':13,'axes.labelsize':12,'xtick.labelsize':10,'ytick.labelsize':10})
z=np.load('pk.npz');d=np.load('opt_mixed_lopo.npz');xh=d['XH_A'];yh=d['YH_A']
G={k:np.load('gated_%s_lopo.npz'%k) for k in('los','nlos','mixed')};u=G['mixed']['use'];err=10*G['mixed']['ERR']
los=z['los'].astype(bool);gx,gy=z['gx'],z['gy'];tx,ty=z['tx'],z['ty'];anc=z['anc']
GT='#2E7D32';RD='#D32F2F';TL='#1F6F78'
AX={2:('.102',(1.763,0)),3:('.103',(0,0)),4:('.104',(0,1.763)),6:('.106',(1.763,1.763))}
M={0:0.0,1:0.839,2:1.763};fm=lambda v:('0' if v==0 else '%.3f'%v)
order=[(0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)]
W=2.0
def panel(ax,p,ch):
    a,b=p;key={True:'los',False:'nlos',None:'mixed'}[ch];g=G[key];tr=g['V'];m=g['use']&(gx==a)&(gy==b);cx,cy=M[a],M[b]
    ax.plot([0,1.763,1.763,0,0],[0,0,1.763,1.763,0],'-',color='gray',lw=1.2,zorder=1)
    ax.set_xlim(cx-W,cx+W);ax.set_ylim(cy-W,cy+W);ax.set_aspect('equal');ax.grid(alpha=.25)
    ax.set_xticks([int(np.ceil(cx-W)),int(np.floor(cx+W))] if False else np.arange(np.ceil(cx-W),np.floor(cx+W)+1));ax.set_yticks(np.arange(np.ceil(cy-W),np.floor(cy+W)+1))
    if m.sum()==0:
        ax.text(0.5,0.5,'no data',transform=ax.transAxes,ha='center',va='center',fontsize=14,color='gray');ax.set_title('NLOS\nno NLOS packets\n',fontsize=10);return
    ancs=sorted(set(anc[m]))
    for t,col,zo in((False,RD,2),(True,GT,3)):
        for k,ca in enumerate(ancs):
            mm=m&(tr==t)&(anc==ca);ax.scatter(xh[mm],yh[mm],s=14,c=col,alpha=.55,edgecolors='none' if k==0 else 'k',linewidths=.3,marker='o' if k==0 else 's',zorder=zo)
    for ca in ancs:
        nm,(ax_,ay_)=AX[ca];ax.plot(ax_,ay_,'^',color=TL,ms=16,mec='w',mew=1,zorder=5);ax.text(ax_,ay_-0.33 if ay_==0 else ay_+0.2,nm,color=TL,fontsize=11,ha='center',zorder=6)
    ax.plot(cx,cy,'*',color='k',ms=16,mec='w',mew=1,zorder=7)
    mv=(np.median(err[m&tr]) if (m&tr).sum() else float('nan'))
    ax.set_title('%s\nn=%d · %.0f%% valid\nmedian %.1f dm (valid: %s)'%({True:'LOS',False:'NLOS',None:'Mixed'}[ch],m.sum(),100*tr[m].mean(),np.median(err[m]),'–' if np.isnan(mv) else '%.1f'%mv),fontsize=10)
pages=[order[:4],order[4:]]
with PdfPages('fig_pairs_gated.pdf') as pdf:
    for pi,rows in enumerate(pages):
        fig,axs=plt.subplots(4,3,figsize=(8.27,11.0))
        for r,p in enumerate(rows):
            for c,ch in enumerate((True,False,None)):
                panel(axs[r,c],p,ch)
            a,b=p;al=sorted({AX[c_][0] for c_ in set(anc[u&(gx==a)&(gy==b)])})
            axs[r,0].set_ylabel('tag (%s, %s) m\nanchor %s\ny (m)'%(fm(M[a]),fm(M[b]),' + '.join(al)),fontsize=11.5)
            axs[r,1].tick_params(labelleft=False);axs[r,2].tick_params(labelleft=False)
        for c in range(3):axs[3,c].set_xlabel('x (m)')
        leg=[Line2D([],[],marker='o',ls='',color=GT,label='valid'),Line2D([],[],marker='o',ls='',color=RD,label='not valid'),Line2D([],[],marker='*',ls='',color='k',ms=13,label='true tag position'),Line2D([],[],marker='^',ls='',color=TL,ms=11,label='anchor foot'),Line2D([],[],marker='s',ls='',color='gray',mec='k',label='square: anchor .106 at (1.763, 1.763) m')]
        fig.legend(handles=leg,loc='lower center',ncol=5,frameon=False,fontsize=10.5,bbox_to_anchor=(0.5,0.0),columnspacing=1.0,handletextpad=.3)
        fig.suptitle('Valid and not valid estimates around each tag position (LOPO, gated scenario) — page %d of 2'%(pi+1),fontsize=13,y=0.995)
        fig.tight_layout(rect=(0,0.03,1,0.985),h_pad=0.9,w_pad=0.1);pdf.savefig(fig);fig.savefig('fig_pairs_gated_p%d.png'%(pi+1),dpi=110);plt.close(fig)
print('ok')
