"""Draws the figure from sample_1.csv and sample_2.csv: python make_figure.py OUT.png. Needs numpy and matplotlib."""
import csv,os,sys,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.lines import Line2D; from matplotlib.patches import Patch; from braking import spin,Table
D=os.path.dirname(os.path.abspath(__file__)); load=lambda f:list(csv.DictReader(open(os.path.join(D,f))))
one=load('sample_1.csv'); ids={r['gaia_dr4'] for r in one}; new=[r for r in load('sample_2.csv') if r['gaia_dr4'] not in ids and float(r['abs_G'])>4.4]
V=lambda s:np.array([[float(r[k]) for k in ('host_mass','age_myr','period_d')]+[float(r['eclipsing']=='1' or r['wd_neighbour_arcsec']!='')] for r in s]); one,new=V(one),V(new); al=np.r_[one,new]
S=(.1,.15,.2,.25,.3,.4,.5,.6,.8,1.,1.2,1.4,1.6,2.); L={(c,p):Table(p,chi=c) for c in (10.,14.) for p in S}     # starting periods tried, days
INK,SEC,GRID,BLUE,ORANGE,BAND='#191919','#666666','#e6e6e6','#257de0','#f47230','#d2d2d2'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.edgecolor':'#bbbbbb','text.color':INK,'axes.labelcolor':SEC,'xtick.color':SEC,'ytick.color':SEC})
f,A=plt.subplots(1,3,figsize=(13,6.3),sharey=True,facecolor='white'); t=np.geomspace(1.5,900,120)
for a,(lo,hi,name) in zip(A,((.3,.65,'Under 0.65 Suns'),(.65,.85,'0.65 to 0.85 Suns'),(.85,1.1,'0.85 to 1.04 Suns'))):
    q=lambda s:s[(s[:,0]>=lo)&(s[:,0]<hi)]; x,y,z=q(one),q(new),q(al); m=np.median(z[:,0]); a.grid(True,color=GRID,lw=.8); a.set_axisbelow(True)
    P=[min(S,key=lambda p:np.mean(np.log10(z[:,2]/L[c,p](z[:,0],z[:,1]))**2)) for c in (10.,14.)]; c1,c2=[spin(m,t,p,chi=c) for p,c in zip(P,(10.,14.))]       # the start that leaves the least scatter
    a.fill_between(t,np.minimum(c1,c2),np.maximum(c1,c2),color=BAND,lw=0,zorder=1); a.plot(t,c1,color='#9a9a9a',lw=1.5,zorder=1); a.plot(t,c2,color='#9a9a9a',lw=1.5,zorder=1)
    
    for k,c,o in ((y,ORANGE,2),(x,BLUE,3)):                                   # open: listed as a double star, or a white-dwarf-like source within 3 arcsec
        e=k[:,3]>0; a.scatter(k[~e,1],k[~e,2],s=44,color=c,edgecolor='white',linewidth=1,zorder=o); a.scatter(k[e,1],k[e,2],s=40,facecolor='white',edgecolor=c,linewidth=1.8,zorder=o+.5)
    w=[z[(z[:,1]>=b)&(z[:,1]<c)] for b,c in ((1.5,30),(30,100),(100,200),(200,300),(300,900))]; X,Y=np.array([np.median(k[:,1:3],0) for k in w if len(k)>=5]).T
    a.plot(X,Y,color='white',lw=5,zorder=4); a.plot(X,Y,color=INK,lw=2,marker='s',ms=9,mec='white',mew=1.5,zorder=5)
    a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(1.5,900); a.set_ylim(.1,30); a.set_xticks([3,10,30,100,300]); a.set_xticklabels(['3','10','30','100','300']); a.set_yticks([.1,.3,1,3,10,30]); a.set_yticklabels(['0.1','0.3','1','3','10','30']); a.minorticks_off(); a.set_title(f'{name} ({len(z)} stars)',loc='left',fontsize=13,color=INK)
    a.text(.03,.95,f'braking law: fitted start\n{min(P):g} to {max(P):g} days',transform=a.transAxes,va='top',fontsize=11,color=SEC)
    for s in ('top','right'): a.spines[s].set_visible(False)
    print(name,len(x),len(y),'open:',int(z[:,3].sum()),'fitted starts (chi 10, 14):',P,'not shown (younger than 1.5 Myr):',int((z[:,1]<1.5).sum()),'outside 0.1 to 30 d:',int(((z[:,2]<.1)|(z[:,2]>30)).sum()))
A[1].set_xlabel('Age of the white dwarf since it formed, million years'); A[0].set_ylabel('Rotation period of the ordinary star, days')
f.legend(handles=[Line2D([],[],marker='o',ls='',ms=8,color=BLUE,label='first analysis (266 stars)'),Line2D([],[],marker='o',ls='',ms=8,color=ORANGE,label='only in the second analysis (221 stars)'),Line2D([],[],marker='o',ls='',ms=8,mfc='white',mec=SEC,mew=1.8,label='open: possible third star'),Line2D([],[],color=INK,lw=2,marker='s',ms=8,label='medians of all dots, in five steps of age'),Patch(facecolor=BAND,edgecolor='#9a9a9a',label='braking law, start fitted to the dots')],loc='lower left',bbox_to_anchor=(.05,0),ncol=3,frameon=False,columnspacing=2.2,fontsize=12)
f.tight_layout(rect=(0,.12,1,1)); f.savefig(sys.argv[1],dpi=110)
