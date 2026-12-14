import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Own TAP_SCHEMA inventory + canaries + by-id DSC fetch. Frozen RULES.md
# 2026-12-14T14:39Z. ESA sync first; one switch to AIP async mirror on
# failure; spaced waiter (5 x 60s) on the schema canary, else NOT CHECKED.
import sys, time, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import pandas as pd, numpy as np
from common import ROOT, WORK, RAW, stamp
import taplib

MODE = taplib.MODE
lines = []
def log(m):
    lines.append(str(m)); print(m, flush=True)
    open(os.path.join(RAW, "tap_log.txt"), "a").write(str(m) + "\n")

def cache(name, adql, df):
    open(os.path.join(RAW, name + ".adql.txt"), "w").write(adql + "\n")
    if df is None:
        log(f"CACHE {name} FAILED")
        return None
    df.to_csv(os.path.join(RAW, name + ".csv"), index=False)
    log(f"CACHE {name} n={len(df)} endpoint={MODE[0]}")
    return df

def empty_caches():
    cols = {
        "apclass_byid": ["source_id", "classprob_dsc_combmod_star", "classprob_dsc_combmod_galaxy",
                         "classprob_dsc_combmod_quasar", "classlabel_dsc_joint"],
        "qso_byid": ["source_id", "classprob_dsc_combmod_quasar", "classprob_dsc_combmod_galaxy",
                     "classlabel_dsc_joint", "redshift_qsoc", "redshift_qsoc_prob"],
        "gal_byid": ["source_id", "classprob_dsc_combmod_galaxy", "classprob_dsc_combmod_quasar",
                     "classlabel_dsc_joint", "redshift_ugc"],
    }
    for name, c in cols.items():
        pd.DataFrame(columns=c).to_csv(os.path.join(RAW, name + ".csv"), index=False)
    open(os.path.join(WORK, "NOT_CHECKED.txt"), "w").write(
        f"Gaia TAP NOT CHECKED {stamp()} endpoint={MODE[0]} (ESA and AIP canaries failed)\n")

log(f"01_tap {stamp()} UTC")

# --- schema inventory with spaced waiter (frozen) ---
adql_tables = "SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4.%'"
tables = None
for attempt in range(5):
    tables = taplib.tapdf(adql_tables)
    if tables is not None and len(tables):
        break
    log(f"schema canary try{attempt} failed endpoint={MODE[0]}; spaced waiter 60s")
    if attempt < 4:
        time.sleep(60)
if tables is None or not len(tables):
    log("SCHEMA CANARY FAIL after spaced waiter -> NOT CHECKED path")
    empty_caches()
    cache("canary_schema_tables", adql_tables, tables if tables is not None else pd.DataFrame(columns=["table_name"]))
    print("DONE01_NOT_CHECKED"); sys.exit(0)
cache("canary_schema_tables", adql_tables, tables)
tnames = set(str(x).lower() for x in tables.iloc[:, 0].astype(str))
need = {"gaiadr4.gaia_source", "gaiadr4.ap_class", "gaiadr4.qso_candidates", "gaiadr4.galaxy_candidates"}
log(f"tables present need<=present: {sorted(need & tnames)} missing={sorted(need - tnames)}")
if not need <= tnames:
    log("REQUIRED TABLE MISSING -> NOT CHECKED path"); empty_caches(); print("DONE01_NOT_CHECKED"); sys.exit(0)

adql_cols = ("SELECT table_name, column_name FROM TAP_SCHEMA.columns "
             "WHERE table_name IN ('gaiadr4.gaia_source','gaiadr4.ap_class',"
             "'gaiadr4.qso_candidates','gaiadr4.galaxy_candidates')")
colsdf = taplib.tapdf(adql_cols)
cache("tap_schema_columns", adql_cols, colsdf)
colmap = {}
if colsdf is not None:
    for t, c in zip(colsdf["table_name"].astype(str), colsdf["column_name"].astype(str)):
        colmap.setdefault(t.lower(), set()).add(c.lower())
for t in sorted(need):
    log(f"cols {t}: {sorted(colmap.get(t, []))}")

def have(table, col):
    return col.lower() in colmap.get(table.lower(), set())

# --- canaries ---
ok = True
# K1: 3C273 field (187.277,+2.052) 0.1deg CIRCLE gaia_source JOIN qso_candidates
k1_cols = [c for c in ["source_id", "ra", "dec", "classprob_dsc_combmod_quasar", "classprob_dsc_combmod_galaxy"]
           if True]
adql_k1 = ("SELECT TOP 100 g.source_id, g.ra, g.dec, "
           "q.classprob_dsc_combmod_quasar, q.classprob_dsc_combmod_galaxy "
           "FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id "
           "WHERE CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',187.277,2.052,0.1))=1")
