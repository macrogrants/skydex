"""Detector layout of the Wide Field Instrument relative to the WFI01 reference point, measured from the 18 _wcs.asdf files of one exposure
(program 1062, first F062 exposure), and tested on a second exposure of a different program and roll.
-> work/wd/geometry.json ; prints the worst corner error of the prediction for the test exposure."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import asdf, warnings; warnings.simplefilter("ignore")
def load(prog, exp, filt):
    out = {}
    for d in range(1, 19):
        b = "%s_wfi%02d_%s_wcs.asdf" % (exp, d, filt); f = http_get("roman/public/%s/L2/%s" % (prog, b), W + "/wcs/" + b)
        w = asdf.open(f)["roman"]["meta"]["wcsinfo"]; v = np.array(str(w["s_region"]).replace("POLYGON ICRS", "").split(), float).reshape(-1, 2)
        out[d] = dict(ra_ref=float(w["ra_ref"]), dec_ref=float(w["dec_ref"]), roll_ref=float(w["roll_ref"]), corners=v)
    return out
A = load("1062", "r0106201001001001001_0001", "f062"); r = A[1]; geom = {}
for d in range(1, 19):
    u, v = to_uv(A[d]["corners"][:, 0], A[d]["corners"][:, 1], r["ra_ref"], r["dec_ref"], r["roll_ref"]); geom[d] = np.c_[u, v].tolist()
json.dump(geom, open(W + "/geometry.json", "w"))
allc = np.vstack([np.array(g) for g in geom.values()]); print("field extent (arcsec) u %.0f..%.0f v %.0f..%.0f ; centre %.0f %.0f" % (allc[:, 0].min(), allc[:, 0].max(), allc[:, 1].min(), allc[:, 1].max(), allc[:, 0].mean(), allc[:, 1].mean()))
B = load("1020", sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else None
if B:
    P = det_polys(B[1]["ra_ref"], B[1]["dec_ref"], B[1]["roll_ref"], geometry()); worst = 0
    for d in range(1, 19): worst = max(worst, sep_arcsec(P[d][0], P[d][1], B[d]["corners"][:, 0], B[d]["corners"][:, 1]).max())
    print("test exposure %s: roll %.2f vs %.2f; worst corner error %.2f arcsec" % (sys.argv[1], B[1]["roll_ref"], r["roll_ref"], worst))
