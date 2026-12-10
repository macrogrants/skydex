"""D11b step 12: how much light from other stars can enter the TESS apertures, per star. TIC 8.2 row (MAST catalogs API:
contratio, Tmag) and Gaia DR3 sources within 180 arcsec (NOIRLab Astro Data Lab mirror). For each neighbour the fraction of its
light falling in a circular aperture of radius r around the target is computed for a Gaussian TESS PSF (sigma 0.7 px = 14.7 arcsec);
summed over neighbours and divided by the target's own fraction, this is the contamination ratio for that aperture. Because it
does not depend on the sector's orientation it bounds how much a change of aperture or sector can change the dilution.
Usage: 12_contam.py <tic>"""
import sys, json, csv, io, time, requests, numpy as np
from scipy.special import i0e
from scipy.integrate import quad
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; UA = {"User-Agent": "python-requests (archive-check)"}; out = dict(tic=tic)
r = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps({"service": "Mast.Catalogs.Filtered.Tic", "format": "json", "params": {"columns": "ID,Tmag,contratio,ra,dec,Teff,rad,mass,rho,disposition,duplicate_id", "filters": [{"paramName": "ID", "values": [tic]}]}})}, headers=UA, timeout=120)
row = r.json()["data"][0]; out["tic_row"] = row; print("TIC", row)
q = f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_rp_mean_mag FROM gaia_dr3.gaia_source WHERE q3c_radial_query(ra, dec, {C['ra']}, {C['dec']}, {180/3600})"
G = None
for i in range(3):
    for url, qq in (("https://gea.esac.esa.int/tap-server/tap/sync", q.replace("gaia_dr3.gaia_source", "gaiadr3.gaia_source").replace(f"q3c_radial_query(ra, dec, {C['ra']}, {C['dec']}, {180/3600})", f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{C['ra']},{C['dec']},{180/3600}))")), ("https://datalab.noirlab.edu/tap/sync", q)):
        try:
            x = requests.post(url, data={"request": "doQuery", "lang": "ADQL", "format": "csv", "query": qq, "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": qq}, headers=UA, timeout=300)
            if x.status_code == 200 and not x.text.lstrip().startswith("<"): G = list(csv.DictReader(io.StringIO(x.text))); out["gaia_source_service"] = url; break
            print(url, x.status_code, x.text[:200])
        except Exception as e: print(url, repr(e)[:150])
    if G is not None: break
    time.sleep(20)
def T_of(g, rp):  # Stassun et al. 2019 TIC: T ~ G - 0.43 for these colours; use RP-based approximation when available
    return (float(rp) - 0.0 + 0.0) if rp not in ("", None) else float(g) - 0.43
d = []; ct, st = np.cos(np.radians(C["dec"])), None
for g in G:
    if not g["phot_g_mean_mag"]: continue
    s = 3600 * np.hypot((float(g["ra"]) - C["ra"]) * ct, float(g["dec"]) - C["dec"]); d.append((s, float(g["phot_g_mean_mag"]), g["phot_rp_mean_mag"], g["source_id"]))
d.sort(); tgt = d[0]; assert tgt[0] < 2, tgt
sig = 0.7 * 21.0
def frac_in(rad, sep):  # fraction of a circular Gaussian centred at distance sep inside a circle of radius rad around origin
    f = lambda rr: rr / sig ** 2 * np.exp(-(rr - sep) ** 2 / (2 * sig ** 2)) * i0e(rr * sep / sig ** 2)
    return quad(f, 0, rad, limit=200)[0]
def flux(g, rp): return 10 ** (-0.4 * (float(rp) if rp else float(g) - 0.45))
out["neighbours_180as"] = [dict(source_id=s_id, sep_arcsec=round(s, 1), G=round(gm, 2), RP=(round(float(rp), 2) if rp else None)) for s, gm, rp, s_id in d[1:]][:40]
out["n_neighbours_180as"] = len(d) - 1
res = {}
for rpx in (0.5, 1.0, 1.5, 2.0, 2.5):
    rad = rpx * 21.0; ft = frac_in(rad, 0.0) * flux(tgt[1], tgt[2]); fc = sum(frac_in(rad, s) * flux(gm, rp) for s, gm, rp, _ in d[1:])
    res[f"r{rpx}px"] = round(fc / ft, 5)
out["contamination_ratio_by_aperture_radius"] = res; print(json.dumps({k: v for k, v in out.items() if k != "neighbours_180as"}, default=str))
json.dump(out, open(f"contam_{tic}.json", "w"), indent=1, default=str)
