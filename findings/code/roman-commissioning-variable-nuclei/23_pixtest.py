"""Detector-artefact tests for every object that reached threshold (and the leads listed in recheck_oids.csv), added 2026-12-12 after two
sources of the general transient search in the program 1062 field turned out to be detector artefacts sitting on one pixel position.
Thresholds of the search are not touched; this is a description added to each object.
For each object, filter and date:
  (1) number of exposures, detectors, pointing groups and DISTINCT DETECTOR POSITIONS (same detector and within 1.5 pixels);
  (2) the zero-point-calibrated 0.3-arcsec flux of every exposure, and the mean at every detector position.
For each selected pair of dates (for leads below threshold: every pair) and filter:
  (3) is the change present at every detector position of the later/earlier date?  (each position mean against the other date's mean);
  (4) BRIGHTEST-PIXEL TEST in the detector frame of every position of each date: each exposure minus the mean of the other date's
      exposures, the latter resampled onto its pixel grid with the local sky-to-pixel Jacobians (cubic spline; the dates of these fields
      never share a detector position, so one side has to be resampled).  The differences of one position are stacked on fixed detector
      pixels.  Kept per frame: the 0.2-arcsec aperture sum S, its S/N, and the share of S carried by the brightest one, two and three
      pixels of the 5x5 box.  Light that came through the telescope cannot be more concentrated than the point-spread function: the
      same shares are computed for the field's empirical PSF at 16 sub-pixel phases and the largest is the limit.  A frame is called
      pixel-concentrated when S/N >= 5, the brightest pixel carries more than 1.25 times the PSF maximum and the brightest three carry
      >= 0.85 of S (the two artefacts of the general search had 0.85 to 1.06 in one to three pixels).  Resampling an unresolved core
      leaves residuals of both signs, so the shares of a point-like host are less certain than those of a resolved one.
      Also kept: the change in the two apertures displaced by 0.6 arcsec along the detector axes, and the change of roll (position angle)
      between the two dates: a detector-fixed displaced aperture samples a different part of the galaxy when the roll changes.
  (5) FOOTPRINT WIDTH: D(0.2")/D(0.4") of the change in each filter (from the pair table) against the same ratio of the PSF of that
      filter; a detector artefact has the same footprint in every filter, a real source widens with wavelength as the PSF does.
usage: 23_pixtest.py <field> [--stamps stamps_chk[,stamps_var]]
Output: work/tde/<field>/pixtest_positions.csv, pixtest_exposures.csv, pixtest_frames.csv, pixtest_pairs.csv, pixtest_summary.csv"""
import sys, glob, tdelib as L
from tdelib import np, pd, os
f = sys.argv[1]; D = L.field_dir(f); SDS = [D + "/" + d for d in (sys.argv[sys.argv.index("--stamps") + 1] if "--stamps" in sys.argv else "stamps_chk").split(",")]; fb, fr = L.FIELDS[f]["filts"]
oids = list(pd.read_csv(D + "/recheck_oids.csv").oid); C = pd.read_csv(D + "/cand.csv"); C = C[(C.kind == "real") & C.tier.isin([1, 2]) & C.oid.isin(oids)]
P = pd.read_parquet(D + "/phot.parquet"); P = P[P.oid.isin(oids)].copy()
for k in ("exp", "filt", "date"): P[k] = P[k].astype(str)
P["de"] = P.exp + "_" + P.det.astype(str); Z = pd.read_csv(D + "/expmeta_zp.csv")
P["zp03"] = L.zp_eval(P, Z, "03"); P["c03"] = P.f03 / P.zp03; P["good"] = (P.nbad03 == 0) & P.registered.fillna(False).astype(bool) & np.isfinite(P.sky) & np.isfinite(P.f03) & (P.nring > 100)
PA = pd.read_parquet(D + "/pairs.parquet"); PA = PA[(PA.kind == "real") & PA.oid.isin(oids)].copy(); PA["filt"] = PA.filt.astype(str); EP = pd.read_csv(D + "/epochs.csv"); EE = pd.read_csv(D + "/epsf_check.csv").set_index("filt")
# detector positions: same detector, within 1.5 px in x and y
def posid(g):
    ids = np.zeros(len(g), int); k = 0; xs = g.x.values; ys = g.y.values; dt = g.det.values; done = np.zeros(len(g), bool)
    for i in range(len(g)):
        if done[i]: continue
        m = (dt == dt[i]) & (abs(xs - xs[i]) <= 1.5) & (abs(ys - ys[i]) <= 1.5) & ~done; ids[m] = k; done |= m; k += 1
    return pd.Series(ids, index=g.index)