k1 = taplib.tapdf(adql_k1, dtype={"source_id": str})
cache("canary_3c273_qso", adql_k1, k1)
k1_ok = False; k1_id = None
if k1 is not None and len(k1):
    k1.columns = [c.lower() for c in k1.columns]
    m = k1[pd.to_numeric(k1.get("classprob_dsc_combmod_quasar"), errors="coerce") >= 0.5]
    k1_ok = len(m) >= 1
    if k1_ok: k1_id = str(m.iloc[0]["source_id"]).split(".")[0]
log(f"K1 3C273 qso canary {'PASS' if k1_ok else 'FAIL'} id={k1_id}")
ok &= k1_ok

# K2: ap_class by-id for K1 id (fallback fixed id from kepqso A4)
k2_id = k1_id or "3700386905605055360"
adql_k2 = ("SELECT source_id, classprob_dsc_combmod_star, classprob_dsc_combmod_galaxy, "
           f"classprob_dsc_combmod_quasar, classlabel_dsc_joint FROM gaiadr4.ap_class "
           f"WHERE source_id={k2_id}")
k2 = taplib.tapdf(adql_k2)
cache("canary_apclass_byid", adql_k2, k2)
k2_ok = k2 is not None and len(k2) >= 1
log(f"K2 ap_class by-id canary {'PASS' if k2_ok else 'FAIL'} id={k2_id}")
ok &= k2_ok

# K3: Barnard field high-PM
adql_k3 = ("SELECT TOP 5 source_id FROM gaiadr4.gaia_source "
           "WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',269.454,4.6933,0.1))=1 AND ABS(pmdec)>5000")
k3 = taplib.tapdf(adql_k3)
cache("canary_barnard", adql_k3, k3)
k3_ok = k3 is not None and len(k3) >= 1
log(f"K3 Barnard canary {'PASS' if k3_ok else 'FAIL'}")
ok &= k3_ok

# --- identical-row mirror gate (only when switched to AIP) ---
gate = "NA-ESA"
if MODE[0] == "aip":
    gate = "FAIL"
    try:
        # ap_class row vs read-only kepxp4 cache (first overlapping id in our K2-independent probe)
        ids_all = pd.read_csv(os.path.join(WORK, "matched_ids.csv"), dtype={"source_id": str})
        probe_id = None
        kep_path = os.path.join(ROOT, "work/muse_kepxp4/apclass_matched.csv")
        if os.path.exists(kep_path):
            kep = pd.read_csv(kep_path, dtype={"source_id": str})
            common_ids = ids_all["source_id"].isin(set(kep["source_id"]))
            if common_ids.any(): probe_id = str(ids_all.loc[common_ids, "source_id"].iloc[0])
        if probe_id:
            adql_p = ("SELECT source_id, classprob_dsc_combmod_star, classprob_dsc_combmod_galaxy, "
                      f"classprob_dsc_combmod_quasar FROM gaiadr4.ap_class WHERE source_id={probe_id}")
            probe = taplib.tapdf(adql_p)
            cache("canary_apclass_probe", adql_p, probe)
            kep_row = kep[kep["source_id"] == probe_id].iloc[0]
            prow = probe.iloc[0]
            match = True
            for c in ["classprob_dsc_combmod_star", "classprob_dsc_combmod_galaxy", "classprob_dsc_combmod_quasar"]:
                a = float(prow[c]); b = float(kep_row[c])
                if not (a == b or abs(a - b) <= 1e-6 + 1e-6 * abs(b)): match = False
            log(f"identical-row gate ap_class probe id={probe_id} match={match}")
            gate = "PASS" if match else "FAIL"
            # K1 vs kepqso canary cache if present
            kc_path = os.path.join(ROOT, "work/muse_gaiadr4kepqso/raw/canary_3c273_qso.csv")
            if os.path.exists(kc_path) and k1 is not None and len(k1):
                kc = pd.read_csv(kc_path, dtype={"source_id": str})
                kc.columns = [c.lower() for c in kc.columns]
                shared = [c for c in ["classprob_dsc_combmod_quasar", "classprob_dsc_combmod_galaxy"] if c in kc.columns and c in k1.columns]
                m2 = set(k1["source_id"].astype(str).str.split(".").str[0]) & set(kc["source_id"].astype(str).str.split(".").str[0])
                same = True
                for sid in list(m2)[:5]:
                    r1 = k1[k1["source_id"].astype(str).str.split(".").str[0] == sid].iloc[0]
                    r2 = kc[kc["source_id"].astype(str).str.split(".").str[0] == sid].iloc[0]
                    for c in shared:
                        a = float(r1[c]); b = float(r2[c])
                        if abs(a - b) > 1e-6 + 1e-6 * abs(b): same = False
                log(f"identical-row gate K1-vs-kepqso-cache overlap={len(m2)} probs_match={same}")
                if m2 and not same: gate = "FAIL"
    except Exception as e:
        log(f"identical-row gate error {e!r}")
log(f"identical-row mirror gate: {gate} endpoint={MODE[0]}")
if gate == "FAIL":
    ok = False

if not ok:
    log("CANARY/GATE FAIL -> NOT CHECKED path")
    empty_caches(); print("DONE01_NOT_CHECKED"); sys.exit(0)

