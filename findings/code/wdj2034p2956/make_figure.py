"""The figure of the entry, from the files in this folder: uv run --with numpy,scipy,matplotlib,pillow python make_figure.py out.webp"""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
from check_lines import read, times, depths, wave, WINDOWS, NIGHTS
BLUE,ORANGE,AQUA,INK,MUTED,GRID='#257de0','#f47230','#00b894','#191919','#666666','#e4e4e4'
plt.rcParams.update({'font.size':12,'text.color':INK,'axes.labelcolor':MUTED,'xtick.color':MUTED,'ytick.color':MUTED,'axes.edgecolor':'#bbbbbb','axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#ffffff','axes.facecolor':'#ffffff'})
D=[read(f'j2034_blue_{n}.csv') for n in NIGHTS]; ph=[times(n)[1] for n in NIGHTS]
fig=plt.figure(figsize=(12.4,10.2)); gs=fig.add_gridspec(2,2,height_ratios=(1.5,1),hspace=.3,wspace=.16,left=.085,right=.98,top=.945,bottom=.065)
# spectra of the two halves of the cycle; every half of every night is divided by a smooth curve fitted to its line-free places
ed=np.arange(4000,5481,6.); x=ed[:-1]+3; FREE=[(4000,4040),(4175,4240),(4425,4690),(4950,4965),(5195,5290),(5400,5420),(5470,5480)]; half=[0,0]; wt=[0,0]
for (W,F,E),p in zip(D,ph):
    k=(W>4400)&(W<4700); sc=np.median(F[:,k],1)[:,None]; Y=F/sc; S=E/sc; med=np.median(Y,0); w=(abs(Y-med)<6*S)/S**2; i=np.digitize(W,ed)-1
    def binned(sel):
        y=np.full(len(x),np.nan); v=y.copy()
        for j in range(len(x)):
            q=w[sel][:,i==j]
            if q.size and q.sum()>0: v[j]=1/q.sum(); y[j]=(Y[sel][:,i==j]*q).sum()*v[j]
        return y,v
    for h,sel in enumerate((np.cos(2*np.pi*p)>0,np.cos(2*np.pi*p)<=0)):
        y,v=binned(sel); g=np.isfinite(y); f=g&np.any([(x>a)&(x<b) for a,b in FREE],0); c=np.polynomial.legendre.legfit((x[f]-4740)/740,y[f],4,w=1/np.sqrt(v[f])); s=np.polynomial.legendre.legval((x-4740)/740,c); half[h]=half[h]+np.where(g,y/s/v*s**2,0); wt[h]=wt[h]+np.where(g,s**2/v,0)
a=fig.add_subplot(gs[0,:]); a.grid(color=GRID,lw=.7); a.set_axisbelow(True)
for h,(col,lab) in enumerate(((ORANGE,'half of the cycle around maximum light'),(BLUE,'half of the cycle around minimum light'))): a.plot(x,half[h]/wt[h],color=col,lw=2,label=lab)
a.set_xlim(4000,5480); a.set_ylim(.70,1.10); a.set_xlabel('wavelength in vacuum (angstrom)'); a.set_ylabel('light over a smooth curve'); a.set_title('54 Keck spectra from three nights, averaged in two halves',loc='left',fontsize=13); a.legend(frameon=False,loc='lower right',ncol=1)
def bracket(z,y,up,text,col):
    a.plot([z[0],z[-1]],[y]*2,color=col,lw=1.2); [a.plot([q]*2,[y,y+up],color=col,lw=1.2) for q in z]; a.text(z[1],y-up*.7,text,ha='center',va='top' if up>0 else 'bottom',color=col)
# hydrogen in a field of 4 million gauss (our calculation, strength-weighted places; H delta: strongest parts); carbon in 5.25 (linear and estimated quadratic shift)
for n,z in (('H delta',(4040,4085,4102)),('H gamma',(4291,4333,4362)),('H beta',(4812,4859,4900))): bracket(z,.738,.014,n,INK)
for n,z in (('C I 4773',(4709,4769,4821)),('C I 5054',(4981,5049,5106)),('C I 5382',(5302,5378,5444))): bracket(z,1.058,-.014,n,MUTED)
# depth of H gamma and of a blank window over the cycle
for j,(w,t,lim) in enumerate((('H gamma','Depth of H gamma minus its average',(-.075,.075)),('blank near 4600','Control: a window without lines, 4590 to 4620 angstrom',(-.075,.075)))):
    b=fig.add_subplot(gs[1,j]); b.grid(color=GRID,lw=.7); b.set_axisbelow(True); L=[depths(*d,*WINDOWS[w]) for d in D]; c,_,_=wave(L,ph); u=np.linspace(0,2,200); b.plot(u,c[0]*np.cos(2*np.pi*u)+c[1]*np.sin(2*np.pi*u),color=INK,lw=1.6,zorder=3)
    for (d,e,_),p,n,m,col in zip(L,ph,NIGHTS,'os^',(BLUE,ORANGE,AQUA)):
        o=(d/e**2).sum()/(1/e**2).sum()
        for k in (0,1): b.errorbar(p+k,d-o,e,fmt=m,ms=6,color=col,mec='#ffffff',mew=.8,elinewidth=1,label=n if k==0 else None)
    b.set_xlim(0,2); b.set_ylim(*lim); b.set_title(t,loc='left',fontsize=13); b.set_xlabel('phase of the 428.574 s cycle (0 = brightest), repeated')
    if j==0: b.set_ylabel('deeper line: up'); b.legend(frameon=False,ncol=3,loc='upper left',columnspacing=1,handletextpad=.2)
out=sys.argv[1]; fig.savefig('tmp.png',dpi=100); im=Image.open('tmp.png').convert('RGB'); im.save(out,quality=82,method=6); print(im.size)
import os; os.remove('tmp.png')
