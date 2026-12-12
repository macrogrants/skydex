import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, hashlib
def md5(p):
    h=hashlib.md5()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
def sep(r1,d1,r2,d2): return float(np.hypot((r1-r2)*np.cos(np.radians(d1)),d1-d2)*3600.0)
def sn_at(lam,sn,lo,win):
    k=np.abs(lam-lo)<=win
    if not k.sum() or not np.isfinite(sn[k]).any(): return np.nan,np.nan
    i=np.nanargmax(sn[k]); return float(sn[k][i]), float(lam[k][i])

F=pd.read_csv("work/muse_grism/final_passers_table.csv")            # 23 wave-1 passers
C=pd.read_csv("work/muse_prism/confirmation18.csv")                 # 18 prism verdicts (win12)
PIX=pd.read_csv("work/muse_prism/pixel18.csv").set_index("cid")
SA=pd.read_csv("work/muse_prism/search_all.csv",low_memory=False).set_index("cid")
SV=pd.read_csv("work/muse_prism/search_passers_vetted.csv",low_memory=False).set_index("cid")
GM=pd.read_csv("work/muse_grism/candidates_all_merged.csv",low_memory=False).set_index("cid")
COV=pd.read_csv("work/muse_grism/spec/coverage_cand_all.csv",low_memory=False)
ALLB=pd.read_csv("work/muse_grism/spec/objects_cand_allbright.csv").set_index("cid")
DESI=pd.read_csv("work/muse_grism/spec/objects_desi.csv")
CAT18=pd.read_csv("work/muse_prism/catalogue_checks18.csv").set_index("cid")
CAT8=pd.read_csv("work/muse_prism/catalogue_checks_new8.csv").set_index("cid")
CAT52=pd.read_csv("work/muse_linesynth/catalogue_052727.csv").set_index("cid")
NOV=pd.read_csv("work/muse_grism/passers_novelty.csv").set_index("cid")
SEC=pd.read_csv("work/muse_linesynth/grism_secondary_sn.csv").set_index("cid")
CL=pd.read_csv("work/muse_grism/candidate_lines.csv")
def latent(path):
    d=pd.read_csv(path,low_memory=False); out={}
    for cid,g in d.groupby("cid"):
        hits=int(((g.n_saturated_7x7>0)|(g.brightest_ab_within6<18)).sum())
        out[cid]=(len(g),hits)
    return out
LAT_G=latent("work/muse_grism/latent_all.csv")
LAT_P={}; LAT_P.update(latent("work/muse_prism/latent_check18.csv")); LAT_P.update(latent("work/muse_prism/latent_check_new8.csv"))

provs=[]
for p in ["work/muse_grism/final_passers_table.csv","work/muse_prism/confirmation18.csv","work/muse_prism/search_passers_vetted.csv","work/muse_grism/candidates_all_merged.csv"]:
    provs.append(f"{p} md5={md5(p)}")

# sanity: known pair separation (004661 vs 001139) and cross-wave position agreement for the 18
rA=F[F.cid=="pfac_004661"].iloc[0]; rB=F[F.cid=="pfac_001139"].iloc[0]
sanity_sep=sep(rA.ra,rA.dec,rB.ra,rB.dec)
cross=[]
for _,r in C.iterrows():
    g=F[F.cid==r.cid].iloc[0]; cross.append(sep(r.ra,r.dec,g.ra,g.dec))
sanity=f"known-pair sanity sep(004661,001139)={sanity_sep:.1f} arcsec (expect ~790 from components); cross-wave cid position agreement for 18: max sep={max(cross):.4f} arcsec"
print(sanity)

def desi_match(ra,dec):
    d=np.hypot((DESI.ra.values-ra)*np.cos(np.radians(dec)),DESI.dec.values-dec)*3600
    k=int(np.argmin(d)); return (f"{DESI.cid.values[k]} sep={d[k]:.1f}arcsec" if d[k]<10 else ""), float(d[k])
def stack_sn(cid,lo,win):
    f=f"work/muse_grism/spec/stack/GRISM_{cid}.npz"
    if not os.path.exists(f): return np.nan,np.nan
    z=np.load(f,allow_pickle=False); lam=z["lam"]
    sn=np.where(z["sigma"]>0,z["flux"]/z["sigma"],np.nan)
    return sn_at(lam,sn,lo,win)

