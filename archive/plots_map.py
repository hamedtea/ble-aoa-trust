import numpy as np,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams['font.family']='Inter'
z=np.load('pk.npz');f=np.load('flags.npz');sel=f['sel'];err=f['err'];P=f['P'];K_=1.959964/1.644854;sfl=np.where(f['rho']>K_,'over',np.where(f['rho']<1/K_,'under','cal'));tf=f['tf'];xh=f['xh'];yh=f['yh']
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
plt.tight_layout(rect=(0,0,1,0.935));plt.savefig('fig38_map.png',dpi=100);plt.close()
