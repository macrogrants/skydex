"""Public catalog plot, including the exact intervals for the lead example."""
from conservation import load, test, states, lz
from orbit_audit import linear
import numpy as np
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def intervals(a):
    z=test(a).iloc[0]
    x,c,s,w,n=states(a)
    dL=(lz(s,w)-lz(x,c))[0]
    slope=lz(s,n)[0]
    j=z.mw_rv_E+z.mw_omega*slope
    low=z.mw_min_delta_E+.5*(j-z.mw_rv_E)**2-z.mw_omega*(dL+slope*j)
    assert -z.mw_Q_limit<low<z.mw_Q_limit
    dr=np.sqrt(2*(z.mw_Q_limit-low))
    return [(z.mw_rv_L_low,z.mw_rv_L_high),(j-dr,j+dr)]
def plot(fn):
    a=load()
    z=test(a)
    row=a[a.row==365]
    (l,h),(q,r)=intervals(row)
    rv=linear(row).rv.iat[0]
    print('Theia 3740, Lz interval',l,h,'Q interval',q,r,'linear RV',rv)
    assert h<q
    ink='#132f46'
    teal='#006e69'
    rust='#b04421'
    quiet='#526776'
    grey='#dbe3e7'
    plt.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':quiet,
                         'ytick.color':quiet,'xtick.color':quiet,'font.family':'DejaVu Sans'})
    f=plt.figure(figsize=(9,7.35),facecolor='white')
    ax=f.add_axes([.112,.595,.84,.235])
    bx=f.add_axes([.112,.095,.84,.275])
    def title(y,text,note):
        f.text(.062,y,text,fontsize=15,fontweight='bold')
        f.text(.062,y-.037,note,fontsize=10.7,color=quiet)
    title(.945,'63 of 476 pairs fail the test in both gravity models',
          'Each dot represents a star and its proposed cluster at the catalog’s central values.')
    title(.465,'Theia 3740  /  No radial velocity meets both conditions',
          'Gaia DR3 6238670310767125760   ·   Necessary velocity ranges in MWPotential2014')
    for ax0 in [ax,bx]:
        ax0.spines[['right','top','left']].set_visible(False)
        ax0.spines['bottom'].set_color('#a7bac4')
        ax0.tick_params(axis='both',length=0,pad=6)
        ax0.set_axisbelow(True)
    ax.grid(axis='y',color=grey,linewidth=.8)
    for cond,color,label,size in [(~z.joint,'#acbbc5','Not excluded by both  413',17),
             (z.joint&(z.label!=2),rust,'Other flagged pairs  47',26),
             (z.joint&(z.label==2),teal,'Age-compatible flags  16',35)]:
        ax.scatter(-a.tesc[cond],a.pesc[cond],s=size,c=color,edgecolor='white',lw=.4,label=label)
    ax.set(ylim=(.23,1.06),yticks=[.3,.5,.75,1],yticklabels=['30%','50%','75%','100%'],xlim=(-12, max(-a.tesc)*1.03))
    ax.set_xlabel('Published lookback time (million years)',labelpad=7)
    ax.set_ylabel('Linear pass rate',labelpad=5)
    ax.legend(loc='lower left',frameon=False,bbox_to_anchor=(-.02,1.01),ncol=3,fontsize=9.8,
              handletextpad=.12,columnspacing=1.25,labelcolor=quiet,borderpad=0)
    ex=-row.tesc.iat[0]
    ax.scatter([ex],[1],s=100,edgecolor=teal,facecolor='none',lw=1.25)
    ax.annotate('Theia 3740',xy=(ex,1),xytext=(ex+max(-a.tesc)*.10,.885),fontsize=9.8,color=teal,
                weight='bold',arrowprops=dict(arrowstyle='-',color=teal,shrinkB=7),
                bbox=dict(pad=.75,fc='white',ec='none',alpha=.92))
    bx.set(xlim=(-120,40),ylim=(0,2.6),yticks=[],xticks=np.arange(-120,41,20))
    bx.set_xlabel('White dwarf radial velocity relative to the Sun (km/s)',labelpad=7)
    bx.grid(axis='x',color='#edf0f2',lw=.7)
    bx.axvspan(h,q,color='#fff0e8')
    bx.axvline(rv,color=ink,ls=(0,(3,3)),lw=1.4,ymin=.48,ymax=.8)
    for i,(lo,hi) in enumerate([(l,h),(q,r)]):
        y=1.84-i*.98
        bx.plot([lo,hi],[y,y],color=teal,lw=11,solid_capstyle='butt')
        bx.text((lo+hi)/2,y+.23,['Angular momentum','Energy minus Ω × angular momentum'][i],
                ha='center',fontsize=10.3,color=teal,weight='bold')
        for x in [lo,hi]:bx.text(x,y-.29,('%.1f'%x).replace('-','−'),ha='center',color=teal,fontsize=10)
    bx.text((h+q)/2,1.34,'Gap',ha='center',weight='bold',color=rust)
    bx.text(rv+3,2.04,'Straight-line prediction',fontsize=10.3,color=ink)
    bx.text(rv+3,1.76,'−24.3 km/s',weight='bold',fontsize=10.6)
    f.savefig(fn,dpi=118,facecolor='white',pil_kwargs={'optimize':True})
if __name__=='__main__':
    plot(sys.argv[1] if len(sys.argv)>1 else 'figure.png')
