"""D9 step 6: full vetting of one lead from TESSCut cubes (all sectors) and QLP where it exists.
Usage: 06_vet.py <tic> <P> <t0> <dur_d> <Rstar> <Mstar> <sectors,comma> <outdir>
Writes <outdir>/candidate.json, epochs.csv, fold.csv, vet.npz (difference images, phase curve)."""
import sys, os, json, csv, numpy as np, warnings
warnings.filterwarnings("ignore")
from astropy.timeseries import BoxLeastSquares, LombScargle
from scipy.optimize import least_squares
import lcm, d9lib
tic, P0, t00, dur0, R, M = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
secs = [int(x) for x in sys.argv[7].split(",")]; out = sys.argv[8]; os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(1)
cube = {s: np.load(f"cube/{tic}_s{s}.npz") for s in secs}
for s in secs: assert np.median(cube[s]["F"]) > 0, f"sector {s}: empty cutout (target off the detector), drop it"
QLP = [int(x) for x in os.environ.get("QLP", "").split(",") if x]      # sectors whose QLP light curve is used instead of the cutout photometry
HW = float(os.environ.get("HW", "0.006"))                               # half-width of the period grid, as a fraction of the detection period
def series(r=1, win=1.0, binmin=10.0, src="mix"):
    T, Y, S = [], [], []
    for s in secs:
        z = cube[s]; t, f, bg = d9lib.aper_lc(z["t"], z["F"].astype(float), z["xy"], r)
        if src == "mix" and s in QLP: q = np.load(f"lc/{tic}_QLP_{s}.npz"); t, f = q["t"], q["f"].astype(float)
        lcm.WIN = win; lcm.BIN = binmin / 1440; td, y = lcm.detrend(t, f); lcm.WIN = 1.0; lcm.BIN = 10.0 / 1440
        kk = np.abs(y - np.median(y)) < 10 * lcm.rsig(y); td, y = td[kk], y[kk]      # symmetric 10-sigma clip (both signs) against bad frames
        T.append(td); Y.append(y); S.append(np.full(len(td), s))
    return np.concatenate(T), np.concatenate(Y), np.concatenate(S)
t, y, sc = series(); sig = lcm.rsig(y)
C = dict(tic=tic, sectors=secs, qlp_sectors=QLP, period_grid_halfwidth_frac=HW, photometry=("QLP SAP flux in sectors %s; elsewhere " % QLP if QLP else "") + "TESSCut FFI 15x15 cutouts, 3x3-pixel aperture, per-frame background = median of faintest 30% pixels; 1.0 d running-median detrend, 10-min bins",
         n_points=int(len(t)), sigma_10min_ppt=round(1e3 * sig, 2), sector_ranges_btjd={int(s): [round(float(t[sc == s][0]), 2), round(float(t[sc == s][-1]), 2)] for s in secs})
# ---- 1. per-sector epoch scan at the detection period (sectors the detection did not use are independent tests)
ps = {}
for s in secs:
    k = sc == s; sh, S, Dp = d9lib.scan(t[k], y[k], P0, dur0, t00); sh2, S2, _ = d9lib.scan(t[k], -y[k], P0, dur0, t00); i = int(np.argmax(S))
    far = np.abs((sh - sh[i] + P0 / 2) % P0 - P0 / 2) > 2 * dur0
    ps[int(s)] = dict(best_shift_d=round(float((sh[i] + P0 / 2) % P0 - P0 / 2), 4), snr=round(float(S[i]), 1), depth_ppt=round(1e3 * float(Dp[i]), 2), next_best_snr_elsewhere=round(float(S[far].max()), 1), best_snr_flipped=round(float(S2.max()), 1), n_shifts=len(sh))
