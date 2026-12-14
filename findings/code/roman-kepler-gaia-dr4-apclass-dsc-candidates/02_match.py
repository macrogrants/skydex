import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# DSC tiers per unique matched Gaia id, PM gates, shifted controls, planted
# test. Frozen RULES.md 2026-12-14T14:39Z. Real match reused read-only from
# muse_kepgaia4new/match_1087.parquet (disclosed); tiers computed here from
# own by-id fetch (01_tap.py). Empty NOT CHECKED path if 01 failed canaries.
import sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
from common import ROOT, WORK, RAW, stamp, sep_as

lines = []
def log(m):
    lines.append(str(m)); print(m, flush=True)

log(f"02_match {stamp()} UTC")
try:
    A = pd.read_csv(os.path.join(ROOT, "work/muse_linesynth/joint_catalog.csv")); a1 = A.set_index("cid")
    sp = float(sep_as(float(a1.loc["pfac_004661", "ra"]), float(a1.loc["pfac_004661", "dec"]),
                      float(a1.loc["pfac_001139", "ra"]), float(a1.loc["pfac_001139", "dec"])))
    log(f"unit sanity known pair sep={sp:.1f} arcsec (expect ~788)")
except Exception as e:
    log(f"unit sanity NOT CHECKED {e!r}")

COLS = ["source_id", "ra", "dec", "roman_rid", "gaia_sep", "mag_f146", "nn_arcsec", "stratum",
        "n_det", "n_dates", "sharp_med", "best_exp", "best_det", "best_x", "best_y",
        "phot_g_mean_mag", "bp_rp", "pmra", "pmdec", "pmra_error", "pmdec_error",
        "parallax", "parallax_error", "ruwe", "ps", "pg", "pq", "ap_label", "tier",
        "dq_probQ", "dq_probG", "DQ90", "DQ50", "gal_probG", "gal_probQ", "GAL90", "GAL50",
        "redshift_qsoc", "redshift_qsoc_prob", "D_ZERO", "pm_tier", "FG", "ASTRO_BAD",
        "matched_le03", "headline_gate", "failing_gates", "tier_prob"]

def empty_out(note):
    E = pd.DataFrame(columns=COLS)
    E.to_csv(os.path.join(WORK, "master.csv"), index=False)
    pd.DataFrame(columns=COLS).to_csv(os.path.join(WORK, "headline_pool_pre.csv"), index=False)
    json.dump(dict(not_checked=note, stamp=stamp()),
              open(os.path.join(WORK, "match_summary.json"), "w"), indent=1)
    open(os.path.join(WORK, "02_match.log"), "w").write("\n".join(lines) + "\n")
    print("DONE02_NOT_CHECKED")

if os.path.exists(os.path.join(WORK, "NOT_CHECKED.txt")):
    log("NOT_CHECKED path (01 canary fail): no tier counts exist")
    empty_out(open(os.path.join(WORK, "NOT_CHECKED.txt")).read().strip())
    sys.exit(0)

M = pd.read_parquet(os.path.join(ROOT, "work/muse_kepgaia4new/match_1087.parquet"))
sub = M[(M.dr4_d_prop < 1.0) & (M.dr4_matched1.fillna(False))].copy()
sub["source_id"] = sub["dr4_id"].astype("int64").astype(str)
sub = sub.sort_values("dr4_d_prop").drop_duplicates("source_id")
log(f"unique matched Gaia ids (nearest Roman row each) n={len(sub)}")

def load_byid(name):
    p = os.path.join(RAW, name)
    if not os.path.exists(p):
        log(f"{name} MISSING -> tier NOT CHECKED for this table"); return None
    d = pd.read_csv(p, dtype={"source_id": str})
    d.columns = [c.lower() for c in d.columns]
    return d

ap = load_byid("apclass_byid.csv"); qs = load_byid("qso_byid.csv"); gal = load_byid("gal_byid.csv")
log(f"ap rows={0 if ap is None else len(ap)} qso rows={0 if qs is None else len(qs)} gal rows={0 if gal is None else len(gal)}")
if ap is None:
    empty_out("ap_class by-id fetch missing (01 chunk failures); DSC tiers NOT CHECKED")
    sys.exit(0)

df = sub.copy()
df = df.merge(ap.assign(source_id=ap["source_id"].astype(str)), on="source_id", how="left", suffixes=("", "_ap"))
if qs is not None:
    cols = ["source_id"] + [c for c in ["classprob_dsc_combmod_quasar", "classprob_dsc_combmod_galaxy",
             "redshift_qsoc", "redshift_qsoc_prob"] if c in qs.columns]
    df = df.merge(qs[cols].rename(columns={"classprob_dsc_combmod_quasar": "dq_probQ",
                                           "classprob_dsc_combmod_galaxy": "dq_probG"}),
                  on="source_id", how="left")
