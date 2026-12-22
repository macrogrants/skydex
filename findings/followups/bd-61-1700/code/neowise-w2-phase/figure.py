"""Run in this directory to regenerate the descriptive matched-frame comparison."""
from pathlib import Path
import sys,os
folder=Path(__file__).resolve().parent
os.chdir(folder)
sys.path.insert(0,str(folder))
from analyze import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
matplotlib.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'font.size':11})
a,b=map(read,CENTERS)
u,v,dx,dy=paired(cut(a,mask(a)),cut(b,mask(b)))
sel=(u['w2sat']==0)&(v['w2sat']==0)&(u['qual_frame']==10)&(v['qual_frame']==10)
u,v=cut(u,sel),cut(v,sel)
fig,ax=plt.subplots(2,1,figsize=(10.4,6.6))
fig.subplots_adjust(left=.117,right=.952,top=.79,bottom=.215,hspace=.27)
ink='#15293e'
fig.text(.043,.934,'Twice per orbit in the infrared',fontsize=20,color=ink,weight='bold')
fig.text(.043,.886,'NEOWISE W2  •  827 matched exposures outside eclipse  •  2014–2024',fontsize=12,color='#415768')
fig.text(.043,.50,'Residual W2 magnitude (mmag)',ha='center',va='center',rotation=90,color=ink)
for n,(t,c,name) in enumerate([(u,'#036c74','BD+61 1700'),(v,'#8d491f','TIC 219807735  ·  comparison')]):
    x=ax[n]
    z=((t['bjd']-E)/P)%1
    ok=np.minimum(np.minimum(z,1-z),abs(z-.5005))>=.06
    assert ok.sum()==827
    p=z[ok]
    X,g,stats=regress(t,exc=.06)
    k=np.linalg.lstsq(X[:,:-1],X[:,-1],rcond=None)[0]
    R=X[:,-1]-X[:,:-1]@k
    y=R+k[2]*np.cos(4*np.pi*p)+k[3]*np.sin(4*np.pi*p)
    x.set_ylim(121,-121)
    x.set_xlim(0,1)
    x.axhline(0,color='#bcc7ce',lw=.9)
    for lo,hi in [(0,.06),(.4405,.5605),(.94,1)]:
        x.axvspan(lo,hi,color='#ebeff1')
    x.scatter(p,y,s=10,fc=c,ec='none',alpha=.21,clip_on=True)
    if n:
        out=y< -121
        assert out.sum()==2
        x.scatter(p[out],np.full(2,-111.),marker='^',s=36,c=c)
    for lo,hi in [(.06,.4405),(.5605,.94)]:
        grid=np.linspace(lo,hi,100)
        x.plot(grid,k[2]*np.cos(4*np.pi*grid)+k[3]*np.sin(4*np.pi*grid),color=c,lw=2.5)
    x.text(0,1.04,name,color=ink,weight='bold',transform=x.transAxes)
    x.text(1,1.04,'Cosine coefficient  %+.2f mmag'%k[2],color=c,weight='bold',transform=x.transAxes,ha='right')
    x.set_yticks([-80,0,80])
    x.set_xticks([0,.25,.5,.75,1])
    x.tick_params(axis='both',length=0,pad=6,labelcolor='#46596b')
    if n==0:x.set_xticklabels([])
    print(n,min(y),max(y))
ax[1].set_xlabel('Orbital phase from the TESS ephemeris',color=ink,labelpad=8)
fig.text(.043,.075,'Dots show measurements after subtracting fitted visit offsets and the orbital fundamental.',color=ink,fontsize=10)
fig.text(.043,.044,'Lines show the fitted second harmonic. Gray regions mark excluded phases. Brighter points are higher.',color=ink,fontsize=10)
fig.text(.043,.013,'Triangles mark two comparison measurements beyond the axis (−299 and −250 mmag). Both enter the fit.',color=ink,fontsize=10)
fig.savefig(folder/'NEOWISE.webp',dpi=145,pil_kwargs={'quality':90})
