"""Turn raw inputs into the two CSVs used by analyze.py.
Usage: python3 prepare_inputs.py TESS_DIR GAIA_EPOCH_CSV OUTDIR
TESS_DIR: output of fetch_tess.py, minus sectors 35 and 61 (scattered light).
GAIA_EPOCH_CSV: Gaia DR4 EPOCH_PHOTOMETRY datalink product (DATA_STRUCTURE=DATAMODEL_STANDARD, csv).
Gaia times are BJD-2455197.5 (TCB); subtracting 1802.5 gives BTJD (TCB-TDB of about 20 s ignored)."""
import sys, glob, csv, numpy as np
TD, GF, OUT = sys.argv[1:4]
rows=[]
for f in sorted(glob.glob(TD+'/tess_*.csv'),key=lambda x:int(x.split('_')[-1][:-4])):
    s=int(f.split('_')[-1][:-4]); d=np.genfromtxt(f,delimiter=',',names=True)
    t=d['btjd']; m=-2.5*np.log10(d['flux']/np.median(d['flux']))
    r=m-np.median(m); k=abs(r)<6*1.4826*np.median(abs(r)); t,m=t[k],m[k]
    b=np.floor(t*48).astype(int)
    for u in np.unique(b):
        i=b==u; rows.append((s,round(t[i].mean(),5),round(np.median(m[i]),5),i.sum()))
with open(OUT+'/tess_30min.csv','w') as o:
    o.write('sector,btjd,mag,n\n'); o.writelines('%d,%.5f,%.5f,%d\n'%r for r in rows)
g=list(csv.DictReader(open(GF)))
with open(OUT+'/gaia_dr4_g.csv','w') as o:
    o.write('btjd,mag,mag_err\n')
    for r in g:
        if r['g_mag'] in('','nan','--'): continue
        o.write('%.5f,%s,%.6f\n'%(float(r['g_obs_time'])-1802.5,r['g_mag'],1.0857/float(r['g_flux_over_error'])))