P["pos"] = P.groupby(["oid", "filt"], group_keys=False).apply(posid); P["poskey"] = P.det.astype(str) + ":" + P.groupby(["oid", "filt", "pos"]).x.transform("median").round().astype(int).astype(str) + ":" + P.groupby(["oid", "filt", "pos"]).y.transform("median").round().astype(int).astype(str)
G = P[P.good]
POS = G.groupby(["oid", "filt", "date", "epoch"]).agg(n_exposures=("exp", "nunique"), n_detectors=("det", "nunique"), n_pointing_groups=("pixset", "nunique"), n_detector_positions=("poskey", "nunique"), positions=("poskey", lambda v: ";".join(sorted(set(v))))).reset_index()
EX, _ = L.exposures(f); EX["exp"] = EX.exp.astype(str); pa = G.merge(EX[["exp", "pa"]].drop_duplicates("exp"), on="exp", how="left").groupby(["oid", "filt", "date"]).pa.agg(lambda v: float(np.degrees(np.arctan2(np.sin(np.radians(v)).mean(), np.cos(np.radians(v)).mean())) % 360)).rename("position_angle_deg").reset_index()
POS = POS.merge(pa, on=["oid", "filt", "date"], how="left")      # roll: mean position angle of the exposures of that date
POS.insert(0, "field", f); POS.to_csv(D + "/pixtest_positions.csv", index=False)
RW = pd.read_parquet(D + "/rows.parquet"); RW = RW[RW.kind.astype(str) == "real"][["oid", "filt", "ea", "eb", "z_d1", "D03_d1", "z_d2", "D03_d2"]]; RW["filt"] = RW.filt.astype(str)
G[["oid", "filt", "date", "epoch", "exp", "det", "x", "y", "pixset", "poskey", "f03", "zp03", "c03", "nsus03"]].sort_values(["oid", "filt", "epoch", "exp"]).to_csv(D + "/pixtest_exposures.csv", index=False)
# ---- stamps of these objects
from scipy import ndimage
ST = {}
for p in sorted(sum([glob.glob(d + "/*.npz") for d in SDS], [])):
    z = np.load(p)
    if "stamp" not in z.files: continue
    zo = z["oid"]; ii = np.flatnonzero(np.isin(zo, oids))
    if not len(ii): continue
    exp, fl = os.path.basename(p)[:-4].rsplit("_", 1); zs, zf, zx, zy, zj, zd = z["stamp"], z["flag"], z["x"], z["y"], z["jac"], z["det"]     # each member read once
    for i in ii: ST[(int(zo[i]), fl, exp, int(zd[i]))] = (zs[i].astype(float), zf[i], float(zx[i]), float(zy[i]), zj[i].astype(float).reshape(2, 2))
from pixshare import H, yy, xx, apw, sky_sub, shares
# PSF limit: the empirical PSF (4x oversampled, 27 px) binned to detector pixels at 16 phases
EPSF = np.load(D + "/epsf.npz"); PSFLIM = {}
for fl in (fb, fr):
    e = EPSF[fl]; res = []
    for a in range(4):
        for b in range(4):
            q = np.roll(np.roll(e, a - 2, 1), b - 2, 0); q = q[:104, :104].reshape(26, 4, 26, 4).sum((1, 3)); st = np.zeros((27, 27)); st[:26, :26] = q
            pk = np.unravel_index(np.argmax(st), st.shape); st = np.roll(np.roll(st, H - pk[0], 0), H - pk[1], 1); S, sh, rms, off, _, _ = shares(st, 0, 0, 1.0); res.append(sh + [rms])
    res = np.array(res); PSFLIM[fl] = dict(top1_max=res[:, 0].max(), top2_max=res[:, 1].max(), top3_max=res[:, 2].max(), top1_med=np.median(res[:, 0]), top3_med=np.median(res[:, 2]), rms_min=res[:, 3].min(), rms_med=np.median(res[:, 3]))
