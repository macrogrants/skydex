import os, numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.stats import SigmaClip
from photutils.aperture import CircularAperture, CircularAnnulus, ApertureStats, aperture_photometry
sel=pd.read_csv('selected.csv'); sel['season']=sel.season.astype(str)
sel=sel[[os.path.exists('cut/'+f) for f in sel.fn]].reset_index(drop=True)
def phot(fn, ra, dec, seeing):
    h=fits.open('cut/'+fn)[0]; d=h.data.astype(float); hd=h.header; w=WCS(hd)
    x,y=w.world_to_pixel_values(ra,dec)
    fw=max(seeing/1.012,2.0); r=1.5*fw
    pos=np.array([x.T,y.T]).T
    ap=CircularAperture(pos,r); an=CircularAnnulus(pos,3.5*max(fw,1.0),5.5*max(fw,1.0))
    st=ApertureStats(d,an,sigma_clip=SigmaClip(3,maxiters=5)); sky=st.median
    ph=aperture_photometry(d,ap)['aperture_sum'].value
    flux=ph-sky*ap.area; gain=hd.get('GAIN',6.2)
    var=np.abs(flux)*gain+ap.area*(st.std**2)*gain**2*(1+ap.area/an.area)
    ferr=np.sqrt(var)/gain
    mag=hd['MAGZP']-2.5*np.log10(np.clip(flux,1e-3,None)); merr=1.0857*ferr/np.clip(flux,1e-3,None)
    return mag,merr,sky,np.array(x),np.array(y),d,hd
rows=[]
for band in ['zg','zr']:
    st=pd.read_csv(f'stars_{band}.csv')
    for s in sel[sel.filtercode==band].itertuples():
        mag,merr,sky,x,y,d,hd=phot(s.fn,st.ra.values,st.dec.values,s.seeing)
        xi,yi=int(round(x[0])),int(round(y[0]))
        nn=int(np.isnan(d[yi-10:yi+11,xi-10:xi+11]).sum()) if 10<=xi<d.shape[1]-10 and 10<=yi<d.shape[0]-10 else -1
        for i,sid in enumerate(st.id):
            rows.append(dict(band=band,season=s.season,date=s.date,obsjd=s.obsjd,fn=s.fn,seeing=s.seeing,maglimit=s.maglimit,moonillf=s.moonillf,airmass=s.airmass,
                             star=sid,mag=mag[i],merr=merr[i],sky=sky[i],x=x[i],y=y[i],nan21=nn if sid=='T' else np.nan,magzp=hd['MAGZP']))
P=pd.DataFrame(rows); P.to_csv('phot_raw.csv',index=False)
res=[]
for band,gb in P.groupby('band'):
    piv=gb.pivot(index='fn',columns='star',values='mag'); err=gb.pivot(index='fn',columns='star',values='merr')
    meta=gb.drop_duplicates('fn').set_index('fn')[['season','date','obsjd','seeing','maglimit','moonillf','sky','nan21']]
    meta['sky']=gb[gb.star=='T'].set_index('fn').sky
    meta['nan21']=gb[gb.star=='T'].set_index('fn').nan21
    meta['tgt_mag']=piv['T']; meta['tgt_merr']=err['T']
    y24=piv.index[meta.loc[piv.index,'season']=='2024']
    cs=[c for c in piv.columns if c!='T']
    for sid in piv.columns:
        others=[c for c in cs if c!=sid]
        norm=piv[others]-piv.loc[y24,others].median()
        w=1/err[others]**2; w=w.where(norm.notna()&np.isfinite(w))
        ens=(norm*w).sum(axis=1)/w.sum(axis=1); nens=w.notna().sum(axis=1)
        raw=piv[sid]-ens
        dm=raw-raw.loc[y24].median()     # offset relative to the star's own 2024-season median
        res.append(pd.DataFrame({'band':band,'star':sid,'fn':dm.index,'dmag':dm.values,'err':err[sid].values,'nens':nens.values}).join(meta,on='fn'))
R=pd.concat(res); R.to_csv('diffmags.csv',index=False)
