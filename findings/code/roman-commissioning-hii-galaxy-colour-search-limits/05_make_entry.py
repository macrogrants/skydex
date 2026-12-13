import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, numpy as np
from PIL import Image
ID="roman-commissioning-hii-galaxy-colour-search-limits"
OUT="skydex/muse_hiigal/"+ID
os.makedirs(OUT,exist_ok=True)
for f in ["fig_funnel.png","fig_pointtier.png"]:
    p="work/muse_hiigal/"+f
    if os.path.exists(p):
        Image.open(p).convert("RGB").save(OUT+"/"+f.replace(".png",".webp"),quality=85)
F=pd.read_csv("work/muse_hiigal/funnel.csv",dtype={"prog":str}); C=pd.read_csv("work/muse_hiigal/controls.csv",dtype={"prog":str})
def fin(prog,control,step=None):
    d=F[(F.prog==prog)&(F.control==control)]
    if step: d=d[d.step==step]
    return int(d.n.iloc[-1]) if len(d) else 0
def ctrl(prog,needle):
    d=C[(C.prog==prog)&(C.control.str.contains(needle))]
    return d.iloc[0] if len(d) else None
parts=[]
for prog in ["1062","1084"]:
    real=fin(prog,"real_primary","H5_kink"); sh=ctrl(prog,"shuffle"); mir=fin(prog,"C2_absorption"); sg=ctrl(prog,"shifted"); pt=fin(prog,"real_point_tier"); nm=ctrl(prog,"nearmiss")
    parts.append(prog+" real="+str(real)+" shuffle="+str(round(float(sh.n),1))+"+-"+str(round(float(sh.sd),1))+" mirror="+str(mir)+" shifted="+str(int(sg.n))+" pointtier="+str(pt)+" nearmiss="+str(int(nm.n)))
summary="; ".join(parts)
try:
    PC=pd.read_csv("work/muse_hiigal/positive_control_pr726.csv")
    pc_txt="PR726 control: "+str(int(PC.in_sample.sum()))+" of 18 in 1084 sample within 1.5 arcsec; colour H4H5 pass "+str(int(PC.colour_only_H4H5.sum()))+"; full primary pass "+str(int(PC.all_H0_H5_primary.sum()))+"."
except Exception:
    pc_txt="PR726 positive control not available (see tables)."
try:
    PV=pd.read_csv("work/muse_hiigal/pixel_verdicts.csv",dtype={"prog":str})
    pix_txt="Pixel P1-P5 automated on frozen cap 20/prog: pass "+str(int(PV.pixel_pass.sum()))+" of "+str(len(PV))+". No visual claim."
except Exception:
    pix_txt="Pixel verdicts not available."
try:
    KN=pd.read_csv("work/muse_hiigal/known_matches.csv")
    kn_txt="Known dispositions for "+str(len(KN))+" rows in tables.txt (SIMBAD/NED cones, Skydex match, PR726 cross-match)."
except Exception:
    kn_txt="Known checks not available."
