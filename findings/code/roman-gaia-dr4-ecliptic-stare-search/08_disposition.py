import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, subprocess, datetime
import numpy as np, pandas as pd, requests

W="work/muse_gaiadr4ecliptic"; OUT=f"{W}/disp"; os.makedirs(OUT,exist_ok=True)
logf=open(f"{W}/disposition_log.txt","w")
def logmsg(s):
    print(s,flush=True); logf.write(s+"\n"); logf.flush()

S=pd.read_csv(f"{W}/headline_shortlist.csv")
logmsg(f"shortlist {len(S)}")
try:
    P=pd.read_csv(f"{W}/pixel_results.csv")
except Exception:
    P=pd.DataFrame()
pix={}
if len(P):
    for _,r in P.iterrows():
        pix[(str(r.category),int(r.gaia_source_id))]=r

# --- Skydex match.py (existing index, not rebuilt by this agent)
sky_csv=f"{W}/skydex_matches.csv"
cmd=[".venv/bin/python","code/skydex/match.py","--csv",f"{W}/headline_shortlist.csv","--ra-col","roman_ra","--dec-col","roman_dec","--id-col","gaia_source_id","--radius","10","--out",sky_csv]
logmsg("SKYDEX CMD "+" ".join(cmd))
try:
    res=subprocess.run(cmd,capture_output=True,text=True,timeout=600)
    logmsg(f"skydex exit={res.returncode} stdout_tail={res.stdout[-2000:]!r} stderr={res.stderr[-1000:]!r}")
except Exception as e:
    logmsg(f"skydex FAILED {e!r}")
sky={}
if os.path.exists(sky_csv):
    try:
        SK=pd.read_csv(sky_csv)
        logmsg(f"skydex rows {len(SK)} cols={list(SK.columns)}")
        # columns vary by match.py version; store raw and parse defensively in verdict step via file copy
        SK.to_csv(f"{OUT}/skydex_raw.csv",index=False)
        # try common column names
        idcol=[c for c in SK.columns if "id" in c.lower()][0] if len(SK.columns) else None
        sepcol=[c for c in SK.columns if "sep" in c.lower() or "dist" in c.lower()]
        for _,r in SK.iterrows():
            try: sid=int(float(r[idcol]))
            except Exception: continue
            sep=float(r[sepcol[0]]) if sepcol else np.nan
            if sid not in sky or sep<sky[sid][0]:
                sky[sid]=(sep, str(r.to_dict()))
    except Exception as e:
        logmsg(f"skydex parse failed {e!r}")

