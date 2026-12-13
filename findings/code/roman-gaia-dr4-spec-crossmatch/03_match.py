import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# A/B/B2 verdicts vs DR4 spec tables (frozen RULES + A1). Reads cached cone/box CSVs only; no TAP here.
import re, math, glob
import pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4spec/raw"); OUT=os.path.join(ROOT,"work/muse_gaia4spec")
def sep_as(ra1,dec1,ra2,dec2):
    ddec=(dec1-dec2)*3600.0; dra=(ra1-ra2)*3600.0*math.cos(math.radians((dec1+dec2)/2))
    return math.hypot(dra,ddec)
def load(p):
    if not os.path.exists(p): return None
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return None
def propagate(df,dt=10.8):
    # returns ra,dec arrays propagated if |pm|>10 mas/yr (columns pmra/pmdec may be absent)
    ra=df["ra"].to_numpy(float).copy(); dec=df["dec"].to_numpy(float).copy(); flag=np.zeros(len(df),dtype=bool)
    if "pmra" in df and "pmdec" in df:
        pmra=pd.to_numeric(df["pmra"],errors="coerce").fillna(0).to_numpy(float); pmdec=pd.to_numeric(df["pmdec"],errors="coerce").fillna(0).to_numpy(float)
        m=(np.abs(pmra)>10)|(np.abs(pmdec)>10)
        if m.any():
            dec[m]+= (pmdec[m]*dt/1000.0)/3600.0
            ra[m]+= (pmra[m]*dt/1000.0)/3600.0/np.cos(np.radians(dec[m]))
            flag[m]=True
    return ra,dec,flag
def nearest(df,ra,dec):
    if df is None or len(df)==0: return None
    pra,pdec,flag=propagate(df)
    seps=[sep_as(r,d,ra,dec) for r,d in zip(pra,pdec)]
    i=int(np.argmin(seps)); row=df.iloc[i].to_dict(); row["_sep"]=seps[i]; row["_propagated"]=bool(flag[i]); return row

# --- target lists ---
targets=[]
A=pd.read_csv(os.path.join(ROOT,"work/muse_linesynth/joint_catalog.csv"))
def branches(ev,tent):
    ev=str(ev); out=[]
    for pat in [r"Ha\)?\s*=\s*([0-9.]+)",r"OIII\]5007\)?\s*=\s*([0-9.]+)",r"z\(Ha\)=\s*([0-9.]+)",r"5007\)=\s*([0-9.]+)",r"z~([0-9.]+)"]:
        for m in re.findall(pat,ev):
            try: out.append(float(m))
            except: pass
    # dedup preserve
    seen=[]; 
    for x in out:
        if not any(abs(x-y)<1e-9 for y in seen): seen.append(x)
    return seen
for _,r in A.iterrows():
    targets.append(dict(list="A",id=str(r.cid),ra=float(r.ra),dec=float(r.dec),parent=str(r.joint_verdict),branches=branches(r.id_evidence,r.tentative_id),box="pfac1084"))
B=[("B01",262.722032,73.269039),("B02",263.436398,73.139771),("B03",263.648652,72.905626),("B04",263.733944,72.830769),("B05",263.763170,73.238024),("B06",264.471109,72.836680),("B07",264.576706,73.436100),("B08",265.465982,73.342036),("B09",265.691478,72.911537),("B10",265.806330,73.122971)]
for cid,ra,dec in B: targets.append(dict(list="B",id=cid,ra=ra,dec=dec,parent="PR745 1084 pixel passer (colours only)"+(" [B01: suspect saturated flag inherited]" if cid=="B01" else ""),branches=[],box="pfac1084"))
rc=pd.read_csv(os.path.join(ROOT,"work/muse_redcompact/pixel_passed_unique.csv"),usecols=["cid","prog","ra","dec"])
km={}
try:
    k=pd.read_csv(os.path.join(ROOT,"work/muse_redcompact/known_matches.csv"))
    for _,r in k.iterrows(): km[(round(float(r.ra),5),round(float(r.dec),5))]=r
