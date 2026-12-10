"""D9 step 22 (sector 96, from grey): Gaia neighbours for the sector-96 detections that fail only rule P6 and repeat in other sectors. Derived from 07_leads.py.
Original header: D9 step 7: lead list = (a) the known lead, (b) D2 sector-97 detections failing only P6, (c) D6 sector-98 rule-T hits
(depth ceiling relaxed to 3 %) with S/N >= 13 away from the 7.2-7.3 d systematic. For each: Gaia DR3 identity (through the
DR2 id), neighbours within 42 arcsec and the eclipse depth each would need, RUWE, NSS. -> leads_vet.csv"""
import csv, time, numpy as np
from tap import tap, GAIA
PIX = 21.0
def gaia(ra, dec, depth, dr2=""):
    tid = None; pmra = pmde = 0.0
    if dr2 and dr2 not in ("None", ""):
        n = tap(GAIA, f"SELECT dr3_source_id, angular_distance FROM gaiadr3.dr2_neighbourhood WHERE dr2_source_id = {dr2}", tries=3)
        if len(n): tid = int(sorted(n, key=lambda r: float(r["angular_distance"]))[0]["dr3_source_id"])
    if tid is not None:
        p = tap(GAIA, f"SELECT ra, dec, pmra, pmdec FROM gaiadr3.gaia_source WHERE source_id = {tid}", tries=3)[0]
        ra, dec = float(p["ra"]), float(p["dec"]); pmra = 0.0 if np.ma.is_masked(p["pmra"]) else float(p["pmra"]); pmde = 0.0 if np.ma.is_masked(p["pmdec"]) else float(p["pmdec"])
    t = tap(GAIA, f"SELECT source_id, phot_g_mean_mag, phot_rp_mean_mag, ruwe, non_single_star, phot_variable_flag, parallax, pmra, pmdec, "
                  f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS d FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {42/3600.0}))", tries=3)
    rows = sorted(({c: (None if np.ma.is_masked(r[c]) else r[c]) for c in t.colnames} for r in t), key=lambda r: r["d"])
    near = [r for r in rows if r["phot_g_mean_mag"] is not None and ((tid is not None and int(r["source_id"]) == tid) or (tid is None and r["d"] < 4.0))]
    if not near: return dict(gaia_status="no_target")
    tg = min(near, key=lambda r: r["phot_g_mean_mag"]); mag = lambda r: r["phot_rp_mean_mag"] if r["phot_rp_mean_mag"] is not None else r["phot_g_mean_mag"]
    ft = 10 ** (-0.4 * float(mag(tg))); lst = []
    for r in rows:
        if r["source_id"] == tg["source_id"] or r["phot_g_mean_mag"] is None: continue
        both = r["phot_rp_mean_mag"] is not None and tg["phot_rp_mean_mag"] is not None; fn = 10 ** (-0.4 * float(r["phot_rp_mean_mag"] if both else r["phot_g_mean_mag"])); ft = 10 ** (-0.4 * float(tg["phot_rp_mean_mag"] if both else tg["phot_g_mean_mag"]))   # same band for both (RP if both have it, else G); an earlier version mixed bands when the neighbour had no RP
        lst.append((round(float(r["d"]), 1), round(float(r["phot_g_mean_mag"]), 2), round(float(depth * (ft + fn) / fn), 3), str(r["source_id"]), r["parallax"], r["pmra"], r["pmdec"]))
    dt = 2025.9 - 2016.0
    return dict(gaia_status="ok", ra_now=ra + pmra * dt / 3.6e6 / np.cos(np.radians(dec)), dec_now=dec + pmde * dt / 3.6e6, gaia_dr3=str(tg["source_id"]), gaia_g=round(float(tg["phot_g_mean_mag"]), 2),
                gaia_rp=(None if tg["phot_rp_mean_mag"] is None else round(float(tg["phot_rp_mean_mag"]), 2)), ruwe=(None if tg["ruwe"] is None else round(float(tg["ruwe"]), 2)), non_single_star=tg["non_single_star"],
                gaia_var_flag=str(tg["phot_variable_flag"]), gaia_plx=(None if tg["parallax"] is None else round(float(tg["parallax"]), 2)), n_neigh_42=len(lst), n_capable_42=sum(1 for x in lst if x[2] <= 1),
                neighbours="; ".join("%.1f arcsec G=%.2f needs %.0f%% (DR3 %s plx %s)" % (x[0], x[1], 100 * x[2], x[3], x[4]) for x in lst))
F = {r["tic"]: r for r in csv.DictReader(open("../grey_s96/flagged.csv"))}
L = [dict(src="D2 s96 fails only P6 (shape)", tic=t_, **{k: F[t_][k] for k in ("ra", "dec", "gaia_dr2", "P", "t0", "dur", "depth", "snr", "Tmag", "Teff", "rad", "mass")}) for t_ in ("311086350", "166808002", "154844593", "201834464", "204291707", "364304346")]
out = []
for x in L:
    try: x.update(gaia(float(x["ra"]), float(x["dec"]), float(x["depth"]), x.get("gaia_dr2", ""))); x["vet_status"] = "ok"
    except Exception as e: x["vet_status"] = "error " + repr(e)[:100]
    out.append(x); print(x["tic"], x.get("gaia_dr3"), "G", x.get("gaia_g"), "ruwe", x.get("ruwe"), x.get("gaia_var_flag"), "nss", x.get("non_single_star"), "plx", x.get("gaia_plx"), "|", x.get("neighbours"), x["vet_status"], flush=True); time.sleep(1)
keys = list(dict.fromkeys(k for r in out for k in r)); w = csv.DictWriter(open("leads_vet.csv", "w"), fieldnames=keys, restval=""); w.writeheader(); w.writerows(out)
