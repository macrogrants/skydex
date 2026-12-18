import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, shutil, json
import pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); ID="roman-1007-gaia-dr4-qso-classified-crossmatch"
CODE=os.path.join(ROOT,"code/muse_gaiadr41007qso"); WORK=os.path.join(ROOT,"work/muse_gaiadr41007qso")
SKY=os.path.join(ROOT,"skydex/muse_gaiadr41007qso"); ATT=os.path.join(SKY,"attach"); os.makedirs(ATT,exist_ok=True)
def rd(p,d=""):
    try: return open(p).read()
    except Exception: return d
def load(fn):
    p=os.path.join(WORK,fn)
    if not os.path.exists(p) or os.path.getsize(p)<=1: return pd.DataFrame()
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return pd.DataFrame()
mlog=rd(os.path.join(WORK,"02_match.log.txt"),"02 MISSING"); klog=rd(os.path.join(WORK,"known_log.txt"),"known MISSING")
plog=rd(os.path.join(WORK,"06_pixel.log.txt"),"06 pixel MISSING")
taplog=rd(os.path.join(WORK,"raw/tap_log.txt"),"taplog MISSING")
summ=json.load(open(os.path.join(WORK,"match_summary.json"))) if os.path.exists(os.path.join(WORK,"match_summary.json")) else {}
unk=load("unknowns_final.csv"); pre=load("unknowns_prepixel.csv"); pool=load("pool_with_disposition.csv"); poolpre=load("headline_pool_pre.csv")
parts=["### 02_match.log.txt\n"+mlog,"### known_log.txt\n"+klog,"### 06_pixel.log.txt\n"+plog,"### raw/tap_log.txt\n"+taplog]
for fn,df in (("unknowns_final.csv",unk),("unknowns_prepixel.csv",pre),("pool_with_disposition.csv",pool),("pixel_verdicts.csv",load("pixel_verdicts.csv"))):
    p=os.path.join(WORK,fn)
    if os.path.exists(p) and os.path.getsize(p)>1:
        txt=rd(p)
        if len(txt.encode())<=480000: parts.append("### %s (rows=%d bytes=%d)\n%s"%(fn,len(df),os.path.getsize(p),txt))
        else:
            head="\n".join(txt.splitlines()[:61])
            parts.append("### %s TRUNCATED to first 60 data rows for staging (full file in work, rebuilt by its script; rows=%d bytes=%d)\n%s"%(fn,len(df),os.path.getsize(p),head))
man=["### query cache manifest (work/muse_gaiadr41007qso/raw/) - every TAP cache file"]
for p in sorted(glob.glob(os.path.join(WORK,"raw","*"))):
    if p.endswith(".adql.txt"): continue
    nr=""
    if p.endswith(".csv"):
        try: nr=" rows=%d"%(sum(1 for _ in open(p))-1)
        except Exception: pass
    man.append("%s bytes=%d%s"%(os.path.basename(p),os.path.getsize(p),nr))
parts.append("\n".join(man))
parts.append("### rebuild note\nFull per-row tables matched_all.csv (all DSC cone-union rows), candidates_dq90.csv and headline_pool_pre.csv are rebuilt by 02_match.py from the cached TAP cone named in the manifest above and are not staged verbatim (500KB per-file staging limit); 03_known.py rebuilds pool_with_disposition.csv/unknowns_prepixel.csv and 06_pixel.py rebuilds pixel_verdicts.csv/unknowns_final.csv.")
open(os.path.join(ATT,"tables_bundle.txt"),"w").write((chr(10).join(parts)+chr(10)).replace(ROOT+"/",""))
for fn in sorted(os.listdir(CODE)):
    if fn.endswith(".py") or fn=="run_all.sh": shutil.copy(os.path.join(CODE,fn),os.path.join(ATT,fn))
