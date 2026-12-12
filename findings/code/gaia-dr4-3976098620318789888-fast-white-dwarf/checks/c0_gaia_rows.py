"""Catalogue rows for the five targets, read from the ESA Gaia archive.

Writes one JSON with, per target:
  - the full Gaia DR4 gaia_source row (nothing is typed in by hand downstream);
  - every Gaia DR4 all_source_astrometry row within 15 arcsec (a fast-moving
    faint star can be split into two entries; this would show it);
  - the DR4 all_source_flags row;
  - every Gaia DR3 gaia_source row within 20 arcsec (was a parallax or proper
    motion already published in DR3?).

Usage: python c0_gaia_rows.py <cache_dir> <out.json>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import GAIA_TAP, TARGETS, csv_rows, fnum, gaia_tap, propagate, sep_arcsec, write_json

ALLSRC = ("source_id,ra,dec,parallax,parallax_error,pmra,pmdec,astrometric_params,astrometric_matched_transits,"
          "matched_transits,verified_transits,matched_semesters,which_matched_semesters,visibility_periods_used,"
          "in_gaia_source,quality_flag,ruwe,unreliable_astrometry,spurious_class,duplicated_source,"
          "astrometric_duplicate_source_id,source_ids_sharing_transits,num_components,astro_pipeline,"
          "raw_g_mean_mag,astrometric_sigma5d_max,blended_transits,matched_multi_peak_transits")
DR3 = ("source_id,ra,dec,ref_epoch,parallax,parallax_error,pmra,pmdec,astrometric_params_solved,"
       "astrometric_matched_transits,visibility_periods_used,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,"
       "phot_bp_mean_flux_over_error,phot_rp_mean_flux_over_error,ruwe,duplicated_source")


def clean(row):
    return {k: (fnum(v) if fnum(v) is not None and k not in ("source_id", "astrometric_duplicate_source_id",
                                                              "source_ids_sharing_transits", "designation",
                                                              "solution_id", "healpix_id", "healpix29")
                else (v if v != "" else None)) for k, v in row.items()}


def attempt(fn):
    try:
        return {"status": "ok", "rows": fn()}
    except Exception as e:
        return {"status": "not checked", "error": str(e)}


def main():
    cache_dir, out_path = sys.argv[1], sys.argv[2]
    ids = ",".join(str(i) for _, i in TARGETS)
    main_rows = {r["source_id"]: clean(r) for r in csv_rows(
        gaia_tap(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", cache_dir))}
    out = {"service": GAIA_TAP, "targets": {}}
    for name, sid in TARGETS:
        g = main_rows[str(sid)]
        ra, dec = g["ra"], g["dec"]

        def cone(table, cols, r_as, ra=ra, dec=dec):
            adql = (f"SELECT {cols} FROM {table} WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
                    f"CIRCLE('ICRS',{ra},{dec},{r_as / 3600.0}))")
            return [clean(r) for r in csv_rows(gaia_tap(adql, cache_dir))]

        rec = {"name": name, "gaia_dr4": g}
        rec["dr4_all_source_astrometry_15as"] = attempt(lambda: cone("gaiadr4.all_source_astrometry", ALLSRC, 15))
        rec["dr4_gaia_source_15as"] = attempt(lambda: cone(
            "gaiadr4.gaia_source", "source_id,ra,dec,parallax,pmra,pmdec,phot_g_mean_mag,bp_rp", 15))
        rec["dr4_all_source_flags"] = attempt(lambda: [clean(r) for r in csv_rows(gaia_tap(
            f"SELECT * FROM gaiadr4.all_source_flags WHERE source_id = {sid}", cache_dir))])
        # DR3 positions are at epoch 2016.0: search around where the star was then.
        ra16, dec16 = propagate(ra, dec, g["pmra"], g["pmdec"], 2017.5, 2016.0)
        dr3 = attempt(lambda: cone("gaiadr3.gaia_source", DR3, 20, ra16, dec16))
        if dr3["status"] == "ok":
            for r in dr3["rows"]:
                r["sep_from_predicted_2016_arcsec"] = round(sep_arcsec(ra16, dec16, r["ra"], r["dec"]), 3)
        rec["gaia_dr3_20as"] = dr3
        out["targets"][str(sid)] = rec
        print(name, sid, "all_source:", len(rec["dr4_all_source_astrometry_15as"].get("rows", [])),
              "dr3:", [(r["source_id"], r["sep_from_predicted_2016_arcsec"], r["parallax"])
                       for r in dr3.get("rows", [])], dr3.get("error", ""))
        write_json(out_path, out)


if __name__ == "__main__":
    main()
