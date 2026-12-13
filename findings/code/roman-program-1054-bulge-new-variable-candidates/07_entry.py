import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Entry + draft assembly (RULES 2026-12-13): headline UNKNOWN-OBJECTS table from
pixel PASS candidates; tables.txt bundle; draft in skydex/muse_bulgevarnew/<id>/.
Credit lines exact per task prompt."""
import glob, shutil, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
CODE=os.path.join(ROOT,"code","muse_bulgevarnew")
ID="roman-program-1054-bulge-new-variable-candidates"
S=os.path.join(ROOT,"skydex","muse_bulgevarnew",ID)
def yq(s):
    return chr(39)+str(s).replace(chr(39),chr(39)+chr(39))+chr(39)
def readtxt(name):
    p=os.path.join(WORK,name)
    return open(p).read() if os.path.exists(p) else "(missing %s)"%name
def main():
    R=pd.read_csv(os.path.join(WORK,"refit.csv"),low_memory=False)
    C=pd.read_csv(os.path.join(WORK,"candidates_n1.csv"),low_memory=False)
    PX=pd.read_csv(os.path.join(WORK,"pixel_results.csv"),low_memory=False)
    cones=None
    if os.path.exists(os.path.join(WORK,"cones.csv")):
        cones=pd.read_csv(os.path.join(WORK,"cones.csv"),low_memory=False)
    summ01=readtxt("summary01.txt"); summ02=readtxt("summary02.txt"); summ03=readtxt("summary03.txt")
    H=PX[PX.pixel_pass==True].copy()
    # merge candidate info into headline rows
    keyC={(str(r.unit),int(r.star)):r for r in C.itertuples()}
    def crow(r):
        return keyC.get((str(r.unit),int(r.star)))
    n_pass=len(H); n_unk=int(C.unknown.sum()); n_all=int(R.pass_all.sum())
    claim_type="candidate list" if n_pass>0 else "null-result"
    # headline table (markdown)
    hdr="| # | unit star | RA deg | Dec deg | F146 mag | tier | P h | model | amp frac | dchi | p_scr | night-1 | in bycatch A | nearest on-disk known |"
    sep="|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    trows=[]
    for i,(_,r) in enumerate(H.iterrows(),1):
        c=crow(r)
        if c is None: continue
        Pc=float(c.P1) if c.claim=="1h" else float(c.P2)
        dc=float(c.dchi1) if c.claim=="1h" else float(c.dchi2)
        am=float(c.amp1) if c.claim=="1h" else float(c.amp2)
        kn="%s (%s, %.2f arcsec)"%(c.known_name,c.known_src,float(c.known_sep))
        trows.append("| %d | %s %d | %.6f | %.6f | %.2f | %s | %.4f | %s | %.3f | %.0f | %.3f | %s | %s | %s |"%(
            i,r.unit,int(r.star),float(r.ra),float(r.dec),float(r.mag),r.tier,Pc,c.claim,am,dc,float(c.p_scr),c.n1_flag,"yes" if bool(c.bycatchA) else "no",kn))
    headline="\n".join([hdr,sep]+trows) if trows else "No pixel-PASS unknown candidate (see pixel-selected failures table in tables.txt)."
    failrows=[]
    for _,r in PX[PX.pixel_pass!=True].iterrows():
        c=crow(r)
        Pc=float(c.P1) if (c is not None and c.claim=="1h") else (float(c.P2) if c is not None else np.nan)
        failrows.append("| %s %d | %.6f | %.6f | %.2f | %s | %.4f | %s | %s |"%(
            r.unit,int(r.star),float(r.ra),float(r.dec),float(r.mag),r.tier,Pc,str(getattr(r,"n1_flag","")),str(getattr(r,"pixel_fail_reasons",""))))
    failtab="\n".join(["| unit star | RA | Dec | mag | tier | P h | night-1 | pixel fail reasons |","|---|---|---|---|---|---|---|---|"]+failrows) if failrows else "none"
    cones_txt="cones not run"
    if cones is not None:
        parts=[]
        for _,r in cones.iterrows():
            parts.append("- %s %d (pixel_pass=%s): SIMBAD: %s VSX: %s GaiaDR4: %s"%(r.unit,int(r.star),r.pixel_pass,r.simbad,r.vsx,r.gaia_dr4))
        cones_txt="\n".join(parts)
    claim=("A Roman-native period search was run on program 1054 night-2 (2026-09-29/30) F146 light curves "
           "(108 units x 35 exposures, 2738641 varindex stars, mag 15.5-21.0) with the prior bulge detrending "
           "reused read-only, for periodic variables absent from the on-disk OGLE/VSX/VIVACE bulge catalogues. "
           "Rules were frozen on 2026-12-13 before any OGLE matching (Amendments A1-A2 recorded in the rules). "
           "A fine 1-harmonic and 2-harmonic grid (0.25-12 h) refit of the frozen screen (3020 stars) plus per-star "
           "199-permutation scrambled false-alarm gates leaves %d candidate(s) passing all gates, %d of them unknown "
           "to the on-disk catalogues at 1 arcsec; %d capped pixel-vetted finalist(s) pass Level-2 pixel, saturation-proxy "
           "and preceding-exposure latent checks and are listed in the UNKNOWN-OBJECTS table with periods. "
           "No variable-star subclass is claimed for any candidate. Candidates already present in the earlier "
           "unvetted bycatch-A table are flagged as such and are not claimed as first discoveries."%(n_all,n_unk,n_pass))
    short="1054 night-2 Roman-native period search: %d pixel-vetted new periodic variable candidates"%n_pass
    if len(short)>120: short=short[:117].rstrip()
    fm=[]
    fm.append("---")
    fm.append("id: "+ID)
    fm.append("name: "+yq("Roman program 1054 bulge new periodic variable candidates from a night-2 F146 period search"))
    fm.append("short_description: "+yq(short))
    fm.append("claim: "+yq(claim))
    fm.append("claim_type: "+claim_type)
    if n_pass>0: fm.append("batch_count: %d"%n_pass)
    fm.append("status: candidate")
    fm.append("kind: bulge-new-variable-candidates")
    fm.append("moving: false")
    fm.append("discoverer: "+yq("@pmcao, Anna Cao, Alex Cao"))
    fm.append("discovered_date: "+yq("2026-12-13"))
    fm.append("viewer: figure")
    fm.append("images:")
    fm.append("  cutout: null")
    fm.append("  cutout_label: null")
    fm.append("  fov_arcsec: 36")
    fm.append("  survey: auto")
    fm.append("  blink_surveys: []")
    fm.append("  scale_label: null")
    fm.append("  figure: findings/assets/%s/stage_counts.webp"%ID)
    fm.append("  figure_caption: "+yq("Stage counts: frozen screen, harmonic refit gates, scrambled-FAP gate, on-disk OGLE/VSX/VIVACE exclusion, and pixel PASS."))
    fm.append("coords:")
    fm.append("  ra_deg: null")
    fm.append("  dec_deg: null")
    fm.append("  epoch_mjd: null")
    fm.append("identifiers:")
    fm.append("- Roman program 1054 (Galactic bulge), F146 night 2 2026-09-29/30 (primary) and night 1 2026-09-15/16 (consistency diagnostic)")
    fm.append("- On-disk catalogues (read-only): work/bulge2/known_variables.csv (VSX, OGLE-OCVS, VIVACE, assembled 2026-12-11); earlier unvetted bycatch-A table flagged per candidate")
    fm.append("summary_rows:")
    for lab,val,dim in [
        ("searched varindex stars (night 2)","2738641","108 units x 35 F146 exposures; frozen screen 3020 stars (Track S 1008 + Track H 2026, overlap 14)"),
        ("pass all gates (incl. scrambled FAP)","%d"%n_all,"global scrambled coarse control in tables.txt (summary02)"),
        ("unknown to on-disk catalogues","%d"%n_unk,"no known_variables row within 1 arcsec and no lpv/o3lpv row within 3 arcsec"),
        ("pixel PASS headline candidates","%d"%n_pass,"cap 12 pixel-selected finalists; saturation tiers and latent test in tables"),
        ("cuts frozen","2026-12-13","before OGLE matching; Amendments A1 (screen breadth, aggregates only) and A2 (cones scope)")]:
        fm.append("- label: "+yq(lab)); fm.append("  value: "+yq(val)); fm.append("  dim: "+yq(dim))
    files=[("tables.txt","Concatenated result tables: stage summaries, headline and failure tables, pixel results, cones log, injections"),
           ("run_all.sh","Gated chain (1 worker, load<27): screen, refit, exclusion, night-1, pixel, cones, figures, entry"),
           ("01_screen.py","Frozen Track S/H screen over all night-2 varindex stars"),
           ("02_refit.py","Fine 1h/2h harmonic refit, pointing model, per-star scrambled FAP, global scramble control, injections"),
           ("03_exclude.py","On-disk OGLE/VSX/VIVACE exclusion (unknown definition), bycatch-A overlap, VSX P<1d positive control"),
           ("02b_n1.py","Night-1 fixed-period consistency diagnostic"),
           ("04_pixel.py","Level-2 pixel vetting (cap 12) with saturation-proxy and latent predecessor checks"),
           ("05_cones.py","Fresh VSX/SIMBAD/GaiaDR4-vari/Skydex disposition cones with per-service controls"),
           ("06_figs.py","Stage-count, light-curve and stamp figures"),
           ("07_entry.py","This entry generator"),
           ("calcut.py","Level-2 cutout range-request reader (copied from earlier bulge pixel work)"),
           ("occ_common.py","Range-request helpers")]
    fm.append("reproduce:")
    fm.append("  command: sh findings/code/%s/run_all.sh"%ID)
    fm.append("  files:")
    for fn,lab in files:
        fm.append("  - path: findings/code/%s/%s"%(ID,fn)); fm.append("    label: "+yq(lab))
    fm.append("  data_inputs: Roman program 1054 F146 light-curve products of the earlier bulge searches (night-2 varindex and night-1/night-2 light-curve matrices, read-only) detrended with the prior bulge code read-only; on-disk VSX/OGLE-OCVS/VIVACE tables (2026-12-11) for exclusion; public Level-2 cal images by range request for pixel vetting; fresh read-only TAP cones 2026-12-13 (see body)")
    fm.append("credit:")
    fm.append("  found_by: "+yq("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"))
    fm.append("  measured_by: "+yq("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"))
    fm.append("  observed_by: "+yq("Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)"))
    fm.append("reported_to: not yet")
    fm.append("---")
    body=[]
    body.append("# Roman program 1054 bulge new periodic variable candidates")
    body.append("")
    body.append("## Headline UNKNOWN-OBJECTS table")
    body.append("")
    body.append("Pixel-PASS candidates absent from the on-disk catalogues (rules frozen 2026-12-13). Periods are Roman night-2 harmonic-refit periods; no subclass is claimed. Candidates flagged in bycatch A were already listed in that earlier unvetted table (see Novelty); the new content here is the expanded harmonic search, scrambled-FAP gate, night-1 diagnostic, saturation tiers, pixel vetting and fresh cones applied uniformly.")
    body.append("")
    body.append(headline)
    body.append("")
    body.append("## What was searched")
    body.append("")
    body.append("Program 1054 F146 night 2 (2026-09-29/30): 108 field-detector units, 35 exposures each over about 5.0 h, 2,738,641 stars in the existing varindex product (mag 15.5-21.0). Detrending, masked-core epoch cleaning and errors reuse code/bulge (lcproc, 04_search.prepare, 04b_varindex.clean_f) read-only, with each star varindex sigma. Night 1 (2026-09-15/16, 10 exposures per unit over about 1.35 h, matrices on disk) is a fixed-period consistency diagnostic only (position-matched, phase free); no cross-gap phase coherence is claimed.")
    body.append("")
    body.append("## Novelty (why this is not bulgecross, bulgevar4 or bycatch A)")
    body.append("")
    body.append("- muse_bulgecross (PR908 draft) is a known-variable recovery census: its rules state unknowns are counted, never listed. It made no new-candidate list and no pixel vetting of unknowns.")
    body.append("- bulgevar4 (wave 12) was scoped as Gaia DR4 variability tables cross Roman verification; no folders or products exist on disk for it. This search is Roman-native: periods are measured in Roman data first, catalogues are used afterwards for exclusion and disposition.")
    body.append("- The earlier bulge bycatch A (code/bulge/16_bycatch.py, README) listed 584 uncatalogued short-period periodic stars from a night-2 coarse 1-harmonic grid with VSX/VIVACE 0.5 arcsec exclusion only, explicitly not individually vetted: no OGLE-OCVS exclusion, no per-star scrambled FAP, no night-1 check, no saturation tiers, no pixel vetting, no fresh cones. This entry expands (2-harmonic track, finer grid) and vets that material under frozen gates; the bycatch-A column flags overlap per candidate and no vetted bycatch member is presented as a first discovery.")
    body.append("- BLS eclipse (muse_eclipse) and single-dip (muse_occulters) searches are different observables and are out of scope here.")
    body.append("")
    body.append("## Frozen gates (2026-12-13, before OGLE matching)")
    body.append("")
    body.append("Screen: Track S = bycatch-A cuts verbatim (sin_dchi>=300, sin_rchi<=2.5, beats pointing model by >=100, P<=6 h, amp>=0.02, nvis=10, nbad<=2; 1008 stars). Track H prefilter (Amendment A1, aggregate counts only): strong visit-mean variability or near-threshold sinusoids beating the pointing model (2026 stars; union 3020). Refit: fine log grid 0.25-12 h, 180 points, 1-harmonic and 2-harmonic weighted fits. Candidate gates: claiming-model dchi>=300 (1h) or dchi2>=350 with dchi2-dchi1>=80 (2h); rchi<=2.5; headline period 0.25-6 h (6-12 h diagnostics only); semi-amplitude>=0.02; beats 5-level pointing model by >=100; per-star scrambled FAP from 199 exposure permutations (coarse grid) p<=0.01. Saturation tiers: mag<17.5 is saturation-risk (catalogue fluxes suspect below F146 17.5 in prior LMC/bulge lessons), mag>=17.5 clean; headline saturation-risk candidates require pixel PASS including no saturated-proxy pixel (central 7x7, >=900 DN/s) at maximum phase. Unknown: no on-disk known_variables row within 1.0 arcsec and no OGLE-OCVS lpv/o3lpv row within 3.0 arcsec.")
    body.append("")
    body.append("## Real versus controls")
    body.append("")
    body.append("```")
    body.append(summ01.strip())
    body.append(summ02.strip())
    body.append(summ03.strip())
    body.append("```")
    body.append("")
    body.append("Pixel vetting (cap 12, frozen selection: clean tier first, night-1 consistent first, claiming dchi descending, at most 2 per unit) uses Level-2 F146 cutouts at catalogue maximum/minimum epochs: PASS requires aperture(r=4 px)/catalogue aper04 in [0.5,1.6] and peak within 3 px at both phases, no saturated-proxy pixel at maximum, and the preceding-exposure latent test passed (same detector pixel 3x3 sum mag<17 flags suspect). Pixel-selected failures:")
    body.append("")
    body.append(failtab)
    body.append("")
    body.append("## Fresh disposition cones (2026-12-13)")
    body.append("")
    body.append("Each service was controlled first (a service whose control failed is recorded NOT CHECKED in tables.txt / cones_log): VSX via VizieR TAP (control OGLE-BLG-ECL-172899), SIMBAD via CDS/Harvard TAP (control cone in the bulge field), Gaia DR4 via ESA TAP (gaiadr4.gaia_source cone, then DR4 vari tables by source_id, since the vari tables are source_id-keyed), and the Skydex index via match.py at 10 arcsec. Radius 5 arcsec for VSX/SIMBAD/Gaia cones. Per-candidate results:")
    body.append("")
    body.append(cones_txt)
    body.append("")
    body.append("## Limits and not checked")
    body.append("")
    body.append("- Periods above 6 h, BLS eclipse shapes, single dips/flares and two-epoch-only variables are out of scope; a candidate period is a night-2 (about 5 h span) harmonic period with alias/harmonic ambiguity recorded in tables.txt, not a monitored ephemeris.")
    body.append("- Night 1 spans only about 1.35 h with trailed first exposures removed by the prior quality cuts; its flag is a consistency diagnostic, not confirmation and not a veto (printed per candidate).")
    body.append("- Saturation-risk tier (mag<17.5) catalogue amplitudes are suspect; tier is printed per candidate and pixel saturation-proxy results are in tables.txt.")
    body.append("- Crowded blends (nn_distance) are recorded in tables.txt; a pixel PASS at 0.11 arcsec pixels does not exclude a sub-pixel blend, and no subclass (eclipsing, RR Lyrae, delta Scuti, rotational) is claimed from single-filter 5 h data.")
    body.append("- Services whose control or query failed on 2026-12-13 are recorded as NOT CHECKED per candidate in tables.txt; the offline validator does not test external catalogues. Nothing was submitted to any catalogue or index.")
    body.append("")
    body.append("## Artefacts in this folder")
    body.append("")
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
    # tables.txt bundle (keep under the 500 KB staged-file limit)
    T=[]
    T.append("### summary01.txt\n"+summ01)
    T.append("### summary02.txt\n"+summ02)
    T.append("### summary03.txt\n"+summ03)
    if os.path.exists(os.path.join(WORK,"cones_log.txt")):
        T.append("### cones_log.txt\n"+open(os.path.join(WORK,"cones_log.txt")).read())
    cols=["unit","star","ra","dec","mag","tier","track","claim","P1","dchi1","amp1","P2","dchi2","amp2","p_scr","unknown","known_name","known_src","known_cls","known_sep","lpv_sep","bycatchA","bycatchA_sep","n1_flag","dchi_n1_atP","amp_n1_atP"]
    cols=[c for c in cols if c in C.columns]
    T.append("### candidates_n1_unknown_plus_pixel_selected.csv\n"+C[(C.unknown==True)].to_csv(index=False,columns=cols))
    T.append("### pixel_results.csv\n"+PX.to_csv(index=False))
    if cones is not None: T.append("### cones.csv\n"+cones.to_csv(index=False))
    if os.path.exists(os.path.join(WORK,"injections.csv")):
        T.append("### injections.csv\n"+open(os.path.join(WORK,"injections.csv")).read())
    bundle="\n".join(T)
    open(os.path.join(S,"code","tables.txt"),"w").write(bundle)
    print("tables.txt bytes",len(bundle.encode()))
    for fn in glob.glob(os.path.join(CODE,"*.py"))+glob.glob(os.path.join(CODE,"*.sh")):
        shutil.copy(fn,os.path.join(S,"code",os.path.basename(fn)))
    print("wrote draft",S,"headline pass",n_pass,"unknown",n_unk,"pass_all",n_all)
if __name__=="__main__":
    main()