# where star stamps of the same filter exist in a field with full stamps (23b_starshares.py), the limit is the larger of the PSF-model value
# and the 99th percentile of real stars
SS = L.WORK + "/summary/star_shares.csv"
if os.path.exists(SS):
    ss = pd.read_csv(SS).groupby("filt")[["top1_q99", "top2_q99", "top3_q99"]].max()
    for fl in (fb, fr):
        PSFLIM[fl]["model_top1_max"] = PSFLIM[fl]["top1_max"]; PSFLIM[fl]["model_top3_max"] = PSFLIM[fl]["top3_max"]
        if fl in ss.index: PSFLIM[fl].update(top1_max=max(PSFLIM[fl]["top1_max"], ss.top1_q99[fl]), top2_max=max(PSFLIM[fl]["top2_max"], ss.top2_q99[fl]), top3_max=max(PSFLIM[fl]["top3_max"], ss.top3_q99[fl]), star_limit=True)
def to_frame(sr, se):
    """the sky-subtracted stamp sr of another exposure resampled (cubic spline) onto the detector-pixel grid of stamp se, using the local sky-to-pixel
    Jacobians of the two stamps (rotation, scale and the sub-pixel shift), in flux per pixel of se"""
    Je, Jr = se[4], sr[4]; M = Jr @ np.linalg.inv(Je); ce = np.array([se[3] - np.rint(se[3]) + H, se[2] - np.rint(se[2]) + H]); cr = np.array([sr[3] - np.rint(sr[3]) + H, sr[2] - np.rint(sr[2]) + H])   # (row, column)
    Myx = M[::-1, ::-1]; return ndimage.affine_transform(sky_sub(sr[0], sr[1]), Myx, offset=cr - Myx @ ce, order=3, mode="nearest") * abs(np.linalg.det(Jr)) / abs(np.linalg.det(Je))
