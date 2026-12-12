"""BLIND calibration for one field and survey: colour transformations Roman -> archival bands, saturation and
non-linearity limits, local zero points, and scatter tables by magnitude and class.  Prints aggregates only; no
individual outlier is listed.  usage: 05_calibrate.py <field> <survey>
Outputs: work/irvar/calib/<field>_<survey>_calib.json, work/irvar/calib/<field>_<survey>_calib.txt (the printed summary)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, cmp, arch

field, survey = sys.argv[1], sys.argv[2]
OUT = os.path.join(W, "calib"); os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "%s_%s_calib.txt" % (field, survey)), "w")
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n")

F = cmp.Field(field); filts = F.filts
A = arch.load(field, survey); rb = arch.RBEAM[survey]; bands = [b for b in arch.BANDS[survey] if b in cmp.PAIRS[field]]
ep = 1858.879 + np.nanmedian(np.c_[[A["mjd_" + b].values for b in bands if "mjd_" + b in A]], axis=0) / 365.25 if any("mjd_" + b in A for b in bands) else np.full(len(A), np.nan)
A["epoch"] = ep
ra, dec, gi, pm = F.predict(A, ep)
A["ra_p"] = ra; A["dec_p"] = dec; A["gi"] = gi; A["pm"] = pm
P("field", field, "survey", survey, "rows", len(A), "epoch median %.2f" % np.nanmedian(ep), "Gaia-matched %d" % (gi >= 0).sum(), "r_beam", rb)
P("master info", json.dumps(F.M.attrs["info"]))
bm = F.beams(ra, dec, rb)
cal = dict(field=field, survey=survey, rbeam=rb, bands={}, filts=filts, master_info=F.M.attrs["info"], date=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
xy = F.proj(ra, dec)
for b in bands:
    cb = dict(pairs={}, scatter={}); cal["bands"][b] = cb
    m = A["m_" + b].values; e = A["e_" + b].values; okb = A["ok_" + b].values & ~A.ext.values
    f0 = cmp.ONEFILT[field][b]
    if f0 not in filts: continue
    cov = F.coverage(ra, dec, f0)
    inF = cov >= 2
    P("\n== band", b, "| archive usable & in Roman %s coverage (>=2 exp): %d ; all rows in coverage: %d" % (f0, (okb & inF).sum(), inF.sum()))
    # ---- bright limit (amendment 2): residual of isolated beams against archival magnitude, single filter, aggregate only
    has = bm["prim_" + f0].values >= 0; sat = bm["sat_" + f0].values; usef = bm["use_" + f0].values; iso = bm["iso_" + f0].values
    y1 = bm["mab_" + f0].values - m
    mid = okb & inF & has & iso & usef & np.isfinite(y1)
    a0p = -float(np.median(y1[mid])) if mid.sum() > 50 else np.nan
    d1 = y1 + a0p
    rows = []
    for lo in np.arange(6, 22.01, 0.5):
        s0 = okb & inF & (m >= lo) & (m < lo + 0.5)
        if s0.sum() < 15: continue
        s = s0 & has & iso & np.isfinite(d1)
        med = float(np.median(d1[s])) if s.sum() >= 20 else np.nan
        sg = float(cmp.robust_sigma(d1[s])) if s.sum() >= 20 else np.nan
        fo = float((np.abs(d1[s]) > 0.5).mean()) if s.sum() >= 20 else np.nan
        rows.append((lo, int(s0.sum()), float(sat[s0].mean()), float((~has[s0]).mean()), float(usef[s0].mean()), int(s.sum()), med, sg, fo))
    P("  mag_lo  N  frac_SATbit  frac_no_Roman_source  frac_usable | iso beams: n  median  scatter  frac>0.5mag")
    for r in rows: P("  %5.1f %6d   %.3f   %.3f   %.3f | %5d  %+.3f  %.3f  %.3f" % r)
    good = [r for r in rows if np.isfinite(r[7])]
    mhard = np.nan
    if good:
        ib = int(np.argmin([r[7] for r in good]))
        mhard = good[0][0]                               # if no bin fails, the brightest tabulated bin edge
        for r in good[:ib + 1][::-1]:                    # from the best bin towards bright magnitudes
            if abs(r[6]) > 0.10 or r[7] > 0.15 or r[8] > 0.10:
                mhard = r[0] + 0.5; break
    mbright = mhard + 0.5
    if survey != "tmass":
        pt = os.path.join(OUT, "%s_tmass_calib.json" % field)
        if os.path.exists(pt):
            tb = json.load(open(pt))["bands"].get(b, {}).get("m_bright", np.nan)
            if np.isfinite(tb) and not (mbright >= tb):
                P("  m_bright from this survey %.2f replaced by the 2MASS-based limit %.2f" % (mbright, tb)); mbright = tb
    cb["m_hard"] = float(mhard); cb["m_bright"] = float(mbright); cb["a0_prelim"] = a0p
    satb = [r[0] for r in rows if r[2] >= 0.05]
    cb["m_satbit"] = float(max(satb) + 0.5) if satb else np.nan
    P("  m_hard %.2f  m_bright %.2f (archival %s; Roman measurements brighter than this are limits)  [SATURATED bit set for >5%% of stars brighter than %.1f]" % (mhard, mbright, b, cb["m_satbit"]))
    msat = mbright - 0.5                                # calibrators must be fainter than m_bright (msat + 0.5 below)
    # ---- colour transformations
    for k, (f1, f2) in enumerate(cmp.PAIRS[field][b]):
        if f1 not in filts or f2 not in filts: continue
        c = okb & (e < 0.05) & bm["use_" + f1].values & bm["use_" + f2].values & bm["iso_" + f1].values & (m > msat + 0.5 if np.isfinite(msat) else True) & ~bm["neb_" + f1].values
        if c.sum() < 100: P("  pair", f1, f2, "too few calibrators:", int(c.sum())); continue
        C = (bm["mab_" + f1] - bm["mab_" + f2]).values; y = m - bm["mab_" + f1].values
        co, s, ok = cmp.fit_poly(np.where(c, C, np.nan), np.where(c, y, np.nan))
        cmin, cmax = np.nanpercentile(C[c], [0.5, 99.5])
        cb["pairs"][str(k)] = dict(f1=f1, f2=f2, coef=[float(x) for x in co], cmin=float(cmin), cmax=float(cmax), ncal=int(c.sum()), sig=float(s))
        P("  pair %d %s,%s: ncal %d  m_%s - m_AB(%s) = %.3f %+.3f C %+.3f C^2 (C = %s-%s, range %.2f..%.2f)  clipped rms %.3f" % (k, f1, f2, c.sum(), b, f1, co[2], co[1], co[0], f1, f2, cmin, cmax, s))
    c1 = okb & (e < 0.05) & bm["use_" + f0].values & bm["iso_" + f0].values & (m > msat + 0.5 if np.isfinite(msat) else True)
    if c1.sum() >= 100:
        y = (m - bm["mab_" + f0].values)[c1]
        cb["one"] = dict(f=f0, a0=float(np.median(y)), sig=float(cmp.robust_sigma(y)), ncal=int(c1.sum()))
        P("  single filter %s: a0 %.3f robust scatter %.3f (n %d)" % (f0, cb["one"]["a0"], cb["one"]["sig"], c1.sum()))
    # ---- residuals, local zero point, non-linearity limit, scatter tables
    msyn, which, erom, f1u, cext = cmp.synth(field, bm, b, cal, filts)
    d = msyn - m
    cl = cmp.classes(bm, f1u, filts)
    ringamb = np.zeros(len(A), bool)
    for f in filts: ringamb |= (f1u == f) & bm["ringamb_" + f].values
    calm = okb & np.isfinite(d) & (which >= 0) & (which < 9) & (cl == "iso") & (e < 0.1) & (m > msat + 0.5 if np.isfinite(msat) else True) & (np.abs(d - np.nanmedian(d[okb & np.isfinite(d)])) < 0.5)
    zp, cnt = cmp.local_zp(xy[calm], d[calm], xy)
    np.savez(os.path.join(OUT, "%s_%s_zpcal_%s.npz" % (field, survey, b)), xy=xy[calm], d=d[calm])   # frozen calibrators for 06_select.py
    P("  local zero point: calibrators %d ; median |zp| %.3f ; 5-95%% range %.3f..%.3f ; positions without a local zp: %d" % (calm.sum(), np.nanmedian(np.abs(zp)), *np.nanpercentile(zp, [5, 95]), int(np.isnan(zp[okb & inF]).sum())))
    d2 = d - np.nan_to_num(zp)
    mn = mbright
    roman_ok = (msyn - np.nan_to_num(zp) >= mn) if np.isfinite(mn) else np.ones(len(A), bool)      # limit applies on the Roman side
    for w in sorted(set(which[which >= 0])):
        for c in ("iso", "crowd", "neb"):
            bins = []; sig = []; nn = []
            for lo in np.arange(8, 22, 0.5):
                s = okb & inF & np.isfinite(d2) & (which == w) & (cl == c) & (m >= lo) & (m < lo + 0.5) & roman_ok & (m >= mn if np.isfinite(mn) else True)
                if s.sum() >= 30:
                    bins.append(float(lo)); sig.append(float(cmp.robust_sigma(d2[s]))); nn.append(int(s.sum()))
            if bins:
                cb["scatter"]["%d|%s" % (w, c)] = dict(bins=bins, sigma=sig, n=nn)
                P("  scatter which=%d class=%s:" % (w, c), " ".join("%.1f:%.3f(%d)" % (x, y, z) for x, y, z in zip(bins, sig, nn)))
    use = okb & inF & np.isfinite(d2) & roman_ok
    P("  comparisons available: %d of %d usable archival stars in coverage; by which: %s ; by class: %s ; ring-ambiguous: %d ; colour-extrapolated: %d ; shortvar: %d"
      % (use.sum(), (okb & inF).sum(), dict(pd.Series(which[use]).value_counts()), dict(pd.Series(cl[use]).value_counts()), int((ringamb & use).sum()), int((cext & use).sum()),
         int(sum(((f1u == f) & bm["shortvar_" + f].values & use).sum() for f in filts))))
    # distribution of |Delta| in aggregate only (counts above fixed levels; no objects listed)
    P("  aggregate tail of |Delta| (after local zp), counts above 0.5/1.0/1.5/2.0/3.0 mag: %s (brighter) %s (fainter)" % (
        [int(((d2 < -x) & use).sum()) for x in (0.5, 1.0, 1.5, 2.0, 3.0)], [int(((d2 > x) & use).sum()) for x in (0.5, 1.0, 1.5, 2.0, 3.0)]))
json.dump(cal, open(os.path.join(OUT, "%s_%s_calib.json" % (field, survey)), "w"), indent=1)
P("written", os.path.join("work/irvar/calib", "%s_%s_calib.json" % (field, survey)))
