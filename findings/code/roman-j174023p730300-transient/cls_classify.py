"""Classification driver (task 7): fits every supernova class to the forced light curves of the objects in a table and
applies RULES_classification.txt.
usage: cls_classify.py <objects.csv> [--ids a,b,...] [--out work/transients2/cls/fits]
objects.csv columns:
   id, tag          light curve = work/transients2/cls/<tag>/lc_<id>.csv  (or 'lcfile' with an explicit path)
   status           known | new
   flux             raw | baseline     (baseline = one free constant per filter: host light under the aperture)
   zkind,z,zlo,zhi,zsource     host redshift (spec | phot | none)
   mwebv            Milky Way E(B-V)
   drop             filters to leave out (list separated by ';'), optional;  mjd_min, mjd_max optional;  err_scale_before
                    (optional pair 'mjd;factor': errors of points before that MJD are multiplied by the factor)
   host_*, note     copied to the output table
Outputs per object in <out>/: <id>_classes.csv (class x mode table), <id>_best.json, <id>_fit.png, <id>_row.json."""
import sys, os, json, argparse, numpy as np, pandas as pd
sys.path.insert(0, "code/transients2"); import cls_fit as cf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
COL = {"Ia": "#257de0", "II": "#f47230", "IIn": "#00b894", "SE": "#f2a600", "SLSN": "#ee7fac"}; INK = "#1f2430"; MUTED = "#6b7280"
FLAG = {"allowed": "A", "disfavoured": "D", "excluded": "X", "poor fit": "P", "not tested": "-"}

def load(o):
    path = o.get("lcfile") if isinstance(o.get("lcfile"), str) and o.get("lcfile") else "work/transients2/cls/%s/lc_%s.csv" % (o["tag"], o["id"])
    t = pd.read_csv(path); t["filt"] = t.filt.str.lower(); t = t[np.isfinite(t.flux_nJy) & np.isfinite(t.err_nJy) & (t.err_nJy > 0)]
    if isinstance(o.get("drop"), str) and o["drop"]: t = t[~t.filt.isin(o["drop"].split(";"))]
    if np.isfinite(o.get("mjd_min", np.nan)): t = t[t.mjd >= o["mjd_min"]]
    if np.isfinite(o.get("mjd_max", np.nan)): t = t[t.mjd <= o["mjd_max"]]
    if isinstance(o.get("err_scale_before"), str) and ";" in o["err_scale_before"]:
        m_, k_ = map(float, o["err_scale_before"].split(";")); t = t.copy(); t.loc[t.mjd < m_, "err_nJy"] *= k_
    return pd.DataFrame(dict(mjd=t.mjd.values, filt=t.filt.values, flux=t.flux_nJy.values, err=t.err_nJy.values)), path