except Exception: pass
b2=rc[rc.prog==1049].drop_duplicates(subset=["ra","dec"]).reset_index(drop=True)
for _,r in b2.iterrows():
    zlist=[]
    kr=km.get((round(float(r.ra),5),round(float(r.dec),5)))
    if kr is not None:
        for c in ["simbad","ned"]:
            for m in re.findall(r"z\s*=\s*([0-9.]+)",str(kr.get(c,""))):
                try: zlist.append(float(m))
                except: pass
    targets.append(dict(list="B2",id=str(r.cid),ra=float(r.ra),dec=float(r.dec),parent="PR745 1049 known COSMOS2015 galaxy",branches=zlist if zlist else [0.26,0.74],box="cosmos1049",branch_is_range=(len(zlist)==0)))

# box-level supporting tables (loaded once)
boxdata={}
for box in ("pfac1084","cosmos1049","edfs1062"):
    boxdata[box]={}
    for kind in ("gumgalaxy","gumqso","apclass","gravlens","galaxy","qso","variagn"):
        # foot files from 02 (galaxy/qso may be absent=timeout) and 02b gum/apclass/gravlens
        df=load(os.path.join(RAW,f"foot_{box}_{kind}.csv"))
        if df is not None: boxdata[box][kind]=df
# tile PFAC galaxy/qso (list C accumulation + fallback for A/B nearest within tiles) merged dedup
for kind,pat in (("galaxy","tile_pfac_gal_*.csv"),("qso","tile_pfac_qso_*.csv")):
    parts=[load(p) for p in sorted(glob.glob(os.path.join(RAW,pat)))]
    parts=[p for p in parts if p is not None and len(p)]
    if parts:
        m=pd.concat(parts).drop_duplicates(subset=["source_id"])
        boxdata["pfac1084"][kind]=m if kind not in boxdata["pfac1084"] else pd.concat([boxdata["pfac1084"][kind],m]).drop_duplicates(subset=["source_id"])

def cone_df(lst,cid,kind):
    safe=re.sub(r"[^A-Za-z0-9_.-]","_",cid)
    # 02b naming: cone_A_pfac_004661_gal70 ; B ids B01.. ; B2 cid contains underscores fine
    for cand in [f"cone_{lst}_{safe}_{kind}70.csv", f"cone_{lst}_{safe}_{'gal' if kind=='galaxy' else 'qso'}70.csv"]:
        df=load(os.path.join(RAW,cand))
        if df is not None: return df
    return None

