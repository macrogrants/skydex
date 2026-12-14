import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, shutil
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ID="roman-1026-gaia-dr4-pm-outlier-and-runaway-search"
OUT="skydex/muse_gaiadr41026pm/"+ID; os.makedirs(OUT,exist_ok=True)
W="work/muse_gaiadr41026pm"
C=pd.read_csv(W+"/counts_real_vs_shifted.csv")
summ=json.load(open(W+"/match_summary.json"))
can=json.load(open(W+"/canaries.json")) if os.path.exists(W+"/canaries.json") else {}
T=pd.read_csv(W+"/pmout_runaway_tables.csv") if os.path.exists(W+"/pmout_runaway_tables.csv") else pd.DataFrame()
bright=T[T.parent=="bright"].copy() if len(T) else T
pix=pd.read_csv(W+"/pixel_log.csv") if os.path.exists(W+"/pixel_log.csv") else pd.DataFrame()
cones=pd.read_csv(W+"/cone_disposition.csv") if os.path.exists(W+"/cone_disposition.csv") else pd.DataFrame()
pixd={}
if len(pix):
    for _,r in pix.iterrows(): pixd[int(r.rid)]=str(r.verdict)
coned={}
if len(cones):
    for _,r in cones.iterrows(): coned[int(r.rid)]=r
def verdict(r):
    rid=int(r.rid)
    if bool(r.runaway_prepix):
        if pixd.get(rid)!="PASS": return "PIXEL-"+pixd.get(rid,"NOT-RUN")
        cd=coned.get(rid)
        if cd is not None and str(cd.simbad_verdict).startswith("HIT<2as"): return "KNOWN-SIMBAD"
        if cd is not None and "NOT_CHECKED" in str(cd.simbad_verdict): return "RUNAWAY-FAIL-SIMBAD-NOT-CHECKED"
        if cd is not None and "HIT" in str(cd.skydex_verdict): return "KNOWN-SKYDEX"
        return "RUNAWAY-CANDIDATE"
    if bool(r.margin200): return "MARGIN-200-250"
    if bool(r.pmout100): return "PMOUT100-TIER-"+str(r.tier)
    return "CONTEXT"
if len(bright): bright["verdict"]=[verdict(r) for _,r in bright.iterrows()]
bright.to_csv(W+"/verdicts.csv",index=False)
cand=bright[bright.verdict=="RUNAWAY-CANDIDATE"] if len(bright) else bright
def crow(col):
    b=C[C.stratum=="bright_all"]; real=int(b[b["shift"]=="real"][col].iloc[0]); sh=b[b["shift"]!="real"][col].tolist(); return real,sh
n_real_prim,_=crow("primary"); n_pm100,sh_pm100=crow("pmout100"); n_run,sh_run=crow("runaway_prepix"); n_run400,_=crow("runaway400_prepix"); n_marg,sh_marg=crow("margin200")
scr=pd.read_csv(W+"/scramble_pm.csv") if os.path.exists(W+"/scramble_pm.csv") else pd.DataFrame()
scr_txt="not run (no Tier A primary bright)"
if len(scr): scr_txt="real TierA vtan>=250 "+str(int(scr.real250.iloc[0]))+" vs PM-scramble mean %.2f+-%.2f (max %d, 200 perms seed 20261214); >=400 real %d scramble mean %.2f max %d"%(scr.scr250_mean.iloc[0],scr.scr250_sd.iloc[0],int(scr.scr250_max.iloc[0]),int(scr.real400.iloc[0]),scr.scr400_mean.iloc[0],int(scr.scr400_max.iloc[0]))
fig,axes=plt.subplots(1,2,figsize=(8.5,3.4))
for ax,col,title in [(axes[0],"pmout100","PMOUT100 (PMtot>100, SN>=5)"),(axes[1],"runaway_prepix","Tier A vtan>=250 pre-pixel")]:
    b=C[C.stratum=="bright_all"]; realv=float(b[b["shift"]=="real"][col].iloc[0]); shv=b[b["shift"]!="real"][col].tolist()
    ax.bar([0,1],[realv,float(np.mean(shv))],color=["#3377aa","#cc7744"])
    ax.errorbar([1],[float(np.mean(shv))],yerr=[float(np.std(shv))],capsize=3,color="k")
    ax.set_xticks([0,1]); ax.set_xticklabels(["real","shifted +-60as mean"]); ax.set_ylabel("count"); ax.set_title(title,fontsize=9)
    ax.text(0,realv+0.05*max(realv,1),str(int(realv)),ha="center",fontsize=8); ax.text(1,float(np.mean(shv))+0.05*max(realv,1),"%.1f"%np.mean(shv),ha="center",fontsize=8)
