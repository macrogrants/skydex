import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pathlib, json, shutil
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/"work/muse_gaiadr41061spec"
BASE=ROOT/"skydex/muse_gaiadr41061spec"; ATT=BASE/"attach"
BASE.mkdir(parents=True,exist_ok=True); ATT.mkdir(parents=True,exist_ok=True)
ID="roman-1061-gaia-dr4-spec-search"
CRA,CDEC=52.67917,-52.53056
canary=(OUT/"canary_verdict.txt").read_text().strip() if (OUT/"canary_verdict.txt").exists() else "MISSING"
summary=json.loads((OUT/"summary_counts.json").read_text()) if (OUT/"summary_counts.json").exists() else {}
known=json.loads((OUT/"known_summary.json").read_text()) if (OUT/"known_summary.json").exists() else {}
executed=(canary=="PASS" and summary.get("status")=="EXECUTED")
endpoint=(OUT/"endpoint.txt").read_text().strip() if (OUT/"endpoint.txt").exists() else "unknown"
failed_tiles=(OUT/"failed_tiles.txt").read_text().strip() if (OUT/"failed_tiles.txt").exists() else "unknown"
planted=(OUT/"planted_test.txt").read_text().strip() if (OUT/"planted_test.txt").exists() else "NOT RUN"
# ---------- figures ----------
# fig1 cone map
fig,ax=plt.subplots(figsize=(6.2,5.2))
if executed and (OUT/"spec_union_classified.csv").exists():
    sp=pd.read_csv(OUT/"spec_union_classified.csv",dtype={"source_id":str})
    x=(sp.ra.values-CRA)*np.cos(np.radians(CDEC)); y=sp.dec.values-CDEC
    cls=sp.assigned_class.astype(str).values
    for c,col in [("GALAXY","tab:blue"),("QSO","tab:red")]:
        msk=np.array([(v==c) or v.endswith(" "+c) for v in cls])
        if msk.any(): ax.scatter(x[msk],y[msk],s=7,c=col,alpha=0.7,label=c)
    other=~(np.array([(v in ("GALAXY","QSO")) or v.endswith(" GALAXY") or v.endswith(" QSO") for v in cls]))
    if other.any():
        _idx=np.where(other)[0]
        if len(_idx)>5000: _idx=np.random.default_rng(1).choice(_idx,5000,replace=False)  # display subsample only
        ax.scatter(x[_idx],y[_idx],s=3,c="0.6",alpha=0.6,label="other/gum/gravlens (display subsample)")
    if (OUT/"known_verdicts.csv").exists():
        kv=pd.read_csv(OUT/"known_verdicts.csv",dtype={"source_id":str})
        hu=kv[kv.label=="HEADLINE-UNKNOWN"] if len(kv) else kv
        if len(hu):
            ax.scatter((hu.ra.values-CRA)*np.cos(np.radians(CDEC)),hu.dec.values-CDEC,s=90,marker="*",c="gold",edgecolors="k",label="HEADLINE-UNKNOWN")
    ax.legend(fontsize=8,markerscale=2)
else:
    ax.text(0,0,"NOT EXECUTED\ncanary NOT_CHECKED\n(no rows fabricated)",ha="center",va="center",fontsize=11)
th=np.linspace(0,2*np.pi,200); ax.plot(1.3*np.cos(th),1.3*np.sin(th),"k--",lw=1,label="1.3 deg cone")
ax.plot(0,0,"k+",ms=12)
ax.set_xlabel("dx cos(dec) (deg)"); ax.set_ylabel("dy (deg)"); ax.set_title("Gaia DR4 spec entries in 1061 cone\ncentre 52.67917, -52.53056")
fig.tight_layout(); fig.savefig(BASE/"fig_cone.png",dpi=110); plt.close(fig)
from PIL import Image as _Im
_p=BASE/"fig_cone.png"; _im=_Im.open(_p)
if _im.width>1100: _im=_im.resize((1100,int(_im.height*1100/_im.width)))
_im=_im.convert("RGB").quantize(colors=128,method=2)
_im.save(_p,optimize=True)
print("fig_cone resized",_im.size,_p.stat().st_size,flush=True)
# fig2 real vs shifted
fig,ax=plt.subplots(figsize=(6.5,4.5))
if executed:
    real=summary.get("roman_matched_1as",0); shift=summary.get("shifted_roman_1as",0)
    h=summary.get("headline_candidates_H",0); h13s=summary.get("H13_shifted_1as",0)
    bars=ax.bar(["spec union\nRoman <=1as","H1-H3 subset\n+60as Dec shift"],[real,h13s],color=["tab:blue","tab:orange"])
    ax.bar(["headline H\ncandidates"],[h],color="gold",edgecolor="k")
    for b,v in zip(ax.patches,[real,h13s,h]): ax.text(b.get_x()+b.get_width()/2,v,str(v),ha="center",va="bottom")
    ax.set_ylabel("objects")
