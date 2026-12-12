"""Ranked tables and near-miss lists for Track 2 (blind search) and Track 1 (catalogued systems), per RULES.md section 7.

Inputs : work/trapezium/search_real_K1.parquet, track1_tests.parquet, gaia_all.parquet, audit_summary.json (optional),
         queries/mamajek_EEM_dwarf_table.txt
Outputs: deliverables/track2_ranked.csv/.md, track2_near_misses.csv/.md, track1_ranked.csv/.md, track1_tested_systems.csv/.md,
         work/trapezium/listed_quartets.json (names + source ids of every quartet listed anywhere; drives audit/plates/pixel checks)
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/08_tables.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
import tables

cat = Cat(load_gaia())
pos = {int(s): i for i, s in enumerate(cat.sid)}
wj = json.load(open(os.path.join(DELIV, "roman_release_wcs.json")))
RMSPX = wj["fit"]["rms_radial_px"]
audit = json.load(open(os.path.join(W, "audit_summary.json"))) if os.path.exists(os.path.join(W, "audit_summary.json")) else {}
for _k, _a in audit.items():        # attach Gaia source ids to the per-star SIMBAD summaries (stars are in target order)
    _f = os.path.join(W, "audit_%s.json" % _k)
    if os.path.exists(_f):
        _ids = json.load(open(_f))["source_ids"]
        for _s, _i in zip(_a.get("star_simbad", []), _ids): _s["source_id"] = int(_i)
nirfile = os.path.join(W, "nir_matches.json")
nir = json.load(open(nirfile)) if os.path.exists(nirfile) else {}
tables.setup(cat, audit, nir)
pixsum = pd.read_csv(os.path.join(W, "pixel_checks_summary.csv")) if os.path.exists(os.path.join(W, "pixel_checks_summary.csv")) else None


elb = json.load(open(os.path.join(W, "elbadry_check.json"))) if os.path.exists(os.path.join(W, "elbadry_check.json")) else {}
pixall = pd.read_csv(os.path.join(W, "pixel_checks.csv")) if os.path.exists(os.path.join(W, "pixel_checks.csv")) else None


def extras(key):
    """Novelty-audit and pixel-check one-line summaries for a quartet, if those steps have been run."""
    e = dict(audit_key=key)
    a = audit.get(key)
    eb = elb.get(key)
    if a and eb:      # El-Badry+ 2021 was checked separately on the CfA mirror (20_elbadry_cones.py)
        a = dict(a, ElBadry=("%d pair(s) within 30\", %d containing a member (CfA mirror)" % (eb["pairs_within_30arcsec"], len(eb["pairs_containing_a_member"]))) if eb.get("status") == "checked" else eb.get("status"))
    if a:
        mem = {k: v for k, v in a.get("membership_star", {}).items() if v not in (0, "0")}
        par = sorted({"%s [%s]" % (p[0], p[1]) for s_ in a.get("star_simbad", []) for p in s_.get("parents", [])})
        e["novelty"] = ("WDS rows within 30\" of the centroid: %s, within 3\" of a member: %s; MSC: %s; Abt & Corbally 2000: %s; Salukvadze (within 3'): %s; El-Badry+ 2021: %s; "
                        "SIMBAD objects within 30\": %s (types %s); SIMBAD parents of the members: %s; membership/YSO catalogue rows within 3\" of a member: %s"
                        % (a.get("WDS_30"), a.get("WDS_3"), a.get("MSC"), a.get("AbtCorbally"), a.get("Salukvadze"), a.get("ElBadry"), a.get("simbad_in_30"),
                           ", ".join(a.get("simbad_otypes_30", [])), "; ".join(par) or "none", ", ".join("%s %s" % kv for kv in mem.items()) or "none"))
    if pixsum is not None and (pixsum.name == key).any():
        ps = pixsum[pixsum.name == key]; parts = []
        for st_, g in ps.groupby("star"):
            parts.append("%s: core flagged SATURATED in %d of %d filters (L2), median centroid offset %.2f px" % (st_, int((g.frac_core_saturated > 0).sum()), len(g), g.offset_med_px.median()))
        rr = pixall[(pixall.name == key) & pixall["product"].str.startswith("release")] if pixall is not None else []
        if len(rr): parts.append("release raster: display-clipped cores for %s" % (",".join(rr[rr.core_saturated].star.tolist()) or "none"))
        e["pixels"] = "; ".join(parts)
    return e


quartet_record = tables.quartet_record; md_quartet = tables.md_quartet; flat = tables.flat

HEAD = ("Coordinates are Gaia DR3 ICRS at epoch 2016.0. Pixel coordinates are 0-based (x = column, y = row from the top) in the 45680 x 28406 release image, "
        "for positions propagated to 2026.81, through the refined WCS (rms %.2f px = %.0f mas per star). Masses are approximate main-sequence values "
        "(method in code/trapezium/photom.py; pre-main-sequence stars are over-estimated). RUWE >= 1.4 is marked (!). "
        "Nothing here shows a system is bound: passing means consistent with common distance and motion within the stated errors.\n" % (RMSPX, RMSPX * 110))

# ------------------------------------------------------------------ Track 2
T = pd.read_parquet(os.path.join(W, "search_real_K1.parquet"))
listed = []
fin = T[T.pass_F1].copy()
def rank_sort(d):
    d = d.copy()
    d["cls"] = d.tier.map({"P": 0, "S": 2}) + (d.nrelaxed > 0).astype(int)
    d["lp"] = np.floor(np.log10(d.P3.clip(lower=1e-300)))
    return d.sort_values(["cls", "lp", "hull_triangle", "procrustes"], ascending=[True, True, False, True])
fin = rank_sort(fin)
# groups sharing stars: keep the best ranked
used = set(); keep = []; also = {}
for r in fin.itertuples():
    s = {r.sid0, r.sid1, r.sid2, r.sid3}
    hit = [k for k in keep if s & k[1]]
    if hit: also.setdefault(hit[0][0], []).append(r.Index)
    else: keep.append((r.Index, s))
t2 = []
for n, (ix, s) in enumerate(keep[:5], 1):
    r = fin.loc[ix]
    q = quartet_record([int(r.i0), int(r.i1), int(r.i2), int(r.i3)], "T2-%d" % n, dict(status="passes every Track 2 criterion (strict isolation)", overlapping_survivors=len(also.get(ix, [])), **extras("T2-%d" % n)))
    t2.append(q)
# near misses: K1-pass quartets, ordered by how little they fail
nm = T[~T.pass_F1].copy()
nm["fail_I1"] = ~nm.pass_I1
nm["score"] = nm.N_iso + np.clip(np.log10(nm.P3 / 1e-3), 0, None)
nm = nm.sort_values(["score", "P3"])
near = []; seen = []
for r in nm.itertuples():
    s = {r.sid0, r.sid1, r.sid2, r.sid3}
    if any(len(s & o) >= 2 for o in seen): continue
    seen.append(s)
    f = []
    if r.N_iso > 0: f.append("I1 (strict isolation): %d co-moving neighbour(s) within 2.5 R4" % r.N_iso)
    if not (r.P3 < 1e-3): f.append("F1: P_false = %.2g >= 1e-3 (annulus count %d)" % (r.P3, r.N_ann))
    vb = "passes variant B (quality-matched neighbours)" if r.pass_F1b else "also fails variant B"
    q = quartet_record([int(r.i0), int(r.i1), int(r.i2), int(r.i3)], "NM-%d" % (len(near) + 1),
                       dict(status="NEAR MISS - not a candidate under the pre-registered rules; " + vb, fails="; ".join(f), **extras("NM-%d" % (len(near) + 1))))
    near.append(q)
    if len(near) >= 8: break
# ------------------------------------------------------------------ Track 1
t1 = []; t1all = []
p1 = os.path.join(W, "track1_tests.parquet")
if os.path.exists(p1):
    T1 = pd.read_parquet(p1)
    for r in T1.itertuples():
        if not r.testable: continue
        ids = [int(s) for s in r.gaia_source_ids.split(",")]
        q = quartet_record([pos[s] for s in ids], "WDS %s (%s)" % (r.system, ",".join(sorted(r.components.split(",")))),
                           dict(status="%s: %s" % (r.kind, r.verdict), fails=r.failed_criteria, catalogue_kind=r.kind, verdict=r.verdict, **extras("T1-WDS" + r.system)))
        t1all.append(q)
        if r.kind == "catalogued quadruple" and r.verdict == "CONFIRMED": t1.append(q)

for qs, stem, title, intro in [
        (t2, "track2_ranked", "Track 2: uncatalogued Trapezium candidates from the blind Gaia DR3 search (ranked)", "%d quartet(s) pass every criterion of RULES.md with strict isolation; at most five are listed." % len(keep)),
        (near, "track2_near_misses", "Track 2: nearest misses (NOT candidates)", "Quartets that pass the geometric and kinematic cuts but fail isolation and/or the Poisson test, ordered by how little they fail. They are listed to show what the search rejects, not as candidates."),
        (t1, "track1_ranked", "Track 1: catalogued Trapezium quadruples confirmed by Gaia DR3 (ranked)", "%d catalogued quadruple(s) inside the Roman release image pass every criterion." % len(t1)),
        (t1all, "track1_tested_systems", "Track 1: catalogued systems inside the Roman release image tested with Gaia DR3", "Every 4-component set that could be matched to four distinct Gaia DR3 sources, with the outcome of each test.")]:
    df = flat(qs)
    df.to_csv(os.path.join(DELIV, stem + ".csv"), index=False)
    md = ["# " + title, "", intro, "", HEAD]
    if not qs: md.append("**None.**\n")
    for n, q in enumerate(qs, 1):
        md.append(md_quartet(q, n))
    open(os.path.join(DELIV, stem + ".md"), "w").write("\n".join(md))
    print(stem, len(qs))
json.dump(dict(track2=t2, near=near, track1=t1, track1_all=t1all), open(os.path.join(W, "listed_quartets.json"), "w"), indent=1, default=float)
