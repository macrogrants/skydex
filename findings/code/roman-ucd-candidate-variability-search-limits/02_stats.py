"""Frozen variability statistics + controls + injections for muse_ucdvar.
Rules: work/muse_ucdvar/RULES.md frozen 2026-12-12. Thread limits first.
Outputs: results/filter_stats.csv, resultsper_target_summary.csv,
         results/screen_passers.csv, results/ensemble_summary.csv,
         results/injection_summary.csv, results/stats_log.txt
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import pyarrow as pa
pa.set_cpu_count(1); pa.set_io_thread_count(1)
from scipy import stats as st

ROOT = "."; OUT = f"{ROOT}/work/muse_ucdvar/results"
lc = pd.read_parquet(f"{OUT}/lightcurves.parquet")
tg = pd.read_csv(f"{OUT}/targets.csv")
log = []
def say(s): print(s, flush=True); log.append(str(s))

# usable points: finite, err>0, sn>=3 (sep<1 already at matching; pm_det sep is det-vs-master, keep all matched there)
lc["sn"] = lc.flux / lc.err
use = lc[np.isfinite(lc.flux) & np.isfinite(lc.err) & (lc.err > 0) & (lc.sn >= 3)].copy()
say(f"LC rows={len(lc)} usable(sn>=3)={len(use)}")

def wmean(f, e):
    w = 1.0 / e**2
    return float(np.sum(w*f)/np.sum(w)), float(np.sqrt(1.0/np.sum(w)))

def filter_stats(g, tier):
    f = g.flux.values; e = g.err.values
    n = len(f)
    if n < 3: return None
    mu, emu = wmean(f, e)
    chi2_all = float(np.sum(((f-mu)/e)**2)); dof_all = n-1
    p_all = float(st.chi2.sf(chi2_all, dof_all)) if dof_all > 0 else np.nan
    med = float(np.median(f))
    # epoch means
    eps = sorted(g.epoch.unique())
    em = []; ee = []
    for ep in eps:
        gg = g[g.epoch == ep]
        m_, e_ = wmean(gg.flux.values, gg.err.values); em.append(m_); ee.append(e_)
    em = np.array(em); ee = np.array(ee)
    if len(eps) >= 2:
        chi2_ep = float(np.sum(((em-mu)/ee)**2)); dof_ep = len(eps)-1
        p_ep = float(st.chi2.sf(chi2_ep, dof_ep))
        amp_ep = float((em.max()-em.min())/med) if med > 0 else np.nan
    else:
        chi2_ep, p_ep, amp_ep = np.nan, np.nan, np.nan
    amp_pt = float((f.max()-f.min())/(2*med)) if med > 0 else np.nan
    dev = (f-mu)/e
    n_dev_pos = int(np.sum(dev > 3.5)); n_dev_neg = int(np.sum(dev < -3.5))
    return dict(n=n, n_epoch=len(eps), med_flux=med, med_mag=31.4-2.5*np.log10(med) if med > 0 else np.nan,
                wmean=mu, chi2_all=chi2_all, dof_all=dof_all, p_all=p_all,
                chi2_epoch=chi2_ep, dof_epoch=(len(eps)-1 if len(eps) >= 2 else 0), p_epoch=p_ep,
                amp_frac_epoch=amp_ep, amp_frac_point=amp_pt, n_dev_pos=n_dev_pos, n_dev_neg=n_dev_neg,
                epoch_means=";".join(f"{m:.1f}+-{ee_:.1f}" for m, ee_ in zip(em, ee)),
                epoch_list=";".join(str(x) for x in eps))

rows = []
for (tid, filt), g in use.groupby(["target_id", "filt"]):
    r0 = g.iloc[0]
    s = filter_stats(g, r0.tier)
    if s is None: continue
    s.update(target_id=tid, tier=r0.tier, source=r0.source, field=r0.field, filt=filt)
    # frozen screen
    if r0.tier.startswith("A") or r0.tier.startswith("CTL"):  # controls use the Tier-A screen of their field
        s["screen"] = bool(s["n_epoch"] >= 2 and np.isfinite(s["p_epoch"]) and s["p_epoch"] < 1e-4
                           and np.isfinite(s["amp_frac_epoch"]) and s["amp_frac_epoch"] >= 0.15)
    else:  # B1
        s["screen"] = bool(s["p_all"] < 1e-4 and s["amp_frac_point"] >= 0.20
                           and (s["n_dev_pos"] >= 2 or s["n_dev_neg"] >= 2))
    rows.append(s)
fs = pd.DataFrame(rows)
fs.to_csv(f"{OUT}/filter_stats.csv", index=False)
say(f"filter_stats rows={len(fs)} screen passers={int(fs.screen.sum()) if len(fs) else 0}")
if len(fs):
    say(fs[fs.screen][["target_id", "tier", "source", "filt", "n", "n_epoch", "p_epoch", "p_all", "amp_frac_epoch", "amp_frac_point"]].to_string(index=False))

# per-target summary (targets only, role=target)
ts = []
for tid, g in fs.groupby("target_id"):
    trow = tg[tg.target_id == tid]
    if not len(trow): continue
    trow = trow.iloc[0]
    scr = g[g.screen]
    ts.append(dict(target_id=tid, tier=trow.tier, source=trow.source, field=trow.field, name=trow.name,
                   role=trow.role, n_filt_tested=len(g), n_filt_screen=len(scr),
                   filt_screen=";".join(scr.filt.astype(str)) if len(scr) else "",
                   min_p_epoch=float(np.nanmin(g.p_epoch)) if np.isfinite(g.p_epoch).any() else np.nan,
                   min_p_all=float(np.nanmin(g.p_all)) if np.isfinite(g.p_all).any() else np.nan))
ts = pd.DataFrame(ts)
# targets with no testable filter
all_t = tg[tg.role == "target"]
missing = [t for t in all_t.target_id if t not in set(ts.target_id)]
for t in missing:
    r = all_t[all_t.target_id == t].iloc[0]
    ts = pd.concat([ts, pd.DataFrame([dict(target_id=t, tier=r.tier, source=r.source, field=r.field, name=r.name,
                                           role=r.role, n_filt_tested=0, n_filt_screen=0, filt_screen="",
                                           min_p_epoch=np.nan, min_p_all=np.nan)])], ignore_index=True)
ts.to_csv(f"{OUT}/per_target_summary.csv", index=False)
for tier, g in ts[ts.role == "target"].groupby("tier"):
    say(f"TIER {tier}: targets={len(g)} tested(>=1 filter)={int((g.n_filt_tested>0).sum())} "
        f">=1 filt screen={int((g.n_filt_screen>=1).sum())} >=2 filt screen={int((g.n_filt_screen>=2).sum())}")
for tier, g in ts[ts.role == "control"].groupby("tier"):
    say(f"CONTROL {tier}: targets={len(g)} tested={int((g.n_filt_tested>0).sum())} >=1 filt screen={int((g.n_filt_screen>=1).sum())}")
    # also field-ensemble note: controls here are Kepler disc + COSMOS non-UCD; UCD-field ensemble in script 03

# ---- epoch scrambles for screen passers (targets) ----
rng = np.random.default_rng(20261212)
scr_rows = []
passers = fs[(fs.screen) & (fs.target_id.isin(set(tg[tg.role == "target"].target_id)))]
say(f"Epoch-scramble targets (screen passers, targets only): {len(passers)}")
for _, s in passers.iterrows():
    g = use[(use.target_id == s.target_id) & (use.filt == s.filt)].copy()
    if s.tier.startswith("B"):
        scr_rows.append(dict(target_id=s.target_id, filt=s.filt, tier=s.tier, n_scr=0, p_scramble=np.nan,
                             note="TierB single visit: epoch scramble N/A (one epoch)"))
        continue
    obs = s.chi2_epoch
    eps = g.epoch.values.copy(); cnt = 0; nscr = 500
    wmu = s.wmean
    for _ in range(nscr):
        rng.shuffle(eps)
        em, ee = [], []
        for ep in sorted(set(eps)):
            m_ = eps == ep
            mm, eee = wmean(g.flux.values[m_], g.err.values[m_]); em.append(mm); ee.append(eee)
        c = float(np.sum(((np.array(em)-wmu)/np.array(ee))**2))
        if c >= obs: cnt += 1
    scr_rows.append(dict(target_id=s.target_id, filt=s.filt, tier=s.tier, n_scr=nscr,
                         p_scramble=(cnt+1)/(nscr+1), note=""))
scr = pd.DataFrame(scr_rows)
scr.to_csv(f"{OUT}/epoch_scrambles.csv", index=False)
if len(scr): say(scr.to_string(index=False))

# ---- split-half replication for single-filter screen passers / all Kepler passers ----
sh_rows = []
for _, s in passers.iterrows():
    if s.tier.startswith("B"): continue
    g = use[(use.target_id == s.target_id) & (use.filt == s.filt)].sort_values("mjd")
    eps = sorted(g.epoch.unique())
    if len(eps) < 2: continue
    halves = {}
    for hname, gg in [("even", g.iloc[::2]), ("odd", g.iloc[1::2])]:
        ms = []
        for ep in eps:
            h = gg[gg.epoch == ep]
            if len(h): ms.append(wmean(h.flux.values, h.err.values))
        if len(ms) >= 2:
            (m1, e1), (m2, e2) = ms[0], ms[-1]
            halves[hname] = (m1-m2)/np.sqrt(e1**2+e2**2)
    sh_rows.append(dict(target_id=s.target_id, filt=s.filt, tier=s.tier,
                        z_even=halves.get("even", np.nan), z_odd=halves.get("odd", np.nan)))
sh = pd.DataFrame(sh_rows); sh.to_csv(f"{OUT}/split_half.csv", index=False)
if len(sh): say("SPLIT-HALF\n" + sh.to_string(index=False))

# sensitivity: exclude bit30/bit0 points, recompute screen for passers
sens_rows = []
for _, s in passers.iterrows():
    g = use[(use.target_id == s.target_id) & (use.filt == s.filt)]
    g2 = g[((g.image_flags.values & (1 << 30)) == 0) & ((g.image_flags.values & 1) == 0)]
    s2 = filter_stats(g2, s.tier) if len(g2) >= 3 else None
    if s2 is None:
        sens_rows.append(dict(target_id=s.target_id, filt=s.filt, n_clean=len(g2), screen_clean=False, p_epoch_clean=np.nan))
    else:
        if s.tier.startswith("A") or s.tier.startswith("CTL"):
            ok = bool(s2["n_epoch"] >= 2 and np.isfinite(s2["p_epoch"]) and s2["p_epoch"] < 1e-4 and s2["amp_frac_epoch"] >= 0.15)
        else:
            ok = bool(s2["p_all"] < 1e-4 and s2["amp_frac_point"] >= 0.20 and (s2["n_dev_pos"] >= 2 or s2["n_dev_neg"] >= 2))
        sens_rows.append(dict(target_id=s.target_id, filt=s.filt, n_clean=len(g2), screen_clean=ok, p_epoch_clean=s2["p_epoch"]))
sens = pd.DataFrame(sens_rows); sens.to_csv(f"{OUT}/flag_sensitivity.csv", index=False)
if len(sens): say("FLAG SENSITIVITY\n" + sens.to_string(index=False))

# ---- injections ----
# base curves: control light curves (Kepler disc + COSMOS controls) per target-filter with >=3 pts,
# plus target curves flattened (flux replaced by wmean, keep errors/times/epochs).
inj_rows = []
def apply_screen(gdf, tier):
    s = filter_stats(gdf, tier)
    if s is None: return False
    if tier.startswith("A") or tier.startswith("CTL"):
        return bool(s["n_epoch"] >= 2 and np.isfinite(s["p_epoch"]) and s["p_epoch"] < 1e-4 and s["amp_frac_epoch"] >= 0.15)
    return bool(s["p_all"] < 1e-4 and s["amp_frac_point"] >= 0.20 and (s["n_dev_pos"] >= 2 or s["n_dev_neg"] >= 2))

base_groups = []
ctl_ids = set(tg[tg.role == "control"].target_id)
for (tid, filt), g in use.groupby(["target_id", "filt"]):
    if tid in ctl_ids and len(g) >= 3:
        base_groups.append((tid, filt, g.copy()))
say(f"Injection base control curves: {len(base_groups)}")
# sinusoidal
for amp in (0.05, 0.10, 0.20, 0.40):
    for per in (0.5, 5.0, 30.0):
        ntry = 0; nok = 0
        for tid, filt, g in base_groups:
            tier = g.tier.iloc[0]
            # Tier A controls: Kepler disc (A4-like, F146 multi-epoch?) epoch count from g; screen needs >=2 epochs
            phase = rng.uniform(0, 2*np.pi)
            gg = g.copy()
            base = np.median(gg.flux.values)
            gg["flux"] = base * (1 + amp*np.sin(2*np.pi*gg.mjd.values/per + phase))
            ntry += 1; nok += int(apply_screen(gg, tier))
        inj_rows.append(dict(kind="sinusoid", amp=amp, period_d=per, delta=np.nan, n=ntry, n_pass=nok, frac=nok/max(ntry, 1)))
        say(f"INJ sinusoid amp={amp} P={per}d: {nok}/{ntry} = {nok/max(ntry,1):.3f}")
for delta in (0.10, 0.20, -0.20):
    ntry = 0; nok = 0
    for tid, filt, g in base_groups:
        tier = g.tier.iloc[0]
        gg = g.copy(); base = np.median(gg.flux.values)
        first_ep = gg.epoch.min()
        gg["flux"] = np.where(gg.epoch.values == first_ep, base, base*(1+delta))
        ntry += 1; nok += int(apply_screen(gg, tier))
    inj_rows.append(dict(kind="box_step", amp=np.nan, period_d=np.nan, delta=delta, n=ntry, n_pass=nok, frac=nok/max(ntry, 1)))
    say(f"INJ box delta={delta}: {nok}/{ntry} = {nok/max(ntry,1):.3f}")
inj = pd.DataFrame(inj_rows); inj.to_csv(f"{OUT}/injection_summary.csv", index=False)

with open(f"{OUT}/stats_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say("DONE02")
