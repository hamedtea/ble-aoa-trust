import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Inter','font.size':19,'axes.labelsize':19,'axes.titlesize':20,'xtick.labelsize':17,'ytick.labelsize':17,'legend.fontsize':17})
z=np.load('pk.npz');d=np.load('opt_mixed_lopo.npz');u=d['use'];P=d['P_A'];T=d['T_A'];err=10*d['ERR'];ql=10*d['QL']
ex=10*(d['XH_A']-z['tx']);ey=10*(d['YH_A']-z['ty']);los=z['los'].astype(bool);gx,gy=z['gx'],z['gy'];tr=P>=T
M={0:0.0,1:0.839,2:1.763};pos=gx*3+gy
GT='#2E7D32';RD='#D32F2F';CL='#1F6F78';CN='#E08A00'
fig=plt.figure(figsize=(14.4,14.4),dpi=100);gs=GridSpec(2,2,hspace=0.30,wspace=0.02,left=0.17,right=0.92,top=0.925,bottom=0.33);gb=GridSpec(1,2,wspace=0.28,left=0.09,right=0.98,top=0.235,bottom=0.075)
L=36
for r,(ch,nm) in enumerate(((True,'LOS'),(False,'NLOS'))):
    for c,(t,tn,col) in enumerate(((True,'trusted',GT),(False,'not trusted',RD))):
        ax=fig.add_subplot(gs[r,c]);m=u&(los==ch)&(tr==t)
        for rad in (10,20):
            ax.add_patch(plt.Circle((0,0),rad,fill=False,ls='--',lw=1.2,color='gray'));ax.text(rad*0.71,rad*0.71,'%d dm'%rad,color='dimgray',fontsize=14,ha='left',va='bottom',bbox=dict(fc='w',ec='none',alpha=.75,pad=1))
        ax.scatter(ex[m],ey[m],s=16,c=col,alpha=.45,edgecolors='none')
        ax.plot(0,0,'k*',ms=20,mec='w',mew=1)
        ax.set_xlim(-L,L);ax.set_ylim(-L,L);ax.set_aspect('equal');ax.grid(alpha=.25);ax.set_xticks([-30,-20,-10,0,10,20,30]);ax.set_yticks([-30,-20,-10,0,10,20,30])
        ax.set_title('%s, %s  (n=%d)'%(nm,tn,m.sum()),color=col if False else 'black')
        ax.text(0.03,0.04,'median %.1f dm\n95th %.1f dm'%(np.median(err[m]),np.percentile(err[m],95)),transform=ax.transAxes,fontsize=16.5,va='bottom',bbox=dict(fc='w',ec='none',alpha=.8))
        if c==0:ax.set_ylabel('y error (dm)')
        else:ax.tick_params(labelleft=False)
        if r==1:ax.set_xlabel('x error (dm)')
        else:ax.tick_params(labelbottom=False)
order=[(0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)]
fm=lambda v:('0' if v==0 else '%.2f'%v if v!=1.763 else '1.76')
a=fig.add_subplot(gb[0,0]);w=.38
for k,(ch,col,nm) in enumerate(((True,CL,'LOS'),(False,CN,'NLOS'))):
    v=[]
    for (p,q) in order:
        m=u&(gx==p)&(gy==q)&(los==ch);v.append(100*tr[m].mean() if m.sum() else np.nan)
    a.bar(np.arange(8)+(k-.5)*w,v,w,color=col,label=nm)
a.set_xticks(range(8));a.set_xticklabels(['%s,%s'%(fm(M[p]),fm(M[q])) for p,q in order],rotation=50,ha='right',fontsize=14.5);a.set_ylim(0,135);a.set_yticks([0,25,50,75,100]);a.set_ylabel('trusted (%)');a.set_title('Share trusted per tag position (m)');a.legend(frameon=False,loc='upper left',ncol=2,fontsize=15);a.grid(alpha=.25,axis='y')
a=fig.add_subplot(gb[0,1]);w=.36;xs=np.arange(2)
for k,(t,col,nm) in enumerate(((True,GT,'trusted'),(False,RD,'not trusted'))):
    med=[np.median(err[u&(los==ch)&(tr==t)]) for ch in (True,False)];p95=[np.percentile(err[u&(los==ch)&(tr==t)],95) for ch in (True,False)]
    a.bar(xs+(k-.5)*w,med,w,color=col,label=nm+' (median)')
    a.plot(xs+(k-.5)*w,p95,'kv',ms=11,label='95th percentile' if k==0 else None)
a.set_xticks(xs);a.set_xticklabels(['LOS','NLOS']);a.set_ylabel('position error (dm)');a.set_title('Median and 95th percentile');a.legend(frameon=False,loc='upper left',fontsize=14.5);a.grid(alpha=.25,axis='y');a.set_ylim(0,58)
fig.suptitle('Position error of the estimates (star = true position; mixed set, LOPO, method A)',fontsize=21,y=0.985)
plt.savefig('fig38_map.png',dpi=100);plt.close();print('ok')