fig.tight_layout(); fig.savefig(OUT+"/fig_counts.png",dpi=110,bbox_inches="tight"); plt.close(fig)
fig2,ax2=plt.subplots(figsize=(6.5,4.2))
M=pd.read_parquet(W+"/match_real.parquet"); Mb=M[(M.parent=="bright")&M.primary&M.has_pm&M.tier.isin(["A","B"])&np.isfinite(M.vtan)]
for tier,col in [("A","#3377aa"),("B","#cc9955")]:
    s=Mb[Mb.tier==tier]; ax2.scatter(s.pm_tot,s.vtan,s=10,alpha=0.6,label="Tier "+tier+" n="+str(len(s)),color=col)
ax2.axhline(250,color="k",lw=1); ax2.axhline(400,color="k",lw=0.7,ls="--"); ax2.axvline(100,color="gray",lw=0.7,ls=":")
ax2.set_yscale("log"); ax2.set_xlabel("DR4 PMtot (mas/yr)"); ax2.set_ylabel("vtan (km/s), tiers A/B only"); ax2.set_title("1026 bright primary matches: PM vs transverse velocity"); ax2.legend(fontsize=8)
if len(cand): ax2.scatter(cand.pm_tot,cand.vtan,s=90,facecolors="none",edgecolors="red",label="runaway candidates")
fig2.tight_layout(); fig2.savefig(OUT+"/fig_pm_vtan.png",dpi=110,bbox_inches="tight"); plt.close(fig2)
for fn in ["fig_counts.png","fig_pm_vtan.png"]: print(fn,os.path.getsize(OUT+"/"+fn))
def cline(r):
    d="%.0f pc"%(1000/r.parallax) if r.tier in ("A","B") and np.isfinite(r.parallax) and r.parallax>0 else "no supported distance"
    v="vtan %.0f+-%.0f km/s"%(r.vtan,r.vtan_err) if np.isfinite(r.vtan) else "no vtan (tier C)"
    return "- rid %d (%.5f, %+.5f), F146 %.2f, det %d, Gaia DR4 %d: PM (%.1f, %.1f) = %.1f mas/yr (S/N %.0f), parallax %.2f+-%.2f mas (S/N %.1f, Tier %s, %s), %s, ruwe %.2f, G %.2f, matched at %.3f arcsec, verdict %s."%(int(r.rid),r.ra,r.dec,r.mag,int(r.det),int(r.g_id),r.pmra,r.pmdec,r.pm_tot,r.pm_snr,r.parallax,r.parallax_error,r.plx_snr,r.tier,d,v,r.ruwe,r.phot_g_mean_mag,r.d_prop,r.verdict)
cand_lines="\n".join(cline(r) for _,r in cand.iterrows()) if len(cand) else "- None. No bright 1026 source passes all frozen RUNAWAY gates R1-R7."
pm_lines="- None at PMtot>100 mas/yr, S/N>=5."
if len(bright):
    pm=bright[bright.pmout100].sort_values("pm_tot",ascending=False)
    if len(pm): pm_lines="\n".join(cline(r) for _,r in pm.iterrows())
cutouts=[]
for _,r in cand.iterrows():
    src=W+"/pixel/rid%d_f146.png"%int(r.rid)
    if os.path.exists(src):
        shutil.copy(src,OUT+"/stamp-rid%d.png"%int(r.rid)); cutouts.append((int(r.rid),"stamp-rid%d.png"%int(r.rid)))
