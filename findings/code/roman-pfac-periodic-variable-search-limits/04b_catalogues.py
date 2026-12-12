"""Catalogue checks for diagnostic stars: Skydex match.py, VSX bycatch tables
on disk (coverage checked), SIMBAD TAP (Harvard mirror) with control.
Failures recorded as not checked. Read-only; generic UA; no personal details."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import subprocess, glob, io
import numpy as np, pandas as pd, requests

ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"
vet = pd.read_csv(f"{OUT}/vet_diagnostics.csv")
log = []
def say(s): print(s, flush=True); log.append(str(s))

def sep_as(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(np.radians, (np.asarray(ra1, float), np.asarray(dec1, float), np.asarray(ra2, float), np.asarray(dec2, float)))
    h = np.sin((d2-d1)/2)**2 + np.cos(d1)*np.cos(d2)*np.sin((a2-a1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h, 0, 1))))*3600

rows = []
# --- Skydex ---
for rad in (10, 60):
    say(f"SKYDEX radius {rad}arcsec:")
    for r in vet.itertuples():
        try:
            o = subprocess.run([f"{ROOT}/.venv/bin/python", f"{ROOT}/code/skydex/match.py", str(r.ra), str(r.dec), str(rad)],
                               capture_output=True, text=True, timeout=120, cwd=ROOT)
            line = [x for x in o.stdout.splitlines() if "match" in x]
            say(f"  rid {r.rid}: {line[-1] if line else o.stdout[-120:]}")
        except Exception as e:
            say(f"  rid {r.rid}: SKYDEX FAILED {type(e).__name__}")

# --- VSX bycatch tables: coverage + cone ---
tables = sorted(glob.glob(f"{ROOT}/work/bulge/ext/vsx_*.tsv")) + [f"{ROOT}/work/lmcvar/ext/vsx.tsv", f"{ROOT}/work/m13/ext/vsx_vizier.tsv"]
vsx_hits = {int(r.rid): [] for r in vet.itertuples()}
for tf in tables:
    try:
        d = pd.read_csv(tf, sep="\t", comment="#", header=None, dtype=str, low_memory=False)
        # locate RA/DE columns from the VizieR #Column lines
        cols = []
        with open(tf) as fh:
            for ln in fh:
                if ln.startswith("#Column\t"):
                    cols.append(ln.split("\t")[1].strip())
                if cols and not ln.startswith("#"):
                    break
        if len(cols) != d.shape[1]:
            say(f"VSX {tf}: column parse mismatch {len(cols)} vs {d.shape[1]} -> skipped (not checked via this table)")
            continue
        d.columns = cols
        rac = [c for c in cols if c in ("RAJ2000", "_RAJ2000")][0]; dec_ = [c for c in cols if c in ("DEJ2000", "_DEJ2000")][0]
        namec = "Name" if "Name" in cols else cols[1]
        ra = pd.to_numeric(d[rac], errors="coerce").values; dec = pd.to_numeric(d[dec_], errors="coerce").values
        ok = np.isfinite(ra) & np.isfinite(dec)
        cov_txt = f"ra[{np.nanmin(ra[ok]):.1f},{np.nanmax(ra[ok]):.1f}] dec[{np.nanmin(dec[ok]):.1f},{np.nanmax(dec[ok]):.1f}] n={int(ok.sum())}"
        in_field = ok & (ra > 260) & (ra < 268) & (dec > 71) & (dec < 75)
        say(f"VSX {tf.split('/')[-2:] }: {cov_txt}; rows in PFAC box: {int(in_field.sum())}")
        if in_field.sum():
            for r in vet.itertuples():
                s = sep_as(r.ra, r.dec, ra[in_field], dec[in_field])
                k = int(np.argmin(s))
                if s[k] < 10:
                    vsx_hits[int(r.rid)].append(f"{tf.split('/')[-1]}:{d[namec].values[in_field][k]}@{s[k]:.1f}arcsec")
    except Exception as e:
        say(f"VSX {tf}: FAILED {type(e).__name__} (not checked via this table)")
for rid, h in vsx_hits.items():
    say(f"VSX rid {rid}: {' '.join(h) if h else 'no match <10arcsec in covering bycatch tables'}")

# --- SIMBAD TAP (Harvard mirror), control first ---
UA = {"User-Agent": "deepvar-search/1.0 (read-only cone checks)"}
def simbad_cone(ra, dec, rad_arcsec):
    q = (f"SELECT TOP 50 main_id, ra, dec, otype FROM basic JOIN CPTLIST ON oid = id_ref "
         f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {rad_arcsec/3600.0})) = 1")
    r = requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync", params=dict(query=q, format="csv"), headers=UA, timeout=60)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))
try:
    ctl = simbad_cone(264.25, 73.13, 3600)
    say(f"SIMBAD control (1deg cone at field centre): {len(ctl)} rows -> {'PASS' if len(ctl) > 0 else 'FAILED (empty)'}")
    simbad_ok = len(ctl) > 0
except Exception as e:
    say(f"SIMBAD control FAILED {type(e).__name__}: not checked"); simbad_ok = False
if simbad_ok:
    for r in vet.itertuples():
        try:
            d = simbad_cone(r.ra, r.dec, 10)
            if len(d):
                s = sep_as(r.ra, r.dec, d.ra.values, d.dec.values)
                say(f"SIMBAD rid {r.rid}: {len(d)} within 10arcsec: " + ",".join(f"{m}@{ss:.1f}\"" for m, ss in zip(d.main_id, s)))
            else:
                say(f"SIMBAD rid {r.rid}: none within 10arcsec (checked)")
        except Exception as e:
            say(f"SIMBAD rid {r.rid}: FAILED {type(e).__name__} (not checked)")
with open(f"{OUT}/catalogue_checks.log", "w") as f: f.write("\n".join(log) + "\n")
print("DONE04b")
