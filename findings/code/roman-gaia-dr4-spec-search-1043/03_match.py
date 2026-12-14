import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Union DR4 spec catalogue in the frozen 1043 box, class assignment (gaia4spec),
# PM propagation, match to Roman deepvar parent (real + 2 shifted controls),
# supporting ap_class/vari_agn/grav_lens fetch for matched ids, novelty screen.
import glob, json, math, subprocess
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_gaiadr41043spec")
from gate import gate
import taplib
gate("03_match")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_gaiadr41043spec"); RAW = os.path.join(W, "raw")
RA0, RA1, DE0, DE1 = 293.60, 295.05, 45.80, 46.82
ROMAN_YR = 2026.82
lines = []
def say(m):
    print(m, flush=True); lines.append(m)

def load(p):
    if not os.path.exists(p):
        return None
    try:
        return pd.read_csv(p, dtype={"source_id": str})
    except Exception:
        return None

def fnum(s):
    return pd.to_numeric(s, errors="coerce") if s is not None else pd.Series(dtype=float)

gal_parts = [load(p) for p in sorted(glob.glob(os.path.join(RAW, "tile_gal_*.csv")))]
qso_parts = [load(p) for p in sorted(glob.glob(os.path.join(RAW, "tile_qso_*.csv")))]
gal_parts = [p for p in gal_parts if p is not None and len(p)]
qso_parts = [p for p in qso_parts if p is not None and len(p)]
gal = pd.concat(gal_parts).drop_duplicates("source_id") if gal_parts else pd.DataFrame()
qso = pd.concat(qso_parts).drop_duplicates("source_id") if qso_parts else pd.DataFrame()
for name, d in (("galaxy_tiles", gal), ("qso_tiles", qso)):
    if len(d):
        m = (d.ra >= RA0) & (d.ra <= RA1) & (d.dec >= DE0) & (d.dec <= DE1)
        say("%s clipped n=%d of %d" % (name, int(m.sum()), len(d)))
    else:
        say("%s NOT CHECKED (no cached tile rows)" % name)
if len(gal):
    gal = gal[(gal.ra >= RA0) & (gal.ra <= RA1) & (gal.dec >= DE0) & (gal.dec <= DE1)].reset_index(drop=True)
if len(qso):
    qso = qso[(qso.ra >= RA0) & (qso.ra <= RA1) & (qso.dec >= DE0) & (qso.dec <= DE1)].reset_index(drop=True)

gumgal = load(os.path.join(RAW, "foot_gumgalaxy.csv"))
gumqso = load(os.path.join(RAW, "foot_gumqso.csv"))
say("gum_galaxy n=%s" % (None if gumgal is None else len(gumgal)))
say("gum_qso n=%s" % (None if gumqso is None else len(gumqso)))

# union by source_id with class rule (frozen)
def base_cols(df, prefix):
    out = pd.DataFrame()
    out["source_id"] = df["source_id"].astype(str)
    out["ra"] = fnum(df.ra); out["dec"] = fnum(df.dec)
    out["mag_g"] = fnum(df.phot_g_mean_mag) if "phot_g_mean_mag" in df else fnum(df.get("mag_g"))
    out["pmra"] = fnum(df.pmra) if "pmra" in df else np.nan
    out["pmdec"] = fnum(df.pmdec) if "pmdec" in df else np.nan
    out["parallax"] = fnum(df.parallax) if "parallax" in df else np.nan
    out["ref_epoch"] = fnum(df.ref_epoch) if "ref_epoch" in df else 2017.5
    return out

