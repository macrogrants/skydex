"""Channel B follow-up of windows above threshold (or any planet named on the command line):
halves, sectors, per-epoch depths, SAP versus PDCSAP, centroid shift, other catalogued planets / TOIs on the star.
usage: python -I code/exomoon/12_trojan_vet.py [planet name ...] [--zmin=5.0]
Output: work/exomoon/trojan_summary/vet.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import csv, importlib.util, io, json, math, os, sys, urllib.request
import numpy as np
sys.path.insert(0, "code/exomoon")
import xlib as X
spec = importlib.util.spec_from_file_location("tj", "code/exomoon/10_trojan.py"); tj = importlib.util.module_from_spec(spec); spec.loader.exec_module(tj)
O = X.W + "/trojan_summary"
zmin = float(([a.split("=")[1] for a in sys.argv if a.startswith("--zmin=")] or ["5.0"])[0])
names = [a for a in sys.argv[1:] if not a.startswith("--")]

def toi_table():
    fn = X.W + "/cat/exofop_toi.csv"
    if not os.path.exists(fn):
        try:
            req = urllib.request.Request("https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv", headers={"User-Agent": "astro-archive-client/1.0"})
            open(fn, "wb").write(urllib.request.urlopen(req, timeout=300).read())
        except Exception as e:
            return None, "not checked: ExoFOP TOI table download failed (%s)" % str(e)[:80]
    return list(csv.DictReader(open(fn, encoding="utf-8", errors="replace"))), "ExoFOP TOI table"

def vet(name, key):
    o = json.load(open("%s/trojan/%s.json" % (X.W, name.replace(" ", "_"))))
    rows, extra = X.rows_with_toi(o["tic"])
    r = [x for x in rows if x["pl_name"] == name][0]
    for x in rows:
        if x["pl_name"] != name and "P_toi" in x: x["P"], x["t0b"] = x["P_toi"], x["t0b_toi"]
    rows = rows + extra
    r["P"], r["t0b"] = o["P_fit"], o["t0_fit_btjd"]; P, t0 = r["P"], r["t0b"]
    lc = X.load_lc(o["tic"]); t, sec = lc["t"], lc["sec"]
    T14d = r["T14_h"] / 24.0; D0 = o["D0_h"] / 24.0
    mask_all = X.transit_mask(t, rows); win = max(3 * T14d, 0.5)
    c = o["cen_" + key]; j = o["wid_" + key]; wph = [D0 / P, D0 / P + 10 / 360, D0 / P + 30 / 360][j]; noise = o["noise"][j]
    ph = ((t - t0) / P + 0.5) % 1.0 - 0.5
    ind = np.abs((ph - c + 0.5) % 1.0 - 0.5) < wph / 2
    out = dict(pl_name=name, window=key, eph_source=o.get("eph_source"), P_fit=P, P_cat=o["P_cat"], P_toi=o.get("P_toi"), Z=o["Z_" + key], centre_phase=c, centre_deg=c * 360, box_width_h=wph * P * 24, depth_ppm=o["depth_" + key] * 1e6, noise_ppm=noise * 1e6)
    def prep(flux):
        fl = X.flatten(t, flux, sec, mask_all, win); ok = np.isfinite(fl) & ~mask_all
        w = np.zeros(t.size)
        for s in np.unique(sec):
            m = (sec == s) & ok
            if m.sum() < 50: continue
            sg = X.robust_sigma(fl[m]); w[m & (fl < 5 * sg)] = 1 / sg ** 2
        return np.where(np.isfinite(fl), fl, 0.0), w
    fl, w = prep(lc["f"])
    def dep(m):
        m = m & ind & (w > 0)
        if m.sum() < 5: return None
        d = -np.sum(w[m] * fl[m]) / np.sum(w[m]); se = 1 / math.sqrt(np.sum(w[m]))
        return [float(d * 1e6), float(se * 1e6), int(m.sum())]
    allm = np.ones(t.size, bool)
    out["pdcsap_depth_white_se_n"] = dep(allm)
    infl = noise / (out["pdcsap_depth_white_se_n"][1] * 1e-6)           # red-noise inflation of the white-noise error
    out["red_noise_inflation"] = float(infl)
    tmid = np.median(t)
    out["first_half"] = dep(t < tmid); out["second_half"] = dep(t >= tmid)
    out["per_sector"] = {int(s): dep(sec == s) for s in np.unique(sec) if dep(sec == s)}
    # the planet's own transit, per sector, in the same flattened flux (transit points carry weight here: recompute weights without the mask)
    ind_dip = ind
    indp = np.abs(ph) < 0.5 * D0 / P
    wp = np.zeros(t.size)
    for s_ in np.unique(sec):
        m_ = (sec == s_) & np.isfinite(fl)
        if m_.sum() > 50:
            sg_ = X.robust_sigma(fl[m_ & ~mask_all]); wp[m_ & (fl < 5 * sg_)] = 1 / sg_ ** 2
    def depp(m):
        m = m & indp & (wp > 0)
        if m.sum() < 5: return None
        return [float(-np.sum(wp[m] * fl[m]) / np.sum(wp[m]) * 1e6), float(1e6 / math.sqrt(np.sum(wp[m]))), int(m.sum())]
    out["planet_per_sector"] = {int(s_): depp(sec == s_) for s_ in np.unique(sec) if depp(sec == s_)}
    out["planet_depth_all"] = depp(allm)
    ep = np.round((t - t0 - c * P) / P).astype(int); eps = []
    for e in np.unique(ep[ind]):
        d = dep(ep == e)
        if d: eps.append([int(e)] + d)
    eps = np.array(eps)
    if len(eps):
        wgt = 1 / eps[:, 2] ** 2; contrib = eps[:, 1] * wgt / np.sum(eps[:, 1] * wgt)
        out["n_epochs"] = int(len(eps)); out["epoch_median_depth_ppm"] = float(np.median(eps[:, 1])); out["epoch_frac_positive"] = float(np.mean(eps[:, 1] > 0))
        out["largest_single_epoch_share"] = float(np.max(contrib)); k_ = int(np.argmax(contrib))
        out["largest_epoch"] = dict(epoch=int(eps[k_, 0]), depth_ppm=float(eps[k_, 1]), se_ppm=float(eps[k_, 2]), t_btjd=float(t0 + c * P + eps[k_, 0] * P))
        keep = np.ones(len(eps), bool); keep[k_] = False
        out["depth_without_largest_epoch_ppm"] = float(np.sum(eps[keep, 1] * wgt[keep]) / np.sum(wgt[keep])) if keep.sum() else None
    # phase-curve check: subtract const + two orbital harmonics fitted outside the transit and the dip itself
    mfit = (w > 0) & ~ind
    Ah = np.vstack([np.ones(t.size), np.cos(2 * np.pi * ph), np.sin(2 * np.pi * ph), np.cos(4 * np.pi * ph), np.sin(4 * np.pi * ph)]).T
    sw_ = np.sqrt(w[mfit]); ch = np.linalg.lstsq(Ah[mfit] * sw_[:, None], fl[mfit] * sw_, rcond=None)[0]
    out["harmonic_coeffs_ppm"] = [float(x * 1e6) for x in ch]
    fl_keep = fl; fl = fl - Ah @ ch
    out["depth_after_harmonics_white_se_n"] = dep(allm)
    out["Z_after_harmonics"] = float(out["depth_after_harmonics_white_se_n"][0] * 1e-6 / noise) if out["depth_after_harmonics_white_se_n"] else None
    fl = fl_keep
    # SAP flux through the same steps
    fl_p, w_p = fl, w
    fl, w = prep(lc["sap"]); out["sap_depth_white_se_n"] = dep(allm)
    # centroid shift in the dip relative to out of dip (pixels), flattened the same way
    cen = {}
    for nm in ("cx", "cy"):
        v = np.where(np.isfinite(lc[nm]), lc[nm], 0.0)
        fc = X.flatten(t, v, sec, mask_all, win); ok = np.isfinite(fc) & (w_p > 0)
        a = fc[ok & ind]; b_ = fc[ok & ~ind]
        if a.size > 5: cen[nm] = [float(np.mean(a) - np.mean(b_)), float(X.robust_sigma(b_) / math.sqrt(a.size) * infl)]
    out["centroid_shift_pix_and_err"] = cen
    # other bodies on the star
    out["catalogue_siblings"] = [dict(pl_name=x["pl_name"], P=x["P"], ratio=x["P"] / P) for x in rows if x["pl_name"] != name]
    tois, src = toi_table(); out["toi_source"] = src
    if tois:
        out["tois_on_star"] = [dict(toi=q.get("TOI"), P=q.get("Period (days)"), disp=q.get("TFOPWG Disposition"), depth_ppm=q.get("Depth (ppm)"), epoch_bjd=q.get("Epoch (BJD)"))
                               for q in tois if str(q.get("TIC ID", "")).strip() == str(o["tic"])]
    return out

if __name__ == "__main__":
    S = json.load(open(O + "/summary.json")) if os.path.exists(O + "/summary.json") else {}
    todo = []
    import pandas as pd
    T = pd.read_csv(O + "/planets.csv")
    for _, q in T.iterrows():
        for key in ("L4", "L5"):
            if (q["pl_name"] in names) or (not names and q["Z_" + key] >= zmin): todo.append((q["pl_name"], key))
    res = []
    for name, key in todo:
        try: res.append(vet(name, key))
        except Exception as e:
            import traceback; traceback.print_exc(); res.append(dict(pl_name=name, window=key, error=repr(e)[:200]))
    json.dump(res, open(O + "/vet.json", "w"), indent=1)
    for r in res: print(json.dumps({k: v for k, v in r.items() if k not in ("per_sector", "tois_on_star")}, indent=None)[:1500]); print()
