"""Targeted check of the MPC isolated-tracklet file (ITF) against the candidate's fitted orbit family.
The ITF itself is NOT downloaded here: the archive-coverage agent's cached copy is read (work/archives/cache/itf_tmp_*/itf.txt.gz)
and the observations since 2025 with RA 9h-11h are extracted once to followup/mpc/itf_2025_2026_ra9h_10h.txt (see run_all.sh).
For every ITF observation within RA 146-154, Dec -1..+6: the candidate's orbit family (Dchi2 <= 11.8, up to ~3000 orbits + best
fit; 34_ct1_orbit.py) is propagated (N-body) to the observation time and viewed from the observing station; an observation is
flagged if it lies within max(10 arcsec, 3 x family sampling) of a family position. Tracklets with >= 2 flagged observations
get a joint 6-parameter fit with the candidate's Roman astrometry.
usage: 35_ct1_itf.py <id> [<orbit tag> ...]     e.g. 35_ct1_itf.py CT1 "" _withX05
-> work/transients/followup/<id><tag>_itf_flagged.csv, <id>_itf.txt"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of
from astropy.time import Time
from scipy.optimize import least_squares
cid = sys.argv[1]; tags = sys.argv[2:] or [""]; out = "work/transients/followup"; L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
rows = []
for l in open(out + "/mpc/itf_2025_2026_ra9h_10h.txt"):
    try:
        y, mo, dd = int(l[15:19]), int(l[20:22]), float(l[23:32]); ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; sg = -1 if l[44] == "-" else 1; dec = sg * (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)
        rows.append((l[:12].strip(), "%04d-%02d-%02d" % (y, mo, int(dd)), dd - int(dd), ra, dec, l[65:70].strip(), l[70:71], l[77:80]))
    except Exception: pass
d = pd.DataFrame(rows, columns=["trk", "date", "frac", "ra", "dec", "mag", "band", "stn"]); d = d[(d.ra > 146) & (d.ra < 154) & (d.dec > -1) & (d.dec < 6)].reset_index(drop=True)
d["mjd_utc"] = Time(list(d.date), scale="utc").mjd + d.frac; ok = []
for c in d.stn.unique():
    try: of.obscode(c); ok.append(c)
    except KeyError: pass
P("ITF observations since 2025-01 within RA 146-154, Dec -1..+6: %d in %d tracklet identifiers; by station: %s; months: %s" % (len(d), d.trk.nunique(), d.stn.value_counts().to_dict(), d.date.str[:7].value_counts().sort_index().to_dict()))
d = d[d.stn.isin(ok)].reset_index(drop=True); tt = Time(d.mjd_utc.values, format="mjd", scale="utc"); d["mjd_tdb"] = tt.tdb.mjd; R = np.zeros((len(d), 3))
for c in d.stn.unique():
    m = (d.stn == c).values; R[m] = of.site_bary(c, tt[m])[0]
A = pd.read_csv("%s/%s_astrometry.csv" % (out, cid)); RA_ = A[["roman_bary_x_au", "roman_bary_y_au", "roman_bary_z_au"]].values
for tag in tags:
    Fm = np.load("%s/%s%s_orbit_family.npz" % (out, cid, tag)); p = Fm["p"][Fm["dchi2"] <= 11.83]; p = np.vstack([p[::max(1, len(p) // 3000)], Fm["p_best"][None]]); t0 = float(Fm["t0"]); Rref, Vref = Fm["Rref"], Fm["Vref"]
    eph = of.Ephem(d.mjd_tdb.min() - 3, max(d.mjd_tdb.max(), t0) + 3); r, v = of.state_from_attr(p, Rref, Vref); ut, inv = np.unique(d.mjd_tdb.values, return_inverse=True)
    Rg, Vg = of.propagate(eph, r, v, t0, ut); mind = np.zeros(len(d)); ext = np.zeros(len(d)); dbest = np.zeros(len(d))
    for i in range(len(d)):
        dv = Rg[inv[i]] - R[i][None, :]; dv -= Vg[inv[i]] * (np.linalg.norm(dv, axis=1) / of.CL)[:, None]; u = dv / np.linalg.norm(dv, axis=1)[:, None]
        ra = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360; dec = np.degrees(np.arcsin(u[:, 2])); sep = np.hypot((ra - d.ra[i]) * np.cos(np.radians(d.dec[i])), dec - d.dec[i]) * 3600
        mind[i] = sep.min(); dbest[i] = sep[-1]; ext[i] = np.hypot(np.ptp(ra) * np.cos(np.radians(d.dec[i])), np.ptp(dec)) * 3600
    d["min_dist"] = mind; d["dist_best"] = dbest; d["fam_extent"] = ext; d["sampling"] = ext / np.sqrt(len(p)); fl = d[d.min_dist < np.maximum(10.0, 3 * d.sampling)].copy()
    P("orbit %s%s: %d family orbits; family extent at the ITF epochs: %s" % (cid, tag, len(p), "; ".join("%s: %.0f arcsec (%d obs, nearest %.0f arcsec)" % (k, g.fam_extent.median(), len(g), g.min_dist.min()) for k, g in d.groupby(d.date.str[:7]))))
    P("   flagged observations (within max(10 arcsec, 3 x sampling) of a family position): %d in %d tracklets" % (len(fl), fl.trk.nunique()))
    res = []
    for trk, g in fl.groupby("trk"):
        g2 = d[d.trk == trk]
        if len(g) < 2:
            res.append(dict(trk=trk, n_obs=len(g2), n_flagged=len(g), date=g.date.iloc[0], stn=g.stn.iloc[0], min_dist=round(g.min_dist.min(), 1), joint_rms_tracklet_arcsec=np.nan, joint_chi2_candidate=np.nan, verdict="single flagged observation, no fit")); continue
        k = g2.index.values; oa = np.radians(g2.ra.values); od = np.radians(g2.dec.values); tb = g2.mjd_tdb.values; Ro = R[k]; ca = np.radians(A.ra.values); cd = np.radians(A.dec.values)
        def fun(q, p0, sc):
            pp = (p0 + q * sc)[None, :]; rr, vv = of.state_from_attr(pp, Rref, Vref); a1, d1, _ = of.observe(eph, rr, vv, t0, tb, Ro); a2, d2, _ = of.observe(eph, rr, vv, t0, A.mjd_tdb.values, RA_)
            return np.concatenate([(a1[:, 0] - oa) * np.cos(od) * of.ASEC / 0.2, (d1[:, 0] - od) * of.ASEC / 0.2, (a2[:, 0] - ca) * np.cos(cd) * of.ASEC / A.sig_ra.values, (d2[:, 0] - cd) * of.ASEC / A.sig_dec.values])
        # start from the family orbit closest to the tracklet's first observation
        i0 = k[0]; dv = Rg[inv[i0]] - R[i0][None, :]; u = dv / np.linalg.norm(dv, axis=1)[:, None]; sep = np.hypot((np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360 - d.ra[i0]) * np.cos(od[0]), np.degrees(np.arcsin(u[:, 2])) - d.dec[i0]); p0 = p[int(np.argmin(sep))]
        sc = np.array([1e-7, 1e-7, 1e-9, 1e-9, 0.002 * p0[4], 2e-6]); s_ = least_squares(fun, np.zeros(6), args=(p0, sc), diff_step=1e-2, max_nfev=60); rj = fun(s_.x, p0, sc); no = len(g2)
        rms_t = float(np.sqrt((rj[:2 * no] ** 2).mean()) * 0.2); chi_c = float((rj[2 * no:] ** 2).sum())
        res.append(dict(trk=trk, n_obs=no, n_flagged=len(g), date=g.date.iloc[0], stn=g.stn.iloc[0], min_dist=round(g.min_dist.min(), 1), joint_rms_tracklet_arcsec=round(rms_t, 2), joint_chi2_candidate=round(chi_c, 1),
                        verdict="consistent (linkage candidate)" if (rms_t < 0.5 and chi_c < 24 + 30) else "not linked"))
    Rz = pd.DataFrame(res); fl.to_csv("%s/%s%s_itf_flagged.csv" % (out, cid, tag), index=False)
    if len(Rz):
        Rz.to_csv("%s/%s%s_itf_tracklets.csv" % (out, cid, tag), index=False); P("   " + Rz.verdict.value_counts().to_string().replace("\n", "; ")); pd.set_option("display.width", 220)
        P(Rz.sort_values("joint_rms_tracklet_arcsec").head(15).to_string(index=False))
open("%s/%s_itf.txt" % (out, cid), "w").write("\n".join(L) + "\n")