if gal is not None:
    cols = ["source_id"] + [c for c in ["classprob_dsc_combmod_galaxy", "classprob_dsc_combmod_quasar"] if c in gal.columns]
    df = df.merge(gal[cols].rename(columns={"classprob_dsc_combmod_galaxy": "gal_probG",
                                             "classprob_dsc_combmod_quasar": "gal_probQ"}),
                  on="source_id", how="left")

for c in ["classprob_dsc_combmod_star", "classprob_dsc_combmod_galaxy", "classprob_dsc_combmod_quasar"]:
    df[c] = pd.to_numeric(df.get(c), errors="coerce")
df = df.rename(columns={"classprob_dsc_combmod_star": "ps", "classprob_dsc_combmod_galaxy": "pg",
                        "classprob_dsc_combmod_quasar": "pq"})
if "classlabel_dsc_joint" in df.columns:
    df["ap_label"] = df["classlabel_dsc_joint"]
else:
    df["ap_label"] = np.nan

def tier_row(r):
    ps, pg, pq = r.get("ps"), r.get("pg"), r.get("pq")
    if not (np.isfinite(ps) and np.isfinite(pg) and np.isfinite(pq)): return "AP-MISSING"
    if pq >= 0.90 and pg >= 0.90: return "AMBIG-DOUBLE"
    if pq >= 0.90 and pq > pg and pq > ps and pg <= 0.10: return "HIGH-QSO"
    if pg >= 0.90 and pg > pq and pg > ps and pq <= 0.10: return "HIGH-GALAXY"
    if 0.50 <= pq < 0.90 and pq > pg and pq > ps: return "MID-QSO"
    if 0.50 <= pg < 0.90 and pg > pq and pg > ps: return "MID-GALAXY"
    if ps >= 0.90 and ps > pq and ps > pg: return "HIGH-STAR"
    return "AP-OTHER"
df["tier"] = df.apply(tier_row, axis=1)
df["tier_prob"] = np.where(df.tier == "HIGH-QSO", df.pq, np.where(df.tier == "HIGH-GALAXY", df.pg, np.nan))
# cross tiers
for c in ["dq_probQ", "dq_probG", "gal_probG", "gal_probQ"]:
    if c not in df.columns: df[c] = np.nan
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["DQ90"] = (df.dq_probQ >= 0.9) & (df.dq_probQ > df.dq_probG)
df["DQ50"] = (df.dq_probQ >= 0.5) & (df.dq_probQ > df.dq_probG)
df["GAL90"] = (df.gal_probG >= 0.9) & (df.gal_probG > df.gal_probQ)
df["GAL50"] = (df.gal_probG >= 0.5) & (df.gal_probG > df.gal_probQ)
df["DQ90"] = df["DQ90"].fillna(False); df["DQ50"] = df["DQ50"].fillna(False)
df["GAL90"] = df["GAL90"].fillna(False); df["GAL50"] = df["GAL50"].fillna(False)

