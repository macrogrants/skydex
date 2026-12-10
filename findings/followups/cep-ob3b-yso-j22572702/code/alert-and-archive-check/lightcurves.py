"""NEOWISE + ZTF DR24 light-curve checks for 2MASS J22572702+6241074.
Usage: python3 lightcurves.py <raw_irsa_dir> <mei2023_epochs.tsv> <out_dir>
Inputs are the IRSA Gator / ZTF light-curve downloads listed in NOTES.md. Needs numpy only."""
import sys, os, csv, json, math
import numpy as np
raw, mei_path, out = sys.argv[1:4]
rng = np.random.default_rng(20261209)
yr = lambda mjd: 2018 + (np.asarray(mjd) - 58119) / 365.25      # parent's year convention

def read_tbl(path):
    cols = None; rows = []
    for line in open(path):
        if line.startswith("\\"): continue
        if line.startswith("|"):
            if cols is None: cols = [c.strip() for c in line.strip().strip("|").split("|")]
            continue
        v = line.split()
        if len(v) >= len(cols): rows.append(dict(zip(cols, v)))   # clon/clat are single tokens
    return rows

def neowise_visits(path):
    rows = read_tbl(path); n0 = len(rows); keep = []
    for r in rows:
        try:
            if r["w1mpro"] == "null" or r["w1sigmpro"] == "null" or r["w2mpro"] == "null" or r["w2sigmpro"] == "null": continue
            if int(r["qual_frame"]) <= 0 or float(r["qi_fact"]) <= 0 or float(r["saa_sep"]) < 5: continue
            if r["moon_masked"][:2] != "00": continue
            if float(r["w1rchi2"]) > 20 or float(r["w2rchi2"]) > 20: continue
            keep.append((float(r["mjd"]), float(r["w1mpro"]), float(r["w2mpro"])))
        except (KeyError, ValueError): continue
    a = np.array(sorted(keep)); vis = []; i = 0
    while i < len(a):                       # a visit = exposures within 20 d of the first one
        j = i
        while j < len(a) and a[j, 0] - a[i, 0] < 20: j += 1
        b = a[i:j]
        if len(b) >= 4:
            vis.append(dict(mjd=float(np.median(b[:, 0])), n=len(b), w1=float(np.median(b[:, 1])),
                            w1_sd=float(np.std(b[:, 1], ddof=1)), w2=float(np.median(b[:, 2])),
                            # split-half inside each visit: odd vs even exposures
                            w1_odd=float(np.median(b[0::2, 1])), w1_even=float(np.median(b[1::2, 1]))))
        i = j
    return n0, len(a), vis

res = {}
names = {"target": "neowise_target.tbl", "ctrlA_J225720.83+624059.7": "neowise_ctrlA_J225720.83.tbl",
         "ctrlB_J225731.60+624137.8": "neowise_ctrlB_J225731.60.tbl", "known_Gaia20fgx": "neowise_gaia20fgx.tbl"}