# --- by-id fetch for matched unique ids ---
ids = pd.read_csv(os.path.join(WORK, "matched_ids.csv"), dtype={"source_id": str})
idlist = [str(int(x)) for x in ids["source_id"]]
log(f"by-id fetch unique matched ids n={len(idlist)} chunks of 1000")
CH = 1000
specs = {
    "apclass": ("gaiadr4.ap_class",
                ["source_id", "classprob_dsc_combmod_star", "classprob_dsc_combmod_galaxy",
                 "classprob_dsc_combmod_quasar", "classlabel_dsc_joint"]),
    "qso": ("gaiadr4.qso_candidates",
            ["source_id", "classprob_dsc_combmod_quasar", "classprob_dsc_combmod_galaxy",
             "classlabel_dsc_joint", "redshift_qsoc", "redshift_qsoc_prob"]),
    "gal": ("gaiadr4.galaxy_candidates",
            ["source_id", "classprob_dsc_combmod_galaxy", "classprob_dsc_combmod_quasar",
             "classlabel_dsc_joint", "redshift_ugc"]),
}
def fetch_range(name, table, have_cols, a, b, depth=0):
    # Amendment A3 (2026-12-14, mechanics only): split-on-failure recursion.
    # Successful (sub)ranges cached as raw/{name}_r{a}_{b}.csv; a combined
    # range is cached only when every subrange succeeded, so a rerun retries
    # only the failed subranges. Legacy 1000-id chunk caches are reused.
    rname = f"{name}_r{a}_{b}"
    rpath = os.path.join(RAW, rname + ".csv")
    if os.path.exists(rpath):
        try:
            d = pd.read_csv(rpath, dtype={"source_id": str})
            if len(d) or os.path.getsize(rpath) > 0: return d, True
        except Exception:
            pass
    if depth == 0 and b - a >= CH and (b - a) % CH == 0:
        # reuse any legacy whole-chunk cache inside this range handled by caller ranges
        pass
    chunk = idlist[a:b]
    adql = (f"SELECT {','.join(have_cols)} FROM {table} "
            f"WHERE source_id IN ({','.join(chunk)})")
    d = taplib.tapdf(adql, dtype={"source_id": str})
    if d is not None:
        cache(rname, adql, d)
        return d, True
    log(f"FETCH FAIL {rname} (n={b-a}) depth={depth}")
    if b - a <= 250 or depth >= 3:
        return None, False
    mid = a + (b - a) // 2
    log(f"SPLIT {rname} -> [{a},{mid}) + [{mid},{b})")
    d1, ok1 = fetch_range(name, table, have_cols, a, mid, depth + 1)
    d2, ok2 = fetch_range(name, table, have_cols, mid, b, depth + 1)
    parts2 = [x for x in [d1, d2] if x is not None]
    both = ok1 and ok2
    if parts2:
        dd = pd.concat(parts2, ignore_index=True)
        if both:
            cache(rname, adql, dd)
        return dd, both
    return None, False

for name, (table, want) in specs.items():
    have_cols = [c for c in want if c == "source_id" or have(table, c)]
    miss = [c for c in want if c not in have_cols]
    if miss: log(f"{name} missing schema cols (logged, fetched subset): {miss}")
    parts = []
    for ci in range(0, len(idlist), CH):
        chunk = idlist[ci:ci + CH]; cname = f"{name}_chunk{ci//CH:03d}"
        cpath = os.path.join(RAW, cname + ".csv")
        if os.path.exists(cpath):
            try:
                d = pd.read_csv(cpath, dtype={"source_id": str})
                if len(d) or os.path.getsize(cpath) > 0:
                    parts.append(d); continue
            except Exception:
                pass
        d, okall = fetch_range(name, table, have_cols, ci, min(ci + CH, len(idlist)))
        if d is None:
            log(f"FETCH FAIL {cname} -> chunk NOT CHECKED (recorded; later chunks continue)")
            continue
        if not okall:
            log(f"FETCH PARTIAL {cname}: some subranges NOT CHECKED (see FETCH FAIL lines above)")
        parts.append(d)
    allp = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=have_cols)
    allp = allp.drop_duplicates(subset=["source_id"]) if len(allp) else allp
    allp.to_csv(os.path.join(RAW, f"{name}_byid.csv"), index=False)
    open(os.path.join(RAW, f"{name}_byid.adql.txt"), "w").write(
        f"by-id chunks of {CH} over matched_ids.csv; per-chunk ADQL in *_chunkNNN.adql.txt; endpoint={MODE[0]}\n")
    log(f"{name}_byid total rows={len(allp)}")

json.dump(dict(endpoint=MODE[0], gate=gate, stamp=stamp(), n_ids=len(idlist)),
          open(os.path.join(WORK, "tap_summary.json"), "w"), indent=1)
open(os.path.join(WORK, "01_tap.log"), "w").write("\n".join(lines) + "\n")
print("DONE01")