# PM tiers (zero-motion reference)
for c in ["dr4_pmra", "dr4_pmdec", "dr4_pmra_err", "dr4_pmdec_err"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
fin = np.isfinite(df.dr4_pmra) & np.isfinite(df.dr4_pmdec) & np.isfinite(df.dr4_pmra_err) & np.isfinite(df.dr4_pmdec_err) & (df.dr4_pmra_err > 0) & (df.dr4_pmdec_err > 0)
df["D_ZERO"] = np.where(fin, np.hypot(df.dr4_pmra / np.maximum(df.dr4_pmra_err, 0.05),
                                     df.dr4_pmdec / np.maximum(df.dr4_pmdec_err, 0.05)), np.nan)
df["pm_tier"] = np.where(~fin, "PM-MISSING", np.where(df.D_ZERO < 3, "PM-XGAL", "PM-MOVING"))
plx = pd.to_numeric(df.dr4_parallax, errors="coerce"); plxe = pd.to_numeric(df.dr4_parallax_err, errors="coerce")
df["FG"] = (np.isfinite(plx) & np.isfinite(plxe) & (plxe > 0) & (plx / plxe >= 3) & (plx > 0.10)).fillna(False)
ruwe = pd.to_numeric(df.dr4_ruwe, errors="coerce")
df["ASTRO_BAD"] = (np.isfinite(ruwe) & (ruwe > 1.4)).fillna(False)

df["stratum"] = pd.cut(pd.to_numeric(df.nn_arcsec, errors="coerce"),
                       [-np.inf, 2, 5, np.inf], labels=["nn<2", "nn2-5", "nn>=5"]).astype(str)
df["matched_le03"] = pd.to_numeric(df.dr4_d_prop, errors="coerce") <= 0.3

def failing(r):
    f = []
    if r.tier not in ("HIGH-QSO", "HIGH-GALAXY"): f.append(f"tier={r.tier}")
    if not (r.pm_tier == "PM-XGAL"): f.append(f"pm={r.pm_tier}")
    if bool(r.FG): f.append("FG")
    if bool(r.ASTRO_BAD): f.append("ASTRO-BAD")
    if not (pd.to_numeric(r.nn_arcsec, errors="coerce") >= 2): f.append("nn<2")
    return ";".join(f)
df["failing_gates"] = df.apply(failing, axis=1)
df["headline_gate"] = df.failing_gates == ""

out = pd.DataFrame({
    "source_id": df.source_id, "ra": df.ra, "dec": df.dec, "roman_rid": df.rid,
    "gaia_sep": df.dr4_d_prop, "mag_f146": df.mag_f146, "nn_arcsec": df.nn_arcsec,
    "stratum": df.stratum, "n_det": df.n_det, "n_dates": df.n_dates, "sharp_med": df.sharp_med,
    "best_exp": df.best_exp, "best_det": df.best_det, "best_x": df.best_x, "best_y": df.best_y,
    "phot_g_mean_mag": df.dr4_gmag, "bp_rp": df.dr4_bp_rp,
    "pmra": df.dr4_pmra, "pmdec": df.dr4_pmdec, "pmra_error": df.dr4_pmra_err, "pmdec_error": df.dr4_pmdec_err,
    "parallax": plx, "parallax_error": plxe, "ruwe": ruwe,
    "ps": df.ps, "pg": df.pg, "pq": df.pq, "ap_label": df.get("ap_label"),
    "tier": df.tier, "dq_probQ": df.dq_probQ, "dq_probG": df.dq_probG, "DQ90": df.DQ90, "DQ50": df.DQ50,
    "gal_probG": df.gal_probG, "gal_probQ": df.gal_probQ, "GAL90": df.GAL90, "GAL50": df.GAL50,
    "redshift_qsoc": df.get("redshift_qsoc"), "redshift_qsoc_prob": df.get("redshift_qsoc_prob"),
    "D_ZERO": df.D_ZERO, "pm_tier": df.pm_tier, "FG": df.FG, "ASTRO_BAD": df.ASTRO_BAD,
    "matched_le03": df.matched_le03, "headline_gate": df.headline_gate,
    "failing_gates": df.failing_gates, "tier_prob": df.tier_prob,
})
out.to_csv(os.path.join(WORK, "master.csv"), index=False)
pool = out[out.headline_gate].copy()
pool = pool.sort_values(["tier_prob", "gaia_sep", "source_id"], ascending=[False, True, True])
pool.to_csv(os.path.join(WORK, "headline_pool_pre.csv"), index=False)
log(f"master n={len(out)} tiers={out.tier.value_counts().to_dict()}")
log(f"headline_gate (H1-H6) n={len(pool)}: HIGH-QSO={int((pool.tier=='HIGH-QSO').sum())} HIGH-GALAXY={int((pool.tier=='HIGH-GALAXY').sum())}")
log(f"matched<=0.3as HIGH rows={int(((out.tier.isin(['HIGH-QSO','HIGH-GALAXY']))&(out.matched_le03)).sum())}")

# --- shifted controls + planted test ---
# Gaia propagated positions: kepxp4 gaia_cat_ra/dec propagated to Roman epoch
# with sibling PMs where available; else the matched Roman position (<1as from
# the propagated Gaia position). Logged mechanics (RULES amendment A1 in log).
gaiaxy = None
try:
    U = pd.read_parquet(os.path.join(ROOT, "work/muse_kepxp4/classified_unique_gaia.parquet"),
                        columns=["gaia_source_id", "gaia_cat_ra", "gaia_cat_dec", "gaia_ref_epoch"])
    U["source_id"] = U["gaia_source_id"].astype("int64").astype(str)
    gpos = out.merge(U[["source_id", "gaia_cat_ra", "gaia_cat_dec", "gaia_ref_epoch"]], on="source_id", how="left")
    dt = 2026.84 - pd.to_numeric(gpos.gaia_ref_epoch, errors="coerce").fillna(2017.5)
    cosd = np.cos(np.radians(gpos.dec))
    gra = gpos.gaia_cat_ra + gpos.pmra / cosd / 1000.0 / 3600.0 * 0 + (pd.to_numeric(gpos.pmra, errors="coerce").fillna(0) / cosd) * dt / 3.6e6
    gdec = gpos.gaia_cat_dec + pd.to_numeric(gpos.pmdec, errors="coerce").fillna(0) * dt / 3.6e6
    miss = ~np.isfinite(gpos.gaia_cat_ra)
    gra = np.where(miss, gpos.ra, gra); gdec = np.where(miss, gpos.dec, gdec)
    bad = ~np.isfinite(gra) | ~np.isfinite(gdec)
    if bad.any():
        gra = np.where(bad, gpos.ra.values, gra); gdec = np.where(bad, gpos.dec.values, gdec)
    log(f"shifted-control Gaia positions: catalogue-propagated {int((~miss).sum())}, matched-Roman fallback {int(miss.sum())}, nonfinite-fixed {int(bad.sum())}")
    gaiaxy = (gra, gdec)
except Exception as e:
    log(f"gaia_cat merge failed ({e!r}); shifted positions = matched Roman positions")
    gaiaxy = (out.ra.values, out.dec.values)

ref_ra, ref_dec = float(M.ra.median()), float(M.dec.median())
cosr = np.cos(np.radians(ref_dec))
def flat(ra, dec): return np.column_stack([(np.asarray(ra) - ref_ra) * cosr * 3600.0, (np.asarray(dec) - ref_dec) * 3600.0])
tree = cKDTree(flat(M.ra.values, M.dec.values))
nn_sample = pd.to_numeric(M.nn_arcsec, errors="coerce").values
gra, gdec = gaiaxy
gxy = flat(gra, gdec)
shift_names = ["RA+60", "RA-60", "Dec+60", "Dec-60"]
shift_counts = {}
for name, (dx, dy) in zip(shift_names, [(60, 0), (-60, 0), (0, 60), (0, -60)]):
    d, idx = tree.query(gxy + np.array([dx, dy]), k=1)
    hit = d <= 1.0
    sub2 = out.iloc[np.where(hit)[0]]
    gate = False
    # rerun H1-H6 with shifted Roman nn (tiers/PM per Gaia source unchanged)
    okk = ((sub2.tier.isin(["HIGH-QSO", "HIGH-GALAXY"])) & (sub2.pm_tier == "PM-XGAL") &
           (~sub2.FG) & (~sub2.ASTRO_BAD) & (pd.to_numeric(nn_sample[idx[hit]], errors="coerce") >= 2))
    shift_counts[name] = dict(matched=int(hit.sum()), headline_gate=int(np.nansum(okk)),
                              high_q=int(((sub2.tier == "HIGH-QSO") & (sub2.pm_tier == "PM-XGAL")).sum()),
                              high_g=int(((sub2.tier == "HIGH-GALAXY") & (sub2.pm_tier == "PM-XGAL")).sum()))
    log(f"shift {name}: matched={hit.sum()} headline_gate={shift_counts[name]['headline_gate']}")

rng = np.random.default_rng(20261214)
pi = rng.choice(len(M), size=20, replace=False)
pra = M.ra.values[pi] + 0.15 / 3600 / cosr; pdec = M.dec.values[pi] + 0.10 / 3600
d1, _ = tree.query(flat(pra, pdec), k=1)
d2, _ = tree.query(flat(pra + 60 / 3600 / cosr, pdec), k=1)
planted = dict(rec_le1=int((d1 <= 1.0).sum()), rec_shift60=int((d2 <= 1.0).sum()))
log(f"planted 20 at 0.15as: recovered<=1as {planted['rec_le1']}/20; +60asRA recovered {planted['rec_shift60']}/20")

strata = {}
for s, g in out.groupby("stratum"):
    strata[str(s)] = dict(n=int(len(g)), **{t: int((g.tier == t).sum()) for t in
                                            ["HIGH-QSO", "HIGH-GALAXY", "MID-QSO", "MID-GALAXY", "HIGH-STAR", "AP-MISSING"]},
                          headline_gate=int(g.headline_gate.sum()))
json.dump(dict(stamp=stamp(), master=int(len(out)),
               tiers={k: int(v) for k, v in out.tier.value_counts().items()},
               dq90=int(out.DQ90.sum()), dq50=int(out.DQ50.sum()),
               gal90=int(out.GAL90.sum()), gal50=int(out.GAL50.sum()),
               ap_present=int(np.isfinite(out.pq).sum()),
               headline_gate=int(len(pool)), strata=strata,
               shifts=shift_counts, planted=planted),
          open(os.path.join(WORK, "match_summary.json"), "w"), indent=1)
open(os.path.join(WORK, "02_match.log"), "w").write("\n".join(lines) + "\n")
print("DONE02")
