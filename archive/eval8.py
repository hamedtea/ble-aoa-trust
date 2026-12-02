import numpy as np
from scipy.stats import spearmanr
z=np.load('pk.npz');p=np.load('pred.npz');los=z['los'];deg=np.degrees
eaz=deg(p['az']-z['az']);eel=deg(p['el']-z['el']);e2=np.hypot(eaz,eel)
print('RFF 2D median LOS %.1f NLOS %.1f  (report 16.8 / 23.0)'%(np.median(e2[los]),np.median(e2[~los])))
v=p['v'];s2=lambda vv:deg(np.sqrt(vv)*np.sqrt(p['jaz']**2+p['jel']**2))
for nm,vv in(('raw',v),('A',p['vA']),('B',p['vB'])):
    sa=deg(np.sqrt(vv)*p['jaz']);se=deg(np.sqrt(vv)*p['jel']);s2d=np.hypot(sa,se)
    zz=(eaz/sa)**2+(eel/se)**2
    cov=(zz<=4.605).mean()
    print(nm,'median s2D LOS/NLOS %.1f/%.1f'%(np.median(s2d[los]),np.median(s2d[~los])),'C(0.9) LOS/NLOS/all %.2f/%.2f/%.2f'%((zz[los]<=4.605).mean(),(zz[~los]<=4.605).mean(),cov),'std z az/el(LOS) %.2f %.2f'%(np.std(eaz[los]/sa[los]),np.std(eel[los]/se[los])),'Spearman %.2f'%spearmanr(s2d,e2)[0])
print('report: raw 6.5/7.6, 0.25/0.18/0.21 ; A 23.7/27.5 0.95/0.91/0.93 ; B 18.1/26.2 0.84/0.86/0.85')
# constant baseline
pos=z['gx']*3+z['gy'];T=np.stack([-np.cos(z['el'])*np.sin(z['az']),np.sin(z['el'])],1);cb=np.zeros(len(pos))
for q in set(pos):
    m=pos==q;t=T[~m].mean(0);y,zc=t;x=np.sqrt(1-y*y-zc*zc);a=np.arctan2(-y,x);e=np.arcsin(zc)
    cb[m]=np.hypot(deg(a-z['az'][m]),deg(e-z['el'][m]))
print('constant baseline median %.1f (report 20.2)'%np.median(cb))
