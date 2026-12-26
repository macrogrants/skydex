"""JWST positions of the ten galaxies (JADES DR2 catalogue, identifiers given in the paper's Table 1) and of every JWST source in the field"""
import numpy as np,json,warnings; warnings.filterwarnings('ignore'); from astropy.io import fits; 
M={'G1':(53.1628,-27.7608),'G2':(53.1570,-27.7726),'G3':(53.1421,-27.7798),'G4':(53.1384,-27.7787),'G5':(53.1318,-27.7893),'G6':(53.1647,-27.7770),'G7':(53.1639,-27.7915),'G8':(53.1691,-27.7932),'G9':(53.1623,-27.7774),'G10':(53.1407,-27.8022)}   # places printed in the preprint
h=fits.open('dl/jades/hlsp_jades_jwst_nircam_goods-s-deep_photometry_v2.0_catalog.fits',memmap=True); print([(x.name,x.header.get('NAXIS2')) for x in h]); t=h['FLAG'].data if 'FLAG' in h else h[1].data; print(t.names[:12])
c=h['CIRC'].data; f=np.array(c['F200W_CIRC2'],'f8') if 'F200W_CIRC2' in c.names else None; print([n for n in c.names if 'F200W' in n or 'F444W' in n][:12])
i=np.array(t['ID']); ra=np.array(t['RA'],'f8'); de=np.array(t['DEC'],'f8'); np.savez('out/jades.npz',id=i,ra=ra,dec=de,f200=f if f is not None else np.zeros(len(i))); print(len(i))
I=dict(G1=142397,G2=131701,G3=208145,G4=127233,G5=118814,G7=117358,G9=295448,G10=110739); P={}; cd=np.cos(np.radians(27.79)); dr=[];dd=[]
for g,(a,b) in M.items():
    a2=a+.087/3600/cd; b2=b-.262/3600; d=np.hypot((ra-a2)*cd,de-b2)*3600; o=np.argsort(d)[:4]; s=' '.join(f'{i[k]}@{d[k]:.2f}({(ra[k]-a2)*cd*3600:+.2f},{(de[k]-b2)*3600:+.2f}) {f[k] if f is not None else 0:.1f}nJy' for k in o)
    if g in I:
        k=np.where(i==I[g])[0]
        if len(k): P[g]=(ra[k[0]],de[k[0]]); s=f'paper id {I[g]} at {d[k[0]]:.2f} arcsec; '+s
        else: s=f'paper id {I[g]} NOT in DR2; '+s
    if g not in P: P[g]=(a2,b2)
    print(g,s)
json.dump(P,open('out/pos_jades.json','w'))
