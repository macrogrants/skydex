"""Channel A step 1a: WFI detector layout relative to detector 1's reference point and roll.
Fetches the 18 per-detector _wcs.asdf files of one exposure, reads wcsinfo.s_region (4 corners), expresses each corner
as a tangent-plane offset from (ra_ref, dec_ref) of wfi01 rotated by roll_ref, and saves the layout. A second exposure
from another program (different roll and declination) is predicted from the layout and compared (validation)."""
import sys, os, re, json, numpy as np, asdf
sys.path.insert(0, "code"); import s3util
OUT = "work/dyson/chanA"; os.makedirs(OUT + "/wcs", exist_ok=True)
def load(prog, exp, filt):
    R = {}
    for d in range(1, 19):
        k = "roman/public/%s/L2/%s_wfi%02d_%s_wcs.asdf" % (prog, exp, d, filt)
        f = s3util.get(k, OUT + "/wcs/" + os.path.basename(k))
        with asdf.open(f) as a:
            w = a["roman"]["meta"]["wcsinfo"]
            R[d] = dict(ra_ref=float(w["ra_ref"]), dec_ref=float(w["dec_ref"]), roll_ref=float(w["roll_ref"]), s_region=str(w["s_region"]))
    return R
def corners(s):
    v = [float(x) for x in re.findall(r"[-+]?\d+\.\d+(?:[eE][-+]?\d+)?", s)]
    return np.array(v).reshape(-1, 2)
def tp(ra, dec, ra0, dec0):
    a, d, a0, d0 = map(np.radians, (ra, dec, ra0, dec0)); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    return np.degrees(np.cos(d) * np.sin(a - a0) / c), np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c)
def itp(xi, eta, ra0, dec0):
    xi, eta, a0, d0 = np.radians(xi), np.radians(eta), np.radians(ra0), np.radians(dec0)
    den = np.cos(d0) - eta * np.sin(d0); ra = a0 + np.arctan2(xi, den); dec = np.arctan2((np.sin(d0) + eta * np.cos(d0)) * np.cos(ra - a0), den)
    return np.degrees(ra) % 360, np.degrees(dec)
def layout(R):
    r1 = R[1]; t = np.radians(r1["roll_ref"]); L = {}
    for d in R:
        c = corners(R[d]["s_region"]); xi, eta = tp(c[:, 0], c[:, 1], r1["ra_ref"], r1["dec_ref"])
        L[d] = np.c_[xi * np.cos(t) - eta * np.sin(t), xi * np.sin(t) + eta * np.cos(t)].tolist()   # rotate by +roll
    return L
def predict(L, ra1, dec1, roll):
    t = np.radians(roll); P = {}
    for d, c in L.items():
        c = np.array(c); xi = c[:, 0] * np.cos(t) + c[:, 1] * np.sin(t); eta = -c[:, 0] * np.sin(t) + c[:, 1] * np.cos(t)
        P[d] = np.c_[itp(xi, eta, ra1, dec1)]
    return P
if __name__ == "__main__":
    A = load("1087", "r0108701001001001001_0001", "f146"); L = layout(A)
    print("wfi01 ref", A[1]["ra_ref"], A[1]["dec_ref"], "roll", A[1]["roll_ref"]); print("s_region example:", A[1]["s_region"])
    B = load("1062", "r0106201001001001001_0001", "f062"); print("validation exposure roll", B[1]["roll_ref"], "dec", B[1]["dec_ref"])
    worst = {}
    for sgn in (1, -1):
        Ls = {d: (np.array(c) * [1, 1]).tolist() for d, c in L.items()}
        if sgn == -1:   # opposite rotation sense
            r1 = A[1]; t = np.radians(-r1["roll_ref"]); Ls = {}
            for d in A:
                c = corners(A[d]["s_region"]); xi, eta = tp(c[:, 0], c[:, 1], r1["ra_ref"], r1["dec_ref"]); Ls[d] = np.c_[xi * np.cos(t) - eta * np.sin(t), xi * np.sin(t) + eta * np.cos(t)].tolist()
        P = predict(Ls, B[1]["ra_ref"], B[1]["dec_ref"], sgn * B[1]["roll_ref"]); w = 0
        for d in B:
            c = corners(B[d]["s_region"]); dx = (P[d][:, 0] - c[:, 0]) * np.cos(np.radians(c[:, 1])) * 3600; dy = (P[d][:, 1] - c[:, 1]) * 3600; w = max(w, np.hypot(dx, dy).max())
        worst[sgn] = w; print("rotation sense %+d: worst corner mismatch on validation exposure %.2f arcsec" % (sgn, w))
        if w < 5: json.dump(dict(sense=sgn, layout=Ls, worst_arcsec=w), open(OUT + "/wfi_layout.json", "w"))
    allc = np.array([c for d in L for c in L[d]]); print("layout extent (deg):", allc.min(0), allc.max(0))
