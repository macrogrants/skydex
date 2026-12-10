"""D11 step 5c: stellar parameters of an F/G/K host without the M-dwarf relations. Gaia DR3 row (NOIRLab Astro Data Lab mirror, used
because the ESA archive was timing out), radius from the Stefan-Boltzmann law with
the Gaia G bolometric correction of Andrae et al. (2018) at the TIC effective temperature (no extinction correction), mass from
TIC 8.2, and the star's place against the stars within 50 pc of the same colour (Gaia Catalogue of Nearby Stars). Usage: 05c_stellar_fgk.py <tic>"""
import sys, json, csv, io, time, numpy as np, requests, os
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; DL = "https://datalab.noirlab.edu/tap/sync"; UA = {"User-Agent": "python-requests (archive-check)"}
def q(s, timeout=280):
    for i in range(2):
        try:
            r = requests.post(DL, data={"request": "doQuery", "lang": "ADQL", "format": "csv", "query": s}, headers=UA, timeout=timeout); time.sleep(1)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"): return list(csv.DictReader(io.StringIO(r.text)))
        except Exception as e: pass
        time.sleep(10)
    raise RuntimeError("Data Lab TAP failed")
g = q(f"SELECT source_id, parallax, parallax_error, phot_g_mean_mag, bp_rp, ruwe, teff_gspphot, logg_gspphot, ag_gspphot FROM gaia_dr3.gaia_source WHERE source_id = {C['gaia3_t']}")[0]
plx, G, bprp = float(g["parallax"]), float(g["phot_g_mean_mag"]), float(g["bp_rp"]); teff = C["teff"]; MG = G + 5 * np.log10(plx) - 10
dT = teff - 5772.0; BC = 6e-2 + 6.731e-5 * dT - 6.647e-8 * dT ** 2 + 2.859e-11 * dT ** 3 - 7.197e-15 * dT ** 4
def radius(mg, te): d = te - 5772.0; bc = 6e-2 + 6.731e-5 * d - 6.647e-8 * d ** 2 + 2.859e-11 * d ** 3 - 7.197e-15 * d ** 4; return float(np.sqrt(10 ** (-0.4 * (mg + bc - 4.74))) * (5772.0 / te) ** 2)
R = radius(MG, teff); R_lo, R_hi = radius(MG + 0.03, teff + 150), radius(MG - 0.03 - 0.15, teff - 150)     # Teff +-150 K; up to 0.15 mag of unmodelled extinction makes the star larger
M = C["tic_M"]; rho = M / R ** 3; rho_tic = C["tic_M"] / C["tic_R"] ** 3
if not os.path.exists("ms_sample_fgk.npz") and "--no-sample" not in sys.argv:        # Gaia Catalogue of Nearby Stars (Gaia EDR3, VizieR J/A+A/649/A6, Harvard mirror): stars within 50 pc
    r = requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": "J/A+A/649/A6/table1c", "-out": "Plx,Gmag,BPmag,RPmag,RUWE", "Plx": ">20", "Gmag": "<12", "-out.max": "200000"}, headers=UA, timeout=300)
    assert "#Name: J/A+A/649/A6/table1c" in r.text; rows = []
    for l in r.text.splitlines():
        p = l.split("\t")
        try: plx_, g_, bp_, rp_, ru_ = [float(v) for v in p]
        except Exception: continue
        if ru_ < 1.2 and 0.5 < bp_ - rp_ < 1.3: rows.append((bp_ - rp_, g_ + 5 * np.log10(plx_) - 10))
    np.savez_compressed("ms_sample_fgk.npz", ms=np.array(rows, "f4"))
if os.path.exists("ms_sample_fgk.npz"): MS = np.load("ms_sample_fgk.npz")["ms"]; k = np.abs(MS[:, 0] - bprp) < 0.03; col = MS[k, 1]
else: k = np.zeros(1, bool); col = np.array([np.nan])
out = dict(tic=tic, source="Gaia DR3 (NOIRLab Astro Data Lab mirror)", parallax_mas=plx, parallax_err=float(g["parallax_error"]), dist_pc=round(1000 / plx, 1), G=G, bp_rp=round(bprp, 3), M_G=round(float(MG), 2), teff_used=teff, teff_gspphot=g["teff_gspphot"], logg_gspphot=g["logg_gspphot"], ag_gspphot=g["ag_gspphot"],
           BC_G=round(float(BC), 3), R=round(R, 3), R_range=[round(R_lo, 3), round(R_hi, 3)], R_err=round((R_hi - R_lo) / 2, 3), M=M, M_source="TIC 8.2", tic_R=C["tic_R"], rho_solar=round(rho, 3), rho_tic_solar=round(rho_tic, 3), log_rho_err_dex=0.15,
           ms_n=int(k.sum()), ms_median_M_G=round(float(np.median(col)), 2), mag_above_ms_median=round(float(np.median(col) - MG), 2), ms_frac_brighter=round(float((col < MG).mean()), 3), ms_p05_p95_M_G=[round(float(x), 2) for x in np.percentile(col, [5, 95])])
json.dump(out, open(f"stellar_{tic}.json", "w"), indent=1); print(out)
