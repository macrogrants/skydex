"""Selection for a streamed sector run (results.csv + meta.csv from local_run.py): rules T and S of CRITERIA_transits.txt, the
mirrored-flux control counts, and the blind recovery of TOIs. Then fetches the QLP light curve of every hit into lc/hit_<tic>.npz
(a few hundred kB in total) so that 06_vet.py can plot it. Writes tls_all.csv, hits.csv, tls_counts.json.
The eclipsing-binary pass was not run on streamed sectors, so "already flagged by the EB search" is not applied here; deep eclipses
are removed by the depth ceiling, the odd/even test and the phase-0.5 test instead.
Usage: 22_select_stream.py <sector> <dir with results.csv and meta.csv>"""
import sys, os, io, json, importlib, requests, pandas as pd, numpy as np
from astropy.io import fits
sector = int(sys.argv[1]); src = sys.argv[2]
o = pd.read_csv(os.path.join(src, "results.csv"), low_memory=False).drop_duplicates("tic"); m = pd.read_csv(os.path.join(src, "meta.csv"), low_memory=False).drop_duplicates("tic")
d = m.merge(o, on="tic", how="left")
def T(d, p="", deep=False):
    r = (d[p + "sde"] >= 9) & (d[p + "snr"] >= 8) & (d[p + "depth"] >= 0.0005) & (d[p + "ntr"] >= 3) & (d[p + "oe"] < 3) & (d[p + "sec_sigma"].abs() < 3) & \
        (d[p + "dur_ratio"] >= 0.3) & (d[p + "dur_ratio"] <= 1.6) & (d[p + "min_tr"] >= 0.3 * d[p + "mean_tr"])
    return r if deep else r & (d[p + "depth"] <= 0.01)
def S(d, p=""): return (d[p + "se_depth"] >= 0.005) & (d[p + "se_snr"] >= 12) & (d[p + "se_snr2"] < 6)
ok = d.status == "ok"
for p in ("", "inv_"):
    d[p + "T"] = T(d, p) & ok; d[p + "Tdeep"] = T(d, p, True) & ok; d[p + "S"] = S(d, p) & ok
d["T_keep"] = d["T"] & ~d["inv_T"]; d["S_keep"] = d["S"] & ~d["inv_S"] & ~d["T"]
d.to_csv("tls_all.csv", index=False)
C = dict(sector=sector, n_light_curves_looked_up=int(len(m)), tic_selection=m["select"].value_counts().to_dict(),
         search_status=d[d["select"] == "dwarf"].status.fillna("pending").str.replace(r":.*", "", regex=True).value_counts().to_dict(), n_dwarfs_searched=int(ok.sum()),
         rule_T=dict(real=int(d["T"].sum()), mirrored=int(d["inv_T"].sum()), both=int((d["T"] & d["inv_T"]).sum())),
         rule_T_without_depth_ceiling=dict(real=int(d["Tdeep"].sum()), mirrored=int(d["inv_Tdeep"].sum())),
         rule_S=dict(real=int(d["S"].sum()), mirrored=int(d["inv_S"].sum())), T_kept=int(d.T_keep.sum()), S_kept=int(d.S_keep.sum()))
try:
    N = importlib.import_module("09_novelty_final")
    r = requests.get("https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv", headers=N.UA, timeout=180)
    t = pd.read_csv(io.StringIO(r.text))
    pc = [c for c in t.columns if c.startswith("Period (days)")][0]; dc = [c for c in t.columns if c.startswith("Depth (ppm)")][0]; disp = [c for c in t.columns if "TFOPWG Disp" in c][0]
    t = t.rename(columns={"TIC ID": "tic", pc: "toi_P", dc: "toi_depth_ppm", disp: "toi_disp"})[["tic", "TOI", "toi_P", "toi_depth_ppm", "toi_disp"]]
    j = d[ok].merge(t, on="tic", how="inner")
    pm = lambda P, q: np.isfinite(q) and q > 0 and any(abs(P / q - r_) < 0.02 * r_ for r_ in (0.5, 1.0, 2.0))
    j["p_ok"] = [pm(a_, b_) for a_, b_ in zip(j.P, j.toi_P)]; j["in_range"] = (j.toi_P >= 0.6) & (j.toi_P <= 8.9)
    j.to_csv("tls_toi_recovery.csv", index=False); q = j[j.in_range]; nf = q[~q.toi_disp.fillna("").isin(["FP", "FA"])]
    f = lambda q: dict(n=int(len(q)), period_recovered_any_sde=int(q.p_ok.sum()), period_recovered_sde_ge_9=int((q.p_ok & (q.sde >= 9)).sum()),
                       pass_rule_T_no_depth_ceiling_and_period=int((q.p_ok & q.Tdeep).sum()), pass_rule_T_and_period=int((q.p_ok & q["T"]).sum()),
                       shallow_under_1pct=int((q.toi_depth_ppm < 10000).sum()), shallow_pass_rule_T_and_period=int((q.p_ok & q["T"] & (q.toi_depth_ppm < 10000)).sum()))
    C["toi_recovery"] = dict(toi_rows_in_table=int(len(t)), tois_on_searched_dwarfs=int(len(j)), period_0p6_8p9_all=f(q), period_0p6_8p9_not_false_positive=f(nf),
                             dispositions=q.toi_disp.fillna("none").value_counts().to_dict())
