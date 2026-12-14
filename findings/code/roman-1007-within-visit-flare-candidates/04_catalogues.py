import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, time, subprocess, requests
W="work/muse_1007flare"; OUT=W+"/results"
UA={"User-Agent":"sky-1007flare/1.0 public-data research read-only TAP"}
loglines=[]
def log(s): print(s,flush=True); loglines.append(str(s))
P=pd.read_csv(OUT+"/pixel_latent.csv")
def post_tap(url,q,timeout=120):
    err=None
    for _ in range(3):
        try:
            r=requests.post(url,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=UA,timeout=timeout)
            r.raise_for_status(); return r.text
        except Exception as e: err=e
    raise err
def parse_csv(txt):
    lines=[x for x in txt.strip().splitlines() if x.strip()]
    if len(lines)<2: return []
    hdr=[h.strip().strip('"') for h in lines[0].split(",")]
    rows=[]
    for ln in lines[1:]:
        parts=[p.strip().strip('"') for p in ln.split(",")]
        rows.append(dict(zip(hdr,parts)))
    return rows
def sep_arcsec(ra1,dec1,ra2,dec2):
    x=(float(ra1)-float(ra2))*np.cos(np.radians(dec1))*3600; y=(float(dec1)-float(dec2))*3600
    return float(np.hypot(x,y))
# --- Gaia DR4 canary (Sirius 3deg cone must return rows)
GAIA="https://gea.esac.esa.int/tap-server/tap/sync"
gaia_canary="FAIL"
try:
    q="SELECT TOP 5 source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',101.287508,-16.71868,0.5))=1"
    txt=post_tap(GAIA,q); rows=parse_csv(txt)
    gaia_canary=f"OK rows={len(rows)} first={rows[0] if rows else None}"
except Exception as e:
    gaia_canary=f"FAIL {e!r}"
log("GAIA canary: "+gaia_canary[:400])
# --- SIMBAD canary (279.2347,38.7836 180arcsec cone, varnative pattern)
SIM="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; Qc=chr(39)
sim_canary="FAIL"
try:
    q=("SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT("+Qc+"ICRS"+Qc+", ra, dec), CIRCLE("+Qc+"ICRS"+Qc+", 279.234735, 38.783689, 0.05)) = 1")
    txt=post_tap(SIM,q); rows=parse_csv(txt)
    sim_canary=f"OK rows={len(rows)} first={rows[0] if rows else None}"
except Exception as e:
    sim_canary=f"FAIL {e!r}"
log("SIMBAD canary: "+sim_canary[:400])

out=[]
for _,r in P.iterrows():
    rec=dict(ti=int(r.ti),label=r.label,sid=int(r.sid),ra=float(r.ra),dec=float(r.dec),pix_pass=bool(r.pix_pass),latent=r.latent)
    # Gaia 5 arcsec
    rec.update(gaia_status="NOT_CHECKED",gaia_source_id="",gaia_g="",gaia_sep=np.nan,gaia_varflag="")
    if gaia_canary.startswith("OK"):
        try:
            q=("SELECT TOP 5 source_id, ra, dec, phot_g_mean_mag, phot_variable_flag FROM gaiadr4.gaia_source "
               "WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1")%(float(r.ra),float(r.dec),5/3600)
            rows=parse_csv(post_tap(GAIA,q))
            if rows:
                b=min(rows,key=lambda z: sep_arcsec(r.ra,r.dec,z.get("ra",0),z.get("dec",0)))
                rec.update(gaia_status="HIT",gaia_source_id=b.get("source_id",""),gaia_g=b.get("phot_g_mean_mag",""),
                           gaia_sep=sep_arcsec(r.ra,r.dec,b.get("ra",0),b.get("dec",0)),gaia_varflag=b.get("phot_variable_flag",""))
            else: rec["gaia_status"]="NO_HIT"
        except Exception as e: rec["gaia_status"]="NOT_CHECKED"; rec["gaia_err"]=repr(e)[:200]
    # SIMBAD 5 arcsec
    rec.update(simbad_status="NOT_CHECKED",simbad_main_id="",simbad_otype="",simbad_sep=np.nan)
    if sim_canary.startswith("OK"):
        try:
            q=("SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT("+Qc+"ICRS"+Qc+", ra, dec), CIRCLE("+Qc+"ICRS"+Qc+", %.6f, %.6f, %.6f)) = 1")%(float(r.ra),float(r.dec),5/3600)
            rows=parse_csv(post_tap(SIM,q))
            if rows:
                b=min(rows,key=lambda z: sep_arcsec(r.ra,r.dec,z.get("ra",0),z.get("dec",0)))
                rec.update(simbad_status="HIT",simbad_main_id=b.get("main_id",""),simbad_otype=b.get("otype",""),
                           simbad_sep=sep_arcsec(r.ra,r.dec,b.get("ra",0),b.get("dec",0)))
            else: rec["simbad_status"]="NO_HIT"
        except Exception as e: rec["simbad_status"]="NOT_CHECKED"; rec["simbad_err"]=repr(e)[:200]
    # Skydex match.py 5 arcsec
    rec.update(skydex_status="NOT_CHECKED",skydex_raw="")
    try:
        cp=subprocess.run([".venv/bin/python","code/skydex/match.py",str(float(r.ra)),str(float(r.dec)),"5"],
                          capture_output=True,text=True,timeout=120)
        rec["skydex_raw"]=(cp.stdout+cp.stderr)[:500].replace("\n"," | ")
        rec["skydex_status"]="HIT" if ("MATCH" in cp.stdout.upper() or "finding" in cp.stdout.lower()) and "no match" not in cp.stdout.lower() else ("NO_HIT" if cp.returncode==0 else "NOT_CHECKED")
        if cp.returncode!=0: rec["skydex_status"]="NOT_CHECKED"
    except Exception as e: rec["skydex_raw"]=repr(e)[:300]
    out.append(rec); log(f"ti{rec['ti']} gaia={rec['gaia_status']} simbad={rec['simbad_status']}/{rec['simbad_main_id']} skydex={rec['skydex_status']}")
D=pd.DataFrame(out); D.to_csv(OUT+"/dispositions.csv",index=False)
open(OUT+"/catalogue_canaries.txt","w").write("date 2026-12-13\nGAIA canary: %s\nSIMBAD canary: %s\n"%(gaia_canary,sim_canary))
log("CATALOGUES DONE")