rows=[]
E18=F[F.verdict=="pass"].cid.tolist()
EXCL={"pfac_036296":"PIXEL-REJECT","pfac_004970":"PIXEL-REJECT","pfac_003398":"KNOWN-SIMBAD","pfac_011820":"CONTROL-SAMPLE","pfac_011833":"CONTROL-SAMPLE"}
NEW7=["pfac_030798","pfac_032485","pfac_033626","prism_022898","prism_043865","prism_065465","prism_079687"]
# prism_* -> grism allbright pfac id by position (verified in explore2, recomputed here)
def grism_match(ra,dec):
    d=np.hypot((ALLB.ra.values-ra)*np.cos(np.radians(dec)),ALLB.dec.values-dec)*3600
    k=int(np.argmin(d)); return ALLB.index[k], float(d[k])

for cid in E18:
    g=F[F.cid==cid].iloc[0]; c=C[C.cid==cid].iloc[0]
    pv=c.verdict; snp=c.sn_peak; ratio=c.ratio_p_g
    off=(c.lam_peak_prism-c.lam_grism) if pd.notna(c.lam_peak_prism) else np.nan
    knot=PIX.loc[cid,"knot_offset_px"] if cid in PIX.index else np.nan
    if pv=="REFUTED": jv="CONTRADICTED"
    elif pv=="INDETERMINATE": jv="INDETERMINATE-NO-COVERAGE" if pd.isna(snp) else "INDETERMINATE-MARGINAL"
    elif pv=="CONTAMINATED":
        jv="CONTAMINATED-LINED" if (pd.notna(snp) and snp>=5 and pd.notna(knot) and abs(knot)<=6) else "CONTAMINATED-NOLINE"
    elif pv=="CONFIRMED":
        jv="CONFIRMED-CLEAN" if (pd.notna(ratio) and 0.25<=ratio<=4) else "CONFIRMED-DISCREPANT"
    else: jv="?"
    # identification evidence (grism second lines; wave-1 S7: >=2 lines SN>=3, or PR726-stated doublet)
    ev=""; tid="undetermined (single line)"
    lam=float(g.lam_nm)
    zHA=lam/656.28-1; zO3=lam/500.69-1
    s=SEC.loc[cid] if cid in SEC.index else None
    if cid=="pfac_032769" and s is not None:
        tid="TENTATIVE-Halpha"; ev=f"grism: [OIII]5007 companion at same z: SN10={s.HA_OIII5007_sn10:.1f} at {s.HA_OIII5007_lam10:.0f}nm (pred {500.69*(1+zHA):.0f}nm); PR726 z~1.55"
    elif cid=="pfac_026233":
        tid="TENTATIVE-[OIII]5007 (WITHDRAWN jointly)"; ev="grism candidate_lines peak 1364nm SN24.2 vs [OIII]4959 pred 1368nm at z_OIII=1.76 (PR726 doublet); prism REFUTED -> id withdrawn"
    elif cid=="pfac_030258":
        tid="undetermined (not retained)"; ev="PR726: [OIII]4959 companion separation matches at z_OIII=1.08, but doublet separation only ~10nm (unresolved in grism box/prism); prism CONTAMINATED-NOLINE (SN0.3) -> not retained"
    else:
        bits=[]
        if s is not None:
            if pd.notna(s.HA_OIII5007_sn10) and s.HA_OIII5007_sn10>=3: bits.append(f"HA-hyp [OIII]5007 SN10={s.HA_OIII5007_sn10:.1f}@{s.HA_OIII5007_lam10:.0f}")
            if pd.notna(s.OIII_Hb_sn10) and s.OIII_Hb_sn10>=3: bits.append(f"OIII-hyp Hb SN10={s.OIII_Hb_sn10:.1f}")
        ev=f"single grism line; no PR726 second-line pair >=5sigma; z if Ha={zHA:.2f}, if [OIII]5007={zO3:.2f}"+(("; marginal companions: "+"; ".join(bits)) if bits else "; no companion SN>=3 (well-separated windows)")
        if jv=="CONTRADICTED": tid="withdrawn (feature contradicted)"
    if jv.startswith("CONFIRMED-DISCREPANT"):
        ev+=f"; DISCREPANT prism/grism ratio {ratio:.2f} (outside [0.25,4]) - id not strengthened"
    if jv=="CONTAMINATED-LINED":
        ev+="; feature in both modes but prism cmag/fnu cut failed - id tentative only"
    latg=LAT_G.get(cid); latp=LAT_P.get(cid)
    rows.append(dict(cid=cid,group="wave1_18",ra=g.ra,dec=g.dec,m_f158=g.m_f158,
        grism_lam=g.lam_nm,grism_flux=g.line_flux_1e17,grism_max_sn=g.max_sn,grism_n=int(g.n_frames),grism_parent="pass(PR726)",
        prism_lam=c.lam_peak_prism,prism_flux=c.flux_prism_1e17,prism_sn=snp,prism_parent=pv,prism_tol=c.tol_nm,
        lam_offset=off,ratio_p_g=ratio,joint_verdict=jv,grism_substatus="",prism_substatus=f"prism reason: {c.reason}",
        tentative_id=tid,id_evidence=ev,
        prism_flux_at=c.flux_at_1e17,prism_sigma_exp=c.sigma_exp_1e17,prism_expected_sn=c.expected_sn,
        latent_grism=(f"run {latg[0]} pairs {latg[1]} hits PASS" if latg else "NOT-RUN"),
        latent_prism=(f"run {latp[0]} pairs {latp[1]} hits PASS" if latp else "NOT-RUN"),
        simbad=(CAT18.loc[cid,"simbad"] if cid in CAT18.index else NOV.loc[cid,"simbad"] if cid in NOV.index else ""),
        simbad_status=(CAT18.loc[cid,"simbad_status"] if cid in CAT18.index else "checked wave1 (passers_novelty)"),
        desi=desi_match(g.ra,g.dec)[0]))