else:
    ax.text(0.5,0.5,"NOT EXECUTED (TAP canary NOT_CHECKED)",ha="center",va="center",fontsize=11); ax.axis("off")
ax.set_title("Real vs shifted Roman matches (1 arcsec)")
fig.tight_layout(); fig.savefig(BASE/"fig_counts.png",dpi=130); plt.close(fig)
for p in (BASE/"fig_cone.png",BASE/"fig_counts.png"):
    print(p.name, p.stat().st_size, flush=True)
# ---------- tables bundle ----------
kv=pd.read_csv(OUT/"known_verdicts.csv",dtype={"source_id":str}) if (OUT/"known_verdicts.csv").exists() else pd.DataFrame()
lines=[]
lines.append("muse_gaiadr41061spec tables bundle")
lines.append(f"Canary: {canary}  Endpoint (02): {endpoint}")
lines.append("Frozen BEFORE ranking: work RULES.md (2026-12-14 14:03 UTC)")
lines.append("House credit discoverer @pmcao, Anna Cao, Alex Cao (exact strings in entry YAML)")
lines.append("")
lines.append(f"Summary counts: {json.dumps(summary,indent=1)}")
lines.append("")
lines.append(f"Known-check summary: {json.dumps(known,indent=1)}")
lines.append("")
lines.append("Failed tiles / tables NOT CHECKED:")
lines.append(failed_tiles)
lines.append("")
lines.append("Planted test:")
lines.append(planted)
lines.append("")
if len(kv):
    lines.append("Known-check verdicts top100 (rank order):")
    lines.append(kv.to_csv(index=False))
else:
    lines.append("Known-check verdicts: none (no headline candidates checked / NOT CHECKED path)")
lines.append("")
inv=OUT/"raw"/"inventory_log.txt"
if inv.exists():
    lines.append("Inventory/canary log (tail 60):")
    lines.append("\n".join(inv.read_text().splitlines()[-60:]))
bundle="\n".join(lines)+"\n"
(ATT/"tables_bundle.txt").write_text(bundle)
# copy code into attach
SRC=ROOT/"code/muse_gaiadr41061spec"
for f in sorted(SRC.iterdir()):
    if f.is_file() and f.suffix in (".py",".sh"):
        shutil.copy(f,ATT/f.name)
shutil.copy(OUT/"RULES.md",ATT/"RULES.md")
print(f"attach files: {sorted(p.name for p in ATT.iterdir())}",flush=True)
# ---------- entry ----------
if executed:
    nk=known.get("label_counts",{})
    claim=(f"Gaia DR4 spectroscopic catalogue cross-match in the Roman program 1061 cone "
           f"(centre 52.67917, -52.53056, radius 1.3 deg), executed 2026-12-14 after ESA TAP canaries "
           f"(endpoint logged in the bundle; AIP partner async fallback per the frozen endpoint rule if ESA was unavailable). "
           f"DR4 spec union retrieved by tiled cones: galaxy_candidates {summary.get('gal_rows',0)} rows, "
           f"qso_candidates {summary.get('qso_rows',0)} rows, gum_galaxy {summary.get('gumgal_rows',0)}, gum_qso {summary.get('gumqso_rows',0)}, "
           f"grav_lens_redshift {summary.get('grav_rows',0)} (supporting); deduplicated spec union {summary.get('spec_union',0)} source_ids clipped to the cone. "
           f"Roman master cross-check (compactgal 1061 master, finite m158 and S/N>=5, 1-arcsec dedupe): "
           f"{summary.get('roman_matched_1as',0)} spec objects have a Roman counterpart within 1 arcsec, against "
           f"{summary.get('shifted_roman_1as',0)} for +60-arcsec Dec-shifted positions. "
           f"Frozen headline gates H1-H6 (assigned DSC prob >=0.5, finite assigned redshift, Roman counterpart <=1 arcsec, "
           f"not stellar-vetoed, not within 1 arcsec of a gaia4spec object) pass for {summary.get('headline_candidates_H',0)} objects; "
           f"known-object labels among the top 100 checked: {json.dumps(nk)}. "
           f"DR4 classes/redshifts are catalogue facts; no new redshift is measured here. "
           f"Tables or tiles that failed are NOT CHECKED (see bundle), never treated as absences.")