# --- SIMBAD TAP fresh cones, canary first (Sirius)
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
HDR={"User-Agent":"sky-gaiadr4ecliptic/1.0 read-only TAP"}
def simtap(name,ra,dec,radius_arcsec=10.0,tries=2):
    cf=f"{OUT}/{name}.csv"
    if os.path.exists(cf):
        try: return pd.read_csv(cf)
        except Exception: pass
    rad=radius_arcsec/3600.0
    adql=(f"SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{float(ra):.6f},{float(dec):.6f}))*3600 AS sep_arcsec "
          f"FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(ra):.6f},{float(dec):.6f},{rad:.6f})) ORDER BY sep_arcsec")
    open(f"{OUT}/{name}.adql.txt","w").write(adql+"\n")
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=90)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                logmsg(f"{name} FAILED HTTP {r.status_code} head={r.text[:200]!r}"); time.sleep(3); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(cf,index=False)
            logmsg(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            logmsg(f"{name} FAILED {e!r}"); time.sleep(3)
    return None

can=simtap("simbad_canary_sirius",101.287,-16.716,10)
canok=can is not None and len(can)>=1 and can.main_id.astype(str).str.contains("Sirius|alf CMa|.*CMa.*",regex=True).any()
logmsg(f"SIMBAD CANARY Sirius pass={canok} n={None if can is None else len(can)} ids={[] if can is None else can.main_id.tolist()[:3]}")
if not canok:
    # second canary try Algol field object
    can2=simtap("simbad_canary_algol",46.196,40.956,10)
    canok=can2 is not None and len(can2)>=1
    logmsg(f"SIMBAD CANARY2 Algol-field pass={canok} n={None if can2 is None else len(can2)}")

rows=[]
for _,r in S.iterrows():
    sid=int(r.gaia_source_id); cat=str(r.category); field=str(r.field)
    sim=None; sim_verdict="NOT CHECKED (SIMBAD canary failed)"
    if canok:
        df=simtap(f"simbad_{sid}", float(r.roman_ra), float(r.roman_dec), 10)
        if df is None:
            sim_verdict="NOT CHECKED (SIMBAD query failed)"
        elif len(df)==0:
            sim_verdict="no SIMBAD within 10as"
        else:
            sim=df.sort_values("sep_arcsec").iloc[0]
            sim_verdict=f"nearest {sim.main_id} ({sim.otype}) sep {float(sim.sep_arcsec):.2f}as"
    sky_sep=np.nan; sky_hit=False
    if sid in sky:
        sky_sep,sky_raw=sky[sid]; sky_hit=np.isfinite(sky_sep) and sky_sep<=5.0
    prow=pix.get((cat,sid))
    pixel=str(prow.pixel) if prow is not None and "pixel" in prow else "not pixel-triggered"
    latent=str(prow.latent) if prow is not None and "latent" in prow else "not pixel-triggered"
    mover=bool(r.mover_excl) if "mover_excl" in r and pd.notna(r.mover_excl) else False
    # verdict precedence (frozen RULES s5/s7)
    if mover:
        verdict="mover-suspect-excluded"
    elif pixel.startswith("FAIL"):
        verdict="artefact/blend-suspect"
    elif sim is not None and isinstance(sim,pd.Series) and float(sim.sep_arcsec)<=2.0:
        verdict=f"known-match SIMBAD {sim.main_id}"
    elif sky_hit:
        verdict="known-match Skydex <=5as"
    elif cat=="A_dr4only" and pixel.startswith("PASS"):
        verdict="UNKNOWN-candidate (DR4-only, Roman pixel-verified)"
    elif cat=="B_vari":
        # suggestive flag lives in vari_characterized; check by sid
        verdict="DR4-vari Roman-characterized (see vari table)"
    elif cat=="C_highpm" and pixel.startswith("PASS"):
        verdict="Gaia-known high-PM star, Roman listing (not a new-object claim)"
    elif pixel.startswith("not checked") or pixel.startswith("not pixel"):
        verdict="candidate-not-claimed (pixel not checked)"
    else:
        verdict="unconfirmed"
    rows.append(dict(category=cat, field=field, gaia_source_id=sid, roman_rid=int(r.roman_rid),
        roman_ra=float(r.roman_ra), roman_dec=float(r.roman_dec), phot_g=float(r.phot_g),
        sep_arcsec=float(r.sep_arcsec), rank_score=float(r.rank_score) if pd.notna(r.get("rank_score",np.nan)) else np.nan,
        pm_tot=float(r.pm_tot) if "pm_tot" in r and pd.notna(r.pm_tot) else np.nan,
        plx_sn=float(r.plx_sn) if "plx_sn" in r and pd.notna(r.plx_sn) else np.nan,
        tracklet_minsep=float(r.tracklet_minsep) if pd.notna(r.get("tracklet_minsep",np.nan)) else np.nan,
        mover_excl=mover, pixel=pixel, latent=latent,
        simbad_verdict=sim_verdict, skydex_sep=sky_sep, skydex_hit5=sky_hit, verdict=verdict))

D=pd.DataFrame(rows)
# B suggestive upgrade: merge roman_suggestive from vari_characterized
try:
    Bc=pd.read_csv(f"{W}/vari_characterized.csv")
    sugg={int(x):bool(y) for x,y in zip(Bc.gaia_source_id, Bc.roman_suggestive)}
    mask=D.category=="B_vari"
    D.loc[mask,"roman_suggestive"]=D.loc[mask,"gaia_source_id"].map(lambda x: sugg.get(int(x),False))
    def bverdict(r):
        if r.verdict.startswith("mover") or r.verdict.startswith("artefact") or r.verdict.startswith("known-match"): return r.verdict
        if bool(r.get("roman_suggestive",False)) and str(r.pixel).startswith("PASS"):
            return "UNKNOWN-candidate (DR4 vari, Roman-suggestive, pixel-verified)"
        if bool(r.get("roman_suggestive",False)):
            return "candidate-not-claimed (DR4 vari Roman-suggestive, pixel not passed)"
        return "DR4-vari Roman-unconfirmed at stated sensitivity"
    D.loc[mask,"verdict"]=D[mask].apply(bverdict,axis=1)
except Exception as e:
    logmsg(f"B suggestive merge failed {e!r}")
D.to_csv(f"{W}/dispositioned_shortlist.csv", index=False)
logmsg(f"verdicts {D.verdict.value_counts().to_dict() if len(D) else {}}")
print(D.to_string() if len(D) else "empty", flush=True)
logmsg("DISPOSITION DONE")
