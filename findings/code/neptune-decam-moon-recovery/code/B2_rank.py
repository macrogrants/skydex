"""Rank the archival sequences from B1_inventory.py by the depth a shift-and-stack at the planet's rate would reach.
Sequence = exposures of one planet, one night (caldat or UT date), one filter, pointings within 0.3 deg.
Depth model (point source, 5 sigma, AB): m_stack = m5(filter, 90 s) + 1.25 log10(total exposure / 90 s) - 0.2 (masking, trailing, seeing spread),
with m5(90 s) for DECam: u 22.5, g 23.6, r 23.3, i 22.8, z 22.1, Y 20.7, VR 23.5; for CFHT MegaPrime the same values + 0.1 (gri and wide filters).
The model reproduces the published depth of the DECam DEEP long stares (about 100 x 120 s in VR: model 26.0, published 50% depth 26.1-26.2).
Published limits used for 'reach' (see B0_literature.txt): Jupiter 24.0 (complete to about 2 km), Saturn 26.3, Uranus 26.5, Neptune 27.0.
-> work/satellite/B2_sequences.csv, B2_rank.txt"""
import numpy as np, pandas as pd
W = "work/satellite"; LIM = {"Jupiter": 24.0, "Saturn": 26.3, "Uranus": 26.5, "Neptune": 27.0}; M5 = {"u": 22.5, "g": 23.6, "r": 23.3, "i": 22.8, "z": 22.1, "Y": 20.7, "VR": 23.5}
out = open(W + "/B2_rank.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
def cluster(g, tol=0.3):
    cid = -np.ones(len(g), int); cen = []
    for i, (a, d) in enumerate(zip(g.ra.values, g.dec.values)):
        for k, (ca, cd) in enumerate(cen):
            if np.hypot((a - ca) * np.cos(np.radians(d)), d - cd) < tol: cid[i] = k; break
        else: cen.append((a, d)); cid[i] = len(cen) - 1
    return cid
def seqs(d, inst, fov_r, dm0=0.0):
    rows = []
    for (pl, night, f), g in d.groupby(["planet", "night", "f"]):
        g = g.sort_values("mjd").copy(); g["cid"] = cluster(g)
        for c, s in g.groupby("cid"):
            if f not in M5: continue
            tot = s.exptime.sum(); m = M5[f] + dm0 + 1.25 * np.log10(max(tot, 1) / 90.0) - 0.2
            rows.append(dict(planet=pl, inst=inst, night=night, filt=f, n=len(s), exptime_med=s.exptime.median(), total_s=tot, span_h=(s.mjd.max() - s.mjd.min()) * 24, ra=s.ra.median(), dec=s.dec.median(), sep_deg=s.sep_deg.median(), sep_hill=s.sep_hill.median(),
                             inner_edge_hill=max((s.sep_deg.median() - fov_r) / s.hill_deg.median(), 0), hill_deg=s.hill_deg.median(), proposal=";".join(sorted(set(str(x) for x in s.proposal)))[:60], release=str(s.release.max())[:10], depth_model=m, reach=m - LIM[pl]))
    return pd.DataFrame(rows)
S = []
try:
    d = pd.read_csv(W + "/B1_decam_exposures.csv").drop_duplicates(["planet", "dateobs_min"]); d["f"] = d.ifilter.fillna("").str.split().str[0]; d["night"] = d.caldat.astype(str).str[:10]; d = d.rename(columns={"ra_center": "ra", "dec_center": "dec", "exposure": "exptime", "release_date": "release"})
    say("DECam instcal exposures within 0.7 Hill radii + 1.1 deg of a planet: %d (%s)" % (len(d), d.groupby("planet").size().to_dict())); S.append(seqs(d, "DECam", 1.1))
except FileNotFoundError: say("no DECam table")
try:
    c = pd.read_csv(W + "/B1_cadc_planes.csv"); say("CADC planes: %d; by collection/instrument:" % len(c)); say(c.groupby(["planet", "collection", "instrument_name"]).size().to_string())
    m = c[(c.collection == "CFHT") & c.instrument_name.fillna("").str.startswith("MegaPrime") & (c.calibrationLevel >= 1)].drop_duplicates(["observationID"]).copy()
    m["f"] = m.energy_bandpassName.fillna("").str.extract(r"^([ugrizw])", expand=False).replace({"w": "VR"}); m["night"] = pd.to_datetime((m.mjd - 0.4) * 86400e9 + pd.Timestamp("1858-11-17").value).dt.strftime("%Y-%m-%d")
    m = m.rename(columns={"time_exposure": "exptime", "proposal_id": "proposal", "dataRelease": "release"}); S.append(seqs(m, "CFHT MegaPrime", 0.55, 0.1))
except FileNotFoundError: say("no CADC table")
S = pd.concat(S); today = "2026-12-11"; S["public"] = S.release <= today; S = S.sort_values("reach", ascending=False); S.to_csv(W + "/B2_sequences.csv", index=False)
pd.set_option("display.width", 250); cols = ["planet", "inst", "night", "filt", "n", "exptime_med", "span_h", "sep_hill", "inner_edge_hill", "depth_model", "reach", "proposal", "public"]
for pl in LIM:
    g = S[(S.planet == pl) & (S.n >= 5) & (S.span_h >= 0.5) & (S.inner_edge_hill < 0.7)]
    say("\n=== %s: %d sequences with >= 5 exposures over >= 0.5 h whose field reaches inside 0.7 Hill radii; published limit %.1f; %d reach fainter than it by the depth model (%d public)" % (pl, len(g), LIM[pl], (g.reach > 0).sum(), ((g.reach > 0) & g.public).sum()))
    say(g[cols].head(15).round(2).to_string(index=False))
