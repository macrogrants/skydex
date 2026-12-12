"""Two-date verdict table for forced photometry (rule R6 of RULES_classification.txt): brightened / faded / constant between
the first and the last date of each object, per-filter fluxes on both dates, and the nearest extended Roman source.
usage: cls_rapid.py <tag> <out.csv> [id,id,...]     (reads work/transients2/cls/<tag>/lc_<id>.csv and hosts.csv)"""
import sys, os, glob, numpy as np, pandas as pd
def ab(f): return round(31.4 - 2.5 * np.log10(f), 2) if f > 0 else np.nan
def run(tag, out, ids=None):
    OUT = "work/transients2/cls/" + tag; H = pd.read_csv(OUT + "/hosts.csv") if os.path.exists(OUT + "/hosts.csv") else pd.DataFrame(columns=["id"]); rows = []
    for f in sorted(glob.glob(OUT + "/lc_*.csv")):
        lc = pd.read_csv(f); oid = str(lc.id.iloc[0])
        if ids and oid not in ids: continue
        e = sorted(lc.epoch.unique()); e1, e2 = e[0], e[-1]; a = lc[lc.epoch == e1].set_index("filt"); b = lc[lc.epoch == e2].set_index("filt"); com = [x for x in a.index if x in b.index]
        d = b.loc[com, "flux_nJy"] - a.loc[com, "flux_nJy"]; v = b.loc[com, "err_nJy"] ** 2 + a.loc[com, "err_nJy"] ** 2
        D = (d / v).sum() / (1 / v).sum(); eD = (1 / v).sum() ** -0.5; sig = D / eD
        r = dict(id=oid, date1=e1, date2=e2, n_filters=len(com), mean_change_nJy=round(D, 1), change_err_nJy=round(eD, 1), change_sigma=round(sig, 1),
                 verdict="brightened" if sig > 5 else ("faded" if sig < -5 else "constant"), n_filters_5sig_up=int((d / np.sqrt(v) > 5).sum()), n_filters_5sig_down=int((d / np.sqrt(v) < -5).sum()))
        for x in com:
            r["%s_d1_nJy" % x] = a.loc[x, "flux_nJy"]; r["%s_d1_err" % x] = a.loc[x, "err_nJy"]; r["%s_d2_nJy" % x] = b.loc[x, "flux_nJy"]; r["%s_d2_err" % x] = b.loc[x, "err_nJy"]
            r["%s_d1_ab" % x] = ab(a.loc[x, "flux_nJy"]) if a.loc[x, "flux_nJy"] > 3 * a.loc[x, "err_nJy"] else ">%.2f" % (31.4 - 2.5 * np.log10(3 * a.loc[x, "err_nJy"]))
            r["%s_d2_ab" % x] = ab(b.loc[x, "flux_nJy"]) if b.loc[x, "flux_nJy"] > 3 * b.loc[x, "err_nJy"] else ">%.2f" % (31.4 - 2.5 * np.log10(3 * b.loc[x, "err_nJy"]))
        h = H[(H.id.astype(str) == oid) & (H.get("host_rank", 0) == 1)]
        if len(h):
            h = h.iloc[0]; on = (h.sep < 1.5) or (h.sep < 2 * h.semimajor)
            r.update(on_galaxy="yes" if on else "no", nearest_ext_sep_arcsec=round(h.sep, 2), nearest_ext_r50_arcsec=round(h.r50, 2), nearest_ext_semimajor_arcsec=round(h.semimajor, 2), nearest_ext_d50=round(h.d50, 1), nearest_ext_dA=round(h.dA, 1), host_adopted=("yes" if h.dA < 4 else "no"),
                     nearest_ext_ra=round(h.ra, 6), nearest_ext_dec=round(h.dec, 6), nearest_ext_kron_f158=h.get("kron_f158", np.nan), nearest_ext_kron_f106=h.get("kron_f106", np.nan))
        else: r.update(on_galaxy="no", nearest_ext_sep_arcsec=np.nan, note_host="no extended Roman catalogue source within 12 arcsec")
        rows.append(r)
    t = pd.DataFrame(rows); t.to_csv(out, index=False); return t
if __name__ == "__main__":
    t = run(sys.argv[1], sys.argv[2], set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None); pd.set_option("display.width", 250)
    print(t[[c for c in t.columns if not c.endswith("_err") and not c.endswith("_nJy") or c.startswith("mean")]].to_string(index=False))