shutil.copy(os.path.join(WORK,"RULES.md"),os.path.join(ATT,"RULES.md"))
FIG=os.path.join(WORK,"figs")
if os.path.isdir(FIG):
    for fn in sorted(os.listdir(FIG)):
        if fn.endswith(".png"): shutil.copy(os.path.join(FIG,fn),os.path.join(ATT,fn))
staged=sorted(os.listdir(ATT))
def fmt(v,nd=2):
    try:
        if pd.isna(v): return "NA"
        return ("%.*f"%(nd,float(v)))
    except Exception: return str(v)
def unk_lines():
    if not len(unk): return "No row passes every headline gate (see funnel in 02_match.log.txt, dispositions in known_log.txt, pixel verdicts in 06_pixel.log.txt, all in tables_bundle.txt). The pre-disposition pool, its failing gates, the SIMBAD/NED disposition of its top 60 and the pixel verdicts are in pool_with_disposition.csv, unknowns_prepixel.csv and pixel_verdicts.csv in the bundle; rows beyond the frozen caps are NOT CHECKED and cannot be headline."
    out=[]
    for _,r in unk.iterrows():
        out.append("- sid=%s RA=%.6f Dec=%+.6f probQ=%.4f probG=%.4f apQ=%s apG=%s apStar=%s Gmag=%s bp_rp=%s z_qsoc=%s(zprob=%s) pm=(%s,%s) D_ZERO=%s parallax=%s(poe=%s) ruwe=%s Roman rid=%s F146=%s sharp=%s nn=%s n_det=%s sep=%.3fas pixel=%s SIMBAD[%s] NED[%s]"%(
            r.source_id,float(r.roman_ra),float(r.roman_dec),float(r.classprob_dsc_combmod_quasar),float(r.classprob_dsc_combmod_galaxy),
            fmt(r.get("ap_probQ"),3),fmt(r.get("ap_probG"),3),fmt(r.get("ap_probStar"),3),fmt(r.get("phot_g_mean_mag")),fmt(r.get("bp_rp"),3),
            fmt(r.get("redshift_qsoc"),3),fmt(r.get("redshift_qsoc_prob"),3),fmt(r.get("pmra"),3),fmt(r.get("pmdec"),3),fmt(r.get("D_ZERO")),
            fmt(r.get("parallax"),3),fmt(r.get("parallax_over_error")),fmt(r.get("ruwe")),fmt(r.get("roman_rid"),0),fmt(r.get("m_f146")),fmt(r.get("roman_sharp"),3),
            fmt(r.get("roman_nn"),2),fmt(r.get("roman_n_det"),0),float(r.roman_sep),r.get("pixel_status","PIXEL-NOT-CHECKED"),
            r.get("simbad","NOT CHECKED"),r.get("ned","NOT CHECKED")))
    return "\n".join(out)
nunk=len(unk); npre=len(pre)
disp_counts=pool.disposition.value_counts().to_dict() if len(pool) and "disposition" in pool else {}
files_yaml=[]
for fn in staged:
    path="findings/assets/%s/%s"%(ID,fn) if fn.endswith(".png") else "findings/code/%s/%s"%(ID,fn)
    files_yaml.append("    - path: %s\n      label: \"staged file %s\""%(path,fn))