claim=("A catalogue colour search for HII-galaxy candidates in Roman 1062 (EDFS, six filters) and 1084 (PFAC, five filters) finds no population in excess of controls. "
"The frozen box (written 2026-12-13 before any real colour count) requires detection at S/N at least 5 every filter (8 in F158/F184), F158 AB 19.0-25.5, compact-extended shapes, repeat and neighbour cuts, a continuum guard (F106-F184 at most 0.60, F087-F184 at most 0.80), and a single-band line-boost kink (neighbour-interpolated excess at least 0.20 mag at 3 sigma, or blue-edge reversal), motivated by synthetic HII spectra boosting one Roman band by 0.3-0.5 mag. "
"Final counts ("+summary+") are far below colour-shuffled controls in both fields; absorption-mirror and shifted-guard controls show ordinary continuum curvature and breaks dominate the box. "
"Broadband colours cannot separate HII galaxies from continuum starbursts, AGN, planetary nebulae, hot stars or red-break galaxies; no redshift or class is claimed. "+pc_txt+" "+pix_txt+" No new population is claimed; this is a scoped limit on this colour box.")
L=[]
L.append("---")
L.append("id: "+ID)
L.append("name: \"Roman commissioning fields: HII-galaxy colour-candidate search and its limits\"")
L.append("short_description: \"HII-galaxy colour kink box in 1062/1084: no excess over shuffled/mirror controls; limits only\"")
L.append("claim: \""+claim+"\"")
L.append("claim_type: null-result")
L.append("status: candidate")
L.append("kind: hii-galaxy-colour-search-limits")
L.append("moving: false")
L.append('discoverer: "@pmcao, Anna Cao, Alex Cao"')
L.append("discovered_date: \"2026-12-13\"")
L.append("viewer: figure")
L.append("images:")
L.append("  cutout: null")
L.append("  cutout_label: null")
L.append("  cutouts:")
L.append("  - src: findings/assets/"+ID+"/fig_funnel.webp")
L.append("    label: \"Final-cut counts per program: real primary vs shuffled mean, absorption mirror, shifted guard, point tier, near-miss (log scale)\"")
L.append("  - src: findings/assets/"+ID+"/fig_pointtier.webp")
L.append("    label: \"H5 passers by F158 magnitude: primary compact-extended vs point-like stellar-locus tier (log scale)\"")
L.append("  crosshair: false")
L.append("  survey: auto")
L.append("  blink_surveys: []")
L.append("  figure: findings/assets/"+ID+"/fig_funnel.webp")
L.append("  figure_caption: \"Frozen HII-galaxy colour-kink box final counts vs controls in 1062 and 1084 (log scale). Real is below shuffled in both fields.\"")
L.append("coords:")
L.append("  ra_deg: null")
L.append("  dec_deg: null")
L.append("  epoch_mjd: null")
L.append("identifiers:")
L.append("- Roman WFI program 1062")
L.append("- Roman WFI program 1084")
L.append("summary_rows:")
L.append("- label: \"Searched (stacked sources)\"")
L.append("  value: \"2,503,208 (1062), 5,054,785 (1084)\"")
L.append("  dim: \"L3 sky-cell L4 catalogues linked across filters/visits (muse_bluecompact stacked samples, read-only); 100 px from cell edges; aper02 EE-corrected\"")
L.append("- label: \"Frozen box\"")
L.append("  value: \"kink excess at least 0.20 mag (3 sigma) or blue-edge reversal, plus continuum guard\"")
L.append("  dim: \"guard F106-F184 at most 0.60 and F087-F184 at most 0.80; S/N at least 5 every filter (8 in F158/F184), F158 19.0-25.5, compact-extended, neighbour cuts; rules frozen 2026-12-13 before real counts\"")
L.append("- label: \"Real vs controls at final cut\"")
L.append("  value: \""+summary+"\"")
L.append("  dim: \"shuffle x10 per cell; absorption mirror excess at most -0.20; shifted guard +0.50 mag; near-miss 0.15 internal only\"")
L.append("- label: \"Positive control (PR726 grism)\"")
L.append("  value: \""+pc_txt+"\"")
L.append("  dim: \"18 PR726 spectroscopic candidates (1088 grism, read-only) matched within 1.5 arcsec to 1084 sample\"")
L.append("- label: \"Pixel verification\"")
L.append("  value: \""+pix_txt+"\"")
L.append("  dim: \"automated L3 growth, centroid, spike, neighbour and presence tests P1-P5 on frozen cap 20/prog by kink sigma; no visual classification claimed\"")
L.append("- label: \"Known-object dispositions\"")
L.append("  value: \""+kn_txt+"\"")
L.append("  dim: \"SIMBAD and NED 10-arcsec cones with must-return controls, Skydex match.py (no rebuild), PR726 cross-match within 5 arcsec; log in tables\"")
L.append("- label: \"Point-like tier\"")
L.append("  value: \"per-magnitude counts in tables.txt and fig_pointtier\"")
L.append("  dim: \"colour-passing point-like sources are the stellar-locus contamination estimate (hot stars, PNe, compact HII regions), never promoted\"")
L.append("credit:")
L.append('  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"')
L.append('  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"')
L.append("  observed_by: \"Roman Space Telescope WFI commissioning programs 1062 and 1084 (public archive); PR726 grism positions from program 1088 read-only\"")
L.append("reproduce:")
L.append("  command: sh findings/code/"+ID+"/run_all.sh")
L.append("  files:")
L.append("  - path: findings/code/"+ID+"/tables.txt")
L.append("    label: \"Bundled funnel, controls, point-tier, positive control, pixel cap verdicts, known dispositions, theory and calibration tables\"")
L.append("  - path: findings/code/"+ID+"/RULES.md")
L.append("    label: \"Frozen dated rules, theory justification, degeneracy statement and controls\"")
L.append("evidence: |")
L.append("  Boundary: PR726 is spectroscopic (1088 grism); this is a catalogue colour-kink search in 1062/1084 imaging and claims no line, redshift or class. muse_bluecompact PR845 searched monotonic blue continuum; this box requires a kink or reversal (overlap flagged in tables).")
L.append("  Theory: synthetic HII spectra (00_theory.py) boost one Roman band by 0.33-0.53 mag where H-alpha or [OIII] lands in it; interpolated excesses are typically 0.12-0.39 mag in those windows, motivating the 0.20 threshold and stated incompleteness.")
L.append("  Degeneracy: AGN lines, continuum starbursts, planetary nebulae and compact HII regions (point tier), hot stars, and Balmer-break galaxies can all produce a kink; mirror and shifted controls measure the break population.")
L.append("  Pixel cap: thousands of passers exceed the frozen cap of 20 per program ranked by kink sigma; the cap is a morphology check on the extreme tail only and cannot rescue a population claim below shuffled controls.")
L.append("  Latent: sources are stacked multi-visit; distinct-date counts are in pixel tables. No claim rests on a single date in this limits framing.")
L.append("  Not checked: forced photometry, spectroscopy, dedicated HII catalogues beyond SIMBAD cones (attempted and logged), injection completeness for real HII galaxies, human visual classification, programs beyond 1062/1084.")
L.append("---")
open(OUT+"/"+ID+".md","w").write("\n".join(L)+"\n")
print("wrote entry claim chars",len(claim))