rows = []; frames = []; IMG = []
pairs = {(r.oid, r.ea, r.eb) for r in C.itertuples()} | {(r.oid, r.ea, r.eb) for r in PA[~PA.oid.isin(C.oid)].itertuples()}
for oid, ea, eb in sorted(pairs):
    for fl in (fb, fr):
        pr = PA[(PA.oid == oid) & (PA.ea == ea) & (PA.eb == eb) & (PA.filt == fl)]
        if not len(pr): continue
        pr = pr.iloc[0]; g = G[(G.oid == oid) & (G.filt == fl)]; ga, gb = g[g.epoch == ea], g[g.epoch == eb]
        if not len(ga) or not len(gb): continue
        d = dict(field=f, oid=oid, filt=fl, ea=ea, eb=eb, date_a=ga.date.iloc[0], date_b=gb.date.iloc[0], z=pr.z, D03=pr.D03, sD=pr.sD, frac=pr.frac, q24=pr.D02 / pr.D04 if pr.D04 else np.nan, q24_psf=EE.ee02[fl] / EE.ee04[fl],
                 q64=pr.D06 / pr.D04 if pr.D04 else np.nan, n_pos_a=ga.poskey.nunique(), n_pos_b=gb.poskey.nunique(), n_exp_a=len(ga), n_exp_b=len(gb), n_common_positions=len(set(ga.poskey) & set(gb.poskey)))
        # (3) the change at every position: each position's mean on one date against the other date
        ma, mb = ga.c03.mean(), gb.c03.mean(); sg = np.sign(mb - ma); sda = ga.c03.std(ddof=1) if len(ga) > 1 else np.nan; sdb = gb.c03.std(ddof=1) if len(gb) > 1 else np.nan
        pa_, pb_ = ga.groupby("poskey").c03.mean(), gb.groupby("poskey").c03.mean()
        d.update(mean_a=ma, mean_b=mb, sd_exposures_a=sda, sd_exposures_b=sdb, min_a=ga.c03.min(), max_a=ga.c03.max(), min_b=gb.c03.min(), max_b=gb.c03.max(),
                 every_exposure_separated=bool(gb.c03.min() > ga.c03.max() if sg > 0 else gb.c03.max() < ga.c03.min()), every_position_separated=bool(pb_.min() > pa_.max() if sg > 0 else pb_.max() < pa_.min()),
                 per_position_b=";".join("%s=%.0f(n%d)" % (k, v.mean(), len(v)) for k, v in gb.groupby("poskey").c03), per_position_a=";".join("%s=%.0f(n%d)" % (k, v.mean(), len(v)) for k, v in ga.groupby("poskey").c03),
                 change_per_position_b=";".join("%+.0f" % (v - ma) for v in pb_), change_per_position_a=";".join("%+.0f" % (mb - v) for v in pa_))
        # (4) brightest-pixel test in the detector frame of every position of each date: each exposure minus the other date's exposures resampled onto its
        #     pixel grid; the differences of a position are stacked on fixed detector pixels, so a warm pixel stays one pixel and the sky does not
        fr_ = []
        for nat, ref, tag in ((ga, gb, "a"), (gb, ga, "b")):
            sr = [(ST.get((oid, fl, r.exp, r.det)), r.zp03) for r in ref.itertuples()]; sr = [s for s in sr if s[0] is not None]
            if not sr: continue
            for pk, gp in nat.groupby("poskey"):
                se = [(ST.get((oid, fl, r.exp, r.det)), r.zp03) for r in gp.itertuples()]; se = [s for s in se if s[0] is not None]
                if not se: continue
                x0, y0 = np.rint(se[0][0][2]), np.rint(se[0][0][3]); Ds = []; Ns = []; Es = []; Nu = []
                so = [(ST.get((oid, fl, r.exp, r.det)), r.zp03) for r in nat[nat.poskey != pk].itertuples()]; so = [s for s in so if s[0] is not None]   # same date, other detector positions: the null
                for s, q in se:
                    N = sky_sub(s[0], s[1]) / q; R = np.mean([to_frame(t, s) / qr for t, qr in sr], 0); sh_ = (int(np.rint(s[3]) - y0), int(np.rint(s[2]) - x0))
                    # resampling error: each exposure of the other date taken to this grid and back to its own, against itself (two resamplings, so an
                    # overestimate of one); the largest residual in the 5x5 box at the object, median over those exposures
                    ee = []
                    for t, qr in sr:
                        o = sky_sub(t[0], t[1]); rt = to_frame((to_frame(t, s), np.zeros_like(t[1]), s[2], s[3], s[4]), t); cy, cx = H + int(np.rint(t[3] - np.rint(t[3]))), H + int(np.rint(t[2] - np.rint(t[2])))
                        ee.append(np.abs((rt - o)[cy - 2:cy + 3, cx - 2:cx + 3]).max() / qr)
                    Es.append(float(np.median(ee))); Ds.append(np.roll(N - R, sh_, (0, 1))); Ns.append(np.roll(N, sh_, (0, 1)))
                    if so: Nu.append(np.roll(N - np.mean([to_frame(t, s) / qr for t, qr in so], 0), sh_, (0, 1)))
                Dm = np.mean(Ds, 0); dx = float(np.mean([s[2] for s, q in se]) - x0); dy = float(np.mean([s[3] for s, q in se]) - y0); want = float(np.sign(pr.D03)) * (1 if tag == "b" else -1)
                S, sh, rms, off, ij, oc = shares(Dm, dx, dy, want); noise = np.std(Dm[np.hypot(xx, yy) > 6]) * np.sqrt((apw(oc[0], oc[1], 0.2 / L.PIX) ** 2).sum()); pv = [float(want * q[ij]) for q in Ds]
                ierr = float(np.mean(Es) / S) if S > 0 else np.nan; Sd, shd, rmsd, offd, _, _ = shares(np.mean(Ns, 0), dx, dy, 1.0)
                IMG.append((want * Dm).astype(np.float32))
                Sobj = float((want * Dm * apw(dx, dy, 0.2 / L.PIX)).sum()); nullpk = nullS = np.nan
                if Nu:      # NULL: this position against the other positions of the SAME date, resampled the same way: no true change, only resampling residual
                    Nm = np.mean(Nu, 0); nb = Nm[ij[0] - 2:ij[0] + 3, ij[1] - 2:ij[1] + 3]; nullpk = float(np.abs(nb).max() / S) if S > 0 else np.nan; nullS = float((Nm * apw(oc[0], oc[1], 0.2 / L.PIX)).sum())
                fr_.append(dict(field=f, oid=oid, filt=fl, ea=ea, eb=eb, native_date=gp.date.iloc[0], native="date_" + tag, poskey=pk, n_exp=len(se), n_ref_exp=len(sr), n_pos_native_date=nat.poskey.nunique(), S02_centroid=S, S02_at_object=Sobj, S02_sn=S / noise if noise > 0 else np.nan,
                                top1=sh[0], top2=sh[1], top3=sh[2], interp_err=float(np.nanmax([ierr, nullpk])) if np.isfinite(ierr) or np.isfinite(nullpk) else np.nan, interp_err_roundtrip=ierr, null_same_date_peak_share=nullpk, null_same_date_S02=nullS, top_pixel_nJy=float(want * Dm[ij]), top3_noise=float(np.sqrt(3) * np.std(Dm[np.hypot(xx, yy) > 6]) / S) if S > 0 else np.nan, rms_px=rms, centroid_offset_arcsec=off * L.PIX, top_pixel_x=int(x0 + ij[1] - H), top_pixel_y=int(y0 + ij[0] - H), top_pixel_per_exposure=";".join("%.0f" % v for v in pv),
                                top_pixel_min_over_max=float(min(pv) / max(pv)) if max(pv) > 0 else np.nan, direct_top1=shd[0], direct_top3=shd[2], psf_top1_max=PSFLIM[fl]["top1_max"], psf_top3_max=PSFLIM[fl]["top3_max"]))
        for q in fr_:
            q["concentrated"] = bool(q["S02_sn"] >= 5 and q["top1"] > 1.25 * q["psf_top1_max"] and q["top3"] >= 0.85)
            q["concentrated_after_interp_err"] = bool(q["concentrated"] and q["top3"] - q["interp_err"] >= 0.85 and q["top1"] - q["interp_err"] > 1.25 * q["psf_top1_max"])
            q["above_psf_limit"] = bool(q["S02_sn"] >= 5 and q["top3"] - q["interp_err"] - 2 * q["top3_noise"] > 1.10 * q["psf_top3_max"])   # 10 per cent: field-to-field spread of the star values
        frames += fr_; F_ = pd.DataFrame(fr_)
        if len(F_):
            ok = F_[F_.S02_sn >= 5]; one = ok[ok.n_pos_native_date == 1]; w = ok.loc[ok.top3.idxmax()] if len(ok) else None
            d.update(pix_frames=len(F_), pix_frames_sn5=len(ok), pix_sn_max=F_.S02_sn.max(), pix_top1_max=ok.top1.max() if len(ok) else np.nan, pix_top3_max=ok.top3.max() if len(ok) else np.nan, pix_top3_min=ok.top3.min() if len(ok) else np.nan,
                     pix_interp_err_at_max=w.interp_err if len(ok) else np.nan, pix_top3_single_position_dates=one.top3.max() if len(one) else np.nan, pix_concentrated_frames=int(F_.concentrated_after_interp_err.sum()),
                     pix_concentrated_before_interp_err=int(F_.concentrated.sum()), pix_above_psf_limit_frames=int(F_.above_psf_limit.sum()), pix_concentrated_single_position=bool((F_.concentrated_after_interp_err & (F_.n_pos_native_date == 1) & (F_.interp_err <= 0.15)).any()),
                     pix_centroid_offset_arcsec=float(ok.centroid_offset_arcsec.median()) if len(ok) else np.nan, pix_interp_err_min=float(ok.interp_err.min()) if len(ok) else np.nan,
                     pix_artefact_frame=";".join("%s %s pixel (%d,%d) top1 %.2f top3 %.2f" % (r.native_date, r.poskey, r.top_pixel_x, r.top_pixel_y, r.top1, r.top3) for r in F_[F_.concentrated_after_interp_err & (F_.n_pos_native_date == 1) & (F_.interp_err <= 0.15)].itertuples()))
        d.update({"psf_" + k: v for k, v in PSFLIM[fl].items()})
        rows.append(d)
