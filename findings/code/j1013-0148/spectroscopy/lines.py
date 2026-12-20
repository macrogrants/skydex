"""Audit Q011-B on the two 2QZ epochs. Run in this folder, using Python 3, NumPy, Astropy and Matplotlib."""
import csv
import hashlib
import sys
from pathlib import Path
from urllib.request import urlopen
import numpy as np
from astropy.io import fits
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord

OBJ = 'J101339.3-014839'
Z = 1.510345189860386
C = 299792.458
lines = {'C IV':1549., 'C III]':1909., 'Mg II':2798.}
def rows(name):
    with open(name) as f: return list(csv.DictReader(f))
def save(name,data):
    with open(name,'w') as f:
        w = csv.DictWriter(f,fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)

def load(fn):
    y,h=fits.getdata(fn,header=True)
    assert h['OBJECT']==fn[:16] and h['INSTRUME']=='2dF'
    x=h['CRVAL1']+h['CD1_1']*(np.arange(len(y))+1-h['CRPIX1'])
    valid=(y>-190)&np.isfinite(y)
    return x[valid],y[valid].astype(float),h

def contrast(x,y,z,rest,width=3000):
    v=C*(x/(rest*(1+z))-1)
    core=abs(v)<width
    sides=(abs(v)>5000)&(abs(v)<9000)
    if min(core.sum(),sum(sides&(v>0)),sum(sides&(v<0)))<5:
        return np.nan,np.nan,np.nan
    a,b=np.polyfit(v[sides],y[sides],1)
    resid=y-a*v-b
    delta=resid[core].mean()
    noise=np.std(resid[sides],ddof=2)
    return delta,np.median(resid[core]),delta/noise
def score(x,y,z,width=3000):
    return np.mean([contrast(x,y,z,r,width)[2] for r in lines.values()])

