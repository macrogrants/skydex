# CatWISE2020 neighbours of each primary via IRSA TAP upload (variable cone radius).
# usage: 02_catwise.py <primaries.fits> <outprefix> [shift_deg]
# shift_deg != 0 builds the chance-alignment control: primaries displaced in Dec by shift_deg
# (RA kept; cos(dec) handled by keeping the same RA), same PMs and radii.
import sys, os, numpy as np; sys.path.insert(0,"code")
from tap import tap_async, votable_bytes
from astropy.table import Table, vstack
B="https://irsa.ipac.caltech.edu/TAP"
prim = Table.read(sys.argv[1]); out=sys.argv[2]; shift=float(sys.argv[3]) if len(sys.argv)>3 else 0.0
CH=int(os.environ.get("CHUNK","400"))
Q = """SELECT u.pid, c.source_name, c.ra, c.dec, c.w1mpro_pm, c.w1sigmpro_pm, c.w2mpro_pm, c.w2sigmpro_pm,
c.w1snr_pm, c.w2snr_pm, c.pmra, c.pmdec, c.sigpmra, c.sigpmdec, c.meanobsmjd, c.ab_flags, c.cc_flags, c.nb, c.na,
c.rchi2_pm, c.par_pm, c.par_pmsig
FROM catwise_2020 c, TAP_UPLOAD.prim u
WHERE CONTAINS(POINT('ICRS',c.ra,c.dec), CIRCLE('ICRS',u.ra,u.dec,u.rad))=1
AND c.sigpmra < 0.06 AND c.sigpmdec < 0.06"""
os.makedirs(out, exist_ok=True)
START=int(os.environ.get("START","0")); STOP=int(os.environ.get("STOP",str(len(prim))))
for i in range(START, min(STOP,len(prim)), CH):
    fn=f"{out}/chunk_{i:07d}.fits"
    if os.path.exists(fn): continue
    p = prim[i:i+CH]
    dec = np.array(p["dec"],float)+shift
    dec = np.where(dec>89.5, dec-2*shift, dec); dec=np.where(dec<-89.5, dec-2*shift, dec)
    up = Table({"pid":np.array(p["pid"],dtype="int64"), "ra":np.array(p["ra"],float), "dec":dec, "rad":np.array(p["rad_deg"],float)})
    r = tap_async(B, Q, uploads={"prim":votable_bytes(up)}, fmt="csv", maxrec=5000000)
    r.write(fn, overwrite=True); print(i, len(p), len(r), flush=True)
print("DONE")
