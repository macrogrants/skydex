"""muse_lmcskyflat 01_manifest: build the frozen LMC sample (RULES.md).

1018 (F146): epoch A = 2026-11-17 66.41s exposures, epoch B =
2026-11-29/30 66.41s exposures; the single 18.97s tile-jump exposure
is excluded by the frozen rule. Per epoch drop first OK exposure,
pick 6 equally spaced. 1006: per filter 6 exposures, round-robin by
start date, first per (filter,date) dropped, equally spaced.
Reads data/index/exposures_1018.csv and the CT1 visit index
(prog==1006) only. Outputs work/muse_lmcskyflat/sample.csv +
manifest_report.txt."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
OUT = "work/muse_lmcskyflat"
os.makedirs(OUT, exist_ok=True)
NPER = 6
rows = []
report = []

# ---------------- 1018
df = pd.read_csv("data/index/exposures_1018.csv", dtype={"exp": str})
df["date"] = df["start"].str[:10]
ok = df[df["quality"] == "OK"].copy()
EXCL = "r0101801004001001001_0001"
report.append(f"1018 index OK exposures: {len(ok)} (expected 865)")
for epoch, sel in (("A", ok[(ok.date == "2026-11-17") & (ok.exptime > 60)]),
                   ("B", ok[ok.date.isin(["2026-11-29", "2026-11-30"]) & (ok.exptime > 60)])):
    g = sel.sort_values("start").reset_index(drop=True)
    report.append(f"1018 epoch {epoch}: pool {len(g)} (expected {'216' if epoch == 'A' else '648'}) "
                  f"dates {sorted(g.date.unique())} roll {g.roll_ref.min():.3f}-{g.roll_ref.max():.3f}")
    gg = g.iloc[1:]  # drop first OK exposure of the epoch (frozen)
    idx = np.unique(np.round(np.linspace(0, len(gg) - 1, NPER)).astype(int))
    for i in idx:
        r = gg.iloc[i]
        rows.append(dict(prog=1018, epoch=epoch, filt=str(r["filt"]).upper(), date=str(r["date"]),
                         exp=str(r["exp"]), start=str(r["start"]), mjd_mid=float(r["mjd_mid"]),
                         exptime=float(r["exptime"]), roll_ref=float(r["roll_ref"]),
                         dither=str(r["dither"]), target_ra=float(r["target_ra"]),
                         target_dec=float(r["target_dec"]), ra_ref=float(r["ra_ref"]),
                         dec_ref=float(r["dec_ref"])))
excl = ok[ok.exp == EXCL]
report.append(f"1018 excluded tile-jump exposure {EXCL}: n={len(excl)} "
              f"exptime={list(excl.exptime) if len(excl) else 'NOT IN INDEX'} (frozen exclusion)")

# ---------------- 1006
E = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv", dtype={"exp": str})
e6 = E[E.prog.astype(str) == "1006"].copy()
e6["date"] = e6["start"].str[:10]
e6["filt"] = e6["filt"].astype(str).str.upper()
e6u = e6.groupby("exp", as_index=False).first()
report.append(f"1006 index exposures (de-duplicated by exp): {len(e6u)} (expected 744), "
              f"filters {sorted(e6u.filt.unique())}")
for filt, g in sorted(e6u.groupby("filt")):
    dates = sorted(g["date"].unique())
    alloc = {d: 0 for d in dates}
    for k in range(NPER):
        alloc[dates[k % len(dates)]] += 1
    chosen = []
    for d in dates:
        gg = g[g["date"] == d].sort_values("start").reset_index(drop=True)
        gg = gg.iloc[1:]  # drop first per (filter,date): frozen mechanical guard
        m = min(alloc[d], len(gg))
        if m == 0:
            continue
        idx = np.unique(np.round(np.linspace(0, len(gg) - 1, m)).astype(int))
        for i in idx:
            r = gg.iloc[i]
            chosen.append(dict(prog=1006, epoch="", filt=filt, date=d, exp=str(r["exp"]),
                               start=str(r["start"]), mjd_mid=float(r["mjd_mid"]),
                               exptime=float(r["exptime"]), roll_ref=float(r["roll_ref"]),
                               dither="", target_ra=float(r["target_ra"]),
                               target_dec=float(r["target_dec"]), ra_ref=float(r["ra_ref"]),
                               dec_ref=float(r["dec_ref"])))
    if len(chosen) < NPER:  # mechanical top-up in start order, frozen firsts excluded
        used = set(c["exp"] for c in chosen)
        firsts = set(g.sort_values("start").groupby("date").first()["exp"].astype(str))
        pool = g.sort_values("start")
        pool = pool[(~pool["exp"].isin(used)) & (~pool["exp"].isin(firsts))]
        for _, r in pool.iterrows():
            if len(chosen) >= NPER:
                break
            chosen.append(dict(prog=1006, epoch="", filt=filt, date=str(r["date"]), exp=str(r["exp"]),
                               start=str(r["start"]), mjd_mid=float(r["mjd_mid"]),
                               exptime=float(r["exptime"]), roll_ref=float(r["roll_ref"]),
                               dither="", target_ra=float(r["target_ra"]),
                               target_dec=float(r["target_dec"]), ra_ref=float(r["ra_ref"]),
                               dec_ref=float(r["dec_ref"])))
    report.append(f"1006 {filt}: pool {len(g)} dates {dates} chosen {len(chosen)} "
                  f"roll {g.roll_ref.min():.2f}-{g.roll_ref.max():.2f}")
    rows += chosen

man = pd.DataFrame(rows).sort_values(["prog", "filt", "start", "exp"]).reset_index(drop=True)
man.to_csv(f"{OUT}/sample.csv", index=False)
report.append(f"TOTAL exposures: {len(man)} (expected 60 = 12 + 48); det-exposures planned: {len(man) * 18} (expected 1080)")
for (prog, filt), g in man.groupby(["prog", "filt"]):
    epochs = sorted(set(g.epoch)) if "epoch" in g else []
    report.append(f"prog {prog} {filt}: n={len(g)} epochs={epochs} dates={sorted(g.date.unique())} "
                  f"roll {g.roll_ref.min():.2f}-{g.roll_ref.max():.2f}")
txt = "\n".join([f"manifest built {pd.Timestamp.utcnow().isoformat()}"] + report)
open(f"{OUT}/manifest_report.txt", "w").write(txt + "\n")
print(txt)
