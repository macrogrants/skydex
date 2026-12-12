"""Channel A: Gaia DR3 blend indicators for the survivors (independent of WISE and Roman): ipd_frac_multi_peak,
ipd_frac_odd_win, ipd_gof_harmonic_amplitude, phot_bp_rp_excess_factor (corrected C* following Riello et al. 2021 is
not applied; the raw factor is listed with the expectation 1.15-1.35 for single stars of these colours),
astrometric_excess_noise_sig, non_single_star, in_qso_candidates, in_galaxy_candidates. One query to the ESA archive.
Control row: the SDSS QSO next to survivor 1337956808914782848 is not a Gaia source of the list; the control is that
all requested source_ids come back. usage: a23_gaia_blend.py <ids.csv> <out.csv>"""
import sys, io, time, datetime, requests, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA
V = pd.read_csv(sys.argv[1], dtype={"id": str}); q = "SELECT source_id, ipd_frac_multi_peak, ipd_frac_odd_win, ipd_gof_harmonic_amplitude, phot_bp_rp_excess_factor, astrometric_excess_noise, astrometric_excess_noise_sig, ruwe, non_single_star, in_qso_candidates, in_galaxy_candidates, phot_variable_flag, visibility_periods_used FROM gaiadr3.gaia_source WHERE source_id IN (%s)" % ",".join(V.id)
url = "https://gea.esac.esa.int/tap-server/tap/sync"; t0 = time.time(); r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=300)
open(OUT + "/queries_A.log", "a").write("%s | Gaia blend indicators %d ids | POST | %s | %s | %s | %.1f\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), len(V), url, q[:100], r.status_code, time.time() - t0))
if r.status_code != 200: print("not checked: HTTP", r.status_code, r.text[:200]); sys.exit(1)
G = pd.read_csv(io.StringIO(r.text), dtype={"source_id": str}); G.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 250); print("returned %d of %d" % (len(G), len(V))); print(G.round(3).to_string(index=False))
