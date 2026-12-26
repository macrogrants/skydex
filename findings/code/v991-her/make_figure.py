"""Draws the figure from the tables in this folder. Run: uv run --with numpy,pandas,matplotlib,pillow python make_figure.py OUT.webp"""
import sys,io,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
INK,SUB,GRID,BLUE,ORANGE,GREY='#191919','#666666','#e4e4e4','#257de0','#f47230','#b4b4b4'
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.edgecolor':'#bbbbbb','axes.labelcolor':SUB,'xtick.color':SUB,'ytick.color':SUB,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':10.5,'axes.titleweight':'bold','axes.titlelocation':'left'})
S=pd.read_csv('stars.csv').set_index('star'); C=[c for c in S.index if c!='v991']; yr=lambda jd: 2000+(np.asarray(jd)-2451545)/365.25; M=pd.read_csv('plates.csv'); M['yr']=yr(M.jd)
Q=pd.read_csv('giants19.csv').set_index('star'); G=C+list(Q.index)
BT=pd.concat([S.B_gaia[C],Q.b_est]).astype(float); lev=M[G].median(); L=np.polyfit(BT[G],lev,1)   # plate scale: a line through the 25 giants (B from Gaia)
def com(o): return (M[o]-lev[o]).where(M[o].notna().sum(axis=1)>=8).median(axis=1)
B=[(a,a+5) for a in range(1900,1950,5)]+[(1950,1954),(1965,1975),(1975,1980),(1980,1985),(1985,1990)]
def bins(d):
    o=[]
    for a,b in B:
        q=(M.yr>=a)&(M.yr<b)&d.notna()
        if q.sum()>=8: o.append((M.yr[q].median(),d[q].median(),1.2533*d[q].std()/q.sum()**.5))
    return np.array(o)
fig=plt.figure(figsize=(10,8.2),dpi=150); gs=fig.add_gridspec(2,2,height_ratios=[1.45,1],hspace=.36,wspace=.24,left=.09,right=.98,top=.95,bottom=.07); ax=fig.add_subplot(gs[0,:]); ax.grid(axis='y',color=GRID,lw=.8); ax.set_axisbelow(True)
for c in G: d=(M[c]-com([o for o in G if o!=c]))/L[0]; b=bins(d); ax.plot(b[:,0],b[:,1]-d[(M.yr>=1900)&(M.yr<1915)].median()-.9,color=GREY,lw=.8,alpha=.8)
d=(M.v991-com(G)-L[1])/L[0]-S.B_gaia.v991; b=bins(d); print('plates, B minus 2014-17:',b.round(2).tolist()); ax.errorbar(b[:,0],b[:,1],b[:,2],fmt='o',color=BLUE,ms=7,mec='white',mew=.8,lw=1.5,zorder=4)
V0=S.V_gaia.v991; h=pd.read_csv('hipparcos.csv'); hv=h.hp-(S.Hp-S.V_gaia)[C].mean()-V0; ax.plot(yr(h.jd),hv,'.',color=BLUE,ms=4,alpha=.35,mew=0); ax.plot(1991.5,np.median(hv),'D',color=BLUE,ms=8,mec='white',mew=.8,zorder=5)
a=pd.read_csv('asas3_yearly.csv'); ax.plot(a.year+.5,a.v_mean_of_wave-V0,'s',color=BLUE,ms=6,mec='white',mew=.8,zorder=4)
Z=pd.read_csv('bordeaux.csv').set_index('star'); x=Z.v_m-S.V_gaia; ax.errorbar(Z.mean_epoch.v991,x.v991-x.drop(['v991','hip91236','hip90168'],errors='ignore').mean(),Z.err.v991,fmt='p',color=BLUE,ms=8,mec='white',mew=.8,lw=1.5,zorder=4)
E=pd.read_csv('gaia_brightness.csv'); g0=E.g[E.year<2017.4].median(); y=E.groupby(np.floor(E.year)); ax.plot(y.year.median(),y.g.median()-g0,'^',color=BLUE,ms=7,mec='white',mew=.8,zorder=4)
ax.axhline(0,color=SUB,lw=1,ls=(0,(4,3))); ax.text(1903,.035,'level seen by Gaia in 2014-17',color=SUB,fontsize=9,va='top')
for x,y,s,ha in ((1932,.24,'Harvard plates (blue light)','left'),(1994.5,1.02,'Hipparcos\n1990-93','left'),(2008.5,.52,'ASAS-3','left'),(1997.6,.42,'Bordeaux\n1998.6','right'),(2018.8,-.07,'Gaia','left'),(1903,-1.34,'25 other giants on the same plates (shifted up)','left')): ax.text(x,y,s,ha=ha,color=INK,fontsize=9.5)
ax.set_ylim(1.45,-1.5); ax.set_xlim(1897,2025); ax.set_ylabel('magnitudes fainter than in 2014-17\n(fainter is lower)'); ax.set_title('V991 Her over 120 years')
ax=fig.add_subplot(gs[1,0]); ax.grid(axis='y',color=GRID,lw=.8); ax.set_axisbelow(True); P=20.18; k=(yr(h.jd)>=1991)&(yr(h.jd)<1992)
def fold(t,m,col,mk,lab):
    A=np.c_[np.ones(len(t)),np.cos(2*np.pi*t/P),np.sin(2*np.pi*t/P)]; c=np.linalg.lstsq(A,m,rcond=None)[0]; p0=np.arctan2(c[2],c[1])/(2*np.pi); ph=(t/P-p0)%1; x=np.r_[ph,ph+1]; ax.plot(x,np.r_[m,m]-c[0],mk,color=col,ms=5,mec='white',mew=.5,label=lab); g=np.linspace(0,2,200); ax.plot(g,np.hypot(*c[1:])*np.cos(2*np.pi*g),color=col,lw=2,alpha=.55)