for cid,reason in EXCL.items():
    g=F[F.cid==cid].iloc[0]
    if cid in SV.index:
        s=SV.loc[cid]; psub=f"prism search row: lam={s.lam_max:.0f}nm max_sn={s.max_sn:.1f} loc={s['loc']:.2f} knot={s.knot_offset_px:.0f}px cmag_at={s.cmag_at} fnu={s.fnu_ratio_med:.2f}"
        plam,psn,pflux=s.lam_max,s.max_sn,s.line_flux_1e17
    elif cid in SA.index:
        s=SA.loc[cid]; psub=f"prism search row (fails frozen P5 cuts, not in vetted passers): lam={s.lam_max:.0f} max_sn={s.max_sn:.1f} cmag_at={s.cmag_at} fnu={s.fnu_ratio_med:.1f}"
        plam,psn,pflux=s.lam_max,s.max_sn,s.line_flux_1e17
    else:
        psub="no prism search row"; plam=psn=pflux=np.nan
    rows.append(dict(cid=cid,group="wave1_excluded5",ra=g.ra,dec=g.dec,m_f158=g.m_f158,
        grism_lam=g.lam_nm,grism_flux=g.line_flux_1e17,grism_max_sn=g.max_sn,grism_n=int(g.n_frames),grism_parent=g.verdict,
        prism_lam=plam,prism_flux=pflux,prism_sn=psn,prism_parent="search-row",prism_tol=(SV.loc[cid,"tol_nm"] if cid in SV.index else np.nan),
        lam_offset=(plam-g.lam_nm) if pd.notna(plam) else np.nan,ratio_p_g=np.nan,
        joint_verdict=f"JOINT-EXCLUDED-{reason}",grism_substatus=g.verdict,prism_substatus=psub,
        tentative_id="not assessed (excluded in wave 1)",id_evidence=g.verdict,
        prism_flux_at=np.nan,prism_sigma_exp=np.nan,prism_expected_sn=np.nan,
        latent_grism="NOT-RUN (not in wave-1 18)",latent_prism="NOT-RUN (not in wave-2 18/new8); no claim rests on it",
        simbad=(NOV.loc[cid,"simbad"] if cid in NOV.index and pd.notna(NOV.loc[cid,"simbad"]) else ""),
        simbad_status="checked wave1 SIMBAD cone (passers_novelty.csv)",desi=desi_match(g.ra,g.dec)[0]))