else:
    claim=("NOT EXECUTED (not a null result): Gaia DR4 TAP canaries for the Roman program 1061 cone search did not pass "
           "on 2026-12-14 after the frozen spaced waiter (ESA sync, then the AIP partner async fallback from the "
           "muse_gaiadr4eclipticxp precedent), so no spec-table rows were retrieved, no Roman matching was run, "
           "and no rows were fabricated. The frozen gates, cone (centre 52.67917, -52.53056, radius 1.3 deg), "
           "canary controls and NOT CHECKED labelling rules are attached in RULES.md so the identical chain can be "
           "rerun unchanged when TAP recovers. This draft is a local-only NOT CHECKED record, not a measurement.")
short="Gaia DR4 spec search in Roman 1061 cone: catalogue cross-match, frozen gates, canary-gated"
if len(short)>120: short=short[:120]
figcap=("Left main panel: DR4 spec entries in the 1.3 deg cone around the 1061 centre by assigned class, "
        "with HEADLINE-UNKNOWN objects as stars where the frozen gates and known-object checks pass. "
        "The counts figure shows real Roman matches within 1 arcsec against the +60 arcsec Dec-shifted control.")
files=[]
def flab(txt): return {"path":txt[0],"label":txt[1]}
code_files=[
 (f"findings/code/{ID}/run_all.sh","Gated pipeline in order (load gate before every step)"),
 (f"findings/code/{ID}/taplib.py","ESA sync TAP with logged one-time AIP async fallback"),
 (f"findings/code/{ID}/01_inventory_canary.py","TAP_SCHEMA inventory plus must-return canary controls C1-C5 and spaced waiter"),
 (f"findings/code/{ID}/02_tiles.py","Tiled cone retrieval of galaxy qso gum and gravlens tables, clipped to 1.3 deg"),
 (f"findings/code/{ID}/03_classify_match.py","Frozen classifier, planted test, Roman master match, headline gates H1-H6"),
 (f"findings/code/{ID}/04_known_checks.py","Skydex SIMBAD and NED checks on top 100 ranked candidates"),
 (f"findings/code/{ID}/05_figs_entry.py","Figures, tables bundle and this entry builder"),
 (f"findings/code/{ID}/30_stage.py","Staging script with file and size limits and leftover-path checks"),
 (f"findings/code/{ID}/RULES.md","Frozen rules dated 2026-12-14 before any TAP query by this search"),
 (f"findings/code/{ID}/tables_bundle.txt","Counts, verdicts, canary log, planted test and failed tiles"),
 (f"findings/assets/{ID}/fig_cone.png","DR4 spec entries in the 1061 cone by assigned class"),
 (f"findings/assets/{ID}/fig_counts.png","Real versus shifted Roman match counts"),
]
fm={
 "id":ID,
 "name":"Gaia DR4 spectroscopic search in the Roman program 1061 cone (Abell 3128 field)",
 "short_description":short,
 "claim":claim,
 "claim_type":"measurement",
 "status":"candidate",
 "kind":"gaia-dr4-spec-search",
 "moving":False,
 "discoverer":"@pmcao, Anna Cao, Alex Cao",
 "discovered_date":"2026-12-14",
 "coords":{"ra_deg":None,"dec_deg":None,"epoch_mjd":None},
 "credit":{
   "observed_by":"ESA Gaia DR4 TAP (gaiadr4 galaxy_candidates, qso_candidates, gum_galaxy, gum_qso, grav_lens_redshift, ap_class; ESA sync with logged AIP partner async fallback) and Roman program 1061 master catalogue (compactgal, read-only)",
   "found_by":"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)",
   "measured_by":"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"},
 "data":{"survey":"Gaia DR4 plus Roman commissioning program 1061 (Abell 3128)","release":"Gaia DR4 (2026-12); Roman first public commissioning release"},
 "images":{"cutouts":[],"figure":f"findings/assets/{ID}/fig_cone.png","figure_caption":figcap},
 "reproduce":{"command":f"sh findings/code/{ID}/run_all.sh",
   "files":[flab(x) for x in code_files],
   "data_inputs":"Gaia DR4 TAP sequential read-only queries (UA sky-gaiadr41061spec/1.0); Roman 1061 compactgal master read-only; muse_gaia4spec verdicts_AB.csv read-only for the H5 dedupe; Skydex index via code/skydex/match.py; SIMBAD Harvard TAP and NED TAP canary-first"},
 "viewer":"figure",
}
import yaml
head=yaml.safe_dump(fm,sort_keys=False,width=1000,allow_unicode=True)
body=[]
body.append("## What this is\n")
body.append("A catalogue cross-identification of Gaia DR4 spectroscopic-classification entries inside the Roman program 1061 cone (centre 52.67917, -52.53056, radius 1.3 deg, the Abell 3128 field) against the existing Roman 1061 master catalogue. No new redshift is measured: every DR4 class and redshift is a catalogue value from the named table, and every label applies the frozen rules in the attached RULES.md (written 2026-12-14 before any TAP query by this search). Sibling method: muse_gaia4spec (deep fields 1084/1049/1062 only; 1061 was not in its scope, verified on disk before freezing — no prior 1061 spec product exists). muse_gaiadr41061xp is a different observable (AP-XP stellar classification of bright point sources) and is dedupe-flagged only.\n")
body.append("## Canaries and endpoints\n")
body.append("Must-return controls C1-C5 (3C 273 gaia_source and qso joins, M31 galaxy join, 2-arcsec round-trip, 1061-centre TOP 20) gate all retrieval. ESA sync is tried first; on a non-CSV/unavailable response the chain switches once per run to the AIP partner async TAP (the muse_gaiadr4eclipticxp precedent), logged in the bundle. If the canary ends NOT_CHECKED after the spaced waiter, the search is recorded NOT EXECUTED below and in the claim — explicitly not a null result, with zero fabricated rows.\n")
if executed:
    body.append("## Results (counts from the executed chain)\n")
    body.append(f"Spec union {summary.get('spec_union',0)} unique source_ids in cone (galaxy {summary.get('gal_rows',0)}, qso {summary.get('qso_rows',0)}, gum_galaxy {summary.get('gumgal_rows',0)}, gum_qso {summary.get('gumqso_rows',0)}, gravlens {summary.get('grav_rows',0)} tile rows before dedupe/clip). Class counts {json.dumps(summary.get('class_counts',{}))}. Roman counterparts within 1 arcsec: {summary.get('roman_matched_1as',0)} real vs {summary.get('shifted_roman_1as',0)} shifted +60 arcsec Dec. Headline gates H1-H6 pass: {summary.get('headline_candidates_H',0)}. Known-object labels (top 100 ranked, 5 arcsec): {json.dumps(known.get('label_counts',{}))}; SIMBAD canary ok={known.get('simbad_canary_ok')}; NED status: {known.get('ned_status')}. Failed tiles/tables are listed in the bundle and are NOT CHECKED in those areas.\n")
    if len(kv):
        hu=kv[kv.label=="HEADLINE-UNKNOWN"]
        body.append(f"HEADLINE-UNKNOWN objects (frozen definition: H1-H6 plus Skydex, SIMBAD and NED all checked with no match within 5 arcsec): {len(hu)}.\n")
        if len(hu):
            rows=[]
            for _,r in hu.head(50).iterrows():
                rows.append(f"| {r.source_id} | {r.ra:.6f} | {r.dec:+.6f} | {r.assigned_class} | {r.z_assigned} | {r.roman_m158:.2f} | {r.roman_snr158:.1f} | {r.roman_sep_as:.2f} |")
            body.append("| Gaia DR4 source_id | RA | Dec | class | DR4 z | Roman m158 | Roman S/N158 | sep arcsec |\n|---|---|---|---|---|---|---|---|\n"+"\n".join(rows)+"\n")
        kc=kv[kv.label=="KNOWN"]
        body.append(f"KNOWN within 5 arcsec in at least one of Skydex/SIMBAD/NED: {len(kc)} of the top 100 (named in the bundle). NOT-CHECKED-KNOWN (a check failed or was not run): {int((kv.label=='NOT-CHECKED-KNOWN').sum())}; these are never called unknown.\n")