fold(h.jd.values[k],h.hp.values[k],BLUE,'o','Hipparcos, 1991'); q=E.year<2016; fold(E.day.values[q],E.g.values[q],ORANGE,'^','Gaia, 2014-15'); ax.set_ylim(.42,-.52); ax.set_xlim(0,2); ax.legend(frameon=False,loc='upper center',ncol=2,fontsize=9,handletextpad=.2,columnspacing=1.2); ax.set_xlabel('turns of the star (20.18 days each)'); ax.set_ylabel('magnitudes from the mean'); ax.set_title('The 20-day wave in 1991 and in 2014-15')
ax=fig.add_subplot(gs[1,1]); ax.grid(axis='y',color=GRID,lw=.8); ax.set_axisbelow(True); R=pd.read_csv('gaia_velocities.csv'); mu=np.average(R.rv,weights=1/R.err**2); ph=(R.day/P)%1; ax.errorbar(np.r_[ph,ph+1],np.r_[R.rv,R.rv]-mu,np.r_[R.err,R.err],fmt='o',color=BLUE,ms=5,mec='white',mew=.5,lw=1); g=np.linspace(0,2,300); K=29.785*.08/1.58**(2/3)*(P/365.25)**(-1/3); ax.plot(g,K*np.sin(2*np.pi*g),color=SUB,lw=1.5,ls=(0,(4,3))); ax.text(1,6.6,'dashed: pull of a 0.08-solar-mass star, orbit edge-on',color=SUB,fontsize=9,ha='center',va='center'); ax.text(1.25,-2.3,'41 Gaia velocities',color=INK,fontsize=9.5,ha='center'); ax.set_ylim(-6,7.4); ax.set_yticks(range(-6,7,2)); ax.set_xlim(0,2); ax.set_xlabel('turns of the star (20.18 days each)'); ax.set_ylabel('velocity from the mean, km/s'); ax.set_title('No companion star seen at the spin period')
b=io.BytesIO(); fig.savefig(b); im=Image.open(b).convert('RGB'); im.save(sys.argv[1],'WEBP',quality=86,method=6); print(im.size)