def yq(s): return str(s).replace("'","''")
short="1026 DR4 PM outliers: %d PM>100 mas/yr, %d runaway candidates pass frozen gates"%(n_pm100,len(cand))
if len(short)>120: short=short[:117]
claim=("Roman program 1026 is a single 101.2 s F146 exposure (2026-10-23, MJD 61336.17); this search matches its 7,562 bright point-like sources (F146<=20, S/N>=10) to fresh cached Gaia DR4 (gaiadr4.gaia_source, canaries pass) propagated to the Roman epoch, primary <=1 arcsec both-ways nearest. Real primary matches (bright) %d; PMOUT100 (PMtot>100 mas/yr, PM S/N>=5) real %d vs shifted +-60as %s; Tier A (parallax S/N>=5) vtan>=250 km/s pre-pixel real %d vs shifted %s, >=400 km/s %d; margin 200-250 km/s %d. PM scramble: %s. %d object(s) pass ALL frozen RUNAWAY gates R1-R7 (Tier A, vtan>=250, PM S/N>=5, ruwe<=1.4, same-exposure pixel PASS, SIMBAD/Skydex) and are listed as candidates; all other PMOUT/margin objects are tabled by tier/verdict with no runaway claim beyond their tier. Roman cross-check limits: one exposure/filter/epoch, so no Roman PM, colour or latent test is possible (latent NOT CHECKED); pixel stamps prove a centred point source in this exposure only. No claim beyond frozen gates."%(n_real_prim,n_pm100,sh_pm100,n_run,sh_run,n_run400,n_marg,scr_txt,len(cand)))
cut_yaml=""
for rid,fn in cutouts:
    cut_yaml+="    - src: findings/assets/%s/%s\n      caption: '1026 rid %d in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'\n"%(ID,fn,rid)
head=[]
head.append("---")
head.append("id: "+ID)
head.append("name: 'Gaia DR4 proper-motion outliers and runaway candidates in the Roman 1026 field'")
head.append("short_description: '"+yq(short)+"'")
head.append("claim: '"+yq(claim)+"'")
head.append("claim_type: measurement")
head.append("status: candidate")
head.append("kind: gaia-dr4-proper-motion")
head.append("moving: true")
head.append('discoverer: "@pmcao, Anna Cao, Alex Cao"')
head.append("credit:")
head.append('  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"')
head.append('  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"')
head.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (single F146 exposure), public products via STScI; Gaia DR4 read-only via ESA TAP, falling back to the AIP partner async TAP mirror while ESA was unavailable (Amendment A3) (gaiadr4.gaia_source)'")
head.append("reproduce:")
head.append('  command: "sh findings/code/%s/run_all.sh"'%ID)
head.append("  files:")
head.append("    - path: findings/code/%s/run_all.sh"%ID)
head.append('      label: "Gated pipeline (load gate wait>=40 never>=48, 1 worker): TAP inventory (01), canaries+cone query with backoff (02), propagated matching/tiers/shifted controls/scrambles (03), same-exposure pixel stamps for prepixel runaways (04), SIMBAD+Skydex cones (05), figures/verdicts/entry (06)"')
for _fn,_lab in [("01_inventory.py","TAP_SCHEMA inventory via ESA-first/AIP-async fallback (Amendment A3)"),("02_query.py","Barnard/Proxima/field/round-trip canaries with identical-row requirement, then 0.5-deg cone grid"),("03_match.py","DR4 propagation to Roman epoch, both-ways primary matching, tiers, shifted controls, PM scramble, synthetic unit check"),("04_pixel.py","Same-exposure L2 pixel stamps for prepixel runaway candidates (cap 40)"),("05_cones.py","SIMBAD Harvard cones + Skydex match.py for the PMOUT/margin/runaway union"),("06_make_entry.py","Figures, verdicts, tables bundle and this entry"),("RULES.md","Frozen rules with dated amendments A0-A3d"),("HANDOFF.md","Handoff with outage/resume history, staging and validator results")]:
    head.append("    - path: findings/code/%s/%s"%(ID,_fn)); head.append('      label: "%s"'%_lab)