R = pd.DataFrame(rows); R = R.reindex(columns=list(dict.fromkeys(list(R.columns) + ["pix_frames", "pix_frames_sn5", "pix_sn_max", "pix_top1_max", "pix_top3_max", "pix_top3_min", "pix_interp_err_at_max", "pix_top3_single_position_dates", "pix_concentrated_frames", "pix_concentrated_before_interp_err", "pix_above_psf_limit_frames", "pix_concentrated_single_position", "pix_centroid_offset_arcsec", "pix_interp_err_min", "pix_artefact_frame"])))
R = R.merge(RW, on=["oid", "filt", "ea", "eb"], how="left")   # change in the two apertures displaced by 0.6 arcsec along the detector axes
pam = POS.set_index(["oid", "filt", "date"]).position_angle_deg; R["roll_change_deg"] = [abs((pam.get((r.oid, r.filt, r.date_b), np.nan) - pam.get((r.oid, r.filt, r.date_a), np.nan) + 180) % 360 - 180) for r in R.itertuples()]
R["single_position_some_date"] = (R.n_pos_a == 1) | (R.n_pos_b == 1)
R.to_csv(D + "/pixtest_pairs.csv", index=False); FR = pd.DataFrame(frames); FR.to_csv(D + "/pixtest_frames.csv", index=False); np.savez_compressed(D + "/pixtest_frames_img.npz", img=np.array(IMG))   # difference frames, same order as the table, sign: later minus earlier
# ---- one line per object
S_ = pd.read_parquet(D + "/sample.parquet").set_index("oid"); out = []
for oid, g in R.groupby("oid"):
    sel = g[g.z.abs() >= 5] if (g.z.abs() >= 5).any() else g; k = sel.z.abs().idxmax(); b = sel.loc[k]
    two = sel.groupby(["ea", "eb"]).filter(lambda q: len(q) == 2 and (q.z.abs() >= 5).all()); wid = np.nan
    if len(two): t = two.sort_values("z", key=abs, ascending=False).drop_duplicates("filt").set_index("filt"); wid = float(t.q24[fb] - t.q24[fr])
    c1 = sel.pix_concentrated_single_position.map(lambda v: v is True or v == True); conc1 = bool(c1.any()); conc = bool((sel.pix_concentrated_frames.fillna(0) > 0).any()); single = bool(sel.single_position_some_date.any())
    tested = bool((sel.pix_frames_sn5.fillna(0) > 0).any()); t3 = sel.pix_top3_max.max(); allpos = bool(((sel.n_pos_a >= 2) & (sel.n_pos_b >= 2) & sel.every_position_separated).any()); above = bool((sel.pix_above_psf_limit_frames.fillna(0) > 0).any())
    blur = bool(sel.pix_interp_err_min.min() > 0.3) if tested else False      # unresolved host: resampling residuals as large as the change
    shape = ("resampling error as large as the change (unresolved host): shape not testable" if blur else "more concentrated than a point source but below the artefact threshold" if above
             else "not more concentrated than a point source within the resampling error")
    if conc and not conc1: shape = "a pixel-concentrated residual in a frame without a clean reference (resampling of a point-like core)"
    v = ("ARTEFACT: change carried by one to three detector pixels on a date with a single detector position" if conc1 else
         "seen at every detector position of both dates (two or more each): not a fixed-pixel artefact; shape: " + shape if allpos and tested else
         "seen at every detector position of both dates (two or more each): not a fixed-pixel artefact; pixel test below S/N 5" if allpos else
         "single detector position on a date; shape undecided: " + shape if single and conc else
         "single detector position on a date; " + shape if single and tested else
         "single detector position on a date; pixel test below S/N 5 or stamps missing: not testable" if single else
         "two or more detector positions on both dates, not all separated; " + shape if tested else "two or more detector positions on both dates; pixel test below S/N 5")
    out.append(dict(field=f, oid=oid, ext=S_.ext.get(oid, np.nan) if "ext" in S_ else np.nan, best_filt=b.filt, pair="%d-%d" % (b.ea, b.eb), z=b.z, frac=b.frac, n_pos_a=b.n_pos_a, n_pos_b=b.n_pos_b, n_common=b.n_common_positions, every_exposure_separated=b.every_exposure_separated, every_position_separated=b.every_position_separated,
                    pix_sn_max=sel.pix_sn_max.max(), pix_top1_max=sel.pix_top1_max.max(), pix_top3_max=t3, pix_top3_min=sel.pix_top3_min.min(), interp_err=sel.pix_interp_err_at_max.max(), centroid_offset_arcsec=sel.pix_centroid_offset_arcsec.median(), psf_top1_max=b.psf_top1_max, psf_top3_max=b.psf_top3_max, q24=b.q24, q24_psf=b.q24_psf, q24_blue_minus_red=wid, q24_psf_blue_minus_red=EE.ee02[fb] / EE.ee04[fb] - EE.ee02[fr] / EE.ee04[fr], pixtest=v))
O = pd.DataFrame(out); O.to_csv(D + "/pixtest_summary.csv", index=False); pd.set_option("display.width", 330); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 80); pd.set_option("display.max_rows", 200)
print("PSF limits:", {k: {a: round(float(b), 3) for a, b in v.items()} for k, v in PSFLIM.items()})
if len(FR): print("direct images of compact objects (stars, quasars), shares of the 0.2-arcsec sum, quantiles 50/90/100%: top1", np.round(FR[FR.oid.map(O.set_index("oid").ext) < 0.5].direct_top1.quantile([.5, .9, 1]).values, 3), "top3", np.round(FR[FR.oid.map(O.set_index("oid").ext) < 0.5].direct_top3.quantile([.5, .9, 1]).values, 3))
print(O.round(2).to_string(index=False)); print(O.pixtest.value_counts().to_string())
