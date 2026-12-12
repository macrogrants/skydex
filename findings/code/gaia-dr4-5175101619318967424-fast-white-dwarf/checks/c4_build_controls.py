"""C4: choose the control stars by fixed rules, before any control is analysed.

Positives the checks must flag: the 15 faintest white dwarfs of Kilic et al.
2019 (MNRAS 482, 965), who selected halo white dwarfs by tangential velocity
above 200 km/s in Gaia DR2. Faintest first, because our targets are faint.

Negatives the checks must not flag: 15 ordinary disc white dwarfs from the
Gentile Fusillo et al. 2021 Gaia EDR3 catalogue that look like our targets in
every way except speed: probability of being a white dwarf >= 0.9, G >= 20.3,
parallax >= 8 mas known to better than 12.5 %, proper motion >= 150 mas/yr,
|b| > 15 deg, and a DR3 tangential velocity below 120 km/s. They are taken in
the order of their Gaia ID read backwards, which is as good as random and can
be repeated.

Each control is then located in Gaia DR4 by position and proper motion.

Usage: python c4_build_controls.py <cache_dir> <out controls.json>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import K, csv_rows, fnum, gaia_tap, propagate, sep_arcsec, vizier_tsv, write_json  # noqa: E402

N_EACH = 15


def dr4_match(ra, dec, pmra, pmdec, epoch, cache_dir):
    r, d = propagate(ra, dec, pmra, pmdec, epoch, 2017.5)
    rows = csv_rows(gaia_tap(
        "SELECT source_id, ra, dec, pmra, pmdec, parallax, parallax_error, phot_g_mean_mag FROM gaiadr4.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r},{d},{2.0 / 3600.0}))", cache_dir))
    best = None
    for x in rows:
        if fnum(x["pmra"]) is None:
            continue
        dpm = ((fnum(x["pmra"]) - pmra) ** 2 + (fnum(x["pmdec"]) - pmdec) ** 2) ** 0.5
        s = sep_arcsec(r, d, fnum(x["ra"]), fnum(x["dec"]))
        if dpm < 25 and (best is None or s < best[0]):
            best = (s, x)
    return best


def main():
    cache_dir, out_path = sys.argv[1], sys.argv[2]
    controls, notes = [], {}

    _, tabs = vizier_tsv({"-source": "J/MNRAS/482/965/table1", "-out.max": "1000",
                          "-out": "GaiaDR2,Name,SpType,RA_ICRS,DE_ICRS,plx,Rplx,pmRA,pmDE,Gmag,BPmag,RPmag"}, cache_dir)
    halo = [r for t in tabs for r in t["rows"] if fnum(r.get("Gmag")) is not None]
    notes["kilic2019_rows"] = len(halo)
    halo.sort(key=lambda r: -fnum(r["Gmag"]))
    for r in halo[:N_EACH]:
        plx, pm = fnum(r["plx"]), (fnum(r["pmRA"]) ** 2 + fnum(r["pmDE"]) ** 2) ** 0.5
        controls.append({"name": "Kilic19 " + r["Name"], "role": "halo_positive", "catalogue_epoch": 2015.5,
                         "lit": {"gaia_dr2": r["GaiaDR2"], "sptype": r["SpType"], "plx_dr2": plx,
                                 "plx_snr_dr2": fnum(r["Rplx"]), "pmra": fnum(r["pmRA"]), "pmdec": fnum(r["pmDE"]),
                                 "G": fnum(r["Gmag"]), "vtan_dr2_kms": round(K * pm / plx, 1)},
                         "_pos": (fnum(r["RA_ICRS"]), fnum(r["DE_ICRS"]))})

    _, tabs = vizier_tsv({"-source": "J/MNRAS/508/3877/maincat", "Gmag": ">20.3", "Plx": ">8", "Pwd": ">0.9",
                          "-out.max": "5000",
                          "-out": "WDJname,GaiaEDR3,RA_ICRS,DE_ICRS,Plx,e_Plx,pmRA,pmDE,PM,Gmag,Pwd,GLAT"}, cache_dir)
    disc = []
    for t in tabs:
        for r in t["rows"]:
            plx, e, pm, b = fnum(r["Plx"]), fnum(r["e_Plx"]), fnum(r["PM"]), fnum(r["GLAT"])
            if None in (plx, e, pm, b):
                continue
            if pm >= 150 and plx / e >= 8 and abs(b) > 15 and K * pm / plx < 120:
                disc.append(r)
    notes["gf21_rows_passing_rule"] = len(disc)
    disc.sort(key=lambda r: r["GaiaEDR3"][::-1])
    for r in disc[:N_EACH]:
        plx, pm = fnum(r["Plx"]), fnum(r["PM"])
        controls.append({"name": "GF21 " + r["WDJname"], "role": "disc_negative", "catalogue_epoch": 2016.0,
                         "lit": {"gaia_dr3": r["GaiaEDR3"], "plx_dr3": plx, "plx_err_dr3": fnum(r["e_Plx"]),
                                 "pmra": fnum(r["pmRA"]), "pmdec": fnum(r["pmDE"]), "G": fnum(r["Gmag"]),
                                 "Pwd": fnum(r["Pwd"]), "vtan_dr3_kms": round(K * pm / plx, 1)},
                         "_pos": (fnum(r["RA_ICRS"]), fnum(r["DE_ICRS"]))})

    out = []
    for c in controls:
        ra, dec = c.pop("_pos")
        try:
            m = dr4_match(ra, dec, c["lit"]["pmra"], c["lit"]["pmdec"], c["catalogue_epoch"], cache_dir)
        except Exception as e:
            c["status"] = f"not checked: {e}"
            out.append(c)
            continue
        if m is None:
            c["status"] = "no Gaia DR4 source with matching position and proper motion"
        else:
            c["source_id"] = m[1]["source_id"]
            c["dr4_match_sep_arcsec"] = round(m[0], 3)
            c["status"] = "ok"
        out.append(c)
        print(c["role"], c["name"], c.get("source_id"), c["status"], c["lit"].get("G"),
              c["lit"].get("vtan_dr2_kms", c["lit"].get("vtan_dr3_kms")))
    write_json(out_path, {"rules": __doc__.split("Usage")[0].strip(), "notes": notes,
                          "controls": [c for c in out if c.get("source_id")],
                          "not_matched": [c for c in out if not c.get("source_id")]})


if __name__ == "__main__":
    main()