rows = {}
if len(gal):
    g = base_cols(gal, "gal")
    g["in_gal"] = True; g["in_qso"] = False
    g["prob_gal"] = fnum(gal.classprob_dsc_combmod_galaxy); g["prob_qso"] = fnum(gal.classprob_dsc_combmod_quasar)
    g["z_ugc"] = fnum(gal.redshift_ugc); g["z_qsoc"] = np.nan; g["z_qsoc_prob"] = np.nan
    g["label_gal"] = gal.classlabel_dsc_joint.astype(str) if "classlabel_dsc_joint" in gal else ""
    g["label_qso"] = ""
    for _, r in g.iterrows():
        rows[r.source_id] = r.to_dict(); rows[r.source_id]["table_src"] = "galaxy_candidates"
if len(qso):
    q = base_cols(qso, "qso")
    q["in_qso"] = True
    q["prob_qso_q"] = fnum(qso.classprob_dsc_combmod_quasar); q["prob_gal_q"] = fnum(qso.classprob_dsc_combmod_galaxy)
    q["z_qsoc"] = fnum(qso.redshift_qsoc); q["z_qsoc_prob"] = fnum(qso.redshift_qsoc_prob) if "redshift_qsoc_prob" in qso else np.nan
    q["z_qsoc_lo"] = fnum(qso.redshift_qsoc_lower) if "redshift_qsoc_lower" in qso else np.nan
    q["z_qsoc_hi"] = fnum(qso.redshift_qsoc_upper) if "redshift_qsoc_upper" in qso else np.nan
    q["label_qso"] = qso.classlabel_dsc_joint.astype(str) if "classlabel_dsc_joint" in qso else ""
    for _, r in q.iterrows():
        sid = r.source_id
        if sid in rows:
            base = rows[sid]
            base["in_qso"] = True; base["table_src"] = "galaxy+qso"
            base["prob_qso"] = float(r.prob_qso_q) if pd.notna(r.prob_qso_q) else base.get("prob_qso", np.nan)
            base["prob_gal"] = float(r.prob_gal_q) if pd.notna(r.prob_gal_q) else base.get("prob_gal", np.nan)
            base["z_qsoc"] = float(r.z_qsoc); base["z_qsoc_prob"] = float(r.z_qsoc_prob)
            base["z_qsoc_lo"] = float(r.z_qsoc_lo); base["z_qsoc_hi"] = float(r.z_qsoc_hi)
            base["label_qso"] = r.label_qso
        else:
            d = r.to_dict(); d["in_gal"] = False; d["prob_gal"] = float(r.prob_gal_q); d["prob_qso"] = float(r.prob_qso_q)
            d["z_ugc"] = np.nan; d["z_ugc_lo"] = np.nan; d["z_ugc_hi"] = np.nan; d["label_gal"] = ""
            d["table_src"] = "qso_candidates"; rows[sid] = d
# ugc lo/hi for gal-only rows
if len(gal):
    lo = dict(zip(gal.source_id.astype(str), fnum(gal.redshift_ugc_lower) if "redshift_ugc_lower" in gal else [np.nan] * len(gal)))
    hi = dict(zip(gal.source_id.astype(str), fnum(gal.redshift_ugc_upper) if "redshift_ugc_upper" in gal else [np.nan] * len(gal)))
    for sid in rows:
        if sid in lo:
            rows[sid]["z_ugc_lo"] = float(lo[sid]); rows[sid]["z_ugc_hi"] = float(hi[sid])

def add_gum(df, table, cls):
    if df is None or len(df) == 0:
        return
    for _, r in df.iterrows():
        sid = str(r.source_id)
        if sid in rows:
            rows[sid].setdefault("gum_tables", "")
            rows[sid]["gum_tables"] = (rows[sid].get("gum_tables", "") + ";" + table).strip(";")
            continue
        rows[sid] = dict(source_id=sid, ra=float(r.ra), dec=float(r.dec),
                         mag_g=float(r.mag_g) if "mag_g" in df and pd.notna(r.get("mag_g")) else np.nan,
                         pmra=float(r.pmra) if "pmra" in df and pd.notna(r.get("pmra")) else np.nan,
                         pmdec=float(r.pmdec) if "pmdec" in df and pd.notna(r.get("pmdec")) else np.nan,
                         parallax=np.nan, ref_epoch=2017.5, in_gal=False, in_qso=False,
                         prob_gal=np.nan, prob_qso=np.nan, z_ugc=np.nan, z_qsoc=np.nan, z_qsoc_prob=np.nan,
                         z_ugc_lo=np.nan, z_ugc_hi=np.nan, z_qsoc_lo=np.nan, z_qsoc_hi=np.nan,
                         label_gal="", label_qso="", table_src=table, gum_tables=table, gum_z=float(r.redshift) if "redshift" in df and pd.notna(r.get("redshift")) else np.nan, gum_cls=cls)

