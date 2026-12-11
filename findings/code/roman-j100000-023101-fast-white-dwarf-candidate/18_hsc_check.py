"""Independent epoch test with the Hubble Source Catalog v3 (MAST catalogs API): for every COSMOS candidate list all HST
detections within 0.12 arcsec of the predicted track, and for those taken more than 1 yr from the COSMOS ACS epoch compare
the measured position with the track. Control: the candidate's own ACS detection must be returned.
Output work/pm/cosmos/products/hsc_detections.csv, hsc_check.csv, hsc_check.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import requests, io, time
PR = W + "/cosmos/products"; K = pd.read_csv(PR + "/cosmos_candidates.csv")
URL = "https://catalogs.mast.stsci.edu/api/v0.1/hsc/v3/detailed.csv"
rows = []; summ = []
for _, r in K.iterrows():
    ram = 0.5 * (r.ra + r.ra_acs); decm = 0.5 * (r.dec + r.dec_acs); rad = (0.5 * r.pm * (r.t_roman - r.t_acs) / 1e3 + 1.0) / 3600
    t0 = time.time()
    try:
        q = requests.get(URL, params=dict(ra="%.7f" % ram, dec="%.7f" % decm, radius="%.6f" % rad), headers={"User-Agent": "pm-search/1.0"}, timeout=120)
        log_query("hsc_v3", URL, "cone %.7f %.7f %.6f" % (ram, decm, rad), q.status_code, len(q.content), time.time() - t0)
        d = pd.read_csv(io.StringIO(q.text)) if q.status_code == 200 and len(q.text) > 10 else pd.DataFrame()
    except Exception as e:
        log_query("hsc_v3", URL, "cone %.7f %.7f FAILED %s" % (ram, decm, e), -1, 0, time.time() - t0); d = None
    if d is None: summ.append(dict(name=r["name"], status="query failed")); continue
    if len(d) == 0: summ.append(dict(name=r["name"], status="no HSC sources", n_det=0)); continue
    d = d[d.Det == "Y"].copy()
    d["mjd"] = 0.5 * (d.StartMJD + d.StopMJD); d["t"] = decyear(d.mjd)
    cd = np.cos(np.radians(r.dec))
    # predicted position at each detection epoch from the Roman position and the long-baseline motion (HSC frame is Gaia-based;
    # the ACS catalogue positions carry the field offset removed in the fit, so the Roman position is the anchor)
    px = r.ra + r.pmra * (d.t - r.t_roman) / 3.6e6 / cd; py = r.dec + r.pmdec * (d.t - r.t_roman) / 3.6e6
    d["dx"] = (d.SourceRA - px) * cd * 3600; d["dy"] = (d.SourceDec - py) * 3600; d["doff"] = np.hypot(d.dx, d.dy)
    # along-track position measured from the Roman position (arcsec) for an independent motion estimate
    d["name"] = r["name"]; d["cls"] = r.cls
    on = d[d.doff < 0.12]
    rows.append(on[["name", "cls", "SourceRA", "SourceDec", "mjd", "t", "Instrument", "Filter", "PropID", "MagAuto", "MagAper2", "CI", "dx", "dy", "doff", "ImageName"]])
    ind = on[np.abs(on.t - r.t_acs) > 1.0]
    s = dict(name=r["name"], cls=r.cls, status="ok", n_det=len(d), n_on_track=len(on), own_acs=bool((np.abs(on.t - r.t_acs) < 0.05).any()), n_indep=len(ind), n_indep_epochs=ind.t.round(1).nunique())
    if len(ind):
        s.update(indep_t=" ".join("%.2f" % v for v in sorted(ind.t.round(2).unique())), indep_filters=" ".join(sorted(ind.Filter.unique())), indep_doff_med=ind.doff.median())
        # HST-only motion: earliest COSMOS ACS detection against the mean of the independent detections of the latest epoch
        a = on[np.abs(on.t - r.t_acs) < 0.05]
        if len(a):
            tl = ind.t.round(1).max() if (ind.t > r.t_acs).any() else ind.t.round(1).min(); b = ind[ind.t.round(1) == tl]
            dt = b.t.mean() - a.t.mean()
            s.update(hst_pmra=(b.SourceRA.mean() - a.SourceRA.mean()) * cd * 3.6e6 / dt, hst_pmdec=(b.SourceDec.mean() - a.SourceDec.mean()) * 3.6e6 / dt, hst_dt=dt, pmra=r.pmra, pmdec=r.pmdec, moved=np.hypot(r.pmra, r.pmdec) * abs(dt) / 1e3)
    # what would a static source give: an independent detection within 0.12 arcsec of the ACS position instead
    summ.append(s)
D = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(); D.round(7).to_csv(PR + "/hsc_detections.csv", index=False)
S = pd.DataFrame(summ); S.to_csv(PR + "/hsc_check.csv", index=False)
ok = S[S.status == "ok"]; t = []
t.append("Hubble Source Catalog v3 check of %d candidates: query ok %d, no sources %d, failed %d" % (len(S), len(ok), (S.status == "no HSC sources").sum(), (S.status == "query failed").sum()))
t.append("control: the candidate's own COSMOS ACS detection is returned on the track for %d of %d" % (ok.own_acs.sum(), len(ok)))
i = ok[ok.n_indep > 0]
t.append("candidates with an HST detection on the track at an epoch more than 1 yr from the COSMOS ACS epoch: %d" % len(i))
if len(i) and "hst_pmra" in i:
    j = i[np.isfinite(i.hst_pmra)]
    for _, r in j.iterrows():
        t.append("  %s %-22s epochs %s (%s): HST-only motion (%.1f, %.1f) mas/yr over %.1f yr; long baseline (%.1f, %.1f); expected shift between the HST epochs %.2f arcsec" % (r["name"], r.cls[:22], r.indep_t, r.indep_filters, r.hst_pmra, r.hst_pmdec, r.hst_dt, r.pmra, r.pmdec, r.moved))
open(PR + "/hsc_check.txt", "w").write("\n".join(t) + "\n"); print("\n".join(t))
