"""Known-object checks for screen passers (RULES sec.7): Skydex index,
on-disk bycatch A/B/C, bulge PSPL passF_real, muse_eclipse passers;
TNS mirror for pixel passers with AT2026amvp control."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import subprocess
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); W = os.path.join(ROOT, "work/muse_bulgesn")
res = os.path.join(W, "results")
pas = pd.read_csv(os.path.join(res, "passers_dedup.csv")) if os.path.exists(os.path.join(res, "passers_dedup.csv")) else pd.DataFrame()
pixp = os.path.join(res, "pixel_vet.csv")
pix_pass_ra = []
if os.path.exists(pixp) and os.path.getsize(pixp) > 0:
    try:
        pv = pd.read_csv(pixp)
    except Exception:
        pv = pd.DataFrame()
    if "pix_pass" in pv:
        pp = pv[pv["pix_pass"] == 1]
        pix_pass_ra = [(float(r["ra"]), float(r["dec"])) for _, r in pp.iterrows()]

def match_sep(ra, dec, tab, racol, deccol):
    if tab is None or len(tab) == 0: return np.nan
    dra = (tab[racol].values - ra) * np.cos(np.deg2rad(dec)) * 3600.0
    ddec = (tab[deccol].values - dec) * 3600.0
    s = np.hypot(dra, ddec)
    return float(np.nanmin(s)) if np.isfinite(s).any() else np.nan

tables = {}
for nm, p in [("bycatchA", "work/bulge/bycatch_A.csv"), ("bycatchB", "work/bulge/bycatch_B.csv"),
              ("bycatchC", "work/bulge/bycatch_C.csv"), ("passF_real", "work/bulge/search/passF_real.csv")]:
    fp = os.path.join(ROOT, p)
    if os.path.exists(fp):
        try:
            t = pd.read_csv(fp)
            rc = "ra" if "ra" in t else ("ra_deg" if "ra_deg" in t else None)
            dc = "dec" if "dec" in t else ("dec_deg" if "dec_deg" in t else None)
            tables[nm] = (t, rc, dc, list(t.columns))
        except Exception as e:
            tables[nm] = (None, None, None, [str(e)])
    else:
        tables[nm] = (None, None, None, ["missing"])
# eclipse passers (bulge+all)
ep = os.path.join(ROOT, "work/muse_eclipse/results/passers_dedup.csv")
if os.path.exists(ep):
    try:
        t = pd.read_csv(ep); tables["eclipse_passers"] = (t, "ra", "dec", list(t.columns))
    except Exception as e:
        tables["eclipse_passers"] = (None, None, None, [str(e)])
else:
    tables["eclipse_passers"] = (None, None, None, ["missing"])

# Skydex control + matches via match.py --csv
control_line = ""
try:
    out = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "code/skydex/match.py"),
                          "263.03981", "73.05540", "10"], capture_output=True, text=True, timeout=120, cwd=ROOT)
    control_line = (out.stdout + out.stderr)[:2000]
except Exception as e:
    control_line = f"match.py failed: {e}"

notes = []
with open(os.path.join(res, "catalogue_notes.txt"), "w") as f:
    f.write("Skydex control (AT 2026amvp position 263.03981 73.05540, 10 arcsec):\n" + control_line + "\n\n")
    for nm, (t, rc, dc, cols) in tables.items():
        f.write(f"{nm}: rows={0 if t is None else len(t)} racol={rc} deccol={dc} cols={cols[:12]}\n")
    f.write("SIMBAD/VSX direct: not attempted beyond on-disk tables (RULES sec.7).\n")
    f.write(f"pixel passers for TNS check: {pix_pass_ra}\n")

# TNS mirror cone for pixel passers (control first)
tns_lines = []
try:
    out = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "code/skydex/tns_mirror.py"),
                          "cone", "263.03981", "73.05540", "10"], capture_output=True, text=True, timeout=120, cwd=ROOT)
    tns_lines.append("CONTROL AT2026amvp:\n" + (out.stdout + out.stderr)[:1500])
    for ra, dec in pix_pass_ra:
        out = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "code/skydex/tns_mirror.py"),
                              "cone", str(ra), str(dec), "10"], capture_output=True, text=True, timeout=120, cwd=ROOT)
        tns_lines.append(f"{ra} {dec}:\n" + (out.stdout + out.stderr)[:1500])
except Exception as e:
    tns_lines.append(f"TNS mirror failed: {e}")
with open(os.path.join(res, "tns_check.txt"), "w") as f:
    f.write("\n".join(tns_lines))

rows = []
if len(pas):
    # skydex csv matching
    pas[["ra", "dec"]].to_csv(os.path.join(res, "skydex_query.csv"), index=False)
    mout = os.path.join(res, "skydex_match.csv")
    sub_out = ""
    try:
        out = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "code/skydex/match.py"),
                              "--csv", os.path.join(res, "skydex_query.csv"), "--ra-col", "ra", "--dec-col", "dec",
                              "--radius", "10", "--out", mout], capture_output=True, text=True, timeout=300, cwd=ROOT)
        sub_out = (out.stdout + out.stderr)[:3000]
    except Exception as e:
        sub_out = f"failed: {e}"
    with open(os.path.join(res, "catalogue_notes.txt"), "a") as f:
        f.write("\nSkydex --csv output:\n" + sub_out + "\n")
    for _, r in pas.iterrows():
        ra, dec = float(r["ra"]), float(r["dec"])
        row = dict(unit=r["unit"], sid=int(r["sid"]), ra=ra, dec=dec)
        for nm, (t, rc, dc, cols) in tables.items():
            row[f"sep_{nm}_as"] = match_sep(ra, dec, t, rc, dc) if t is not None and rc else np.nan
        row["known_lt2as"] = int(any(np.isfinite(row[f"sep_{nm}_as"]) and row[f"sep_{nm}_as"] < 2.0 for nm in tables))
        rows.append(row)
chk = pd.DataFrame(rows, columns=["unit", "sid", "ra", "dec"] + [f"sep_{nm}_as" for nm in tables] + ["known_lt2as"])
chk.to_csv(os.path.join(res, "catalogue_checks.csv"), index=False)
print(f"passers {len(pas)}; known<2as {int(chk[known_lt2as].sum()) if len(chk) else 0}")
print(control_line[:500])