for cid in NEW7:
    s=SV.loc[cid]; plam=float(s.lam_max); tol=float(s.tol_nm)
    gid,gsep=grism_match(float(s.ra),float(s.dec))
    cov=COV[COV.cid==gid]
    cov_usable=int(cov.detector.isin(["WFI01","WFI02","WFI03"]).sum()) if len(cov) else 0
    if cid in GM.index:
        m=GM.loc[cid]
        sn10,lam10=stack_sn(cid,plam,10); sntol,lamtol=stack_sn(cid,plam,tol)
        sub="GRISM-BELOW-CUTS"
        det=f"grism stack exists (n={int(m.n_frames)}, max_sn={m.max_sn:.1f} at {m.lam_max:.0f}nm, cmag={m.cmag_at}, fnu={m.fnu_ratio_med:.2f}, h1={m.h1_sn:.1f} h2={m.h2_sn:.1f}); grism SN at prism lam +-10nm={sn10:.2f} (peak {lam10:.0f}nm), +-tol max={sntol:.1f}@{lamtol:.0f}nm; lam offset grismpeak-prism={m.lam_max-plam:+.0f}nm (tol {tol:.0f}nm)"
        glam,gflux,gmax,gn=float(m.lam_max),float(m.line_flux_1e17),float(m.max_sn),int(m.n_frames); gpar="stacked, fails S4"
    else:
        sub="GRISM-UNTESTED"
        det=f"no wave-1 grism stack (pfac-id {gid} by position sep={gsep:.2f}arcsec; not in >=8-frame sample/coverage_cand_all rows={len(cov)}, usable-det rows={cov_usable}); no cached-frame grism measurement exists in tables"
        glam=gflux=gmax=np.nan; gn=cov_usable; gpar="not stacked in wave 1"
    latp=LAT_P.get(cid)
    zHA=plam/656.28-1; zO3=plam/500.69-1
    rows.append(dict(cid=cid,group="prism_new7",ra=float(s.ra),dec=float(s.dec),m_f158=float(s.m_f158),
        grism_lam=glam,grism_flux=gflux,grism_max_sn=gmax,grism_n=gn,grism_parent=gpar,
        prism_lam=plam,prism_flux=float(s.line_flux_1e17),prism_sn=float(s.max_sn),prism_parent="new-candidate(PR763)",prism_tol=tol,
        lam_offset=(glam-plam) if pd.notna(glam) else np.nan,ratio_p_g=np.nan,
        joint_verdict=f"SINGLE-MODE-PRISM/{sub}",grism_substatus=det,prism_substatus=f"loc={s['loc']:.2f} knot={s.knot_offset_px:.0f}px (PR763 vetting pass)",
        tentative_id="undetermined (prism single feature)",
        id_evidence=f"no second line in either mode; if wavelength were grism-tight: z(Ha)={zHA:.2f} or z([OIII]5007)={zO3:.2f}; prism tol {tol:.0f}nm admits both - no redshift claimed",
        prism_flux_at=np.nan,prism_sigma_exp=float(s.sigma_1e17_at),prism_expected_sn=np.nan,
        latent_grism="NOT-RUN (no grism claim)",latent_prism=(f"run {latp[0]} pairs {latp[1]} hits PASS" if latp else "NOT-RUN"),
        simbad=(CAT8.loc[cid,"simbad"] if cid in CAT8.index else ""),simbad_status=(CAT8.loc[cid,"simbad_status"] if cid in CAT8.index else ""),
        desi=desi_match(float(s.ra),float(s.dec))[0]))

