"""Write external_results.json: the numbers this finding quotes from the separate ESO/EFOSC2 spectrum reduction, which
reproduce_j210514_072018.py does not re-run. Every value is read here from the shipped copies in cited/ (scrubbed as
listed in cited/SCRUBS.json; no values changed). No typed numbers. The code of that reduction is not public.
Usage (from this folder): python -I make_external_results.py"""
import hashlib
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
CITED = HERE / "cited"
OUT = HERE / "external_results.json"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


src = {"efosc": CITED / "efosc_results.json", "efosc_prereg": CITED / "efosc_PREREG.md", "scrubs": CITED / "SCRUBS.json"}
E = json.loads(src["efosc"].read_text())
v = E["verdict"]
efosc = {"programme": E["target"]["programme"], "eso_file": E["target"]["eso_file"], "exptime_s": E["target"]["exptime_s"],
         "airmass": E["target"]["airmass"], "slit_pa_deg": E["geometry"]["acq_astrometry"]["PA_plus_x"],
         "verdict": v["prereg"], "validation_flags": v["validation_flags"], "max_tonry_davis_r": v["max_TD_r"],
         "any_clean_feature_ge3sigma": v["any_clean_feature_ge3sigma"], "host_median_snr_per_px": E["host"]["median_snr_per_px"],
         "knot_median_snr_per_px": E["knot"]["median_snr_per_px"]}
out = {"note": "values read by make_external_results.py from the shipped copies in cited/ of a separate analysis; not re-run by reproduce_j210514_072018.py",
       "sources": {k: {"file": f"cited/{p.name}", "sha256": sha(p)} for k, p in src.items()},
       "not_public": "the code of the EFOSC2 reduction is not public",
       "efosc_spectrum": efosc}
OUT.write_text(json.dumps(out, indent=1) + "\n")
