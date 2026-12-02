import numpy as np,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams['font.family']='Inter'
z=np.load('pk.npz');f=np.load('flags.npz');sel=f['sel'];err=f['err'];P=f['P'];sfl=f['sflag'];tf=f['tf'];xh=f['xh'];yh=f['yh']
los=z['los'];gx,gy=z['gx'],z['gy'];y=err<=1.2;pos=gx*3+gy
M={0:0.0,1:0.839,2:1.763}
def lab(a,b):
    fm=lambda v:('0' if v==0 else '%.3f'%v)
    return '(%s, %s)'%(fm(M[a]),fm(M[b]))
ORDER=[(0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)]
ANC={(0,0):'.103',(0,1):'.103',(0,2):'.103',(1,0):'.102',(2,0):'.102',(1,2):'.104',(2,1):'.106',(2,2):'.106'}
AX={'.102':(1.763,0),'.103':(0,0),'.104':(0,1.763),'.106':(1.763,1.763)}
CT={'trusted':'#2E7D32','unc':'#E8A317','dont':'#D32F2F'};MK={'cal':'o','over':'s','under':'D'}
# ---------------- Fig 36
fig,axs=plt.subplots(4,4,figsize=(14.4,14.4),dpi=100)
panels=[]
for r,(grp,lo) in enumerate((([(0,0),(0,1),(0,2),(1,0)],True),([(0,0),(0,1),(0,2),(1,0)],False),([(1,2),(2,0),(2,1),(2,2)],True),([(1,2),(2,0),(2,1),(2,2)],False))):
    for c,(a,b) in enumerate(grp):
        ax=axs[r,c];m=sel&(gx==a)&(gy==b)&(los==lo)
        ax.set_xlim(-1.2,3.2);ax.set_ylim(-1.2,3.2);ax.set_aspect('equal');ax.grid(alpha=.25);ax.set_xticks(range(-1,4));ax.set_yticks([-1,-.5,0,.5,1,1.5,2,2.5,3])
        ax.plot([0,1.763,1.763,0,0],[0,0,1.763,1.763,0],'k-',lw=1.6)
        t='tag %s m, %s, anchor %s'%(lab(a,b),'LOS' if lo else 'NLOS',ANC[(a,b)])
        if m.sum()==0:
            ax.set_title(t+'\nno NLOS data',fontsize=8.5);ax.plot(*AX[ANC[(a,b)]],'^',color='#1F6F78',ms=11)
        else:
            for k in('trusted','unc','dont'):
                for s_,mk in MK.items():
                    mm=m&(tf==k)&(sfl==s_)
                    if mm.sum():ax.scatter(xh[mm],yh[mm],s=16 if mk=='o' else 30,marker=mk,c=CT[k],alpha=.75,edgecolors='k' if mk!='o' else 'none',linewidths=.4)
            ax.plot(*AX[ANC[(a,b)]],'^',color='#1F6F78',ms=11);ax.plot(z['tx'][m][0],z['ty'][m][0],'k*',ms=16)
            tr=(tf[m]=='trusted').mean();ov=(sfl[m]=='over').mean();un=(sfl[m]=='under').mean()
            ax.set_title('%s\nmedian error %.2f m, %.0f%% within 1.2 m\ntrusted %.0f%% · σ-EC over %.0f%% / under %.0f%%'%(t,np.median(err[m]),100*y[m].mean(),100*tr,100*ov,100*un),fontsize=8.5)
            panels.append((lab(a,b),lo,int(m.sum()),float(np.median(err[m])),float(100*y[m].mean()),float(100*tr),float(100*(sfl[m]=='cal').mean())))