rows=[]; shift_counts={("A","dec"):0,("A","ra"):0,("B","dec"):0,("B","ra"):0,("B2","dec"):0,("B2","ra"):0}
ring_notes=[]
for t in targets:
    lst,cid,ra,dec,box=t["list"],t["id"],t["ra"],t["dec"],t["box"]
    gal=cone_df(lst,cid,"galaxy"); qso=cone_df(lst,cid,"qso")
    tap_gal = gal is not None; tap_qso = qso is not None
    # fallback/augment with box+tile data restricted to 70arcsec handled by nearest() over whole box (nearest overall is fine: if nearest box row >70 it just won't match 2")
    gal_all = gal
    if box in boxdata and "galaxy" in boxdata[box]:
        gal_all = boxdata[box]["galaxy"] if gal is None else pd.concat([gal,boxdata[box]["galaxy"]]).drop_duplicates(subset=["source_id"])
    qso_all = qso
    if box in boxdata and "qso" in boxdata[box]:
        qso_all = boxdata[box]["qso"] if qso is None else pd.concat([qso,boxdata[box]["qso"]]).drop_duplicates(subset=["source_id"])
    gumgal=boxdata.get(box,{}).get("gumgalaxy"); gumqso=boxdata.get(box,{}).get("gumqso")
    ap=boxdata.get(box,{}).get("apclass"); gl=boxdata.get(box,{}).get("gravlens")
    n_gal=nearest(gal_all,ra,dec) if gal_all is not None else None
    n_qso=nearest(qso_all,ra,dec) if qso_all is not None else None
    n_gg=nearest(gumgal,ra,dec) if gumgal is not None else None
    n_gq=nearest(gumqso,ra,dec) if gumqso is not None else None
    n_gl=nearest(gl,ra,dec) if gl is not None else None
    n_ap=nearest(ap,ra,dec) if ap is not None else None
    def within(n,r=1.0): return n is not None and n["_sep"]<=r
    entries=[]
    if within(n_gal): entries.append(("GALAXY-galaxy_candidates",n_gal))
    if within(n_qso): entries.append(("QSO-qso_candidates",n_qso))
    if within(n_gg): entries.append(("GALAXY-gum_galaxy",n_gg))
    if within(n_gq): entries.append(("QSO-gum_qso",n_gq))
    # ring 1-2
    ring=[]
    for nm,n in (("galaxy",n_gal),("qso",n_qso),("gumgal",n_gg),("gumqso",n_gq)):
        if n is not None and 1.0<n["_sep"]<=2.0: ring.append(f"{nm}@{n['_sep']:.2f}as id={n.get('source_id')}")
    # class/z
    dr4class="NONE"; zdr4=np.nan; zlo=np.nan; zhi=np.nan; sid=""; sep1=np.nan; tables_found=";".join(e[0] for e in entries)
    pg=np.nan; pq=np.nan
    if n_gal is not None and "classprob_dsc_combmod_galaxy" in n_gal: pg=float(pd.to_numeric(pd.Series([n_gal.get("classprob_dsc_combmod_galaxy")]),errors="coerce").iloc[0]) if pd.notna(n_gal.get("classprob_dsc_combmod_galaxy")) else np.nan
    if n_qso is not None and "classprob_dsc_combmod_quasar" in n_qso: pq=float(pd.to_numeric(pd.Series([n_qso.get("classprob_dsc_combmod_quasar")]),errors="coerce").iloc[0]) if pd.notna(n_qso.get("classprob_dsc_combmod_quasar")) else np.nan
    def gv(row,col):
        v=row.get(col,np.nan)
        try: return float(v)
        except: return np.nan
    if entries:
        kinds=[e[0].split("-")[0] for e in entries]
        if "GALAXY" in kinds and "QSO" in kinds:
            # compare probs if available
            if pd.notna(pg) and pd.notna(pq) and abs(pg-pq)<=0.1: dr4class="AMBIG"
            elif pd.notna(pq) and pd.notna(pg): dr4class="QSO" if pq>=pg else "GALAXY"
            else: dr4class="AMBIG"
        elif "QSO" in kinds: dr4class="QSO"
        else: dr4class="GALAXY"
        # choose row for z/sid/sep: prefer winning class table, else first entry
        chosen=None
        pref = "QSO" if dr4class in ("QSO","AMBIG") else "GALAXY"
        for nm,row in entries:
            if nm.startswith(pref): chosen=row; break
        if chosen is None: chosen=entries[0][1]
        sid=str(chosen.get("source_id","")); sep1=float(chosen["_sep"])
        if dr4class=="GALAXY":
            zdr4=gv(chosen,"redshift_ugc") if "redshift_ugc" in chosen else gv(chosen,"redshift")
            zlo=gv(chosen,"redshift_ugc_lower"); zhi=gv(chosen,"redshift_ugc_upper")
        elif dr4class in ("QSO","AMBIG"):
            zdr4=gv(chosen,"redshift_qsoc") if "redshift_qsoc" in chosen else gv(chosen,"redshift")
            if not pd.notna(zdr4):
                # AMBIG fallback to galaxy ugc
                for nm,row in entries:
                    if nm.startswith("GALAXY"): zdr4=gv(row,"redshift_ugc") if "redshift_ugc" in row else gv(row,"redshift"); break
            zlo=gv(chosen,"redshift_qsoc_lower"); zhi=gv(chosen,"redshift_qsoc_upper")
    ap_star=np.nan; ap_gal=np.nan; ap_qso=np.nan; ap_sep=np.nan; ap_label=""
    if n_ap is not None:
        ap_sep=float(n_ap["_sep"]); ap_star=gv(n_ap,"classprob_dsc_combmod_star"); ap_gal=gv(n_ap,"classprob_dsc_combmod_galaxy"); ap_qso=gv(n_ap,"classprob_dsc_combmod_quasar"); ap_label=str(n_ap.get("classlabel_dsc_joint",""))
    stellar = (n_ap is not None and ap_sep<=1.0 and pd.notna(ap_star) and ap_star>0.9 and (not pd.notna(ap_gal) or ap_gal<0.1) and (not pd.notna(ap_qso) or ap_qso<0.1) and not entries)
    # verdict
    br=t["branches"]
    if tap_gal or tap_qso or gal_all is not None or qso_all is not None:
        tap_status=("both" if (tap_gal and tap_qso) else ("gal_only_cone" if tap_gal else ("qso_only_cone" if tap_qso else "box/tile_only")))
    else: tap_status="NOT-CHECKED"
    if entries:
        if pd.notna(zdr4) and br:
            agree=any(abs(zdr4-b)<=max(0.10,0.15*(1+b)) for b in br)
            if lst=="B2" and t.get("branch_is_range"): agree = (br[0]-0.15*(1+br[0])<=zdr4<=br[1]+0.15*(1+br[1]))
            verdict=(f"CONFIRM-{dr4class}" if agree else f"CONTRADICT-{dr4class}-z")
        elif pd.notna(zdr4):
            verdict=f"CONFIRM-{dr4class}"
        else:
            verdict=f"CONFIRM-{dr4class}-NOZ"
    elif stellar:
        verdict="CONFIRM-STELLAR" if lst=="B" else "CONTRADICT-STELLAR"
        dr4class="STELLAR"
    elif tap_status=="NOT-CHECKED" and gumgal is None and gumqso is None:
        verdict="NOT-CHECKED"
    else:
        verdict="NO-DR4-ENTRY"
    # shifted controls using same cached rows (gal+qso+gum merged nearest spec)
    for mode in ("dec","ra"):
        if mode=="dec": sra,sdec=ra,dec+60/3600
        else: sra,sdec=ra+ (60/3600)/math.cos(math.radians(dec)), dec
        hits=False
        for df_ in (gal_all,qso_all,gumgal,gumqso):
            n=nearest(df_,sra,sdec) if df_ is not None else None
            if n is not None and n["_sep"]<=1.0: hits=True; break
        if hits: shift_counts[(lst,mode)]+=1
    gl_note=""
    if n_gl is not None and n_gl["_sep"]<=1.0: gl_note=f"gravlens ugc={gv(n_gl,'redshift_ugc')} qsoc={gv(n_gl,'redshift_qsoc')} sep={n_gl['_sep']:.2f}"
    if ring: ring_notes.append(f"{lst} {cid}: "+"; ".join(ring))
    rows.append(dict(list=lst,id=cid,ra=ra,dec=dec,parent=t["parent"],roman_branches=";".join(str(x) for x in br),dr4_class=dr4class,dr4_z=zdr4,dr4_z_lower=zlo,dr4_z_upper=zhi,dr4_source_id=sid,sep_arcsec=sep1,tables_found=tables_found,prob_galaxy=pg,prob_quasar=pq,apclass_star=ap_star,apclass_galaxy=ap_gal,apclass_quasar=ap_qso,apclass_sep=ap_sep,apclass_label=ap_label,gravlens=gl_note,ring_1_2as="; ".join(ring),tap_status=tap_status,verdict=verdict))
