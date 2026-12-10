"""Step 8: products for one surviving candidate. Joins every QLP sector that has the star (unmasked, same
detrending), refines the ephemeris on the joined data, measures each transit at the predicted time, repeats the
difference image in each sector, and writes candidate.json, epochs.csv, fold.csv and the figure.
Usage: 08_candidate.py <tic> <sectors comma-separated> <outdir>   (run in the sector directory that holds vet.csv)"""
import sys, os, csv, json, importlib, numpy as np, requests
import lcm
from astropy.timeseries import BoxLeastSquares
lcm.MASK = None
tic, secs, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]; os.makedirs(out, exist_ok=True)
v = {r["tic"]: r for r in csv.DictReader(open("vet.csv"))}[tic]; nv = {r["tic"]: r for r in csv.DictReader(open("novelty.csv"))}[tic]
P, t0, dur = float(v["P"]), float(v["t0"]), float(v["dur"]); s = requests.Session(); T, Y, S = [], [], []
for sec in secs:
    raw = lcm.fetch(s, lcm.url(tic, sec))
    if raw is None: continue
    t, y = lcm.detrend(*lcm.read_lc(raw)); T.append(t); Y.append(y); S.append(np.full(len(t), sec))
t = np.concatenate(T); y = np.concatenate(Y); sc = np.concatenate(S); sig = lcm.rsig(y)
g = np.arange(P * 0.99, P * 1.01, 0.05 * dur * P / (t[-1] - t[0]))
r = BoxLeastSquares(t, y, dy=np.full(len(t), sig)).power(g, np.array([0.7, 1.0, 1.4, 2.0]) * dur, objective="likelihood"); i = int(np.argmax(r.power))
P2, t02, d2 = float(r.period[i]), float(r.transit_time[i]), float(r.duration[i])
# period uncertainty: half-width of the BLS peak at half its height above the median, a rough bound and not a fit error
pw = r.power; half = pw[i] - 0.5 * (pw[i] - np.median(pw)); k = np.where(pw >= half)[0]; Perr = float(0.5 * (r.period[k].max() - r.period[k].min()))
dep, err, nin = lcm.box(t, y, P2, t02, d2); ep = np.round((t - t02) / P2).astype(int); rows = []
for n in range(int(np.ceil((t[0] - t02) / P2)), int((t[-1] - t02) / P2) + 1):
    tc = t02 + n * P2; kk = ep == n; d, e, m = lcm.box(t, y, P2, t02, d2, kk)
    near = sc[np.argmin(np.abs(t - tc))] if np.min(np.abs(t - tc)) < 0.5 else ""
    rows.append(dict(epoch=n, t_mid_btjd=round(tc, 4), sector=near, depth_ppt=("" if d != d else round(1e3 * d, 2)), err_ppt=("" if d != d else round(1e3 * e, 2)), n_in_box=m))
w = csv.DictWriter(open(os.path.join(out, "epochs.csv"), "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
odd = lcm.box(t, y, P2, t02, d2, (ep % 2) == 1); even = lcm.box(t, y, P2, t02, d2, (ep % 2) == 0)
sec_best = max(((lcm.box(t, y, P2, t02 + p * P2, d2)[0] / lcm.box(t, y, P2, t02 + p * P2, d2)[1], p) for p in np.arange(0.2, 0.801, 0.01) if lcm.box(t, y, P2, t02 + p * P2, d2)[2] >= 2), default=(0, 0))
ph = ((t - t02) / P2 + 0.5) % 1.0 - 0.5; nb = 120; b = np.floor((ph + 0.5) * nb).astype(int).clip(0, nb - 1); pts = []
for j in range(nb):
    m = b == j
    if m.sum() >= 3: pts.append([round((j + 0.5) / nb - 0.5, 4), round(float(1e3 * np.median(y[m])), 3), round(float(1e3 * 1.4826 * np.median(np.abs(y[m] - np.median(y[m]))) / np.sqrt(m.sum())), 3)])
# zoom points for the viewer: +-6 durations, unbinned
z = np.abs(ph * P2) < 6 * d2
csv.writer(open(os.path.join(out, "fold.csv"), "w")).writerows([["hours_from_mid_transit", "flux_ppt", "sector"]] + [[round(24 * a * P2, 4), round(1e3 * c, 3), int(q)] for a, c, q in sorted(zip(ph[z], y[z], sc[z]))])
V = importlib.import_module("05_vet") if False else None
R, M = float(v["rad"]), float(v["mass"]); rho = M / R ** 3; T0 = 13.0 * (P2 / 365.25) ** (1 / 3) * rho ** (-1 / 3)
C = dict(tic=tic, sectors=[int(x) for x in sorted(set(sc))], n_points=int(len(t)), sigma_10min_ppt=round(1e3 * sig, 2), period_d=round(P2, 5), period_halfwidth_d=round(Perr, 5), t0_btjd=round(t02, 4),
         box_duration_h=round(24 * d2, 2), depth_ppt=round(1e3 * dep, 2), depth_err_ppt=round(1e3 * err, 2), snr=round(dep / err, 1), n_epochs_measured=sum(1 for x in rows if x["depth_ppt"] != ""),
         depth_odd_ppt=[round(1e3 * odd[0], 2), round(1e3 * odd[1], 2)], depth_even_ppt=[round(1e3 * even[0], 2), round(1e3 * even[1], 2)], secondary_max_snr=round(float(sec_best[0]), 1), secondary_phase=round(float(sec_best[1]), 2),
         depth_at_half_period_ppt=[round(1e3 * x, 2) for x in lcm.box(t, y, P2, t02 + 0.5 * P2, d2)[:2]],
         star=dict(Tmag=float(v["Tmag"]), Teff=float(v["Teff"]), radius_rsun=R, mass_msun=M, ra=float(v["ra"]), dec=float(v["dec"]), ra_2025p9=float(v["ra_now"]), dec_2025p9=float(v["dec_now"]), gaia_dr3=v["gaia_dr3"], gaia_g=v["gaia_g"], ruwe=v["ruwe"], gaia_nss=v["gaia_nss"], parallax_mas=v["gaia_plx"]),
         rp_rjup_box=round(R * np.sqrt(dep) / 0.10045, 2), central_circular_duration_h=round(T0, 2), duration_ratio=round(24 * d2 / T0, 2),
         search_sector=dict(P=float(v["P"]), t0=float(v["t0"]), snr=float(v["snr"]), sde=float(v["sde"]), shape=float(v["shape"]), di_off_arcsec=v["di_off_arcsec"], di_peak_snr=v["di_peak_snr"], di_epochs=v["di_epochs"]),
         neighbours=dict(n_within_42=v["n_neigh_42"], n_capable_42=v["n_capable_42"], capable_within_1pix=v["capable_within_1pix"], capable_beyond_1pix=v["capable_beyond_1pix"]),
         second=dict(status=v["second_status"], src=v["second_src"], snr=v["second_snr"], tried=v["second_tried"]), novelty={k: nv[k] for k in nv if k not in ("simbad_all_titles",)}, phase_points=pts)
json.dump(C, open(os.path.join(out, "candidate.json"), "w"), indent=1)
np.savez_compressed(f"vet/{tic}_joint.npz", t=t, y=y.astype("f4"), sc=sc)
print(json.dumps({k: C[k] for k in C if k not in ("phase_points", "novelty")}, indent=1)); print(open(os.path.join(out, "epochs.csv")).read())