C["per_sector_scan_at_detection_period"] = ps
# ---- 2. joint ephemeris: BLS on a fine grid around the detection period; alias check
span = t[-1] - t[0]; g = np.arange(P0 * (1 - HW), P0 * (1 + HW), 0.03 * dur0 * P0 / span)
bls = BoxLeastSquares(t, y, dy=np.full(len(t), sig)); r = bls.power(g, np.array([0.7, 1.0, 1.3, 1.7]) * dur0, objective="likelihood"); i = int(np.argmax(r.power))
P, t0, dur = float(r.period[i]), float(r.transit_time[i]), float(r.duration[i])
rf = BoxLeastSquares(t, -y, dy=np.full(len(t), sig)).power(g, np.array([0.7, 1.0, 1.3, 1.7]) * dur0, objective="likelihood"); C["joint_bls_depth_snr"] = [round(float(r.depth_snr[i]), 1), round(float(rf.depth_snr[int(np.argmax(rf.power))]), 1)]; C["joint_bls_note"] = "[real, sign-flipped control] on the same period grid"
pw = np.array(r.power); far = np.abs(r.period - P) > 3 * 0.5 * dur * P / span
alias = (float(r.period[far][np.argmax(pw[far])]), float(pw[far].max() / pw[i])) if far.any() else (None, None)
# centre t0 near the middle of the data set and estimate (P, t0) errors from per-epoch mid-times below
n_mid = int(round((np.median(t) - t0) / P)); 
C.update(period_d=round(P, 6), t0_btjd=round(t0, 4), box_duration_h=round(24 * dur, 2), alias_next_best_period_d=alias[0], alias_power_ratio=(None if alias[1] is None else round(alias[1], 3)), n_period_grid=len(g))
dep, err, nin = lcm.box(t, y, P, t0, dur); C.update(depth_ppt=round(1e3 * dep, 2), depth_err_ppt=round(1e3 * err, 2), snr=round(dep / err, 1))
ep = np.round((t - t0) / P).astype(int); ph = (t - t0 + 0.5 * P) % P - 0.5 * P
# ---- 3. per-epoch and per-sector depths
rows = []
for n in np.unique(ep):
    kk = ep == n; d, e, m = lcm.box(t, y, P, t0, dur, kk)
    if d != d or m < 3: continue
    rows.append(dict(epoch=int(n), t_mid_btjd=round(t0 + n * P, 4), sector=int(sc[kk][np.argmin(np.abs(ph[kk]))]), depth_ppt=round(1e3 * d, 2), err_ppt=round(1e3 * e, 2), n_in_box=m))
