"""Pick the comparison stars for the Gaia epoch test from ESA's Gaia DR4 bulk store (VOParquet gaia_source files).

Two lists, both fixed before any comparison star's epoch data were fitted:
  controls   comparison white dwarfs like the target: 19.4 < G < 20.2, parallax/error > 8,
             absolute G > 10 + 2.6 (BP-RP) (the white-dwarf region of the colour-magnitude diagram),
             RUWE < 1.25, at most 2% multi-peak transits, 0.6-1.6 times the target's 684 good along-scan
             observations. Sorted by distance from the target; nearby stars share its scan pattern.
  positives  stars in the same files with a published Gaia DR4 acceleration solution (nss_acceleration_astro),
             G > 17.5: stars on which the fit must find the published acceleration.

The bulk files are found by HEALPix region name and checked against the store's MD5 list before use.
(The archive's query service was tried first on 2026-12-11; it answered 408 and 503 "queue full" for these
selections, so the bulk files are used instead. The cuts are the same.)

Usage: python gaia_controls_bulk.py <download dir> <out dir> <region> [<region> ...]     e.g. ... 32123 32122 32132
"""
import csv, hashlib, math, os, sys, urllib.request
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

B = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
UA = {"User-Agent": "skydex-entry-check/1.0"}
SID, RA, DEC, N_GOOD = 2080412755816404224, 295.60278354015287, 46.33675410964231, 684
COLS = ["source_id", "ra", "dec", "parallax", "parallax_error", "parallax_over_error", "pmra", "pmra_error", "pmdec",
        "pmdec_error", "ruwe", "astrometric_excess_noise", "astrometric_params", "astrometric_n_good_obs_al",
        "astrometric_chi2_al", "astrometric_matched_transits", "visibility_periods_used", "ipd_frac_multi_peak",
        "phot_g_mean_mag", "bp_rp", "nu_eff_used_in_astrometry", "pseudocolour"]


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=1800).read()


def fetch(product, regions, ddir):
    sizes = [ln.rsplit(None, 1) for ln in get(B + product + "/_data_file_sizes.txt").decode().splitlines() if ln.strip()]
    md5 = {p.strip().lstrip("./"): h for h, p in (ln.split(None, 1) for ln in get(B + product + "/_MD5SUM.txt").decode().splitlines() if ln.strip())}
    out = []
    for p, n in sizes:
        rel = p.strip().lstrip("./")
        if rel.split("/")[1].split("=")[1] not in regions:
            continue
        dst = os.path.join(ddir, os.path.basename(rel))
        if not (os.path.exists(dst) and os.path.getsize(dst) == int(n)):
            data = get(B + product + "/" + rel)
            assert hashlib.md5(data).hexdigest() == md5[rel], rel
            open(dst, "wb").write(data)
        else:
            assert hashlib.md5(open(dst, "rb").read()).hexdigest() == md5[rel], rel
        out.append(dst)
        print("have", rel, n, flush=True)
    return out


def sep_deg(ra, dec):
    a1, d1, a2, d2 = map(np.radians, (ra, dec, RA, DEC))
    return np.degrees(2 * np.arcsin(np.sqrt(np.sin((d1 - d2) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a1 - a2) / 2) ** 2)))


def write(path, t, extra=()):
    names = list(t.keys())
    with open(path, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(names)
        for i in np.argsort(t["sep_deg"]):
            wr.writerow([t[k][i] for k in names])


def main():
    ddir, odir, regions = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(ddir, exist_ok=True); os.makedirs(odir, exist_ok=True)
    gs = pa.concat_tables([pq.read_table(p, columns=COLS) for p in fetch("GaiaSource", regions, ddir)])
    g = {c: gs[c].to_numpy(zero_copy_only=False) for c in COLS}
    absg = g["phot_g_mean_mag"] + 5 * np.log10(np.clip(g["parallax"], 1e-9, None) / 100.0)
    keep = (g["phot_g_mean_mag"] > 19.4) & (g["phot_g_mean_mag"] < 20.2) & (g["parallax_over_error"] > 8) & \
           (absg > 10 + 2.6 * g["bp_rp"]) & (g["ruwe"] < 1.25) & (g["ipd_frac_multi_peak"] <= 2) & \
           (g["astrometric_n_good_obs_al"] >= int(0.6 * N_GOOD)) & (g["astrometric_n_good_obs_al"] <= int(1.6 * N_GOOD)) & \
           (g["source_id"] != SID)
    keep &= np.isfinite(g["bp_rp"])
    c = {k: v[keep] for k, v in g.items()}
    c["sep_deg"] = sep_deg(c["ra"], c["dec"])
    write(os.path.join(odir, "gaia_controls.csv"), c)
    print("controls:", int(keep.sum()), "of", len(keep), "sources in regions", regions)
    nss = pa.concat_tables([pq.read_table(p) for p in fetch("Non-single_stars/NssAccelerationAstro", regions, ddir)])
    n = {k: nss[k].to_numpy(zero_copy_only=False) for k in nss.column_names}
    idx = {int(s): i for i, s in enumerate(g["source_id"])}
    rows = [i for i, s in enumerate(n["source_id"]) if int(s) in idx and g["phot_g_mean_mag"][idx[int(s)]] > 17.5]
    p = {k: v[rows] for k, v in n.items() if v.dtype.kind in "iufb" or k == "nss_solution_type"}
    gi = np.array([idx[int(s)] for s in p["source_id"]], dtype=int)
    for k in ("phot_g_mean_mag", "bp_rp", "ruwe", "astrometric_params", "astrometric_n_good_obs_al"):
        p["gs_" + k] = g[k][gi]
    p["sep_deg"] = sep_deg(g["ra"][gi], g["dec"][gi])
    write(os.path.join(odir, "gaia_positives.csv"), p)
    print("positives (published acceleration, G > 17.5):", len(rows), "of", len(n["source_id"]), "acceleration solutions in the regions")


if __name__ == "__main__":
    main()
