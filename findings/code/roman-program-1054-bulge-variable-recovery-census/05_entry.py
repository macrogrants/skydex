import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Build the muse_bulgecross Skydex measurement draft.
Reads work/muse_bulgecross tables; writes skydex/muse_bulgecross/<id>/.
Usage: 05_entry.py"""
import glob, json, shutil
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgecross")
ID="roman-program-1054-bulge-variable-recovery-census"
DEST=os.path.join(ROOT,"skydex","muse_bulgecross",ID)
ASSETS=os.path.join(DEST,"assets"); CODE=os.path.join(DEST,"code")

def yq(s): return chr(39)+str(s).replace(chr(39),chr(39)+chr(39))+chr(39)
def pct(x): return "%.1f%%"%(100*float(x)) if np.isfinite(x) else "n/a"
def head(cat):
    d=pd.read_csv(os.path.join(WORK,"flagged_"+cat+".csv"),low_memory=False)
    m=d[d.match_either==True]; f=d[d.in_foot==True]
    return d,m,f

def main():
    os.makedirs(ASSETS,exist_ok=True); os.makedirs(CODE,exist_ok=True)
    base=json.load(open(os.path.join(WORK,"baselines.json")))
    T=pd.read_csv(os.path.join(WORK,"recovery_tables.csv"))
    sh=pd.read_csv(os.path.join(WORK,"shifted_controls.csv"))
    scr=[]
    p=os.path.join(WORK,"scrambled_summary.txt")
    if os.path.exists(p): scr=open(p).read().splitlines()
    sp=os.path.join(WORK,"sin_scrambled_summary.txt")
    if os.path.exists(sp): scr=scr+["Sinusoid statistic, same permutations:"]+open(sp).read().splitlines()
    scr=scr+["Note: exposure permutation preserves each star flux distribution, so amplitude-normalised statistics with within-visit errors stay inflated at the 99th percentile for genuinely large-amplitude known variables; time coherence is shown by the strict-threshold collapse to about 1 percent, by the median statistic reduction under scrambling, and by the shifted-position control."]
    pix=pd.DataFrame()
    pp=os.path.join(WORK,"pixel_spotcheck.csv")
    if os.path.exists(pp): pix=pd.read_csv(pp)
    diag=pd.DataFrame()
    dp=os.path.join(WORK,"class_nearest_diag.csv")
    if os.path.exists(dp): diag=pd.read_csv(dp)
    cats={}
    for lab,fn in [("VSX","VSX"),("VIVACE","VIVACE"),("OGLE-OCVS","OGLE_OCVS")]:
        cats[lab]=head(fn)
    # figures from existing PNGs
    assets=[]
    for name in ("recovery_vs_period_amp_mag.png","recovery_by_class.png"):
        src=os.path.join(WORK,name)
        if os.path.exists(src):
            out=os.path.join(ASSETS,name.replace(".png",".webp"))
            Image.open(src).convert("RGB").save(out,"WEBP",quality=82)
            assets.append(os.path.basename(out))
    # tables bundle
    with open(os.path.join(CODE,"tables.txt"),"w") as fh:
        for name in ("recovery_tables.csv","shifted_controls.csv","scrambled_summary.txt","sin_scrambled_summary.txt","pixel_spotcheck.csv","class_nearest_diag.csv","astrometry.txt","baselines.json","exposures.txt"):
            fh.write("### "+name+"\n")
            q=os.path.join(WORK,name)
            fh.write(open(q).read() if os.path.exists(q) else "(missing)\n")
            fh.write("\n")
    scripts=["01_catalogues.py","02_metrics.py","02b_diag.py","03_scrambled.py","03b_sinscr.py","04_pixel.py","05_entry.py","calcut.py","occ_common.py","run_all.sh"]
    for s in scripts:
        srcp=os.path.join(ROOT,"code","muse_bulgecross",s)
        if os.path.exists(srcp): shutil.copy(srcp,os.path.join(CODE,s))
    def frac(cat,denom):
        d,m,f=cats[cat]
        den=m if denom=="matched" else f
        return int(len(den)),int(den.recovered_any.sum()),float(den.recovered_any.mean())
    lines=[]; A=lines.append
    short="1054 bulge variable recovery census vs frozen Roman flags, by class, period, amplitude and magnitude"
    A("---"); A("id: "+ID)
    A("name: "+yq("Roman program 1054 bulge variable recovery census: OGLE/VSX completeness of the Roman flags"))
    A("short_description: "+yq(short[:120]))
    vsx_m=cats["VSX"][1]
    claim=("A cross-match recovery census (not a new variable search): catalogued variables from on-disk VSX, VVV VIVACE and "
           "OGLE Collection of Variable Stars tables were matched to existing Roman program 1054 light-curve products "
           "(night-2 F146 within-night variability indices and the night-1 to night-2 two-epoch differences; F146 exposures "
           "60 on 2026-09-15/16 and 210 on 2026-09-29/30). With the frozen flags defined in the dated rules of 2026-12-12, "
           +str(int(vsx_m.recovered_any.sum()))+" of "+str(len(vsx_m))+" VSX variables matched to a Roman sample are recovered as variables "
           "("+pct(vsx_m.recovered_any.mean())+"), against about 1 percent for position-shifted catalogues at the primary threshold and about 1 percent for epoch-scrambled light curves at the stricter threshold (see Controls). " +
           "Recovery is tabulated by catalogue class, period, amplitude and magnitude, and decomposed in the full footprint into "
           "unmatched catalogue rows and matched-but-unflagged rows. No new candidate is claimed; every counted source is a catalogued variable.")
    A("claim: "+yq(claim))
    A("claim_type: measurement"); A("status: candidate"); A("kind: bulge-variable-recovery-census"); A("moving: false")
    A("discoverer: "+yq("@pmcao, Anna Cao, Alex Cao"))
    A("discovered_date: "+yq("2026-12-12"))
    A("viewer: figure"); A("images:")
    A("  cutout: null"); A("  cutout_label: null"); A("  fov_arcsec: 36"); A("  survey: auto"); A("  blink_surveys: []"); A("  scale_label: null")
    if assets:
        A("  figure: findings/assets/"+ID+"/"+assets[0])
        A("  figure_caption: "+yq("VSX recovery fraction (matched denominator, Wilson 95% intervals) vs catalogue period, amplitude and Roman F146 magnitude, frozen flags."))
    else:
        A("  figure: null"); A("  figure_caption: null")
    A("coords:"); A("  ra_deg: null"); A("  dec_deg: null"); A("  epoch_mjd: null")
    A("identifiers:")
    A("- Roman program 1054 (Galactic bulge time-domain survey fields), F146 nights 2026-09-15/16 and 2026-09-29/30")
    A("- On-disk catalogues: VSX (B/vsx/vsx), VIVACE (J/MNRAS/509/2566/vivace), OGLE-OCVS bulge classes, all obtained 2026-12-11")
    A("summary_rows:")
    for lab in ("VSX","VIVACE","OGLE-OCVS"):
        n,k,fr=frac(lab,"matched"); nf,kf,frf=frac(lab,"foot")
        A("- label: "+yq(lab+" recovered (matched denominator)"))
        A("  value: "+yq(str(k)+" of "+str(n)+" ("+pct(fr)+")"))
        A("  dim: "+yq("in-footprint: "+str(kf)+" of "+str(nf)+" ("+pct(frf)+"); full decomposition in tables"))
    A("- label: cuts frozen")
    A("  value: "+yq("2026-12-12 20:34 UTC"))
    A("  dim: "+yq("before any matching; VSX period<1d night-2 slice reproduces the earlier 68% figure as a check"))
    A("reproduce:")
    A("  command: sh findings/code/"+ID+"/run_all.sh")
    A("  files:")
    for fn,lab in [("tables.txt","Concatenated result tables: recovery by class/period/amplitude/magnitude, shifted controls, scrambled summary, pixel spot-check, class diagnostics, astrometry and baselines"),
                   ("run_all.sh","Gated chain (1 worker, load<27): catalogues and matching, metrics, diagnostics, scrambled calibration, pixel spot-check, this entry"),
                   ("01_catalogues.py","On-disk VSX/VIVACE/OGLE-OCVS parsing, astrometry controls, footprint assignment, matching"),
                   ("02_metrics.py","Frozen flags, binned recovery fractions with Wilson intervals, shifted controls, figures"),
                   ("02b_diag.py","Nearest-Roman-star separation diagnostics per catalogue class"),
                   ("03_scrambled.py","Epoch-scrambled vchi2 recomputation for matched variables (seed 20261212)"),
                   ("03b_sinscr.py","Epoch-scrambled sinusoid recomputation for matched variables (seed 20261212)"),
                   ("04_pixel.py","Level-2 pixel spot-check of up to 12 recovered knowns plus preceding-exposure latent check"),
                   ("05_entry.py","This entry generator"),
                   ("calcut.py","Level-2 cutout range-request reader (copied from muse_occulters)"),
                   ("occ_common.py","Range-request helpers (copied from muse_occulters)")]:
        A("  - path: findings/code/"+ID+"/"+fn); A("    label: "+yq(lab))
    A("  data_inputs: Roman program 1054 F146 light-curve products of the earlier bulge searches (varindex night 2 and two-epoch night1-night2 tables, read only) and the public bucket s3://stpubdata/roman/public/ for Level-2 spot-check cutouts; on-disk VSX, VIVACE and OGLE-OCVS tables obtained 2026-12-11; bulge2 footprint grid; no new external catalogue queries were made")
    A("credit:")
    A("  found_by: "+yq("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"))
    A("  measured_by: "+yq("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"))
    A("  observed_by: "+yq("Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)"))
    A("reported_to: not yet")
    A("---"); A("")
    A("# Roman program 1054 bulge variable recovery census"); A("")
    A("## What was counted"); A("")
    A("The denominator is catalogued variable stars, not Roman sources. Three on-disk catalogues obtained on 2026-12-11 are reported separately (they overlap and are never merged): VSX (B/vsx/vsx, the primary census, including the OGLE bulge collection), VIVACE (VVV near-infrared variables), and the OGLE Collection of Variable Stars bulge classes as assembled by bulge2. The Roman footprint is the bulge2 geometric grid (F146 coverage on either night). Each catalogue row is classed as in-footprint or not, matched or not to an existing Roman light-curve sample, and flagged or not by the frozen Roman variability flags. The earlier bulge search reported that 68 percent of catalogued short-period variables were recovered within night 2 (code/bulge 09_known.py, periods below 1 day only); this census extends that slice to all periods and classes, adds the cross-night flag, and adds magnitude stratification and a footprint decomposition. The P<1 d slice below reproduces the earlier figure, which validates the matching chain.")
    A("")
    A("Roman data and exposures. Program 1054 F146: night 1 (E1) 2026-09-15/16, 60 exposures; night 2 (E2) 2026-09-29/30, 210 exposures (35 per field per detector unit). The within-night flag uses the existing night-2 varindex product (2,738,641 stars, visit-mean chi2 indices); the cross-night flag uses the existing two-epoch table (1,264,366 stars, night1-minus-night2 aperture magnitudes). Night 1 has no within-night index product (its first exposures are trailed); it enters only through the cross-night difference, as published.")
    A("")
    A("## Frozen flags (rules dated 2026-12-12, before matching)"); A("")
    A("M_within: night-2 visit-mean chi2 above the 99th percentile of all varindex stars (T99 = "+str(round(float(base["thr99"]),1))+"; secondary 99.9th percentile T999 = "+str(round(float(base["thr999"]),1))+"). M_cross: two-epoch |dm| at least 0.25 mag and |z| at least 5 (the earlier E1 criterion; secondary: the full two-epoch selection flag). Recovered = M_within or M_cross. Match radii 0.2 arcsec (varindex) and 0.25 arcsec (two-epoch) after a median catalogue offset of about (-0.05, -0.10) arcsec removed per catalogue; the astrometry controls are in the tables (the VIVACE control matches at 0.02 arcsec; the bright OGLE LPV control, Ic maximum 13.66, has no varindex star within 3.9 arcsec because the varindex magnitude range starts at 15.5, so it is a saturation/sample-limit control, not an astrometry failure).")
    A("")
    A("## Headline fractions"); A("")
    for lab in ("VSX","VIVACE","OGLE-OCVS"):
        n,k,fr=frac(lab,"matched"); nf,kf,frf=frac(lab,"foot")
        d,m,f=cats[lab]
        A("- "+lab+": matched denominator "+str(k)+"/"+str(n)+" = "+pct(fr)+"; in-footprint "+str(kf)+"/"+str(nf)+" = "+pct(frf)+"; within-night flagged "+str(int(m.M_within.sum()))+", cross-night flagged "+str(int(m.M_cross.sum()))+".")
    A("")
    A("The matched-versus-footprint gap is mostly catalogue depth and sample limits, not flags: most in-footprint VSX rows have no Roman light curve in either sample (they are fainter than the varindex completeness cuts, brighter than its bright limit, or in detectors/fields outside the two published samples). The decomposition counts are in tables.txt (recovery_tables.csv and the summary text).")
    A("")
    A("## By class, period, amplitude and magnitude"); A("")
    for lab in ("VSX_by_period_matched","VSX_by_amp_matched","VSX_by_romanmag_matched","VSX_by_class_matched"):
        t=T[T.table==lab]
        A("### "+lab); A("")
        for _,r in t.iterrows():
            if int(r["n"])==0: continue
            A("- "+str(r["group"])+": "+str(int(r["n_recovered"]))+"/"+str(int(r["n"]))+" = "+pct(r["frac"])+" ["+pct(r["lo95"])+", "+pct(r["hi95"])+"] (within "+pct(r["frac_within"])+", cross "+pct(r["frac_cross"])+")")
        A("")
    A("Reading: short-period classes (RR Lyrae subtypes, eclipsing) are recovered at 60-80 percent among matched rows, driven by the within-night flag; long-period and missing-period rows are recovered at a few percent, because a 5-hour within-night series cannot see them vary and a 14-day two-epoch difference crosses only a small phase interval for periods of tens to hundreds of days — and, for the brightest long-period variables, because no Roman sample star exists at their position (see diagnostics). Amplitude bins use the VSX amplitude derivation of the earlier search; catalogue-magnitude bins mix photometric bands row by row and are reported in tables with that caveat, while the Roman F146 magnitude bins are homogeneous.")
    A("")
    A("## Controls"); A("")
    A("Shifted positions (+10 arcsec in RA and separately in Dec, identical matching and flags): the shifted catalogues match 0.2-1.4 percent-flagged rows to varindex stars, consistent with the 1 percent all-star rate built into T99, and 0.3-1.2 percent cross-flagged, against the all-two-epoch-star cross rate of "+pct(base["frac_te_E1"])+" and real matched cross rates of a few percent. Full counts in shifted_controls.csv.")
    A("")
    if scr:
        A("Scrambled epochs (one exposure-order permutation per matched star, seed 20261212; vchi2 recomputed on the cleaned detrended fluxes with varindex sigmas):")
        A("")
        for s in scr: A("- "+s)
        A("")
    else:
        A("Scrambled-epoch calibration: see tables.txt (scrambled_summary.txt).")
        A("")
    A("## Pixel spot-check"); A("")
    if len(pix):
        A("Up to 12 recovered known variables (frozen round-robin selection by highest within-night chi2 per catalogue-class group, distinct units) were checked on Level-2 F146 cutouts at one night-2 and one night-1 exposure, with the preceding night-2 exposure at the same detector pixel as the latent check. "+str(len(pix))+" rows are in pixel_spotcheck.csv; aperture sums, peak offsets, neighbour distances and latent flags are reported per row there and summarised in the body table accompanying this entry in tables.txt. Failures and fetch errors are recorded per row, not dropped. Rows whose E1 nearest-neighbour separation exceeds a few arcsec (E1_nearest_sep_as column) were not covered by the night-1 unit footprint for that detector, so their E1 cutout is not a valid check and only the E2 rows should be read for those.")
        A("")
        for _,r in pix.iterrows():
            A("- "+str(r["catalogue"])+" "+str(r["cat_id"])+" ("+str(r["cls"])+"): E2 aperture "+(str(round(float(r["E2_ap_njy"]))) if "E2_ap_njy" in r and np.isfinite(r["E2_ap_njy"]) else "n/a")+" nJy vs catalogue "+(str(round(float(r["E2_lc_aper04_njy"]))) if "E2_lc_aper04_njy" in r and np.isfinite(r["E2_lc_aper04_njy"]) else "n/a")+", peak offset ("+str(r.get("E2_peak_dx_px","n/a"))+", "+str(r.get("E2_peak_dy_px","n/a"))+") px, latent_flag="+str(r.get("latent_flag","n/a"))+".")
        A("")
    else:
        A("Pixel spot-check: not completed at draft time; see tables.txt if present, otherwise stated as not done.")
        A("")
    A("## Limits and not checked"); A("")
    A("- OGLE-OCVS lpv and o3lpv classes: their catalogue positions are coarse (median nearest Roman varindex star 2.7-3.2 arcsec; only 1-3 percent within 1 arcsec, class_nearest_diag.csv), so their near-zero matched recovery at a 0.2 arcsec radius measures catalogue astrometry, not Roman blindness. Those two classes should not be quoted as a Roman completeness result.")
    A("- Bright long-period variables (Miras, many VSX L/M rows) fall below the varindex bright limit (F146 15.5) or saturate, and several VSX long-period classes (SR, SRS, L, M) also have coarse catalogue positions (median nearest Roman varindex star 1.7-2.9 arcsec, class_nearest_diag.csv); VSX period bins above 30 days therefore have almost no matched denominator for both reasons. The footprint fraction for those bins is an upper bound on recovery in the published samples, not on recoverability from the images.")
    A("- No night-1 within-night index exists in the published products, so short-period recovery is measured on night 2 only; night 1 enters through the 14-day difference.")
    A("- Catalogue magnitudes in VSX max are in mixed bands (recorded per row); amplitude likewise mixes definitions where the min column is a magnitude versus an amplitude, following the earlier derivation stated in the tables.")
    A("- No new catalogue queries were made; VSX/VIVACE/OGLE-OCVS are the on-disk tables of 2026-12-11. Gaia and SIMBAD were not queried for this census (known-variable catalogue check only).")
    A("- Unmatched Roman variables are counted in the denominators only; none is listed, and no new variable claim is made anywhere in this entry.")
    A("")
    A("## Artefacts in this folder"); A("")
    for a in assets: A("- findings/assets/"+ID+"/"+a)
    A("- findings/code/"+ID+"/tables.txt (all result tables concatenated)")
    A("")
    open(os.path.join(DEST,ID+".md"),"w").write("\n".join(lines)+"\n")
    print("WROTE",DEST)

if __name__=="__main__":
    main()