w = csv.DictWriter(open(os.path.join(out, "epochs.csv"), "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
dd = np.array([x["depth_ppt"] for x in rows]); ee = np.array([x["err_ppt"] for x in rows])
C["n_epochs_measured"] = len(rows); C["epochs_above_2sigma"] = int(np.sum(dd / ee > 2)); C["epoch_depth_chi2_red"] = round(float(np.sum(((dd - np.average(dd, weights=1 / ee ** 2)) / ee) ** 2) / max(len(dd) - 1, 1)), 2)
C["per_sector_depth_ppt"] = {int(s): [round(1e3 * x, 2) for x in lcm.box(t, y, P, t0, dur, sc == s)[:2]] for s in secs}
odd = lcm.box(t, y, P, t0, dur, (ep % 2) == 1); even = lcm.box(t, y, P, t0, dur, (ep % 2) == 0)
C["depth_odd_ppt"] = [round(1e3 * odd[0], 2), round(1e3 * odd[1], 2)]; C["depth_even_ppt"] = [round(1e3 * even[0], 2), round(1e3 * even[1], 2)]
C["odd_even_sigma"] = round(abs(odd[0] - even[0]) / np.hypot(odd[1], even[1]), 2)
# ---- 4. secondary / other phases, with a control on the flipped flux
phs = np.arange(0.1, 0.9001, 0.005); sec_ = [(lcm.box(t, y, P, t0 + p * P, dur)) for p in phs]; S = np.array([a / b for a, b, c in sec_]); j = int(np.argmax(S))
Sf = np.array([(lambda a: a[0] / a[1])(lcm.box(t, -y, P, t0 + p * P, dur)) for p in phs])
h = lcm.box(t, y, P, t0 + 0.5 * P, dur); h2 = lcm.box(t, y, P, t0 + 0.5 * P, 2 * dur)
C["secondary"] = dict(at_phase_0p5_ppt=[round(1e3 * h[0], 2), round(1e3 * h[1], 2)], at_phase_0p5_double_width_ppt=[round(1e3 * h2[0], 2), round(1e3 * h2[1], 2)], upper_3sigma_ppt=round(1e3 * (max(h[0], 0) + 3 * h[1]), 2),
                      deepest_other_phase=round(float(phs[j]), 3), deepest_other_snr=round(float(S[j]), 1), deepest_other_depth_ppt=round(1e3 * sec_[j][0], 2), deepest_on_flipped_flux_snr=round(float(Sf.max()), 1), n_phases=len(phs))
# ---- 5. shape: trapezoid fit to the unbinned (cadence-level) fold, and aperture dependence of the depth
tu, yu, su = series(binmin=0.0)                               # no binning: native cadence (10 min in s30, 200 s later)
phu = (tu - t0 + 0.5 * P) % P - 0.5 * P; k = np.abs(phu) < 4 * dur; x, v = phu[k], yu[k]
def trap(p, x):
    d, T14, fr, c = p; T14 = abs(T14); fr = min(max(abs(fr), 1e-3), 1.0); T23 = T14 * fr; a = np.abs(x - c)
    return np.where(a <= T23 / 2, -d, np.where(a >= T14 / 2, 0.0, -d * (T14 / 2 - a) / max((T14 - T23) / 2, 1e-9)))
best = None
for fr0 in (0.2, 0.5, 0.8):
    f = least_squares(lambda p: trap(p, x) - v, [dep, 1.2 * dur, fr0, 0.0], loss="soft_l1", f_scale=2 * lcm.rsig(v))
    if best is None or f.cost < best.cost: best = f
bs = []
for _ in range(200):
    ii = rng.integers(0, len(x), len(x)); f = least_squares(lambda p: trap(p, x[ii]) - v[ii], best.x, loss="soft_l1", f_scale=2 * lcm.rsig(v)); bs.append([f.x[0], abs(f.x[1]), min(max(abs(f.x[2]), 1e-3), 1.0), f.x[3]])
bs = np.array(bs); q = lambda a: [round(float(z), 3) for z in np.percentile(a, [16, 50, 84])]
C["trapezoid"] = dict(depth_ppt=q(1e3 * bs[:, 0]), T14_h=q(24 * bs[:, 1]), flat_fraction_T23_over_T14=q(bs[:, 2]), centre_offset_min=q(1440 * bs[:, 3]), n_points=int(len(x)), note="16/50/84 percentiles of 200 bootstrap refits; flat fraction near 0 = V-shaped")
ap = {}
for rr, nm in ((0, "1x1"), (1, "3x3"), (2, "5x5")):
    ta, ya, sa = series(r=rr, src="cube"); d, e, m = lcm.box(ta, ya, P, t0, dur); ap[nm] = [round(1e3 * d, 2), round(1e3 * e, 2)]
C["depth_by_aperture_ppt"] = ap
# ---- 6. rotation: Lomb-Scargle on lightly detrended flux (5 d running median), per sector; depth vs rotation phase
rot = {}
for s in secs:
    z = cube[s]; tr, fr_, bg = d9lib.aper_lc(z["t"], z["F"].astype(float), z["xy"], 1); lcm.WIN = 8.0; tt, yy = lcm.detrend(tr, fr_); lcm.WIN = 1.0
    inb = np.abs((tt - t0 + 0.5 * P) % P - 0.5 * P) < dur; tt, yy = tt[~inb], yy[~inb]; kk = np.abs(yy - np.median(yy)) < 5 * lcm.rsig(yy); tt, yy = tt[kk], yy[kk]
    fq = np.linspace(1 / 13.0, 1 / 0.3, 6000); ls = LombScargle(tt, yy); pw_ = ls.power(fq); jj = int(np.argmax(pw_)); Pr = 1 / fq[jj]
    th = ls.model_parameters(fq[jj]); amp = float(np.hypot(th[1], th[2]))
    rot[int(s)] = dict(P_rot_d=round(float(Pr), 3), ls_power=round(float(pw_[jj]), 3), semi_amplitude_ppt=round(1e3 * amp, 2), fap=float("%.2g" % ls.false_alarm_probability(pw_[jj])), ratio_to_orbital=round(float(Pr / P), 3))
    # rotation phase of each transit epoch in this sector, from the sinusoid model evaluated at mid-transit
    for x_ in rows:
        if x_["sector"] == int(s): x_["rot_model_ppt"] = round(1e3 * float(ls.model(np.array([x_["t_mid_btjd"]]), fq[jj])[0] - ls.offset()), 2); x_["rot_phase"] = round(float(((x_["t_mid_btjd"] - tt[0]) * fq[jj]) % 1.0), 3)
C["rotation"] = rot
rm = np.array([x_.get("rot_model_ppt", np.nan) for x_ in rows]); okk = np.isfinite(rm)
if okk.sum() >= 6:
    hi = okk & (rm > np.nanmedian(rm)); lo = okk & (rm <= np.nanmedian(rm)); wm = lambda m: (float(np.average(dd[m], weights=1 / ee[m] ** 2)), float(1 / np.sqrt(np.sum(1 / ee[m] ** 2))))
    a, b = wm(hi), wm(lo); C["depth_vs_rotation"] = dict(bright_half_ppt=[round(a[0], 2), round(a[1], 2)], faint_half_ppt=[round(b[0], 2), round(b[1], 2)], difference_sigma=round(abs(a[0] - b[0]) / np.hypot(a[1], b[1]), 2),
                                                         corr_depth_vs_model=round(float(np.corrcoef(rm[okk], dd[okk])[0, 1]), 2))
w = csv.DictWriter(open(os.path.join(out, "epochs.csv"), "w"), fieldnames=list(dict.fromkeys(k_ for x_ in rows for k_ in x_)), restval=""); w.writeheader(); w.writerows(rows)
# ---- 7. difference image per sector
di = {}; imgs = {}
for s in secs:
    z = cube[s]; d_ = d9lib.diffimage(z["t"], z["F"].astype(float), z["xy"], P, t0, dur)
    if d_ is None: di[int(s)] = "no usable epoch"; continue
    imgs[f"diff_{s}"] = d_["diff"].astype("f4"); imgs[f"mean_{s}"] = d_["mean"].astype("f4"); imgs[f"xy_{s}"] = np.array([z["xy"][0], z["xy"][1], d_["cxy"][0], d_["cxy"][1]], "f4")
    # control: same statistic at a shifted phase (0.37 P): should show no significant peak on the target
    c_ = d9lib.diffimage(z["t"], z["F"].astype(float), z["xy"], P, t0 + 0.37 * P, dur)
    di[int(s)] = dict(n_epochs=d_["n_epochs"], n_in=d_["n_in"], offset_pix=d_["off_pix"], offset_arcsec=d_["off_arcsec"], peak_snr=d_["peak_snr"], depth_in_3x3_ppt=round(1e3 * d_["frac_3x3"], 1), control_phase_0p37=(None if c_ is None else dict(peak_snr=c_["peak_snr"], offset_pix=c_["off_pix"], depth_in_3x3_ppt=round(1e3 * c_["frac_3x3"], 1))))
C["difference_image"] = di
# ---- 8. duration against a central transit of the TIC density
rho = M / R ** 3; T0c = 13.0 * (P / 365.25) ** (1 / 3) * rho ** (-1 / 3)
C["star"] = dict(radius_rsun=R, mass_msun=M, density_solar=round(rho, 2)); C["central_circular_duration_h"] = round(T0c, 2); C["duration_ratio_box"] = round(24 * dur / T0c, 2)
C["duration_ratio_T14"] = round(C["trapezoid"]["T14_h"][1] / T0c, 2); C["rp_rjup_box"] = round(R * np.sqrt(dep) / 0.10045, 2)
# ---- fold products
phn = ((t - t0) / P + 0.5) % 1.0 - 0.5; nb = 120; b = np.floor((phn + 0.5) * nb).astype(int).clip(0, nb - 1); pts = []
for j in range(nb):
    m = b == j
    if m.sum() >= 3: pts.append([round((j + 0.5) / nb - 0.5, 4), round(float(1e3 * np.median(y[m])), 3), round(float(1e3 * 1.4826 * np.median(np.abs(y[m] - np.median(y[m]))) / np.sqrt(m.sum())), 3)])
C["phase_points"] = pts
zk = np.abs(phu) < 6 * dur
csv.writer(open(os.path.join(out, "fold.csv"), "w")).writerows([["hours_from_mid_transit", "flux_ppt", "sector"]] + [[round(24 * a, 4), round(1e3 * c, 3), int(q_)] for a, c, q_ in sorted(zip(phu[zk], yu[zk], su[zk]))])
np.savez_compressed(os.path.join(out, "vet.npz"), t=t, y=y.astype("f4"), sc=sc, **imgs)
json.dump(C, open(os.path.join(out, "candidate.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in C.items() if k != "phase_points"}, indent=1)); print(open(os.path.join(out, "epochs.csv")).read())