add_gum(gumgal, "gum_galaxy", "GALAXY")
add_gum(gumqso, "gum_qso", "QSO")

cat = pd.DataFrame(list(rows.values()))
for c in ["in_gal", "in_qso", "z_ugc_lo", "z_ugc_hi", "z_qsoc_lo", "z_qsoc_hi", "gum_z"]:
    if c not in cat:
        cat[c] = False if c.startswith("in_") else np.nan
if len(cat):
    def assign(r):
        pg = r.prob_gal if pd.notna(r.prob_gal) else np.nan
        pq = r.prob_qso if pd.notna(r.prob_qso) else np.nan
        if r.in_gal and r.in_qso:
            if pd.notna(pg) and pd.notna(pq) and abs(pg - pq) <= 0.1:
                return "BOTH/AMBIG"
            return "QSO" if (pd.notna(pq) and (pd.isna(pg) or pq >= pg)) else "GALAXY"
        if r.in_qso:
            return "QSO"
        if r.in_gal:
            return "GALAXY"
        return str(r.get("gum_cls", "GUM"))
    cat["dr4_class"] = cat.apply(assign, axis=1)
    def pickz(r):
        if pd.notna(r.z_qsoc) and (r.dr4_class in ("QSO",) or (r.dr4_class == "BOTH/AMBIG" and pd.notna(r.z_qsoc_prob))):
            return r.z_qsoc
        if pd.notna(r.z_ugc):
            return r.z_ugc
        if pd.notna(r.z_qsoc):
            return r.z_qsoc
        return r.gum_z
    cat["dr4_z"] = cat.apply(pickz, axis=1)
    # PM propagation to Roman epoch where |pm|>10 mas/yr (frozen)
    cat["propagated"] = False
    pmra = fnum(cat.pmra).fillna(0).to_numpy(float); pmdec = fnum(cat.pmdec).fillna(0).to_numpy(float)
    ref = fnum(cat.ref_epoch).fillna(2017.5).to_numpy(float)
    m = (np.abs(pmra) > 10) | (np.abs(pmdec) > 10)
    dt = ROMAN_YR - ref[m]
    ra = cat.ra.to_numpy(float); dec = cat.dec.to_numpy(float)
    ra[m] = ra[m] + (pmra[m] * dt / 1000.0) / 3600.0 / np.cos(np.radians(dec[m]))
    dec[m] = dec[m] + (pmdec[m] * dt / 1000.0) / 3600.0
    cat["ra_prop"] = ra; cat["dec_prop"] = dec; cat["propagated"] = m
cat.to_csv(os.path.join(W, "dr4_catalogue.csv"), index=False)
say("DR4 union catalogue n=%d" % len(cat))
if len(cat):
    for k, v in cat.dr4_class.value_counts().items():
        say(" class %s n=%d zfinite=%d" % (k, int(v), int(cat[cat.dr4_class == k].dr4_z.notna().sum())))