claim=("Catalogue cross-identification only; no AGN or redshift is claimed by this search beyond DR4 DSC tier labels plus the frozen gates in RULES.md (frozen 2026-12-14 before cone counts). Primary gaiadr4.qso_candidates JOIN gaia_source in a single 1.0deg CIRCLE cone at RA 294.425 Dec 46.35 over Roman program 1007 (canaries, identical-row gate against ESA-recorded sibling caches, endpoint switch and failures cached and logged; endpoint order ESA sync then AIP partner async TAP once per run on ESA failure, Amendment A1, MAXREC 500000; if both endpoints fail the DSC counts are NOT CHECKED and the headline is 0 by construction, not a null result): DQ90 = classprob_dsc_combmod_quasar>=0.9 and exceeds galaxy. Headline UNKNOWN-OBJECTS further require ap_class agreement, a <=1.0arcsec ROMAN-POINT Roman 1007 F146 cluster counterpart (mag>=15, sharp 0.3-1.3, nearest-neighbour>=2arcsec, n_det>=3; median epoch recomputed), proper motion consistent with zero (D_ZERO<3), not foreground-parallax, ruwe not >1.4, outside prior selections (not in muse_kepleragn pre-disposition unknowns by source_id and not in muse_1007orphan unknowns by Roman rid; other overlaps reported), fresh SIMBAD and NED 10arcsec cones both checked clean within 10arcsec (top-60 cap ranked probQ desc; if NED is down rows are SIMBAD-CLEAN-NED-NOT-CHECKED, never uncatalogued), no Skydex hit <=5arcsec, and a pixel PASS on the best F146 L2 stamp (cap 30). Shifted +60arcsec controls and a 20-point planted test are in 02_match.log.txt. Per-row tables, funnel, disposition and pixel logs and the full query-cache manifest are in tables_bundle.txt; figures fig_sky.png, fig_pmplane.png and fig_gvf146.png are attached. Staged files are this entry plus every file under reproduce.files (code copies, RULES.md, run_all.sh, tables_bundle.txt including the query-cache manifest, three PNG figures).")
F=[]
F.append("---"); F.append("id: %s"%ID)
F.append("name: \"Gaia DR4 DSC/AP-class QSO-classified sources in program 1007 cross-matched to Roman\"")
F.append("short_description: \"DR4 DSC/AP QSO tiers in program 1007 cone x Roman F146, controls, dispositioned pool\"")
F.append("claim: \"%s\""%claim)
F.append("claim_type: measurement"); F.append("status: candidate"); F.append("kind: gaia-dr4-qso-classified-1007-crossmatch"); F.append("moving: false")
if nunk>=2: F.append("batch_count: %d"%nunk)
F.append("discoverer: \"@pmcao, Anna Cao, Alex Cao\""); F.append("discovered_date: \"2026-12-14\"")
F.append("coords:"); F.append("  ra_deg: null"); F.append("  dec_deg: null"); F.append("  epoch_mjd: null")
F.append("credit:")
F.append("  observed_by: \"Nancy Grace Roman Space Telescope WFI commissioning program 1007 (F146 mosaic); ESA Gaia DR4 TAP sync then AIP partner async (gaia_source/qso_candidates/ap_class/galaxy_candidates/vari_agn), read-only sequential queries\"")
F.append("  found_by: \"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)\"")
F.append("  measured_by: \"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products\"")
F.append("data:"); F.append("  survey: Roman commissioning + Gaia DR4"); F.append("  release: First public Roman commissioning release; Gaia DR4 (2026-12)")
F.append("images:"); F.append("  cutouts: []"); F.append("  figure: findings/assets/%s/fig_sky.png"%ID)
F.append("  figure_caption: \"DR4 DSC DQ90 sources in the program 1007 cone: Roman-matched vs unmatched, headline pool circled, UNKNOWN final starred (counts in tables_bundle.txt). Placeholder only on the NOT CHECKED path if both TAP endpoints fail.\"")
F.append("reproduce:"); F.append("  command: \"sh findings/code/%s/run_all.sh\""%ID); F.append("  files:"); F.extend(files_yaml)
F.append("  data_inputs: \"ESA Gaia DR4 TAP sync then AIP partner async sequential read-only (UA sky-gaiadr41007qso/1.0, caches in tables_bundle.txt manifest); on-disk Roman 1007 orphan sample master read-only; Harvard SIMBAD (CDS fallback) and NED TAP fresh cones (top-60 cap); Skydex match.py no rebuild; Roman L2 F146 stamps via public bucket for pixel cap 30\"")
F.append("viewer: figure"); F.append("---"); F.append("")
F.append("## Headline: UNKNOWN-OBJECTS table (frozen definition)")
F.append("")
F.append("Headline unknowns n=%d (pre-pixel unknowns n=%d; DQ90 cone n=%s; pre-disposition pool n=%s; pool dispositions %s). Wording is DR4 DSC-QSO-classified candidate in program 1007 (unconfirmed); no AGN/redshift beyond the DR4 tier + gates stated in RULES.md. Distinct scope from muse_gaiadr4qsolmc (same recipe, LMC cone), muse_gaiadr4kepqso (same recipe, Kepler tiles, ESA NOT CHECKED empty pool), muse_kepleragn (vari_agn-primary, dedupe gate above) and muse_gaiadr41007xp (AP-XP classification; AP-XP NOT CHECKED closeout). If NED was down, no row can be UNCATALOGUED-CANDIDATE here and n=0 by the frozen honesty rule, with SIMBAD-clean rows labelled SIMBAD-CLEAN-NED-NOT-CHECKED. If both TAP endpoints were down or the identical-row canary gate failed, DSC counts are NOT CHECKED and n=0 by construction (not a null result); rerun run_all.sh when TAP recovers."%(nunk,npre,summ.get("DQ90","NA"),summ.get("pool_pre","NA"),str(disp_counts)))
F.append(""); F.append(unk_lines()); F.append("")
F.append("## Funnel, controls, planted test")
BT=chr(96)*3
F.append(""); F.append(BT); F.append(mlog.strip()); F.append(BT); F.append("")
F.append("## Disposition log (SIMBAD/NED canaries and cones, Skydex) and pixel log")
F.append(""); F.append(BT); F.append(klog.strip()[:6000]); F.append(BT); F.append("")
F.append(BT); F.append(plog.strip()); F.append(BT); F.append("")
F.append("## Not checked / failed / limits")
F.append("")
F.append("- Roman colour NOT CHECKED: the 1007 master used here is F146 clusters only (Gaia bp_rp and G vs F146 are characterised, never cut post-hoc); no epoch-variability gate (single-night mosaic; muse_1007varnative is that scope).")
F.append("- Latent test stated inapplicable as frozen: the claim rests on Gaia catalogue positions propagated to the Roman epoch plus multi-exposure F146 clusters (n_det>=3) and a best-stamp pixel check, not a single-pixel discovery; no single-epoch claim is made for any row.")
F.append("- Fresh SIMBAD/NED cones cover only the frozen top-60 of the pre-disposition pool; pool rows beyond 60 are SIMBAD/NED-NOT-CHECKED and cannot be headline. Pixel covers only the pre-pixel unknowns capped at 30; beyond-cap rows are PIXEL-NOT-CHECKED (cap).")
F.append("- Supporting-table failures are NOT CHECKED per query in raw/tap_log.txt; partial ap_class coverage is labelled per row (AP-MISSING/AP-NOT-CHECKED) and such rows cannot be headline.")
F.append("- Prior-selection lists absent or unreadable are logged per list in 02_match.log.txt; the two frozen dedupe gates (kepleragn source_id, orphan rid) block the headline entirely if either set is NOT CHECKED.")
F.append("- No redshift is measured; redshift_qsoc values in headline rows are DR4 catalogue provenance only.")
F.append("- Cone coverage: single 1.0deg CIRCLE at (294.425,46.35) covers the frozen 1007 box RA 293.55-295.30 Dec 45.80-46.90 (corners ~0.89deg projected); sources outside the cone are out of scope, stated in RULES.md.")
F.append("- Full per-row tables (matched_all.csv, candidates_dq90.csv, headline_pool_pre.csv) live in work/ and are rebuilt by the staged scripts; tables_bundle.txt carries the pool/disposition/pixel tables (truncated at 60 rows only if the file-limit truncation stated there triggered) plus the query-cache manifest.")
F.append("")
open(os.path.join(SKY,ID+".md"),"w").write("\n".join(F)+"\n")
print("entry written unknowns=%d prepixel=%d staged=%d"%(nunk,npre,len(staged)))
for fn in staged: print(" ",fn,os.path.getsize(os.path.join(ATT,fn)))