out=pd.DataFrame(rows); out.to_csv(os.path.join(OUT,"verdicts_AB.csv"),index=False)
# sanity known pair
a1=A.set_index("cid")
s=sep_as(float(a1.loc["pfac_004661","ra"]),float(a1.loc["pfac_004661","dec"]),float(a1.loc["pfac_001139","ra"]),float(a1.loc["pfac_001139","dec"]))
lines=[]
lines.append(f"known pair 004661-001139 sep={s:.1f} arcsec (expect ~788)")
for lst in ("A","B","B2"):
    sub=out[out.list==lst]
    real1=int(((sub.sep_arcsec.notna())&(sub.sep_arcsec<=1.0)).sum())
    lines.append(f"LIST {lst} n={len(sub)} spec-entry<=1as={real1} shifted_dec60=+ {shift_counts[(lst,'dec')]} shifted_ra60={shift_counts[(lst,'ra')]}")
    for v,c in sub.verdict.value_counts().sort_index().items(): lines.append(f"  {v}: {c}")
for n in ring_notes: lines.append("RING "+n)
lines.append("Per-object:")
for _,r in out.iterrows():
    lines.append(f"{r.list} {r.id} ra={r.ra:.6f} dec={r.dec:+.6f} parent={r.parent} branches={r.roman_branches} DR4class={r.dr4_class} z={r.dr4_z} sid={r.dr4_source_id} sep={r.sep_arcsec} tables={r.tables_found} apstar={r.apclass_star} tap={r.tap_status} verdict={r.verdict} ring={r.ring_1_2as} gravlens={r.gravlens}")
open(os.path.join(OUT,"verdicts_summary.txt"),"w").write("\n".join(lines)+"\n")
print("\n".join(lines[:60]))