V = {}
for k, f in names.items():
    n0, n1, vis = neowise_visits(os.path.join(raw, f)); V[k] = vis
    w1 = np.array([v["w1"] for v in vis])
    res["neowise_" + k] = dict(rows=n0, rows_kept=n1, visits=len(vis), w1_min=float(w1.min()), w1_max=float(w1.max()),
                               w1_range=float(w1.max() - w1.min()), w1_visit_rms=float(np.std(w1, ddof=1)))
    with open(os.path.join(out, f"neowise_visits_{k.split('_')[0] if k=='target' else k}.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["mjd", "year", "n_exp", "W1_med", "W1_sd", "W2_med", "W1-W2", "W1_odd", "W1_even"])
        for v in vis: w.writerow([f"{v['mjd']:.2f}", f"{yr(v['mjd']):.3f}", v["n"], f"{v['w1']:.3f}", f"{v['w1_sd']:.3f}", f"{v['w2']:.3f}", f"{v['w1']-v['w2']:.3f}", f"{v['w1_odd']:.3f}", f"{v['w1_even']:.3f}"])

T = V["target"]; tm = np.array([v["mjd"] for v in T]); tw1 = np.array([v["w1"] for v in T]); tw2 = np.array([v["w2"] for v in T])
# (1) recover the published signal: Mei+ 2023 (J/ApJS/264/38) epochs for their ID 8054
mei = []
for line in open(mei_path):
    p = line.split("\t")
    if len(p) >= 6 and p[0].strip() == "8054": mei.append((float(p[1]), float(p[2]), float(p[4])))
mei = np.array(mei); d1 = []; d2 = []
for m, a, b in mei:
    i = int(np.argmin(np.abs(tm - m)))
    if abs(tm[i] - m) < 30: d1.append(tw1[i] - a); d2.append(tw2[i] - b)
res["mei2023_recovery"] = dict(n_matched=len(d1), n_published=len(mei), w1_diff_median=float(np.median(d1)),
                               w1_diff_max_abs=float(np.max(np.abs(d1))), w2_diff_median=float(np.median(d2)), w2_diff_max_abs=float(np.max(np.abs(d2))))
# (2) event numbers
pre = (yr(tm) > 2015.0) & (yr(tm) < 2017.9); imin = int(np.argmax(tw1)); post = yr(tm) > 2021.5
res["target_event"] = dict(
    w1_2015_2017_median=float(np.median(tw1[pre])), w1_faintest=float(tw1[imin]), w1_faintest_mjd=float(tm[imin]), w1_faintest_year=float(yr(tm[imin])),
    w1_after_2021p5_median=float(np.median(tw1[post])), w1_last=float(tw1[-1]), last_visit_year=float(yr(tm[-1])),
    w1w2_2015_2017=float(np.median((tw1 - tw2)[pre])), w1w2_at_min=float((tw1 - tw2)[imin]), w1w2_after_2021p5=float(np.median((tw1 - tw2)[post])),
    visits=[dict(year=round(float(yr(a)), 3), mjd=round(float(a), 1), w1=round(float(b), 3), w1w2=round(float(b - c), 3)) for a, b, c in zip(tm, tw1, tw2)])
# fade bracket: last visit within 0.3 mag of the pre-fade median before the minimum, and first visit >0.5 mag fainter
base = res["target_event"]["w1_2015_2017_median"]
ib = max(i for i in range(imin) if tw1[i] - base < 0.3); ia = min(i for i in range(ib, len(tm)) if tw1[i] - base > 0.5)
res["target_event"]["fade_bracket"] = dict(last_bright=dict(year=float(yr(tm[ib])), w1=float(tw1[ib])), first_faint=dict(year=float(yr(tm[ia])), w1=float(tw1[ia])))
# rise onset in W1: first visit after minimum that is >0.3 mag brighter than the faintest visit, and visits within 0.3 mag of faintest
low = [i for i in range(len(tm)) if tw1[imin] - tw1[i] < 0.3 and i >= ia]
ir = min(i for i in range(imin, len(tm)) if tw1[imin] - tw1[i] > 0.3)
res["target_event"]["w1_low_state"] = dict(first_year=float(yr(tm[min(low)])), last_year=float(yr(tm[ir - 1])), n_visits=ir - ia,
                                           first_visit_clearly_brighter=dict(year=float(yr(tm[ir])), w1=float(tw1[ir])))
# split-half: the same numbers from odd and even exposures of each visit
for tag in ("w1_odd", "w1_even"):
    x = np.array([v[tag] for v in T]); res["target_event"]["drop_" + tag] = float(x[imin] - np.median(x[pre])); res["target_event"]["rerise_" + tag] = float(x[imin] - np.median(x[post]))
res["target_event"]["drop_all"] = float(tw1[imin] - base); res["target_event"]["rerise_all"] = float(tw1[imin] - np.median(tw1[post]))
# (3) control that can fail: the same statistics for two neighbours
for k in ("ctrlA_J225720.83+624059.7", "ctrlB_J225731.60+624137.8"):
    c = V[k]; cm = np.array([v["mjd"] for v in c]); cw = np.array([v["w1"] for v in c]); j = int(np.argmin(np.abs(cm - tm[imin])))
    res["neowise_" + k]["drop_same_epochs"] = float(cw[j] - np.median(cw[(yr(cm) > 2015.0) & (yr(cm) < 2017.9)]))
    res["neowise_" + k]["rerise_same_epochs"] = float(cw[j] - np.median(cw[yr(cm) > 2021.5]))
# (4) does the published sinusoid (P = 2444.4 d, Mei+ 2023) predict the epochs after their table ends?
P = 2444.4; fitm = tm <= mei[:, 0].max() + 30; late = ~fitm
def design(t): return np.c_[np.ones_like(t), np.sin(2 * np.pi * t / P), np.cos(2 * np.pi * t / P)]
coef, *_ = np.linalg.lstsq(design(tm[fitm]), tw1[fitm], rcond=None)
pred = design(tm) @ coef
res["sinusoid_test"] = dict(period_d=P, fitted_semi_amplitude=float(math.hypot(coef[1], coef[2])), n_fit=int(fitm.sum()), rms_fit=float(np.sqrt(np.mean((tw1 - pred)[fitm] ** 2))),
                            n_late=int(late.sum()), rms_late=float(np.sqrt(np.mean((tw1 - pred)[late] ** 2))),
                            late=[dict(year=round(float(yr(a)), 2), w1_obs=round(float(b), 3), w1_pred=round(float(c), 3)) for a, b, c in zip(tm[late], tw1[late], pred[late])])
flat = np.full(late.sum(), np.median(tw1[fitm]))
res["sinusoid_test"]["rms_late_constant_model"] = float(np.sqrt(np.mean((tw1[late] - flat) ** 2)))

# ---- ZTF DR24 r band (archive PSF photometry), main object only; later epochs are covered by @btrinos' follow-up
def ztf(path, band="zr", oid=None):
    o = []
    for r in csv.DictReader(open(path)):
        if r["filtercode"] != band or int(r["catflags"]) != 0: continue
        if oid and r["oid"] != oid: continue
        o.append((float(r["mjd"]), float(r["mag"]), r["oid"]))
    return o
def yearly(o):
    y = np.floor(yr([a for a, _, _ in o])).astype(int); m = np.array([b for _, b, _ in o])
    return {int(k): (round(float(np.median(m[y == k])), 2), int((y == k).sum())) for k in sorted(set(y))}
zt = ztf(os.path.join(raw, "ztf_lc_all.csv"), oid="831209300011348")
res["ztf_target_r_yearly"] = yearly(zt)
res["ztf_target_r_yearly_field1861"] = yearly(ztf(os.path.join(raw, "ztf_lc_all.csv"), oid="1861201300002565"))
res["ztf_target_n_r"] = len(zt); res["ztf_target_last_mjd"] = max(a for a, _, _ in zt)
zk = ztf(os.path.join(raw, "ztf_gaia20fgx.csv")); oids = {}
for a, b, c in zk: oids.setdefault(c, []).append((a, b, c))
main = max(oids.values(), key=len); res["ztf_known_Gaia20fgx_r_yearly"] = yearly(main)
# rise onset in ZTF r: broken line (constant, then linear) on nightly medians; bootstrap over nights; odd/even nights
t = np.array([a for a, _, _ in zt]); m = np.array([b for _, b, _ in zt]); nights = np.floor(t)
un = np.unique(nights); nt = np.array([np.median(t[nights == n]) for n in un]); nm = np.array([np.median(m[nights == n]) for n in un])
grid = np.arange(58300, 59400, 5.0)
def onset(tt, mm):
    best = (1e99, None)
    for tb in grid:
        x = np.clip(tt - tb, 0, None); A = np.c_[np.ones_like(tt), x]; c, *_ = np.linalg.lstsq(A, mm, rcond=None)
        s = float(np.sum(np.abs(mm - A @ c)))          # L1 misfit: robust to short dips
        if s < best[0]: best = (s, tb, c)
    return best[1], best[2]
tb, c = onset(nt, nm); bs = []
for _ in range(400):
    i = rng.integers(0, len(nt), len(nt)); bs.append(onset(nt[i], nm[i])[0])
lo, hi = np.percentile(bs, [2.5, 97.5])
res["ztf_rise_onset"] = dict(n_nights=len(nt), break_mjd=float(tb), break_year=float(yr(tb)), ci95_year=[float(yr(lo)), float(yr(hi))], plateau_r=float(c[0]), slope_mag_per_yr=float(c[1] * 365.25),
                             odd_nights_break_year=float(yr(onset(nt[0::2], nm[0::2])[0])), even_nights_break_year=float(yr(onset(nt[1::2], nm[1::2])[0])))
json.dump(res, open(os.path.join(out, "lightcurve_results.json"), "w"), indent=1)
r = dict(res); r["target_event"] = {k: v for k, v in res["target_event"].items() if k != "visits"}
print(json.dumps(r, indent=1))
