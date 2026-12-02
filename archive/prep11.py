# Independent re-implementation: raw IQ -> phasors (Ch.3), true angles (Ch.2). Output: pk.npz
import pickle,numpy as np,pandas as pd
d=pickle.load(open('/tmp/dfs.pkl','rb'))
df=pd.concat([d['room_3000'],d['room_7000']],ignore_index=True)
df['x']=df['xy'].apply(lambda v:v.get('x'));df['y']=df['xy'].apply(lambda v:v.get('y'))
df=df[df.y.notna()&(df.x!=3)&(df.y!=3)].reset_index(drop=True)
print(len(df),df.setup_type.value_counts().to_dict())
DEL={0:0.0,1:-0.161,2:-0.237}
ANC={2:(2,0),3:(0,0),4:(0,2),6:(2,2)}          # nominal grid of anchors .102 .103 .104 .106
h=2.6
# switching pattern (Table 3): sample index -> (antenna 0..7, pol 0=V 1=H)
def frame_fwd(s):return [s+i for i in range(8)]            # A1..A8
def frame_rev(s):return [s]+[s+1+i for i in range(7)]      # A1,A8,...,A2  -> antennas 0,7,6,..,1
rev_ant=[0,7,6,5,4,3,2,1]
S=[[[] for _ in range(8)] for _ in range(2)]
for pol,(f0,f1) in {0:(8,17),1:(26,35)}.items():
    for base in (0,36):
        for i in range(8):S[pol][i].append(f0+base+i)
        for j,a in enumerate(rev_ant):S[pol][a].append(f1+base+j)
for p in (0,1):
    for k in range(8):assert len(S[p][k])==4
PAIRS=[(8,16),(17,25),(44,52),(53,61),(26,34),(35,43),(62,70),(71,79)]
X=np.stack(df.iq_samples.values)                      # N x 82 complex
n=np.arange(82)
om=np.angle(sum(X[:,b]*np.conj(X[:,a]) for a,b in PAIRS))/8
Y=X*np.exp(-1j*om[:,None]*n[None,:])
Q=np.zeros((len(df),2,8),complex)
for p in (0,1):
    c=np.stack([Y[:,S[p][k]].mean(1) for k in range(8)],1)
    c=c/np.abs(c)
    Q[:,p,:]=c/c[:,:1]
print('omega mean/std',om.mean(),om.std())
ch=df.ch.values;fc=np.where(ch<=10,2404+2*ch,2428+2*(ch-11))*1e6;lam=299792458/fc
tx=np.array([x+DEL[int(x)] for x in df.x]);ty=np.array([y+DEL[int(y)] for y in df.y])
ax=np.array([ANC[a][0]+DEL[ANC[a][0]] for a in df.ap_ip]);ay=np.array([ANC[a][1]+DEL[ANC[a][1]] for a in df.ap_ip])
dx=ax-tx;dy=ay-ty;L=np.sqrt(dx**2+dy**2+h**2)
az=np.arctan2(dx,h);el=np.arcsin(dy/L)
np.savez('pk.npz',Q=Q,lam=lam,anc=df.ap_ip.values,gx=df.x.values.astype(int),gy=df.y.values.astype(int),tx=tx,ty=ty,ax=ax,ay=ay,az=az,el=el,los=(df.setup_type=='LOS').values,rssi=df.rssi.values,om=om,ch=ch,
         est_raw=np.stack(df.est_raw.values))
