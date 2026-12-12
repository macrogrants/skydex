"""Gaia archive (ESA TAP) queries for the target itself; each result is saved as CSV. Anonymous, read-only.

  target        the star's full gaia_source row in Gaia DR4
  target_flags  its all_source_flags row (non_single_star flag; whether epoch astrometry is published)
  target_spur   its spurious_signal row (scan-direction signals)
  target_dr3    Gaia DR3 sources within 3 arcsec (the DR3 identifier differs from the DR4 one)
  neighbours    every Gaia DR4 source within 30 arcsec (blend check)

The comparison white dwarfs are NOT selected here: on 2026-12-11 the archive answered 408 (over its 60 s limit) and
503 ("maximum number of synchronous queued jobs (150) reached") to those selections, so they are drawn from the
bulk store with the same cuts by gaia_controls_bulk.py.

Usage: python gaia_tap.py <out_dir> [<query name> ...]
"""
import os, sys, time, urllib.parse, urllib.request

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SID, RA, DEC = 2080412755816404224, 295.60278354015287, 46.33675410964231
COLS = ("source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, "
        "astrometric_excess_noise, astrometric_params, astrometric_n_good_obs_al, astrometric_chi2_al, "
        "astrometric_matched_transits, visibility_periods_used, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, "
        "phot_g_mean_mag, bp_rp, nu_eff_used_in_astrometry, pseudocolour, blended, unreliable_astrometry")
Q = {
    "target": f"SELECT * FROM gaiadr4.gaia_source WHERE source_id = {SID}",
    "target_flags": f"SELECT * FROM gaiadr4.all_source_flags WHERE source_id = {SID}",
    "target_spur": f"SELECT * FROM gaiadr4.spurious_signal WHERE source_id = {SID}",
    "target_dr3": ("SELECT source_id, ra, dec, ref_epoch, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, "
                   "ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, duplicated_source, phot_g_mean_mag, "
                   "non_single_star FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), "
                   f"CIRCLE('ICRS', {RA}, {DEC}, {3 / 3600}))"),
    "neighbours": (f"SELECT {COLS}, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {RA}, {DEC})) * 3600 AS sep_arcsec "
                   "FROM gaiadr4.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), "
                   f"CIRCLE('ICRS', {RA}, {DEC}, {30 / 3600})) ORDER BY sep_arcsec"),
}


def run(name, out_dir, tries=8):
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": Q[name]}).encode()
    req = urllib.request.Request(TAP, data=data, headers={"User-Agent": "python-research-check/1.0"})
    t0 = time.time()
    for k in range(tries):
        try:
            body = urllib.request.urlopen(req, timeout=300).read()
            break
        except Exception as e:  # 408 = over the 60 s limit; 503 = the archive's job queue is full
            print("  retry", k + 1, repr(e)[:80], flush=True)
            time.sleep(20)
    else:
        raise SystemExit(f"{name}: not answered; treat as NOT CHECKED")
    open(os.path.join(out_dir, f"gaia_{name}.csv"), "wb").write(body)
    print(name, body.count(b"\n") - 1, "rows", f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for q in (sys.argv[2:] or list(Q)):
        run(q, sys.argv[1])