except Exception as e: C["toi_recovery"] = "error: " + repr(e)[:200]
json.dump(C, open("tls_counts.json", "w"), indent=1); print(json.dumps(C, indent=1))
t_ = d[d.T_keep].copy(); t_["cls"] = "periodic"
s_ = d[d.S_keep].copy(); s_["cls"] = "single"; s_["P"] = 1000.0; s_["t0"] = s_.se_t; s_["dur"] = s_.se_width; s_["depth"] = s_.se_depth; s_["snr"] = s_.se_snr
h = pd.concat([t_.sort_values("sde", ascending=False), s_.sort_values("se_snr", ascending=False)]); h["kind"] = "ecl"; h["ls_P"] = np.nan; h["dsnr"] = h.snr
# Rule E (added 2026-12-10 after seeing that 2/3 of sector-94 hits sit at P ~ 6 d with 3 events, as do the mirrored-flux hits):
# a periodic hit is dropped when at least 3 OTHER stars' rule-T hits in the same sector (real or mirrored flux) have the same
# period within 1 per cent and an event time within 0.1 d (modulo the period). A dip time shared by unrelated stars is instrumental.
pr = pd.concat([d.loc[d["T"], ["tic", "P", "t0"]], d.loc[d["inv_T"], ["tic", "inv_P", "inv_t0"]].rename(columns={"inv_P": "P", "inv_t0": "t0"})])
def shared(tic, P, t0):
    o_ = pr[pr.tic != tic]; dt = np.abs(((o_.t0 - t0 + 0.5 * P) % P) - 0.5 * P)
    return int(((np.abs(o_.P / P - 1) < 0.01) & (dt < 0.1)).sum())
h["n_shared_ephem"] = [shared(a_, b_, c_) if k_ == "periodic" else 0 for a_, b_, c_, k_ in zip(h.tic, h.P, h.t0, h.cls)]
C["rule_E_shared_ephemeris"] = dict(periodic_before=int((h.cls == "periodic").sum()), dropped=int((h.n_shared_ephem >= 3).sum()),
    mirrored_T_dropped_by_same_rule=int(sum(shared(a_, b_, c_) >= 3 for a_, b_, c_ in zip(d.loc[d["inv_T"], "tic"], d.loc[d["inv_T"], "inv_P"], d.loc[d["inv_T"], "inv_t0"]))), mirrored_T_total=int(d["inv_T"].sum()))
json.dump(C, open("tls_counts.json", "w"), indent=1); print(json.dumps(C["rule_E_shared_ephemeris"]))
h.to_csv("hits_before_E.csv", index=False); h = h[h.n_shared_ephem < 3].copy()
os.makedirs("lc", exist_ok=True); ch = []
for tic in h.tic:
    fn = "lc/hit_%d.npz" % tic; s = "%016d" % tic
    if not os.path.exists(fn):
        u = "https://archive.stsci.edu/hlsps/qlp/s%04d/%s/%s/%s/%s/hlsp_qlp_tess_ffi_s%04d-%s_tess_v01_llc.fits" % (sector, s[0:4], s[4:8], s[8:12], s[12:16], sector, s)
        import time as _t
        for k in range(4):
            try:
                r = requests.get(u, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}, timeout=90); r.raise_for_status()
                with fits.open(io.BytesIO(r.content)) as hd:
                    x = hd[1].data; q = np.asarray(x["QUALITY"]) == 0
                    np.savez(fn, **{"%d_t" % tic: np.asarray(x["TIME"], "f8")[q], "%d_det" % tic: np.asarray(x["DET_FLUX"], "f4")[q], "%d_sys" % tic: np.asarray(x["SYS_RM_FLUX"], "f4")[q]})
                break
            except Exception as e:
                print("light curve fetch failed", tic, k, repr(e)[:120], flush=True); _t.sleep(5 * (k + 1))
        else: fn = ""
    ch.append(fn)
h["chunk"] = ch
h[["tic", "ra", "dec", "tmag", "teff", "rad", "gallat", "kind", "cls", "P", "t0", "dur", "depth", "sde", "snr", "dsnr", "ntr", "oe", "sec_sigma", "dur_ratio", "min_tr", "mean_tr", "se_snr", "se_snr2", "ls_P", "n_shared_ephem", "chunk"]].to_csv("hits.csv", index=False)
print("periodic", int((h.cls=="periodic").sum()), "single", int((h.cls=="single").sum()), "light curves missing", sum(1 for c in ch if not c))
