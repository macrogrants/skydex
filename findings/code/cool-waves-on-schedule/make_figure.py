"""draws the figure from the tables here: python make_figure.py out.webp (needs results.csv, written by check_schedule.py --out results.csv)"""
import sys,os,numpy as np,pandas as pd; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import check_schedule as C
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
here=C.here; rd=lambda f:pd.read_csv(os.path.join(here,f)); INK,INK2,GRID,BLUE,GREY='#191919','#666666','#e4e4e4','#257de0','#9a9a9a'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5,'text.color':INK,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':GRID,'axes.linewidth':1})
S=rd('stars.csv').set_index('star'); V=rd('discovery.csv'); U=pd.concat([rd(x) for x in ('unused.csv','unused_atlas_1.csv','unused_atlas_2.csv')]); R=rd('results.csv'); R=R[(R.data=='all')&(R.part=='whole')].set_index('star')
fig=plt.figure(figsize=(11,9.6),facecolor='white'); gs=fig.add_gridspec(2,4,left=.062,right=.985,top=.875,bottom=.425,hspace=.42,wspace=.3); NB=10; q=np.linspace(0,2,400)
for i,n in enumerate(S.index):
    f,_,c,_=C.clock(V[V.star==n],86400/S.start_period_s[n]); D=C.load(n,f,U); x=np.concatenate([(f*d.t)%2 for d in D]); y=np.concatenate([d.y for d in D]); w=np.concatenate([d.w for d in D]); k=(x*NB/2).astype(int); W=np.bincount(k,w,NB); m=np.bincount(k,w*y,NB)/W; m-=m.mean()
    sm=[sum((d.w*d.smear[h]).sum() for d in D)/w.sum() for h in range(4)]; z=np.exp(2j*np.pi*.5*q); L=sum(sm[h]*(np.conj(c[h])*z**(h+1)).real for h in range(4)); ax=fig.add_subplot(gs[i//4,i%4])
    ax.axhline(0,color=GRID,lw=1,zorder=0); ax.plot(q,100*L,color=GREY,lw=2,zorder=2); ax.errorbar((np.arange(NB)+.5)*2/NB,100*m,100*W**-.5,fmt='o',ms=6.5,color=BLUE,mec='white',mew=1.2,elinewidth=1.4,zorder=3)
    r=1.15*max(abs(100*L).max(),(100*(abs(m)+W**-.5)).max()); ax.set_ylim(-r,r); ax.set_xlim(0,2); ax.set_xticks([0,1,2]); ax.yaxis.set_major_locator(plt.MaxNLocator(5)); [ax.spines[s].set_visible(False) for s in ('top','right')]; ax.tick_params(length=0)
    ax.set_title(f"{n}{' (known)' if n=='J0719+7141' else ''}\n",loc='left',fontsize=10.5,fontweight='bold',pad=3); two=S.double[n] in ('yes','published'); ax.text(0,1.035,f'wave {86400/f:,.1f} s'+(f', full cycle {2*86400/f:,.1f} s' if two else ''),transform=ax.transAxes,color=INK2,fontsize=9)
    if i%4==0: ax.set_ylabel('brightness change (%)')
    if i>3: ax.set_xlabel('cycles of the wave')
h=[plt.Line2D([],[],color=GREY,lw=2),plt.Line2D([],[],color=BLUE,marker='o',ls='',ms=6.5,mec='white')]; fig.legend(h,['schedule and shape from Gaia and ZTF g, r (not fitted to the points)','surveys never used to find the wave, averaged'],loc='upper left',bbox_to_anchor=(.055,.988),ncol=2,frameon=False,fontsize=10.5,handletextpad=.6)
ax=fig.add_axes([.125,.062,.86,.262]); Y=np.arange(len(S))[::-1]
for y,n in zip(Y,S.index): r=R.loc[n]; ax.plot([r.lowest,r.highest],[y,y],color='#cfcfcf',lw=9,solid_capstyle='butt',zorder=1); ax.plot(r.sigma,y,'o',ms=9,color=BLUE,mec='white',mew=1.5,zorder=3); ax.text(r.sigma+.17,y,f'{r.sigma:.1f}',va='center',fontsize=9.5)
ax.set_yticks(Y,S.index,color=INK); ax.set_xlim(-4.3,9); ax.set_ylim(-.7,len(S)-.3); ax.grid(axis='x',color=GRID,lw=1); ax.set_axisbelow(True); ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]; ax.set_xlabel('strength of the match (sigma)')
fig.text(.02,.345,'All unused data together: the real schedule (blue) and the full range of 2,000 random schedules (grey)',fontsize=10.5,fontweight='bold')
out=sys.argv[1] if len(sys.argv)>1 else 'figure.webp'; fig.savefig(out+'.png',dpi=105); Image.open(out+'.png').convert('RGB').save(out,quality=86,method=6); os.remove(out+'.png')
