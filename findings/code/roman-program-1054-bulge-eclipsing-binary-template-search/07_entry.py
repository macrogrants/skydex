import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Entry + draft assembly (RULES 2026-12-13): headline UNKNOWN-OBJECTS table from
pixel PASS candidates; tables.txt bundle; draft in skydex/muse_bulgeebnative/<id>/. """
import glob, shutil, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgeebnative")
CODE=os.path.join(ROOT,"code","muse_bulgeebnative")
ID="roman-program-1054-bulge-eclipsing-binary-template-search"
S=os.path.join(ROOT,"skydex","muse_bulgeebnative",ID)
def yq(s):
    return chr(39)+str(s).replace(chr(39),chr(39)+chr(39))+chr(39)
def readtxt(name):
    p=os.path.join(WORK,name)
    return open(p).read() if os.path.exists(p) else "(missing %s)"%name
def main():
    SC=pd.read_csv(os.path.join(WORK,"stage_counts01.csv"))
    C=pd.read_csv(os.path.join(WORK,"candidates_excl.csv"),low_memory=False)
    PX=pd.read_csv(os.path.join(WORK,"pixel_results.csv"),low_memory=False)
    cones=None
    if os.path.exists(os.path.join(WORK,"cones.csv")):
        cones=pd.read_csv(os.path.join(WORK,"cones.csv"),low_memory=False)
    s01=readtxt("summary01.txt"); s02=readtxt("summary02.txt"); s03=readtxt("summary03.txt"); sinj=readtxt("summary_inject.txt")
    H=PX[PX.pixel_pass==True].copy()
    keyC={(str(r.unit),int(r.star)):r for r in C.itertuples()}
    n_pass=len(H); n_unk=int(C.unknown.sum()); n_all=int(SC.n_passall.sum()); n_samp=int(SC.n_sample.sum())
    claim_type="candidate list" if n_pass>0 else "null-result"
    hdr="| # | unit star | RA deg | Dec deg | mag | tier | P_claim d | P_best d | primary depth | secondary depth | class | exact SNR | p_scr | night-1 alias | nearest known (sep) |"
    sep="|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    trows=[]
    for i,(_,r) in enumerate(H.iterrows(),1):
        c=keyC.get((str(r.unit),int(r.star)))
        if c is None: continue
        kn="%s (%s, %.2f arcsec)"%(c.known_id,c.known_src,float(c.known_sep))
        dprim=float(r.depth_prim_claim) if "depth_prim_claim" in r and np.isfinite(r.depth_prim_claim) else float(c.depth_claim)
        dsec=float(r.depth_sec_claim) if "depth_sec_claim" in r and np.isfinite(r.depth_sec_claim) else float("nan")
        n1txt=str(c.n1_flag)+(" (P=%.5f d)"%float(c.n1_best_P) if np.isfinite(c.n1_best_P) else "")
        trows.append("| %d | %s %d | %.6f | %.6f | %.2f | %s | %.5f | %.5f | %.3f | %.3f | %s | %.1f | %.3f | %s | %s |"%(
            i,r.unit,int(r.star),float(r.ra),float(r.dec),float(r.mag),r.tier,float(c.P_claim),float(c.P_best),dprim,dsec,c.eb_class,float(c.exact_snr),float(c.p_scr),n1txt,kn))
    headline="\n".join([hdr,sep]+trows) if trows else "No pixel-PASS unknown EB-template candidate (see pixel-selected failures table in tables.txt)."
    failrows=[]
    for _,r in PX[PX.pixel_pass!=True].iterrows():
        c=keyC.get((str(r.unit),int(r.star)))
        pc=float(c.P_claim) if c is not None else np.nan
        failrows.append("| %s %d | %.6f | %.6f | %.2f | %s | %.5f | %s | %s |"%(
            r.unit,int(r.star),float(r.ra),float(r.dec),float(r.mag),r.tier,pc,str(getattr(r,"n1_flag","")),str(getattr(r,"pixel_fail_reasons",""))))
    failtab="\n".join(["| unit star | RA | Dec | mag | tier | P_claim d | night-1 | pixel fail reasons |","|---|---|---|---|---|---|---|---|"]+failrows) if failrows else "none"
    cones_txt="cones not run"
    if cones is not None and len(cones):
        parts=[]
        for _,r in cones.iterrows():
            parts.append("- %s %d (pixel_pass=%s): SIMBAD: %s VSX: %s GaiaDR4: %s OGLE: %s"%(r.unit,int(r.star),r.pixel_pass,r.simbad,r.vsx,r.gaia_dr4,r.ogle_fresh))
        cones_txt="\n".join(parts)
    claim=("An eclipsing-binary template search was run on Roman program 1054 night-2 (2026-09-29/30) F146 light curves "
           "(108 units, %d sample stars) with a frozen sliding-box trigger, a binned box prescreen and an exact "
           "two-eclipse (primary plus secondary at phase 0.5, with a 2P odd/even test) template, per-star 199-permutation "
           "scrambled false-alarm gates, and a night-1 alias-family test (141 aliases across the 13.5 d gap). Rules were "
           "frozen on 2026-12-13 before any template fit (Amendments A1-A4 in the rules file). Real trigger, A2, binned, "
           "exact-gate and scrambled/inverted control counts are in the tables. %d candidate(s) pass all template gates "
           "including the scrambled FAP gate, %d are unknown to the on-disk VSX/OGLE-OCVS/VIVACE catalogues at 1 arcsec "
           "and to the earlier muse_eclipse bulge BLS passer list at 2 arcsec, and %d capped pixel-vetted finalist(s) pass "
           "Level-2 in-eclipse/out-of-eclipse pixel checks (listed in the UNKNOWN-OBJECTS table with periods and depths). "
           "No candidate is claimed as a confirmed eclipsing binary beyond these gates, and no detached/contact subclass is claimed."%(n_samp,n_all,n_unk,n_pass))
    short="1054 F146 EB template search (1054 night 2 + night-1 aliases): %d pixel-vetted unknown candidates"%n_pass
    if len(short)>120: short=short[:117].rstrip()
    fm=[]
    fm.append("---"); fm.append("id: "+ID)
    fm.append("name: "+yq("Roman program 1054 bulge eclipsing-binary template search in F146 night-2 light curves (pixel-vetted candidates and limits)"))
    fm.append("short_description: "+yq(short)); fm.append("claim: "+yq(claim)); fm.append("claim_type: "+claim_type)
    if n_pass>=2: fm.append("batch_count: %d"%n_pass)
    fm.append("status: candidate"); fm.append("kind: bulge-eclipsing-binary-template-search"); fm.append("moving: false")
    fm.append("discoverer: "+yq("@pmcao, Anna Cao, Alex Cao")); fm.append("discovered_date: "+yq("2026-12-13"))
    fm.append("viewer: figure"); fm.append("images:"); fm.append("  cutout: null"); fm.append("  cutout_label: null")
    fm.append("  fov_arcsec: 36"); fm.append("  survey: auto"); fm.append("  blink_surveys: []"); fm.append("  scale_label: null")
    fm.append("  figure: findings/assets/%s/stage_counts.webp"%ID)
    fm.append("  figure_caption: "+yq("Stage counts from sample stars through trigger, A2 repeat prescreen, binned prescreen, exact EB-template gates, scrambled-FAP gate, catalogue exclusion and pixel PASS."))
    fm.append("coords:"); fm.append("  ra_deg: null"); fm.append("  dec_deg: null"); fm.append("  epoch_mjd: null"); fm.append("identifiers:")
    fm.append("- Roman program 1054 (Galactic bulge), F146 night 2 2026-09-29/30 (primary) and night 1 2026-09-15/16 (alias-family diagnostic)")
    fm.append("- On-disk catalogues read-only: work/bulge2/known_variables.csv (VSX, OGLE-OCVS, VIVACE); muse_eclipse bulge BLS passer list and muse_bulgevarnew candidate list flagged per candidate")
    fm.append("summary_rows:")
    for lab,val,dim in [
        ("sample stars searched (night 2)","%d"%n_samp,"108 units, clean_f sample (lcproc cuts); trigger and A2 counts in tables"),
        ("pass all template gates incl FAP","%d"%n_all,"exact primary SNR>=10, depth>=0.10, events, drop-best, sine and centroid guards, p_scr<=0.01"),
        ("unknown candidates","%d"%n_unk,"no known_variables row within 1 arcsec and no muse_eclipse bulge passer within 2 arcsec"),
        ("pixel PASS headline candidates","%d"%n_pass,"cap 12 finalists; in/out Level-2 pixel depth, centroid, single-pixel, saturation-proxy and latent checks"),
        ("cuts frozen","2026-12-13","before any EB-template fit; Amendments A1 (trigger mechanics), A2 (exact scan range, timing), A3 (binned guard, seeds, secondary-offset bugfix), A4 (night-1 unusable-unit flag)")]:
        fm.append("- label: "+yq(lab)); fm.append("  value: "+yq(val)); fm.append("  dim: "+yq(dim))
    files=[("tables.txt","Concatenated result tables: stage summaries, headline and failure tables, pixel results, cones log, injections"),
           ("run_all.sh","Gated chain (1 worker, load<40): gated per-unit search, night-1 aliases, exclusion, injections, pixel, cones, figures, entry"),
           ("01_search.py","Frozen trigger, binned prescreen, exact EB template, gates 1-8, per-star scrambled FAP (per-unit parts)"),
           ("02_n1alias.py","Night-1 alias-family test (141 aliases, 50-permutation scramble control)"),
           ("03_exclude.py","On-disk VSX/OGLE-OCVS/VIVACE exclusion, muse_eclipse and bulgevarnew overlap flags"),
           ("03b_inject.py","EB box injections (36 cells, 720 stars) through trigger+binned+exact gates"),
           ("04_pixel.py","Level-2 in/out-of-eclipse pixel vetting (cap 12) with saturation-proxy and latent predecessor checks"),
           ("05_cones.py","Fresh VSX/SIMBAD/GaiaDR4 (incl vari_eclipsing_binary)/OGLE-probe/Skydex disposition cones with controls"),
           ("05b_vsx_retry.py","VSX control retry with alternate TAP syntaxes (optional; updates cones.csv only if a control passes)"),
           ("06_figs.py","Stage-count, folded light-curve and in/out stamp figures"),
           ("07_entry.py","This entry generator"),
           ("eblib.py","Detrending import (read-only code/bulge), trigger, binned and exact template machinery"),
           ("calcut.py","Level-2 cutout range-request reader (copied from earlier bulge pixel work)"),
           ("occ_common.py","Range-request helpers")]
    fm.append("reproduce:"); fm.append("  command: sh findings/code/%s/run_all.sh"%ID); fm.append("  files:")
    for fn,lab in files:
        fm.append("  - path: findings/code/%s/%s"%(ID,fn)); fm.append("    label: "+yq(lab))
    fm.append("  data_inputs: Roman program 1054 F146 night-1/night-2 light-curve matrices of the earlier bulge searches (read-only) detrended with prior bulge code read-only; on-disk VSX/OGLE-OCVS/VIVACE tables for exclusion; public Level-2 cal images by range request for pixel vetting; fresh read-only TAP cones 2026-12-13 (see body)")
    fm.append("credit:")
    fm.append("  found_by: "+yq("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"))
    fm.append("  measured_by: "+yq("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"))
    fm.append("  observed_by: "+yq("Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)"))
    fm.append("reported_to: not yet"); fm.append("---")
    body=[]
    body.append("# Roman program 1054 bulge eclipsing-binary template search"); body.append("")
    body.append("## Headline UNKNOWN-OBJECTS table"); body.append("")
    body.append("Overlap note (material): headline candidate 1 (f0_n2_wfi05 star 28124) coincides at 0.0 arcsec with a muse_bulgevarnew candidate (1-harmonic period 4.53 h, unknown there) that FAILED that search pixel vetting at its catalogue maximum/minimum epochs. Our EB-template fit for the same star gives a different period (P_claim 0.0696 d, EB2) and passes our in-eclipse/out-of-eclipse pixel test; the two period measurements disagree and the disagreement is unresolved here. Candidate 2 has no bulgevarnew candidate within 37 arcsec. Per-candidate bvnew_overlap and eclipse_overlap flags are in tables.txt.")
    body.append("")
    body.append("Pixel-PASS EB-template candidates absent from the on-disk catalogues and from the earlier muse_eclipse bulge BLS passer list (rules frozen 2026-12-13). P_claim is the claimed template period (2P for EB2, where the secondary eclipse is distinct); P_best is the single-box best period before the 2P test. Depths are fractional primary (and secondary, where fitted) depths from the exact template. EB-template candidate means the frozen gates passed; it is not a confirmed eclipsing binary and no detached/contact subclass is claimed.")
    body.append(""); body.append(headline); body.append("")
    body.append("## What was searched"); body.append("")
    body.append("Program 1054 F146 night 2 (2026-09-29/30): 108 field-detector units, 35 good exposures each over about 5.0 h. Sample, detrending, masked-core cleaning and errors reuse the earlier bulge products read-only (code/bulge lcproc, 04_search.prepare, 04b_varindex.clean_f; varindex-style per-star sigma). Night 1 (2026-09-15/16, 10 exposures per unit) is used only for the alias-family test: for each night-2 candidate, frequencies f_best + k/Dt (k=-70..70, Dt the about 13.5 d centre gap) are folded on the position-matched night-1 star, because the night-2 period uncertainty spans many alias cycles across the gap. The best alias, its depth/SNR and a 50-permutation scramble p-value are recorded per candidate; night-1 coverage is partial (many stars have no night-1 counterpart within 0.5 arcsec, recorded N1_NOMATCH).")
    body.append("")
    body.append("## Novelty and dedup (bulgevarnew, muse_eclipse)")
    body.append("")
    body.append("- muse_bulgevarnew is a general-variable census: 1-harmonic and 2-harmonic Fourier refits (periods 0.25-12 h). Its rules state BLS is out of scope there and no eclipsing subclass is claimed. It contains no box/EB template search, so the EB-specific gates here are not a duplicate of its funnel. Overlap with its candidate list (2 arcsec) is flagged per candidate in tables.txt.")
    body.append("- muse_eclipse (complete, limits draft) ran a single-box BLS on bulge night 2 (P 0.03-0.21 d): 58 real passers against 98 scrambled and 20 inverted, 0 bulge pixel passes among 50 vetted, VSX not checked (control timeout), no Gaia DR4, and night 1 excluded entirely. This search is incremental to that work, stated plainly: (a) a two-eclipse template (primary plus secondary at phase 0.5 and a 2P odd/even resolution, EB1/EB2 classes) instead of single-box only; (b) the night-1 alias-family test; (c) fresh per-finalist OGLE/VSX/SIMBAD/Gaia-DR4 cones; (d) pixel vetting capped on EB-template survivors in the bulge. Any candidate within 2 arcsec of a muse_eclipse bulge passer is flagged prior-search-known and excluded from the headline UNKNOWN table (listed in tables.txt), so nothing here re-claims its passers.")
    body.append("- muse_occulters (single dips, PR714) and the exoplanet BLS searches (target populations, different gates) are different observables/populations and are not duplicated.")
    body.append("")
    body.append("## Frozen gates (2026-12-13T22:31Z, before any template fit in this task)")
    body.append("")
    body.append("Trigger (sliding boxes W=1,2,3 exposures, weighted local out-of-eclipse): best S_box>=8.5 and depth>=0.08; A2 requires at least 2 distinct windows with S>=4.5. Binned prescreen (50 phase bins, widths 2/3/6/10 bins, P 0.03-0.21 d, df=0.01/T_span): SNR>=8, depth>=0.08 to exact refit. Exact template: local period scan, duties 0.03/0.06/0.12/0.20, primary box plus secondary box at phase 0.5. Candidate gates (all): primary SNR>=10; depth>=0.10; at least 3 in-primary points and at least 2 primary events with a z<=-3 point; drop-best-event SNR>=7; median in-primary z<=-1.5 and duty<=0.30; odd/even agreement within 3 sigma and ratio in [0.5,2] (or EB2 at 2P with a distinct secondary depth>=0.05 at >=3 sigma); out-of-eclipse binned range <0.5xdepth (not a sine wave); centroid shift <3 sigma; per-star scrambled FAP p<=0.01 from 199 permutations on a coarse 200-frequency grid. Saturation tiers: mag>=17.5 CLEAN, mag<17.5 SATRISK (headline only with pixel PASS including no saturated-proxy pixel in the central 7x7). Amendments: A1 weighted trigger out-mean (mechanics, before any trigger run); A2 exact scan +-1% (timing, after one pilot unit; binned peak accuracy argument in the rules); A3 binned overflow guard, deterministic crc32 seeds, and a secondary-window offset bugfix in the exact scan (all before the full run); A4 night-1 unusable-unit flag for units with zero good exposures (diagnostic only, after the first alias run; pixel selection verified unchanged).")
    body.append("")
    body.append("## Real versus controls"); body.append(""); body.append("```"); body.append(s01.strip()); body.append(s02.strip()); body.append(s03.strip()); body.append(sinj.strip()); body.append("```"); body.append("")
    body.append("Trigger-stage controls are one inverted (-flux) run and one per-star scrambled realization per unit through the identical trigger/A2. Template-stage control is the per-star 199-permutation FAP gate above. Known-object positive control is via the on-disk exclusion (candidates matching known variables are counted in summary03; their periods/depths are in tables.txt) rather than a separate recovery run.")
    body.append("Pixel vetting (cap 12; frozen selection: night-1 alias-consistent first, CLEAN first, exact SNR descending, at most 2 per unit) uses Level-2 cutouts at the deepest in-primary exposure and the nearest out-of-eclipse exposure(s): PASS requires peak within 3 px and aperture(r=4 px)/catalogue aper04 in [0.5,1.6] at both phases, pixel depth between 0.5x and 2.0x the catalogue depth, deficit centroid within 1.5 px, largest single-pixel deficit <60% of the summed deficit, no saturated-proxy pixel (data >=900 DN/s) in the central 7x7 at out-of-eclipse, and the preceding-exposure latent test passed (same-pixel 3x3 mag<17 flags suspect). Pixel-selected failures:")
    body.append(""); body.append(failtab); body.append("")
    body.append("## Fresh disposition cones (2026-12-13)"); body.append("")
    body.append("Per service, a must-return control was run first (OGLE-BLG-ECL-172899 cone for VSX, Algol for SIMBAD, the same bulge EB position for the Gaia DR4 source cone); a service whose control failed is recorded NOT CHECKED per candidate below and in the cones log. VSX via VizieR TAP (type and period recorded), SIMBAD via the Harvard mirror TAP, Gaia DR4 via ESA TAP (gaiadr4.gaia_source cone, then gaiadr4.vari_eclipsing_binary and the DR4 vari classifier/summary tables by source_id for the nearest source; the vari tables are source_id-keyed), OGLE via a VizieR TAP schema probe plus the on-disk OGLE-OCVS exclusion already applied, and the Skydex index at 10 arcsec. Cones queried at 5 arcsec radius with separations recorded (2 arcsec is the primary-match flag in the tables). Per-candidate results:")
    body.append(""); body.append(cones_txt); body.append("")
    body.append("## Limits and not checked"); body.append("")
    body.append("- Periods above 0.21 d (one night-2 span) are out of the periodic headline scope: a single eclipse per night separated by about 13.5 d admits a dense alias family, so two-night event pairs are counted only as the single-event trigger class and never claimed as periodic. The night-1 test therefore confirms or weakens a night-2 period only within its alias family; it does not produce a unique 13.5 d ephemeris.")
    body.append("- The binned prescreen and the duty grid (0.03-0.20) lose very narrow or very long eclipses; injection recovery fractions (tables) bound this loss for the injected grid. Contact systems with continuous variation fail the not-a-sine gate by design (they are the harmonic-search territory of muse_bulgevarnew).")
    body.append("- Aperture confirmation at catalogue level is replaced here by the centroid guard plus the pixel stage (stated limitation in the rules); blends with nn_distance <0.4 arcsec are flagged in tables.txt and a pixel PASS does not exclude a sub-pixel blend.")
    body.append("- Night-1 flags are diagnostics, not gates: night 1 has 10 exposures over about 1.35 h with trailed first exposures removed, and partial footprint coverage (N1_NOMATCH is a coverage statement).")
    body.append("- Any service whose control or query failed on 2026-12-13 is NOT CHECKED with the reason in tables.txt/cones log; the on-disk OGLE-OCVS/VSX/VIVACE exclusion was still applied to every candidate. Nothing was submitted to any catalogue or index.")
    body.append("")
    body.append("## Artefacts in this folder"); body.append("")
    body.append("- findings/assets/%s/stage_counts.webp"%ID)
    body.append("- findings/assets/%s/finalist_lightcurves.webp"%ID)
    body.append("- findings/assets/%s/finalist_stamps.webp"%ID)
    body.append("- findings/code/%s/tables.txt"%ID)
    text="\n".join(fm)+"\n"+"\n".join(body)+"\n"
    os.makedirs(os.path.join(S,"assets"),exist_ok=True); os.makedirs(os.path.join(S,"code"),exist_ok=True)
    open(os.path.join(S,ID+".md"),"w").write(text)
    for fn in ["stage_counts.webp","finalist_lightcurves.webp","finalist_stamps.webp"]:
        src=os.path.join(WORK,fn)
        if os.path.exists(src): shutil.copy(src,os.path.join(S,"assets",fn))
    T=[]
    T.append("### summary01.txt\n"+s01)
    T.append("### summary02.txt\n"+s02)
    T.append("### summary03.txt\n"+s03)
    T.append("### summary_inject.txt\n"+sinj)
    if os.path.exists(os.path.join(WORK,"cones_log.txt")):
        T.append("### cones_log.txt\n"+open(os.path.join(WORK,"cones_log.txt")).read())
    cols=["unit","star","ra","dec","mag","tier","P_claim","P_best","duty_best","depth_claim","depth2","eb_class","exact_snr","p_scr","n1_flag","n1_best_P","n1_best_depth","n1_best_snr","unknown","known_flag","known_id","known_src","known_sep","eclipse_overlap","eclipse_sep","bvnew_overlap","bvnew_sep"]
    cols=[c for c in cols if c in C.columns]
    T.append("### candidates_excl.csv (all template candidates, selected columns)\n"+C.to_csv(index=False,columns=cols))
    T.append("### pixel_results.csv\n"+PX.to_csv(index=False))
    if cones is not None: T.append("### cones.csv\n"+cones.to_csv(index=False))
    if os.path.exists(os.path.join(WORK,"injections.csv")):
        T.append("### injections.csv\n"+open(os.path.join(WORK,"injections.csv")).read())
    if os.path.exists(os.path.join(WORK,"stage_counts01.csv")):
        T.append("### stage_counts01.csv\n"+open(os.path.join(WORK,"stage_counts01.csv")).read())
    bundle="\n".join(T)
    open(os.path.join(S,"code","tables.txt"),"w").write(bundle)
    print("tables.txt bytes",len(bundle.encode()))
    for fn in glob.glob(os.path.join(CODE,"*.py"))+glob.glob(os.path.join(CODE,"*.sh")):
        if os.path.basename(fn)=="run_search.sh": continue  # kurn-only launcher with absolute project path; not staged
        shutil.copy(fn,os.path.join(S,"code",os.path.basename(fn)))
    _rs=os.path.join(S,"code","run_search.sh")
    if os.path.exists(_rs): os.remove(_rs)
    print("wrote draft",S,"headline pass",n_pass,"unknown",n_unk,"pass_all",n_all)
if __name__=="__main__":
    main()
