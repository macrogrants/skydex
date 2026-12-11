#!/usr/bin/env python
"""Step 14: purity from the pixel-level sample.

Samples:
  random   the three strips drawn with a fixed seed before any pixel was fetched (pix/strips.json);
  all      those plus the control strip of the published 15-min variable and the strips fetched for the highlighted
           objects, with the highlighted stars themselves removed (the other stars of those strips were not chosen).
For each catalogue star:  V = variability reproduced in my aperture photometry of the pixels at the catalogue frequency
(empirical p <= 0.01 against 300 quiet stars of the same magnitude, amplitude within 0.3-2 of the catalogue value);
C = V and centred on the star (amplitude map if its peak has S/N >= 8, else ring test); O = V but centred elsewhere;
N = not reproduced.  The pixel photometry shares the photons of the catalogue photometry: it tests the processing
(PSF fitting, neighbours, detrending), not photon-noise false alarms; those are bounded by the time-shuffle control.
Output: work/lmcvar/catalogue/summary_purity.csv and printed tables.
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
SEL = os.path.join(V.W, "sel"); PIX = os.path.join(V.W, "pix"); OUT = os.path.join(V.W, "catalogue"); os.makedirs(OUT, exist_ok=True)


def wilson(k, n, z=1.0):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def table(R, by, label):
    rows = []
    for k, g in list(R.groupby(by, observed=True)) + [("ALL", R)]:
        n = len(g); v = int(g.var_ok.sum()); c = int(g.confirmed.sum()); o = int((g.var_ok & (g.loc_final == "off_target")).sum()); lo, hi = wilson(c, n); lo2, hi2 = wilson(v, n)
        rows.append(dict(sample=label, group=str(k), n=n, reproduced=v, centred=c, elsewhere=o, not_reproduced=n - v, frac_reproduced=round(v / n, 3) if n else np.nan,
                         frac_confirmed=round(c / n, 3) if n else np.nan, conf_lo=round(lo, 3), conf_hi=round(hi, 3)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    R = pd.read_csv(os.path.join(PIX, "verify_final.csv"))
    M = pd.read_parquet(os.path.join(SEL, "catalogue_periodic.parquet"))[["det", "sid", "name", "cls", "mag", "p2p", "Ph", "A_meas", "A_conf", "spikebin", "Z", "in_bycatch"]].rename(columns={"mag": "cmag"})
    R = R.merge(M, on=["det", "sid"], how="left"); R["in_cat"] = R.cls.notna()
    rnd = ["%s_c%d" % (d, k) for d, k in json.load(open(os.path.join(PIX, "strips.json")))["random_strips"]]
    hl = json.load(open(os.path.join(PIX, "highlight_strips.json"))) if os.path.exists(os.path.join(PIX, "highlight_strips.json")) else []
    hnames = set(n for _, _, n in hl)
    R["random"] = R.strip.isin(rnd); R["is_highlight"] = R.name.isin(hnames)
    C = R[R.in_cat & ~R.is_highlight].copy()
    C["magbin"] = pd.cut(C.cmag, [16, 20, 21, 22, 24]); C["ampbin"] = pd.cut(C.p2p, [0, 0.01, 0.02, 0.05, 1]); C["dA"] = np.where(C.A_conf, "dateA confirmed", np.where(C.A_meas, "dateA not confirmed", "dateA not measurable"))
    C["Pbin"] = pd.cut(C.Ph, [0, 1, 2, 4, 6, 8.6]); C["Zbin"] = pd.cut(C.Z, [19, 25, 40, 100, 1e6])
    T = []
    for lab, S in (("random strips", C[C.random]), ("all strips", C)):
        for by in ("cls", "magbin", "ampbin", "Pbin", "Zbin", "dA", "spikebin", "in_bycatch"):
            t = table(S, by, lab); t.insert(1, "by", by); T.append(t if by == "cls" else t[t.group != "ALL"])
    T = pd.concat(T, ignore_index=True); T.to_csv(os.path.join(OUT, "summary_purity.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
    print(T.to_string(index=False))
    q = R[R.kind == "quiet"]; print(f"\nquiet-star controls (tested at the frequency of a random catalogue star): {len(q)}; reproduced {int(q.var_ok.sum())}; 'confirmed' {int(q.confirmed.sum())}")
    for k in ("copy", "blend"):
        g = R[(R.kind == k) & ~R.in_cat]
        if len(g): print(f"rejected as {k}: {len(g)} in strips; variability reproduced {int(g.var_ok.sum())}; centred on the star {int(g.confirmed.sum())}; centred elsewhere {int((g.var_ok & (g.loc_final == 'off_target')).sum())}")
    # sample before amendment A6 (catalogue stars + stars removed by A6 that were tested)
    old = R[(R.in_cat | (R.kind == "blend") | (R.kind.astype(str).str.startswith("cat:") & ~R.in_cat)) & ~R.is_highlight]
    for lab, S in (("random strips", old[old.random]), ("all strips", old)):
        print(f"before A6, {lab}: n = {len(S)}, reproduced {int(S.var_ok.sum())}, confirmed {int(S.confirmed.sum())} ({S.confirmed.mean():.3f})")
    for lab, S in (("random strips", C[C.random]), ("all strips", C)):
        print(f"localisation rule before A8, {lab}: n = {len(S)}, confirmed {int(S.confirmed_A7.sum())} ({S.confirmed_A7.mean():.3f}); by class:",
              {k: f"{int(g.confirmed_A7.sum())}/{len(g)}" for k, g in S.groupby('cls')})
    vd = os.path.join(PIX, "verify_dips.csv")
    if os.path.exists(vd):
        Dp = pd.read_csv(vd)
        for lab, S in (("random strips", Dp[Dp.strip.isin(rnd)]), ("all strips", Dp)):
            print(f"eclipse-event stars, {lab}: n = {len(S)}, dip reproduced {int(S.dip_ok.sum())}, and centred on the star {int(S.on_target.sum())}")