def plot(o, lc, res, tab, lab, out):
    mode = "host" if ("host", "Ia") in res["best"] or any(k[0] == "host" for k in res["best"]) else "free"
    fl = sorted(lc.filt.unique()); n = len(fl); nc = min(n, 3); nr = int(np.ceil(n / nc))
    fig, axs = plt.subplots(nr, nc, figsize=(4.2 * nc, 2.9 * nr + 0.9), sharex=True, squeeze=False)
    t0, t1 = lc.mjd.min(), lc.mjd.max(); pad = max(8.0, 0.12 * (t1 - t0)); tt = np.linspace(t0 - pad, t1 + pad, 160); hs = {}
    for k, f in enumerate(fl):
        ax = axs[k // nc][k % nc]; g = lc[lc.filt == f]
        for c in cf.CLASSES:
            b = res["best"].get((mode, c))
            if b is None or f not in b["bands"]: continue
            hs[c], = ax.plot(tt, cf.model_flux(b, res["mwebv"], f, tt), color=COL[c], lw=2, zorder=2)
        ax.errorbar(g.mjd, g.flux, yerr=g.err, fmt="o", ms=5, color=INK, ecolor=INK, elinewidth=1, capsize=0, zorder=3)
        ax.axhline(0, color=MUTED, lw=0.6, zorder=1); ax.set_title(f.upper(), fontsize=10, color=INK, loc="left"); ax.grid(True, color="#e5e7eb", lw=0.6); ax.set_axisbelow(True)
        lo = min(0, (g.flux - g.err).min()); hi = (g.flux + g.err).max(); ax.set_ylim(lo - 0.15 * (hi - lo), hi + 0.35 * (hi - lo))
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        if k % nc == 0: ax.set_ylabel("flux (nJy)")
        if k // nc == nr - 1: ax.set_xlabel("MJD")
    for k in range(n, nr * nc): axs[k // nc][k % nc].axis("off")
    v = {r["cls"]: r for _, r in tab[tab["mode"] == mode].iterrows()}
    labs = ["%s  %s  chi2 %.1f/%d  z %.2f" % (c, v[c]["verdict"], v[c]["chi2"], v[c]["dof"], v[c]["z"]) for c in hs]
    fig.legend([hs[c] for c in hs], labs, loc="upper center", ncol=min(3, max(1, len(hs))), frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.985 - 0.045 / nr * 0))
    zs = ("host z %.3f (%s, %s)" % (o["z"], o["zkind"], o.get("zsource", "")) if mode == "host" else "free redshift (no host redshift)")
    fig.suptitle("%s   best fit of each class, %s%s   ->   %s" % (o["id"], zs, ", free baseline per filter" if res["baseline"] else "", lab["label"]), fontsize=9.5, color=INK, y=0.995 + 0.0)
    fig.tight_layout(rect=(0, 0, 1, (0.90 if nr > 1 else 0.80))); fig.savefig("%s/%s_fit.png" % (out, o["id"]), dpi=110); plt.close(fig)

def one(o, out):
    lc, path = load(o)
    if len(lc) < 3 or (lc.flux > 3 * lc.err).sum() < 1:
        row = dict(id=o["id"], status=o["status"], label="not fitted (fewer than 3 points or no detection)", confidence="none", n_points=len(lc)); json.dump(row, open("%s/%s_row.json" % (out, o["id"]), "w"), default=float); return row
    zp = None if o["zkind"] == "none" else dict(z=float(o["z"]), lo=float(o["zlo"]), hi=float(o["zhi"]), kind=o["zkind"])
    res = cf.fit_object(lc, zp, float(o["mwebv"]), baseline=(o["flux"] == "baseline"), verbose=True); tab = cf.class_table(res); lab = cf.label_object(lc, res, tab)
    gm = tab[(tab["mode"] == ("host" if (tab["mode"] == "host").any() else "free")) & (tab.verdict != "not tested")]
    if len(gm) and gm.sort_values("dchi2").iloc[0]["dof"] <= 0:      # amendment 5: no degrees of freedom -> no label
        lab = dict(lab, label="unclassified (too few points for the free parameters)", confidence="none", note="best class has dof <= 0: 'allowed' carries no weight; an exclusion means the class cannot reproduce the points at all")
    tab.to_csv("%s/%s_classes.csv" % (out, o["id"]), index=False); json.dump({"%s|%s" % k: v for k, v in res["best"].items()}, open("%s/%s_best.json" % (out, o["id"]), "w"), default=float)
    pd.DataFrame([dict(cls=r["cls"], source=r["source"], z=r["z"], chi2=r["chi2"], chi2_shape_only=r["chi2_free"], MB=r["MB"], MB_shape_only=r["MB_free"], t0=r["t0"], ndata=r["ndata"], pars=json.dumps(r["pars"])) for r in res["fits"]]).to_csv("%s/%s_allfits.csv" % (out, o["id"]), index=False)
    try: plot(o, lc, res, tab, lab, out)
    except Exception as ex: print("plot failed", o["id"], repr(ex)[:200])
    det = lc[lc.flux > 3 * lc.err]
    row = dict(id=o["id"], status=o["status"], lc=path, flux_mode=o["flux"], mwebv=o["mwebv"], n_points=len(lc), n_epochs=int(len(np.unique(np.round(lc.mjd)))), n_filters=int(lc.filt.nunique()),
               n_det=len(det), n_det_epochs=int(len(np.unique(np.round(det.mjd)))), span_det_d=round(float(det.mjd.max() - det.mjd.min()), 1), multi_epoch=bool(lab["multi"]),
               z_host=o.get("z", np.nan), z_lo=o.get("zlo", np.nan), z_hi=o.get("zhi", np.nan), z_kind=o["zkind"], z_source=o.get("zsource", ""), label=lab["label"], confidence=lab["confidence"], label_note=lab["note"])
    for k in o.index:
        if k.startswith("host_") or k == "note": row[k] = o[k]
    for mode in ("host", "free"):
        g = tab[tab["mode"] == mode]
        if len(g) == 0:
            for c in cf.CLASSES: row["%s_%s" % (c, mode)] = "no host z"
            continue
        gg = g[g.verdict != "not tested"]; best = gg.sort_values("dchi2").iloc[0]; row["best_class_" + mode] = best["cls"]; row["best_chi2_dof_" + mode] = "%.1f/%d" % (best["chi2"], best["dof"])
        row["best_z_" + mode] = best["z"]; row["best_MB_" + mode] = best["MB"]
        for _, r in g.iterrows():
            row["%s_%s" % (r["cls"], mode)] = r["verdict"]
            if r["verdict"] != "not tested": row["%s_%s_chi2_dof" % (r["cls"], mode)] = "%.1f/%d" % (r["chi2"], r["dof"]); row["%s_%s_dchi2" % (r["cls"], mode)] = r["dchi2"]
        alt = gg[gg.cls != "Ia"].sort_values("dchi2")
        if len(alt): row["best_alt_" + mode] = alt.iloc[0]["cls"]; row["best_alt_chi2_dof_" + mode] = "%.1f/%d (%s, z %.2f)" % (alt.iloc[0]["chi2"], alt.iloc[0]["dof"], alt.iloc[0]["source"], alt.iloc[0]["z"])
        b = res["best"].get((mode, "Ia"))
        if b is not None:
            mi = b.get("minuit", {}); er = mi.get("errors", {}); va = mi.get("values", {})
            row.update({"Ia_z_" + mode: b["z"], "Ia_z_err_" + mode: er.get("z", np.nan), "Ia_t0_" + mode: round(b["t0"], 2), "Ia_t0_err_" + mode: er.get("t0", np.nan), "Ia_x1_" + mode: round(b["pars"]["x1"], 2), "Ia_x1_err_" + mode: er.get("x1", np.nan),
                        "Ia_c_" + mode: round(b["pars"]["c"], 3), "Ia_c_err_" + mode: er.get("c", np.nan), "Ia_MB_" + mode: round(b["MB"], 2) if np.isfinite(b["MB"]) else np.nan, "Ia_MB_shape_only_" + mode: round(b["MB_free"], 2) if np.isfinite(b["MB_free"]) else np.nan,
                        "Ia_chi2_shape_only_" + mode: round(b["chi2_free"], 1), "Ia_x1c_normal_" + mode: bool(abs(b["pars"]["x1"]) < 2.98 and -0.298 < b["pars"]["c"] <= 0.3)})
    json.dump(row, open("%s/%s_row.json" % (out, o["id"]), "w"), default=float); return row

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("objects"); ap.add_argument("--ids", default=""); ap.add_argument("--out", default="work/transients2/cls/fits"); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); O = pd.read_csv(a.objects, dtype=dict(id=str, drop=str, lcfile=str, err_scale_before=str)); pd.set_option("display.width", 250)
    if a.ids: O = O[O.id.isin(a.ids.split(","))]
    for _, o in O.iterrows():
        print("==", o["id"], flush=True); r = one(o, a.out); print("   ->", r.get("label"), "|", r.get("confidence"), flush=True)
        f = "%s/%s_classes.csv" % (a.out, o["id"])
        if os.path.exists(f): print(pd.read_csv(f)[["mode", "cls", "source", "z", "chi2", "dof", "dchi2", "verdict", "MB", "chi2_shape_only", "MB_shape_only", "pars"]].to_string(index=False), flush=True)