leg=[Line2D([],[],marker='o',ls='',color=CT['trusted'],label='trusted'),Line2D([],[],marker='o',ls='',color=CT['unc'],label='uncertain'),Line2D([],[],marker='o',ls='',color=CT['dont'],label='do not trust'),Line2D([],[],marker='o',ls='',color='gray',mec='k',mew=.4,label='σ-EC calibrated'),Line2D([],[],marker='s',ls='',color='lightgray',mec='k',mew=.4,label='σ-EC overconfident'),Line2D([],[],marker='D',ls='',color='gray',mec='k',mew=.4,label='σ-EC underconfident')]
fig.legend(handles=leg,loc='upper center',ncol=6,bbox_to_anchor=(0.5,0.955),fontsize=10,frameon=True)
fig.suptitle('Single-anchor RFF estimates: colour = trust flag, marker = σ-EC flag; star = true tag, triangle = anchor, square = 1.763×1.763 m area',fontsize=12,y=0.985)
plt.tight_layout(rect=(0,0,1,0.935));plt.savefig('fig36_new.png',dpi=100);plt.close()
# ---------------- Fig 35
fig,axs=plt.subplots(2,2,figsize=(14.25,10.5),dpi=100)
a=axs[0,0];s_=sel;Ps=P[s_];ys=y[s_];o=np.argsort(Ps);bins=np.array_split(o,6)
a.plot([0,1],[0,1],'k--',lw=1.2);a.plot([Ps[b].mean() for b in bins],[ys[b].mean() for b in bins],'o-',color='#C2185B',lw=2.2,ms=9)
a.axvline(0.5,color='r',ls=':');a.axvline(0.9,color='g',ls=':');a.set_xlabel('trust score P');a.set_ylabel('observed share within 1.2 m');a.set_title('Trust flag: thresholds 0.9 (trusted) and 0.5 (do not trust)');a.grid(alpha=.3);a.set_xlim(-.03,1.03);a.set_ylim(-.03,1.05)
a=axs[0,1];w=0.28
for j,(k,lbl) in enumerate((('trusted','trusted'),('unc','uncertain'),('dont','do not trust'))):
    for i,(s2,colr,nm) in enumerate((('under','#00897B','underconfident'),('cal','#9E9E9E','calibrated'),('over','#E69F00','overconfident'))):
        m=sel&(tf==k)&(sfl==s2);x=j+(i-1)*w
        if m.sum()>=10:
            v=np.percentile(err[m],95);a.bar(x,v,w,color=colr,label=nm if j==0 else None);a.text(x,v+.05,'%.1f\nn=%d'%(v,m.sum()),ha='center',fontsize=9)
        else:a.text(x,.03,'n=%d'%m.sum(),ha='center',fontsize=9)
a.set_xticks([0,1,2]);a.set_xticklabels(['trusted','uncertain','do not trust']);a.set_ylabel('95th-percentile error (m)');a.set_ylim(0,3.6);a.legend(title='σ-EC flag',loc='upper left');a.set_title('Error by trust flag and σ-EC flag (bars with n<10 omitted)');a.grid(alpha=.3,axis='y')
a=axs[1,0];xs=np.arange(8);bot=np.zeros(8)
for s2,colr,nm in(('under','#00897B','underconfident'),('cal','#BDBDBD','calibrated'),('over','#E69F00','overconfident')):
    v=np.array([100*(sfl[sel&(gx==p)&(gy==q)]==s2).mean() for p,q in ORDER]);a.bar(xs,v,0.8,bottom=bot,color=colr,label=nm);bot+=v
a.set_xticks(xs);a.set_xticklabels([lab(p,q) for p,q in ORDER],rotation=30,ha='right',fontsize=9);a.set_ylabel('% of estimates');a.set_ylim(0,118);a.legend(ncol=3,loc='upper center');a.set_title('σ-EC flag per tag position (method A), positions (x, y) in m')
a=axs[1,1]
for k,col_,lbl in(('trusted','#2E7D32','trusted'),('unc','#E8A317','uncertain'),('dont','#D32F2F','do not trust')):
    e=np.sort(err[sel&(tf==k)]);a.plot(e,np.arange(1,len(e)+1)/len(e),color=col_,lw=2.4,label='%s (n=%d)'%(lbl,len(e)))
a.axvline(1.2,color='k',ls=':');a.set_xlim(0,4);a.set_ylim(-.03,1.05);a.set_xlabel('position error (m)');a.set_ylabel('CDF');a.set_title('Error CDF by trust flag');a.legend(loc='lower right');a.grid(alpha=.3)
plt.tight_layout();plt.savefig('fig35_new.png',dpi=100);plt.close()
json.dump(panels,open('panels.json','w'))
for r in panels:print(r)
