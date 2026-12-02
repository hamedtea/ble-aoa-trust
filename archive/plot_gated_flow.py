# Figure 41: flow chart of the gated best-case scenario (idea, not computed)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
plt.rcParams.update({'font.family':'Inter','font.size':11.5})
B='#0072B2';O='#D55E00';G='#009E73';GR='#6b6b6b'
fig,ax=plt.subplots(figsize=(11.5,6.4));ax.set_xlim(-1.5,101.5);ax.set_ylim(0,60);ax.axis('off')
def box(x,y,w,h,txt,fc,ec,tc='black',fs=11.5,bold=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.25,rounding_size=1.2',fc=fc,ec=ec,lw=1.5))
    ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs,color=tc,fontweight='bold' if bold else 'normal',linespacing=1.25)
def arr(x0,y0,x1,y1,c='#333',ls='-'):
    ax.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='-|>',mutation_scale=14,color=c,lw=1.6,linestyle=ls,shrinkA=0,shrinkB=0))
# titles
ax.text(0,58.3,'Training phase  (training positions only, inner folds)',fontsize=12.5,fontweight='bold',color=B)
ax.text(0,38.7,'Test phase  (every tag–anchor packet, nothing about the true error is used)',fontsize=12.5,fontweight='bold',color=B)
# training boxes
box(0,48,30,8,'1  Fit estimator, σ scale (A),\ntrust model with t*, κ of σ-EC','#e8f1f8',B)
box(35,48,30,8,'2  Conformal bound q̂ (90%)\nof the errors of the gated\ninner packets','#e8f1f8',B)
box(69.5,48,30,8,'3  Check q̂ ≤ τ_req\n(acceptable error); if not,\ntighten the gates','#e8f1f8',B)
arr(30.4,52,34.6,52);arr(65.4,52,69.6,52)
# test row
y=27;h=8.6
box(0,y,13,h,'Packet\n(tag–anchor)','white',GR)
box(17,y,15,h,'Estimate p̂\nand bound b','white',GR)
gx=[37,58,79]
gt=['Gate 1\nbound b ≤ τ_req ?','Gate 2\ntrusted, P ≥ t* ?','Gate 3\nσ-EC: not\noverconfident ?']
for x,t in zip(gx,gt):box(x,y,17,h,t,'#e8f1f8',B,bold=False)
arr(13.4,y+h/2,16.6,y+h/2);arr(32.4,y+h/2,36.6,y+h/2)
arr(54.4,y+h/2,57.6,y+h/2);arr(75.4,y+h/2,78.6,y+h/2)
ax.text(55.9,y+h/2+1.4,'yes',fontsize=10,color=G,ha='center');ax.text(76.9,y+h/2+1.4,'yes',fontsize=10,color=G,ha='center');ax.text(34.5,y+h/2+1.4,'',fontsize=10)
# valid
box(84,10.5,15.5,8.6,'VALID position\nwith its bound',"#e3f4ee",G,bold=True,fs=11)
arr(91.5,y-0.2,91.5,19.4,c=G)
ax.text(92.6,22.6,'yes',fontsize=10,color=G,ha='left')
ax.plot([81.5,81.5],[y-0.2,14.8],color=O,lw=1.6);arr(81.5,14.8,78.6,14.8,c=O)
ax.text(82.6,22.6,'no',fontsize=10,color=O,ha='left')
# reject boxes
box(34,10.5,44,8.6,'No valid position, with a reason code:\nbound too large · not trusted · overconfident','#fbe9dd',O)
for x in (45.5,66.5):
    arr(x,y-0.2,x,19.4,c=O)
    ax.text(x+1,22.6,'no',fontsize=10,color=O,ha='left')
# gate 1 no -> shared reject box
arr(45.5,y-0.2,45.5,19.4,c=O)
# evaluation
ax.add_patch(FancyBboxPatch((0,0.8),99.5,6.6,boxstyle='round,pad=0.25,rounding_size=1.2',fc='#f4f4f4',ec=GR,lw=1.3,linestyle='--'))
ax.text(50,4.1,'Evaluation only (outer fold, true error known):  yield · precision of the valid set vs 0.90 · coverage per tag position ·\nmedian and 95th-percentile error · gate combinations (each alone, pairs, all three)',ha='center',va='center',fontsize=11,color='#222',linespacing=1.3)
fig.savefig('fig_gated_flow.png',dpi=150,bbox_inches='tight',pad_inches=0.05);print('ok')