else:
    body.append("## Status: NOT EXECUTED\n")
    body.append("The TAP canary did not pass (see bundle inventory log and canary_verdict). No tile, match or known-object query was run, so there are no counts to report and this is not a null result. Rerun findings/code/"+ID+"/run_all.sh unchanged when TAP recovers; the spaced waiter and NOT CHECKED path are frozen in RULES.md.\n")
body.append("## Limits and not checked\n")
body.append("- Pixel-level Roman verification: NOT CHECKED as frozen (catalogue-level cross-check only; the Roman sample rests on multi-exposure stacked catalogues, so no new latent-image test applies).\n")
body.append("- Tables/tiles failing TAP after retries are NOT CHECKED in the bundle, never treated as absences; denominators are the retrieved union clipped to the cone.\n")
body.append("- SIMBAD/NED/Skydex failures are NOT CHECKED per object with dates and canary results in the bundle; NED uses schema discovery plus a must-return control cone.\n")
body.append("- Abell 3128 cluster galaxies are expected in gum_galaxy/galaxy_candidates at z~0.06 and will normally be KNOWN via SIMBAD/NED; only the frozen HEADLINE-UNKNOWN definition above supports any novelty wording, and the coordinator decides publication.\n")
text="---\n"+head+"---\n\n"+"\n".join(body)
(BASE/(ID+".md")).write_text(text)
print("entry written",BASE/(ID+".md"),len(text),flush=True)
