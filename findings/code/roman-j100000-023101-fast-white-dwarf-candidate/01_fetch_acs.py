"""Fetch the HST ACS F814W COSMOS source catalogue (Leauthaud et al. 2007; IRSA table acs_iphot_sep07)
over the Roman program-1049 footprint, in RA strips. Output: work/pm/ext/acs_cosmos.parquet"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *

COLS = ("cntr,ra,dec,alphapeak_j2000,deltapeak_j2000,x_image,y_image,mag_auto,magerr_auto,mag_aper,magerr_aper,flux_radius,"
        "fwhm_image,mu_max,mu_class,class_star,flags,a_image,b_image,elongation,isoarea_image,field")
RA0, RA1, D0, D1 = 149.60, 150.90, 1.62, 2.92
out = []
step = 0.05
edges = np.arange(RA0, RA1 + 1e-9, step)
for a in edges[:-1]:
    fn = W + "/ext/acs_strip_%.2f.parquet" % a
    if os.path.exists(fn):
        out.append(pd.read_parquet(fn)); continue
    q = ("SELECT %s FROM acs_iphot_sep07 WHERE ra>=%.4f AND ra<%.4f AND dec>=%.4f AND dec<%.4f" % (COLS, a, a + step, D0, D1))
    d = tap_sync(IRSA, q, ctx="acs_strip_%.2f" % a, timeout=900)
    d.to_parquet(fn); out.append(d); print(a, len(d), flush=True)
d = pd.concat(out, ignore_index=True)
d.to_parquet(W + "/ext/acs_cosmos.parquet")
print("total", len(d), d.field.nunique(), "ACS pointings")