for cid,jv,note in [("prism_021570","KNOWN-FLAGGED","SIMBAD X-ray 1RXS J174235.2+731705"),
                    ("prism_052727","JOINT-REJECTED-ARTEFACT","wave-2: bright neighbouring trace ends at peak rows (cut inspection); cmag_knot=14.9")]:
    s=SV.loc[cid]; plam=float(s.lam_max)
    gid,gsep=grism_match(float(s.ra),float(s.dec)); cov=COV[COV.cid==gid]
    latp=LAT_P.get(cid)
    if cid=="prism_021570":
        simb=CAT8.loc[cid,"simbad"]; sstat=CAT8.loc[cid,"simbad_status"]
    else:
        simb=CAT52.loc[cid,"simbad"]; sstat=CAT52.loc[cid,"simbad_status"]
    rows.append(dict(cid=cid,group="prism_flagged_rejected",ra=float(s.ra),dec=float(s.dec),m_f158=float(s.m_f158),
        grism_lam=np.nan,grism_flux=np.nan,grism_max_sn=np.nan,grism_n=int(cov.detector.isin(["WFI01","WFI02","WFI03"]).sum()) if len(cov) else 0,grism_parent="not stacked in wave 1",
        prism_lam=plam,prism_flux=float(s.line_flux_1e17),prism_sn=float(s.max_sn),prism_parent="localisation survivor (PR763, not claimed)",prism_tol=float(s.tol_nm),
        lam_offset=np.nan,ratio_p_g=np.nan,joint_verdict=jv,
        grism_substatus=f"GRISM-UNTESTED: pfac-id {gid} sep={gsep:.2f}arcsec, coverage_cand_all rows={len(cov)}",
        prism_substatus=f"loc={s['loc']:.2f} knot={s.knot_offset_px:.0f}px; {note}",
        tentative_id="not assessed",id_evidence=note,
        prism_flux_at=np.nan,prism_sigma_exp=float(s.sigma_1e17_at),prism_expected_sn=np.nan,
        latent_grism="NOT-RUN (no grism claim)",latent_prism=(f"run {latp[0]} pairs {latp[1]} hits PASS" if latp else "NOT-RUN (rejected before latent stage; no claim rests on it)"),
        simbad=simb,simbad_status=sstat,desi=desi_match(float(s.ra),float(s.dec))[0]))

J=pd.DataFrame(rows)
assert len(J)==32 and J.cid.is_unique, J.cid.tolist()
J.to_csv("work/muse_linesynth/joint_catalog.csv",index=False)
vc=J.joint_verdict.value_counts()
lines=[sanity,"","Provenance: "+", ".join(provs),"","Joint verdict counts (32 objects):"]+[f"  {k}: {v}" for k,v in vc.items()]
lines+=[""]
g18=J[J.group=="wave1_18"]
lines.append(f"Wave-1 18 changes vs PR726 'new candidate' status: {int((g18.joint_verdict=='CONFIRMED-CLEAN').sum())} CONFIRMED-CLEAN, {int((g18.joint_verdict=='CONFIRMED-DISCREPANT').sum())} CONFIRMED-DISCREPANT, {int((g18.joint_verdict=='CONTRADICTED').sum())} CONTRADICTED, {int(g18.joint_verdict.str.startswith('INDETERMINATE').sum())} INDETERMINATE, {int((g18.joint_verdict=='CONTAMINATED-LINED').sum())} CONTAMINATED-LINED, {int((g18.joint_verdict=='CONTAMINATED-NOLINE').sum())} CONTAMINATED-NOLINE")
lines+=["","Per-object (18):"]
for r in g18.itertuples():
    lines.append(f"  {r.cid} prism={r.prism_parent} -> {r.joint_verdict} lam_off={r.lam_offset} tol={r.prism_tol} ratio={r.ratio_p_g} id={r.tentative_id}")
lines+=["","Prism-new 7 grism assessment:"]+[f"  {r.cid}: {r.joint_verdict} | {r.grism_substatus}" for r in J[J.group=='prism_new7'].itertuples()]
lines+=["","Excluded/flagged:"]+[f"  {r.cid}: {r.joint_verdict} | {r.prism_substatus}" for r in J[J.group!='wave1_18'].itertuples() if r.group!='prism_new7']
lines+=["","Latent flags:"]+[f"  {r.cid}: grism[{r.latent_grism}] prism[{r.latent_prism}]" for r in J.itertuples()]
open("work/muse_linesynth/joint_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
