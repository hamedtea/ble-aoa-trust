import json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Inter','font.size':15,'axes.labelsize':15,'axes.titlesize':16,'xtick.labelsize':13.5,'ytick.labelsize':14,'legend.fontsize':13.5,'axes.linewidth':1.1})
S=[('rand5','Random 5-fold'),('time5','Time-block 5-fold'),('lopo','LOPO')];R={s:json.load(open('sigma_ec_chi2c_%s.json'%s)) for s,_ in S}
C={'under':'#0072B2','cal':'#DDDDDD','over':'#D55E00'}
fig,axs=plt.subplots(1,3,figsize=(12,4.6),sharex=True,sharey=True)
for ax,(s,nm) in zip(axs,S):
    for k,sub in enumerate(('los','nlos','mixed')):
        r=R[s][sub];n=r['n'];y=2-k;x0=0
        for g in ('under','cal','over'):
            w=100*r[g]/n;ax.barh(y,w,left=x0,color=C[g],height=0.62,edgecolor='white',linewidth=0.8)
            if g!='cal':
                if w>=12:ax.text(x0+w/2,y,'%d'%r[g],ha='center',va='center',color='white',fontsize=13,fontweight='bold')
                else:ax.text(0 if g=='under' else 100,y+0.36,'%d'%r[g],ha='left' if g=='under' else 'right',va='bottom',color=C[g],fontsize=13,fontweight='bold')
            x0+=w
    ax.set_title(nm);ax.set_xlim(0,100);ax.set_xlabel('share of estimates (%)');ax.set_xticks([0,25,50,75,100])
    ax.set_yticks([2,1,0]);ax.set_yticklabels(['LOS\n(%d)'%R[s]['los']['n'],'NLOS\n(%d)'%R[s]['nlos']['n'],'mixed\n(%d)'%R[s]['mixed']['n']]);ax.set_ylim(-0.6,2.75)
    ax.spines[['top','right']].set_visible(False)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=C['under'],label=r'underconfident ($\zeta<1/\tau_\zeta$)'),Patch(color=C['cal'],label='calibrated'),Patch(color=C['over'],label=r'overconfident ($\zeta>\tau_\zeta$)')],loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(0.5,1.02))
fig.tight_layout(rect=(0,0,1,0.93),w_pad=1.2);fig.savefig('fig_sigma_ec.png',dpi=150);print('ok')
