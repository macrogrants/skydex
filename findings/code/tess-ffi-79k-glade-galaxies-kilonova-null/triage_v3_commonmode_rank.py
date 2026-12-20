"""G convention CM1 (PD-approved 2026-12-18): spacecraft-triggered common-mode DOWN-RANK of survivors. Logged rank adjustment, never a cut;
every down-ranked survivor still gets its visual look. Trigger is spacecraft/environment-side only (never the candidate's own brightness):
  (W) t_pk within PAD of a DRN-stated anomaly window for the sector (sc_windows.csv: pointing jitter, ACS tests, perigee/downlink,
      guide-star/guiding changes, instrument off, glints; cams=all or a camera list, e.g. Camera-1-only guiding changes);
      DRN per-CCD scattered-light exclusion tables (e.g. S12 Table 2) are covered by trigger B instead;
  (B) the candidate camera's sky background bg_rel >= 1.5 within PAD of t_pk (scattered light; sc_timeline from meta.npz);
  (M) a momentum-dump bin within 0.1 d of t_pk.
Co-firing (>=3 survivors on >=2 CCDs within 0.5 d) is logged as supporting info only; it never triggers by itself.
usage: python commonmode_rank.py <sector> <vetted_candidates.csv> <sc_timeline.csv> <sc_windows.csv> <out.csv>"""
import sys, numpy as np, pandas as pd
PAD, BG_HI, DUMP_PAD = 0.25, 1.5, 0.1
SURV = {"CLEAN_CANDIDATE", "SLOW_TRANSIENT_SN_CANDIDATE", "COFIRE_CHECK"}
s, fc, ft, fw, out = int(sys.argv[1]), *sys.argv[2:6]
c = pd.read_csv(fc, low_memory=False); c = c[c.vet_status.isin(SURV)].copy()
tl = pd.read_csv(ft); W = pd.read_csv(fw); W = W[W.sector == s]
lab = [str(int(g)) if pd.notna(g) and str(g) not in ("", "nan") else "" for g in c.get("glade_id", pd.Series([np.nan] * len(c)))]
res = []
for (_, r), gl in zip(c.iterrows(), lab):
    t = float(r.t_pk); why = []
    for w in W.itertuples():
        if str(w.cams) != "all" and str(int(r.cam)) not in str(w.cams).split("|"): continue   # camera-specific DRN windows
        if w.t0_btjd - PAD <= t <= w.t1_btjd + PAD: why.append(f"W:{w.kind}[{w.t0_btjd}-{w.t1_btjd}]")
    k = tl[(tl.cam == r.cam) & (np.abs(tl.t_btjd - t) <= PAD)]
    if len(k) and k.bg_rel.max() >= BG_HI: why.append(f"B:bg_rel_max={k.bg_rel.max():.2f}")
    k2 = tl[(tl.cam == r.cam) & (np.abs(tl.t_btjd - t) <= DUMP_PAD)]
    if len(k2) and k2.dump.max() > 0: why.append("M:momentum_dump")
    co = c[(np.abs(c.t_pk - t) <= 0.5)]; nco, nccd = len(co), co[["cam", "ccd"]].drop_duplicates().shape[0]
    res.append(dict(cam=r.cam, ccd=r.ccd, glade_id=gl, x_pix=r.x_pix, y_pix=r.y_pix, t_pk=t, vet_status=r.vet_status,
                    cm1_downrank=int(bool(why)), cm1_reason=";".join(why), cofire_n=nco, cofire_nccd=nccd))
R = pd.DataFrame(res); R.to_csv(out, index=False)
print(f"S{s}: survivors {len(R)} | CM1 down-ranked {R.cm1_downrank.sum()} | by trigger:",
      {k: int(R.cm1_reason.str.contains(k + ":").sum()) for k in ("W", "B", "M")},
      "| cofire>=3 on >=2 CCDs but NOT triggered:", int(((R.cofire_n >= 3) & (R.cofire_nccd >= 2) & (R.cm1_downrank == 0)).sum()))
