"""Held-out test (amendment 10): exposures of a target that the build step of A3 dropped are fitted with the star PSF borrowed from the
analysed exposures of the same filter. Same two-source fit as A10.  usage: A13_heldout.py -> work/satellite/A13_heldout.txt, A13_<sid>.csv"""
import sys, numpy as np, pandas as pd
sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")
import A3_companions as A, importlib.util
from scipy.signal import fftconvolve
spec = importlib.util.spec_from_file_location("A10", "code/satellite/A10_binary_check.py")
src = open("code/satellite/A10_binary_check.py").read().split("for sid in want:")[0].replace('out = open(W + "/A10_binary_check.txt", "w")', 'out = open(W + "/A13_heldout.txt", "w")').replace('want = sys.argv[1:] or', 'want =').replace('; sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")', '')
exec(src)          # gains(), best(), say(), SEP, PA from A10 (same code, no copy to drift)
H = A.H
def heldout(sid, mode):
    E = A.build(sid); used = {e["r"].exp for e in E}; g = A.T[A.T.sid == sid].sort_values("mjd"); out_e = []
    for r in g.itertuples():
        if mode == "dropped" and r.exp in used: continue
        if mode == "leave-one-out" and r.exp not in used: continue
        don = [e for e in E if e["r"].filt == r.filt and e["r"].exp != r.exp]
        if not don: continue
        z = A.load(r.name)
        if z is None: continue
        i = np.where((z["kind"] == 0) & (z["sid"] == sid))[0]
        if not len(i): continue
        i = i[0]; J = np.array([[r.Jxe, r.Jye], [r.Jxn, r.Jyn]]); im, sd = A.prep(z["cut"][i], z["dq"][i])
        if im is None: continue
        O = A.resample(im, J, r.x - z["x0"][i], r.y - z["y0"][i]); P0 = np.mean([e["P0"] for e in don], axis=0)
        K = A.trail_kernel(r.rateE, r.rateN, np.hypot(r.rateE, r.rateN) * r.exptime / 3600.0); Mk = fftconvolve(P0, K, mode="same"); Mk /= Mk[A.RR < 0.6].sum()
        v = O[(A.RR > 1.5) & (A.RR < 3.2)]; v = v[np.isfinite(v)]; so = 1.4826 * np.median(np.abs(v - np.median(v)))
        e = dict(r=r, O=O, M=Mk, P0=P0, so=so); e["bank"] = A.bank(Mk); e["Ferr"] = so / np.sqrt(np.sum(Mk[A.FITR] ** 2)); out_e.append(e)
    return out_e
res = {}
for sid, ref in (("1020_1024_r156_S5_003", True), ("1020_1024_r156_S5_000", False)):
    mode = "dropped"; E = heldout(sid, mode)
    if len(E) < 4: mode = "leave-one-out"; E = heldout(sid, mode)
    rows = []; GM = []
    for e in E:
        f = A.fitpos(e["O"], e)
        if not np.isfinite(f[0]) or f[0] / e["Ferr"] < 8: continue
        gd = gains(e["O"], e)
        if gd is None: continue
        j, gmax, sep, pa = best(gd["gm"]); rows.append(dict(exp=e["r"].exp, filt=e["r"].filt, x=e["r"].x, y=e["r"].y, sn=f[0] / e["Ferr"], npix=gd["npix"], chi1=gd["chi1"], chi2=gd["chi1"] - gmax, gain=gmax, sep=sep, pa=pa, ratio_ns=float(gd["ratio"][j]))); GM.append(gd)
    d = pd.DataFrame(rows); d.to_csv("%s/A13_%s.csv" % (W, sid), index=False)
    say("\n=== %s: mode '%s', %d exposures with S/N >= 8 (of %d available)" % (sid, mode, len(d), len(E)))
    if not len(d): continue
    tot = sum(g["gm"] for g in GM); j, gmax, sep, pa = best(tot); gj = np.array([g["gm"][j] for g in GM]); rat = np.array([g["ratio"][j] for g in GM])
    say("  common offset %.3f arcsec at PA %.1f deg (mod 180); summed gain %.0f = %.0f per exposure; chi-square per pixel single %.2f -> two sources %.2f (medians); flux ratio N/S median %.2f (16-84%% %.2f-%.2f)" % (
        sep, pa, gmax, gmax / len(d), (d.chi1 / d.npix).median(), ((d.chi1 - gj) / d.npix).median(), np.median(rat), np.percentile(rat, 16), np.percentile(rat, 84)))
    for f in sorted(d.filt.unique()):
        ii = np.where(d.filt.values == f)[0]; jf, gf, sf, pf = best(sum(GM[i]["gm"] for i in ii)); say("    %s (%d exposures, S/N %.0f-%.0f): %.3f arcsec, PA %.0f, gain %.0f" % (f, len(ii), d.sn.values[ii].min(), d.sn.values[ii].max(), sf, pf, gf))
    res[sid] = (sep, pa, gmax / len(d)); print(d.round(2).to_string(index=False))
s, p, g = res["1020_1024_r156_S5_003"]; h1 = abs(s - 0.197) <= 0.05 and abs((p - 168 + 90) % 180 - 90) <= 20; say("\nH1 (held-out offset within 0.05 arcsec and 20 deg of 0.197 arcsec, PA 168): %s" % ("PASS" if h1 else "FAIL"))
if "1020_1024_r156_S5_000" in res: say("H2 (comparison mover's gain per exposure below 20%% of the candidate's): %s (%.0f against %.0f)" % ("PASS" if res["1020_1024_r156_S5_000"][2] < 0.2 * g else "FAIL", res["1020_1024_r156_S5_000"][2], g))
