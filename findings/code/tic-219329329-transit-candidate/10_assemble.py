"""Step 10: apply the pixel-level rules to the vetted queue. Writes vetted.csv (one row per vetted star with a verdict) and clean.csv.
Rules (fixed before the vetting output was read, after the search rules):
  V1 no vetting error; the sector-104 signal image exists.
  V2 signal centroid within 7.5 arcsec (0.36 pixel) of the catalogue position (cutout WCS).
  V3 the two half-sector signal centroids agree within 10.5 arcsec (when both halves have events).
  V4 no Gaia DR3 source able to produce the signal (required eclipse depth <= 100%) lies closer to the signal centroid than the target.
  V5 no such source within 10.5 arcsec of the target (it could not be told apart at TESS resolution).
  V6 independent reduction: the 3x3-pixel aperture light curve from the same sector shows the dip at the QLP ephemeris with S/N >= 7 (LS class: same period within 3%, power >= 0.3).
  V7 independent data: a different sector shows the signal near the same period: depth S/N >= 7 and depth within a factor 2.5 of the sector-104 aperture depth
     (LS class: peak within 3% of the period with power >= 0.3).
Usage: 10_assemble.py queue.csv"""
import sys, json, os, pandas as pd, numpy as np
q = pd.read_csv(sys.argv[1]); rows = []
for _, r in q.iterrows():
    fn = "vet/%d.json" % r.tic
    if not os.path.exists(fn): rows.append(dict(tic=r.tic, verdict="not_vetted")); continue
    o = json.load(open(fn)); fail = []
    if [e for e in o["errors"] if not e.startswith("other_sector")] or o.get("signal_minus_wcs_arcsec") is None: fail.append("V1_error")
    else:
        if o["signal_minus_wcs_arcsec"] > 7.5: fail.append("V2_off_target")
        if o.get("signal_half_split_arcsec") is not None and o["signal_half_split_arcsec"] > 10.5: fail.append("V3_halves")
        if o.get("capable_neighbours_closer_to_signal"): fail.append("V4_neighbour_closer")
        if o.get("nearest_capable_sep") is not None and o["nearest_capable_sep"] <= 10.5: fail.append("V5_unresolved_neighbour")
        a = o.get("ap104") or {}
        if r.kind == "ecl":
            if not a or a.get("snr", 0) < 7: fail.append("V6_aperture")
        else:
            if not a or abs(a.get("ls_P", 0) / r.P - 1) > 0.03 or a.get("ls_pow", 0) < 0.3: fail.append("V6_aperture")
        ot = (o.get("other") or [None])[0]
        if ot is None: fail.append("V7_no_other_sector" if not o.get("other_skipped") else "V7_skipped")
        elif r.kind == "ecl":
            if ot["depth_snr"] < 7 or not a or not (1 / 2.5 <= ot["depth"] / max(a.get("depth", 1e-9), 1e-9) <= 2.5): fail.append("V7_other_sector")
        else:
            if ot["ls_pow"] < 0.3: fail.append("V7_other_sector")
    ot = (o.get("other") or [None])[0] or {}
    rows.append(dict(tic=r.tic, verdict="clean" if not fail else "|".join(fail), gaia_source_id=o.get("gaia_source_id"), gaia_rp=o.get("gaia_rp"), gaia_g=o.get("gaia_g"), gaia_plx=o.get("gaia_plx"), gaia_ruwe=o.get("gaia_ruwe"),
                     signal_minus_wcs_arcsec=o.get("signal_minus_wcs_arcsec"), signal_minus_direct_arcsec=o.get("signal_minus_direct_arcsec"), signal_half_split_arcsec=o.get("signal_half_split_arcsec"),
                     n_gaia_42=o.get("n_gaia_42"), n_capable_63=o.get("n_capable"), nearest_capable_sep=o.get("nearest_capable_sep"),
                     min_depth_needed_42=min([n["depth_needed"] for n in o.get("neighbours_capable", []) if n["sep"] <= 42], default=None),
                     ap104_depth=(o.get("ap104") or {}).get("depth"), ap104_snr=(o.get("ap104") or {}).get("snr"), ap104_ls_P=(o.get("ap104") or {}).get("ls_P"), ap104_ls_pow=(o.get("ap104") or {}).get("ls_pow"),
                     other_sector=ot.get("sector"), other_P=ot.get("P"), other_depth=ot.get("depth"), other_depth_snr=ot.get("depth_snr"), other_ls_pow=ot.get("ls_pow"), other_t0=ot.get("t0"),
                     other_sectors_available=" ".join(map(str, o.get("other_sectors_available", [])))))
v = q.merge(pd.DataFrame(rows), on="tic", how="left", suffixes=("", "_vet"))
v.to_csv("vetted.csv", index=False)
c = v[v.verdict == "clean"]; c.to_csv("clean.csv", index=False)
from collections import Counter
cnt = Counter()
for x in v.verdict:
    for y in str(x).split("|"): cnt[y] += 1
json.dump(dict(n_queue=int(len(v)), n_vetted=int((v.verdict != "not_vetted").sum()), n_clean=int(len(c)), fail_reasons=dict(cnt)), open("counts_vet.json", "w"), indent=1)
print(json.dumps(json.load(open("counts_vet.json")), indent=1))
print(c[["tic", "kind", "tmag", "P", "depth", "signal_minus_wcs_arcsec", "nearest_capable_sep", "ap104_depth", "ap104_snr", "other_sector", "other_P", "other_depth", "other_depth_snr"]].round(4).to_string())