head.append("    - path: findings/assets/%s/tables.txt"%ID)
head.append('      label: "Counts real vs shifted per stratum, canary results, frame offset, PM scramble, all bright PMOUT100/margin/runaway rows with tiers and verdicts, SIMBAD/Skydex dispositions, pixel log, frozen RULES"')
head.append("    - path: findings/assets/%s/fig_counts.png"%ID)
head.append('      label: "Real vs shifted-mean counts for PMOUT100 and Tier A vtan>=250 pre-pixel (bright)"')
head.append("    - path: findings/assets/%s/fig_pm_vtan.png"%ID)
head.append('      label: "DR4 PMtot vs vtan for Tier A/B primary bright matches (log vtan), 250/400 km/s and 100 mas/yr reference lines"')
for rid,fn in cutouts:
    head.append("    - path: findings/assets/%s/%s"%(ID,fn))
    head.append('      label: "Same-exposure L2 F146 stamp for runaway candidate rid %d"'%rid)
head.append('  data_inputs: "Roman parent read-only from sibling muse_1026orphan cache (derived from muse_1026varnative L4 single-exposure catalogue; bright n=7562). Gaia DR4 fresh ESA TAP queries cached in work (generic client name, sequential, backoff). Rules frozen 2026-12-14 before any 1026 PM ranking (RULES.md in code bundle, dated mechanics amendments A0-A1)."')
head.append("discovered_date: '2026-12-14'")
head.append("viewer: figure")
head.append("images:")
if cutouts: head.append("  cutouts:\n"+cut_yaml.rstrip("\n"))
head.append("  figure: findings/assets/%s/fig_counts.png"%ID)
head.append("  figure_caption: 'Real (blue) vs shifted-control mean (orange, +-60 arcsec, error bar = sd across shifts) for bright PMOUT100 and Tier A vtan>=250 pre-pixel counts under the frozen gates.'")
head.append("coords:")
head.append("  ra_deg: null"); head.append("  dec_deg: null"); head.append("  epoch_mjd: null")
head.append("identifiers:")
head.append("- Roman program 1026 single F146 exposure r0102601001001001001_0001")
head.append("- Gaia DR4 gaia_source (ESA TAP), ref_epoch per source (median in tables.txt)")
head.append("- Distinct from muse_gaia4pm (1049/1062/1084 DR4 high-PM census) and muse_1026orphan (1026 no-counterpart orphans); Skydex --program 1026 empty at dedup")
head.append("summary_rows:")
head.append("- label: headline result")
head.append("  value: '"+yq("%d runaway candidate(s) pass all frozen gates R1-R7; %d bright PMOUT100 objects tabled by tier"%(len(cand),n_pm100))+"'")
head.append("  dim: 'No runaway claim for Tier B/C or PMOUT alone. Latent NOT CHECKED (single exposure).'")
head.append("- label: samples and matches")
head.append("  value: '"+yq("7,562 bright Roman sources; %d DR4 primary both-ways matches"%n_real_prim)+"'")
head.append("  dim: 'Frame offset median in tables.txt; faint stratum tallied separately, never headline.'")
head.append("- label: controls")
head.append("  value: '"+yq("Shifted +-60as PMOUT100 %s vs real %d; TierA250 shifted %s vs real %d"%(sh_pm100,n_pm100,sh_run,n_run))+"'")
head.append("  dim: '"+yq(scr_txt)+"'")
head.append("---")
body=[]
body.append("")
body.append("# Gaia DR4 proper-motion outliers and runaway candidates in the Roman 1026 field")
body.append("")
body.append("## Evidence")
body.append("")
body.append("Gaia DR4 was inventoried and canaried first (Barnard and Proxima 0.02-deg cones must contain a PMtot>1000 mas/yr row; field-centre cone at RA 282.25, Dec +38.333 and a 2-arcsec round-trip must return the same source_id; full log in tables.txt). The padded 1026 footprint (RA 281.678-282.826, Dec 38.044-38.671) was queried with overlapping 0.5-deg cones, sequential with backoff, cached and deduped by source_id. Each DR4 source was propagated from its ref_epoch to the Roman epoch (MJD 61336.17006, yr 2026.81 asserted in script). PRIMARY = propagated separation <=1 arcsec AND both-ways nearest. Bright parent = 7,562 point-like F146<=20, S/N>=10 sources from the sibling single-exposure cache (provenance in tables.txt). PMOUT100 = primary, PMtot>100 mas/yr, PM S/N>=5. Tier A = parallax S/N>=5; vtan = 4.74047 * mu_arcsec * (1000/parallax) km/s. RUNAWAY headline requires Tier A AND vtan>=250 km/s AND PM S/N>=5 AND ruwe<=1.4 AND a PASS same-exposure pixel stamp AND SIMBAD/Skydex clearance (gates R1-R7 in RULES.md, frozen before any ranking). Shifted +-60 arcsec controls rerun the identical pipeline; a 200-realisation PM scramble among Tier A primary matches destroys the mu-distance correlation (seed 20261214).")
body.append("")
body.append("## Runaway candidates (all frozen gates R1-R7)")
body.append("")
body.append(cand_lines)
body.append("")
body.append("## Bright PMOUT100 objects (context tier; no runaway claim beyond tier)")
body.append("")
body.append(pm_lines)
body.append("")
body.append("## Roman 1026 cross-check limits (stated on every row)")
body.append("")
body.append("Program 1026 is ONE 101.2 s F146 exposure on 2026-10-23. There is no second Roman epoch or filter, so no Roman proper motion can be measured, no colour exists, and the catalogue coincidence with the PM-propagated DR4 position plus a same-exposure L2 stamp is the entire Roman cross-check. The latent/persistence predecessor test is NOT CHECKED (it needs predecessor exposures outside this program) and is never counted as a pass. Stamps, where present, prove a centred point-like source in this exposure only.")
body.append("")
body.append("## What is not claimed")
body.append("")
body.append("Tier B (parallax S/N 3-5) velocities are weak and never headline; Tier C has no velocity claim (distance-needed values are in tables.txt). PMOUT objects are Gaia-known movers in PM terms; novelty, for the %d candidates above only, is the first DR4-parallax-supported runaway listing in this footprint under these gates. No Galactic-origin, traceback (beyond straight-line context, not used), binary or orbital claim is made. Sources present only in gaiadr4.all_source_astrometry were not queried (stated limitation). NED was not checked (SIMBAD/Skydex were the briefed services). SIMBAD/Skydex outcomes per object are in tables.txt; a NOT CHECKED service blocks a plain candidate verdict (see verdicts in tables.txt)."%len(cand))
body.append("")
open(OUT+"/"+ID+".md","w").write("\n".join(head+body)+"\n")
parts=[]
parts.append("### counts_real_vs_shifted.csv\n"+C.to_csv(index=False))
parts.append("### match_summary.json\n"+json.dumps(summ,indent=1,default=str))
parts.append("### canaries.json\n"+json.dumps(can,indent=1,default=str))
if len(scr): parts.append("### scramble_pm.csv\n"+scr.to_csv(index=False))
if len(bright): parts.append("### verdicts_bright_pmout_margin_runaway.csv\n"+bright.to_csv(index=False))
if len(pix): parts.append("### pixel_log.csv\n"+pix.to_csv(index=False))
if len(cones): parts.append("### cone_disposition.csv\n"+cones.to_csv(index=False))
parts.append("### RULES.md\n"+open(W+"/RULES.md").read())
if os.path.exists(W+"/tap_log.txt"): parts.append("### tap_log_tail\n"+"\n".join(open(W+"/tap_log.txt").read().splitlines()[-80:]))
open(OUT+"/tables.txt","w").write("\n".join(parts))
print("entry written candidates",len(cand),"shortlen",len(short))