# Roman parent + matching real/shifted (KDTree in cos-scaled degrees)
par = pd.read_csv(os.path.join(ROOT, "work/muse_1043deepvar/parent.csv"))
say("Roman parent n=%d" % len(par))
from scipy.spatial import cKDTree
cosd = math.cos(math.radians(46.3))
def match_counts(ra_r, dec_r, label):
    if len(cat) == 0:
        return {}
    tree = cKDTree(np.c_[cat.ra_prop.to_numpy(float) * cosd, cat.dec_prop.to_numpy(float)])
    d, idx = tree.query(np.c_[np.asarray(ra_r) * cosd, np.asarray(dec_r)], k=1)
    sep = d * 3600.0
    res = {}
    for cls in sorted(cat.dr4_class.unique()):
        sel = cat.dr4_class.to_numpy() == cls
        res[cls] = int(((sep <= 1.0) & sel[idx]).sum())
        res[cls + "_ring1_2"] = int(((sep > 1.0) & (sep <= 2.0) & sel[idx]).sum())
    res["ANY"] = int((sep <= 1.0).sum()); res["ANY_ring1_2"] = int(((sep > 1.0) & (sep <= 2.0)).sum())
    say("match %s (Roman->DR4 nearest): %s" % (label, res))
    return res

pra, pdec = par.ra.to_numpy(float), par.dec.to_numpy(float)
c_real = match_counts(pra, pdec, "real")
c_sdec = match_counts(pra, pdec + 60 / 3600.0, "shifted_dec+60")
c_sra = match_counts(pra + 60 / 3600.0 / cosd, pdec, "shifted_ra+60")
counts = dict(n_dr4=int(len(cat)), n_roman=int(len(par)),
              class_counts=(cat.dr4_class.value_counts().to_dict() if len(cat) else {}),
              real=c_real, shifted_dec60=c_sdec, shifted_ra60=c_sra)
json.dump(counts, open(os.path.join(W, "counts.json"), "w"), indent=1, default=str)

# matched rows (DR4 -> nearest Roman), real only, <=2 arcsec, with ring flag
matched = pd.DataFrame()
if len(cat):
    tree = cKDTree(np.c_[pra * cosd, pdec])
    d, idx = tree.query(np.c_[cat.ra_prop.to_numpy(float) * cosd, cat.dec_prop.to_numpy(float)], k=1)
    sep = d * 3600.0
    keep = sep <= 2.0
    matched = cat[keep].copy()
    matched["sep_arcsec"] = sep[keep]
    matched["ring_1_2"] = matched.sep_arcsec > 1.0
    ri = idx[keep]
    matched["roman_sid"] = par.sid.to_numpy()[ri]
    matched["roman_ra"] = pra[ri]; matched["roman_dec"] = pdec[ri]
    matched["roman_mag_f158"] = par.mag_f158.to_numpy(float)[ri]
    matched["roman_mag_f062"] = par.mag_f062.to_numpy(float)[ri]
    matched["roman_n_dates"] = par.n_dates.to_numpy()[ri]
    matched["roman_nn_med"] = par.nn_med.to_numpy(float)[ri]

