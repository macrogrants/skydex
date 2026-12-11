# Gaia DR3 + DR4 astrometry of the primary and of anything within R arcsec of the candidate's co-moving-track
# position at the Gaia epochs, via the ESA Gaia archive TAP (sync, csv).
# usage: gaia_vet.py <prim_ra> <prim_dec> <prim_pmra> <prim_pmdec> <cand_ra> <cand_dec> <cand_epoch_yr> [R=4]
# (primary position at 2016.0 from Gaia DR3; motions in mas/yr)
import sys, io, csv, math, requests
U = "https://gea.esac.esa.int/tap-server/tap/sync"; H = {"User-Agent": "python-astro-client"}
def q(adql):
    r = requests.post(U, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), headers=H, timeout=180)
    if r.status_code != 200: return "ERROR %s %s" % (r.status_code, r.text[:300])
    return list(csv.DictReader(io.StringIO(r.text)))
pra, pde, pmra, pmdec, ra, dec, ep = map(float, sys.argv[1:8]); R = float(sys.argv[8]) if len(sys.argv) > 8 else 4.0
C = "source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,phot_g_mean_mag,bp_rp,ruwe,astrometric_params_solved,non_single_star"
def at(ra0, de0, dt): return ra0 + pmra * 1e-3 * dt / 3600 / math.cos(math.radians(de0)), de0 + pmdec * 1e-3 * dt / 3600
def show(rows):
    if isinstance(rows, str): print("   ", rows); return
    for r in rows: print("   ", {k: (v[:10] if k not in ("source_id",) else v) for k, v in r.items()})
for tab, epg in (("gaiadr3.gaia_source", 2016.0), ("gaiadr4.gaia_source", 2017.5)):
    cols = C if "dr3" in tab else C.replace("astrometric_params_solved,non_single_star", "astrometric_params,unreliable_astrometry,blended,ipd_frac_multi_peak")
    for lab, (a, d), rad in (("primary", at(pra, pde, epg - 2016.0), 2.0), ("candidate", at(ra, dec, epg - ep), R)):
        rows = q(f"SELECT {cols}, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{a},{d}))*3600 AS d FROM {tab} WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a},{d},{rad/3600})) ORDER BY d")
        print("==", tab, lab, "predicted", round(a, 7), round(d, 7)); show(rows)