if __name__=='__main__':
    for r in rows('spectra.csv'):
        p=Path(r['file'])
        if not p.exists():
            if '--download' not in sys.argv:
                raise SystemExit('Run with --download to retrieve archival spectra')
            p.write_bytes(urlopen(r['url'],timeout=40).read())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
    target={}; items=[]; tests=[]
    for r in rows('spectra.csv'):
        f=r['file']
        x,y,h=load(f)
        date=h['DATETHIS']
        assert date==r['date']
        d=dict(file=f,date=date,role=r['role'],score=score(x,y,Z))
        tests.append(d)
        if r['role']!='target': continue
        target[date]=(x,y)
        desi=SkyCoord(153.41409872618163,-1.8107683133802663,unit='deg')
        print('Offset from B in arcsec (catalog and fibre)')
        print([SkyCoord(h['RA_'+k],h['DEC_'+k],unit='rad').separation(desi).arcsec for k in ['OBJ','2DF']])
        for lab,l in lines.items():
            for width in [2200,3000,3800,4800]:
                delta,med,s=contrast(x,y,Z,l,width)
                items.append(dict(date=date,line=lab,center_A=l*(1+Z),halfwindow_kms=width,mean_excess=delta,median_excess=med,excess_over_side_rms=s))
    save('lines.csv',items)
    save('scores.csv',tests)
    for date,(x,y) in target.items():
        sc=score(x,y,Z)
        controls=[t['score'] for t in tests if t['role']=='control' and t['date']==date]
        print(date,sc,'finite controls',np.isfinite(controls).sum(),'at least as high',sum(v>=sc for v in controls))
    # Restrict the scan so the three lines and both flanking bands fall in the instrument range.
    out=[]
    for z in np.arange(1460,1741)*.001:
        row=dict(z=z)
        for date,(x,y) in target.items(): row[date]=score(x,y,z)
        row['mean']=np.mean([row[d] for d in target])
        out.append(row)
    save('scan.csv',out)
    for key in list(target)+['mean']:
        ok=[r for r in out if np.isfinite(r[key])]
        print('grid peak',key,max(ok,key=lambda r:r[key]),len(ok))
    sens=[]
    for date,(x,y) in target.items():
        for width in [2200,3000,3800,4800]:
            grid=np.arange(1460,1741)*.001
            curve=[score(x,y,z,width) for z in grid]
            sens.append(dict(date=date,halfwindow_kms=width,grid_peak=grid[np.nanargmax(curve)]))
    save('width_checks.csv',sens)

    bg='#0c182a'
    fg='#f2f5fb'
    dim='#bacadd'
    colors=['#65e4cf','#efaedb']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':fg,'axes.labelcolor':dim,'axes.edgecolor':'#40526d','xtick.color':dim,'ytick.color':dim,'axes.facecolor':bg})
    fig=plt.figure(figsize=(10.8,8.25),facecolor=bg)
    fig.text(.064,.94,'Two archived spectra support a redshift near 1.51 for B',size=18,weight='bold')
    fig.text(.064,.898,'Anglo-Australian Telescope  /  2dF  •  J101339.3−014839   •   shaded windows predicted from DESI',color=dim,fontsize=11)
    for i,(date,(x,y)) in enumerate(target.items()):
        c=colors[i]
        for j,(label,rest) in enumerate(lines.items()):
            cen=rest*(1+Z)
            ax=fig.add_axes([.093+j*.301,.653-i*.183,.265,.141])
            v=C*(x/cen-1)
            side=(abs(v)>5000)&(abs(v)<9000)
            a,b=np.polyfit(v[side],y[side],1)
            residual=(y-a*v-b)/np.std(y[side]-a*v[side]-b,ddof=2)
            sel=abs(v)<10500
            ax.axhline(0,color='#788da6',lw=.85)
            ax.axvspan(cen*(1-3000/C),cen*(1+3000/C),facecolor=c,alpha=.13)
            ax.scatter(x[sel],residual[sel],color=dim,alpha=.49,s=5,lw=0)
            bins=np.arange(-10500,10501,1500)
            avgs=[np.mean(residual[(v>=l)&(v<r)]) if np.any((v>=l)&(v<r)) else np.nan for l,r in zip(bins,bins[1:])]
            ax.stairs(avgs,cen*(1+bins/C),color=c,linewidth=1.8,baseline=None)
            ax.set_xlim(cen*(1-10500/C),cen*(1+10500/C))
            ax.set_ylim(-3.25,4.0)
            ax.set_yticks([-2,0,2])
            if j!=0: ax.set_yticklabels([])
            if j==0: ax.set_ylabel(['4 Jan 2000','8 May 2000'][i],color=c,weight='bold')
            if i==0:
                ax.set_title(f'{label}    {cen:,.0f} Å',size=12,weight='bold',pad=10)
                ax.set_xticklabels([])
            for edge in ('top','right'): ax.spines[edge].set_visible(False)
    fig.text(.516,.398,'Observed wavelength (Å)   •   dots show pixels, steps show 1,500 km/s bins',ha='center',color=dim)
    ax=fig.add_axes([.093,.144,.865,.18])
    for i,date in enumerate(target):
        ax.plot([r['z'] for r in out],[r[date] for r in out],lw=1.55,color=colors[i],label=['4 January','8 May'][i])
    ax.axvline(Z,lw=1.2,color=fg,ls='--',label='DESI z = 1.51035')
    ax.axhline(0,color='#465d7a',lw=.8)
    ax.set_xlim(1.46,1.74)
    ax.set_xlabel('Trial redshift for three broad emission lines',labelpad=6)
    ax.set_ylabel('Mean contrast')
    ax.legend(ncol=3,loc='upper right',frameon=False,fontsize=9)
    ax.set_title('Both dates peak at z = 1.511 in this restricted scan',loc='left',weight='bold',fontsize=12,pad=8)
    fig.text(.065,.039,'Continuum removed in local scatter units. The original survey classified both spectra as unidentified. The May spectrum may have fringing.',fontsize=9,color=dim)
    fig.savefig('two-epochs.png',dpi=124)