# supporting fetch for matched source_ids (real, <=2as): ap_class, vari_agn, grav_lens
support_status = {}
if len(matched):
    ids = sorted(matched.source_id.unique())
    sup = os.path.join(W, "support_cache"); os.makedirs(sup, exist_ok=True)
    def fetch(name, qtpl):
        cp = os.path.join(sup, name + ".csv")
        if os.path.exists(cp):
            try:
                df = pd.read_csv(cp, dtype={"source_id": str}); support_status[name] = "cache n=%d" % len(df); return df
            except Exception:
                pass
        parts = []
        for i in range(0, len(ids), 5000):
            gate("support " + name)
            chunk = ids[i:i + 5000]
            q = qtpl % ",".join(chunk)
            df = taplib.tapdf(q)
            if df is None:
                support_status[name] = "FAILED chunk %d -> NOT CHECKED" % i; return pd.DataFrame()
            if len(df):
                parts.append(df)
        df = pd.concat(parts) if parts else pd.DataFrame()
        if len(df):
            df.to_csv(cp, index=False)
        support_status[name] = "fetched n=%d" % len(df)
        return df
    apc = fetch("ap_class_matched", "SELECT source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id IN (%s)")
    vag = fetch("vari_agn_matched", "SELECT source_id FROM gaiadr4.vari_agn WHERE source_id IN (%s)")
    gl = fetch("gravlens_matched", "SELECT source_id,redshift_ugc,redshift_qsoc,redshift_qsoc_prob FROM gaiadr4.grav_lens_redshift WHERE source_id IN (%s)")
    say("support fetch: %s" % support_status)
    if len(apc):
        apc["source_id"] = apc.source_id.astype(str)
        m = dict(zip(apc.source_id, apc.classprob_dsc_combmod_star)) if "classprob_dsc_combmod_star" in apc else {}
        matched["apclass_star"] = matched.source_id.map(m)
    if len(vag):
        vagids = set(vag.source_id.astype(str)) if "source_id" in vag else set()
        matched["vari_agn"] = matched.source_id.isin(vagids)
    if len(gl):
        gl["source_id"] = gl.source_id.astype(str)
        gu = dict(zip(gl.source_id, gl.redshift_ugc)) if "redshift_ugc" in gl else {}
        gq = dict(zip(gl.source_id, gl.redshift_qsoc)) if "redshift_qsoc" in gl else {}
        matched["gravlens_z_ugc"] = matched.source_id.map(gu)
        matched["gravlens_z_qsoc"] = matched.source_id.map(gq)
    for c in ("apclass_star", "vari_agn", "gravlens_z_ugc", "gravlens_z_qsoc"):
        if c not in matched:
            matched[c] = np.nan

# prior-overlap positions (read-only dedupe lists that exist)
def prior_positions():
    pts = []
    inv = {}
    for rel in ["work/muse_1043deepvar/unknown_objects.csv", "work/muse_1043deepvar/verdicts.csv"]:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            inv[rel] = "NOT CHECKED (absent)"; continue
        try:
            d = pd.read_csv(p)
            cols = {c.lower(): c for c in d.columns}
            if "ra" in cols and "dec" in cols:
                pts.append(np.c_[pd.to_numeric(d[cols["ra"]], errors="coerce").to_numpy(float), pd.to_numeric(d[cols["dec"]], errors="coerce").to_numpy(float)])
                inv[rel] = "used n=%d" % len(d)
            else:
                inv[rel] = "NOT CHECKED (no ra/dec columns: %s)" % list(d.columns)
        except Exception as e:
            inv[rel] = "NOT CHECKED (%r)" % e
    for rel in ["work/muse_gaiadr4xp/classified_unique_dedupe.parquet", "work/muse_gaiadr41043xp/classified_unique_dedupe.parquet"]:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            inv[rel] = "NOT CHECKED (absent)"; continue
        try:
            d = pd.read_parquet(p)
            cols = {c.lower(): c for c in d.columns}
            if "ra" in cols and "dec" in cols:
                pts.append(np.c_[pd.to_numeric(d[cols["ra"]], errors="coerce").to_numpy(float), pd.to_numeric(d[cols["dec"]], errors="coerce").to_numpy(float)])
                inv[rel] = "used n=%d" % len(d)
            else:
                inv[rel] = "NOT CHECKED (no ra/dec columns: %s)" % list(d.columns)
        except Exception as e:
            inv[rel] = "NOT CHECKED (%r)" % e
    return (np.vstack(pts) if pts else np.empty((0, 2))), inv

prior_pts, prior_inv = prior_positions()
say("prior dedupe inventory: %s" % prior_inv)
if len(matched):
    if len(prior_pts):
        ptree = cKDTree(np.c_[prior_pts[:, 0] * cosd, prior_pts[:, 1]])
        d, _ = ptree.query(np.c_[matched.ra_prop.to_numpy(float) * cosd, matched.dec_prop.to_numpy(float)], k=1)
        matched["prior_minsep"] = d * 3600.0
    else:
        matched["prior_minsep"] = np.nan
    # novelty prefilter (frozen criteria 1-2; 3-4 applied below)
    pq = pd.to_numeric(matched.prob_qso, errors="coerce")
    zq = pd.to_numeric(matched.z_qsoc, errors="coerce")
    zp = pd.to_numeric(matched.z_qsoc_prob, errors="coerce")
    pre = matched[(matched.in_qso == True) & (pq >= 0.5) & (zq.notna()) & (zp >= 0.5) & (matched.sep_arcsec <= 1.0) & (matched.roman_mag_f158 >= 19) & (matched.roman_mag_f158 <= 25)].copy()
    say("novelty prefilter (crit 1-2) n=%d" % len(pre))
    matched["novelty_pass"] = False
    matched["skydex_minsep"] = np.nan
    if len(pre):
        inp = os.path.join(W, "novelty_skydex_input.csv"); outp = os.path.join(W, "novelty_skydex_matches.csv")
        pre2 = pre.reset_index(drop=True)
        pd.DataFrame(dict(idx=pre2.source_id.astype(str), ra=pre2.ra_prop, dec=pre2.dec_prop)).to_csv(inp, index=False)
        r = subprocess.run([sys.executable, "code/skydex/match.py", "--csv", inp, "--id-col", "idx", "--ra-col", "ra", "--dec-col", "dec", "--radius", "5", "--out", outp], cwd=ROOT, capture_output=True, text=True)
        say("skydex match rc=%d out=%s" % (r.returncode, (r.stdout or "")[-300:]))
        minsep = {}
        ok_sky = False
        open(os.path.join(W, "novelty_skydex_stdout.txt"), "w").write((r.stdout or "") + "\nSTDERR\n" + (r.stderr or ""))
        # Amendment A2 (2026-12-14): match.py writes --out only when len(matches)>0
        # (code/skydex/match.py: `if len(o): ... o.to_csv(a.out)`). File absent with
        # rc=0 and stdout "0 match(es)" is a definitive no-match, not a failure.
        if not os.path.exists(outp) and r.returncode == 0:
            ok_sky = True
            say("skydex: no --out file written by match.py (0 matches, see novelty_skydex_stdout.txt) -> treated as no match within 5arcsec")
        try:
            M = pd.read_csv(outp, dtype={0: str})
            ok_sky = True
            idcol = M.columns[0]
            for qid, g in M.groupby(M[idcol].astype(str)):
                minsep[qid] = float(pd.to_numeric(g.sep_arcsec, errors="coerce").min())
        except Exception as e:
            if not ok_sky:
                say("skydex parse failed %r -> NOT CHECKED, no novelty pass" % e)
        if ok_sky:
            for i, row in pre.iterrows():
                sid = str(row.source_id)
                matched.loc[i, "skydex_minsep"] = minsep.get(sid, np.nan)
                prior_ok = (pd.isna(row.prior_minsep) or float(row.prior_minsep) > 2.0)
                matched.loc[i, "novelty_pass"] = bool(sid not in minsep and prior_ok)
    say("novelty_pass n=%d" % int(matched.novelty_pass.sum()) if len(matched) else "novelty_pass n=0")
    for _, r in matched[matched.novelty_pass].iterrows():
        say(" NOVELTY sid=%s ra=%.6f dec=%+.6f z=%s probQ=%s roman_sid=%s mag158=%.2f sep=%.2f prior_sep=%s" % (r.source_id, r.ra_prop, r.dec_prop, r.z_qsoc, r.prob_qso, r.roman_sid, r.roman_mag_f158, r.sep_arcsec, r.prior_minsep))

matched.to_csv(os.path.join(W, "matched.csv"), index=False)
json.dump(dict(prior_inventory=prior_inv, support=support_status), open(os.path.join(W, "match_meta.json"), "w"), indent=1, default=str)
open(os.path.join(W, "match_summary.txt"), "w").write("\n".join(lines) + "\n")
print("MATCH DONE matched<=2as n=%d" % len(matched))
