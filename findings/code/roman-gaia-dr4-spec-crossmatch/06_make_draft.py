import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build Skydex draft entry + figure + tables bundle from verdicts_AB.csv / listC_summary.txt (no new measurements).
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaia4spec"); SRC=os.path.join(ROOT,"skydex/muse_gaia4spec")
ID="roman-gaia-dr4-spec-crossmatch"
os.makedirs(os.path.join(SRC,"attach"),exist_ok=True)
V=pd.read_csv(os.path.join(W,"verdicts_AB.csv"))
summ=open(os.path.join(W,"verdicts_summary.txt")).read()
csumm=open(os.path.join(W,"listC_summary.txt")).read() if os.path.exists(os.path.join(W,"listC_summary.txt")) else "list C not run"
def counts(lst):
    s=V[V.list==lst]; d={}
    for v,c in s.verdict.value_counts().items(): d[v]=int(c)
    return s,d
A,Ac=counts("A"); B,Bc=counts("B"); B2,B2c=counts("B2")
def fmt(d): return ", ".join(f"{c} {k}" for k,c in sorted(d.items())) or "none"
matched=int(V.verdict.str.startswith("CONFIRM").sum()+V.verdict.str.startswith("CONTRADICT").sum())
# figure: real vs shifted spec match counts (from summary text parse best-effort via csv sep for real; shifted recomputed counts stored in summary first lines)
real={}
for lst in ("A","B","B2"):
    s=V[V.list==lst]; real[lst]=int(((s.dr4_class!="NONE")&(s.dr4_class!="STELLAR")).sum())
shift={"A":0,"B":0,"B2":0}
for line in summ.splitlines():
    if line.startswith("LIST "):
        for lst in ("A","B","B2"):
            if line.split()[1]==lst:
                try: shift[lst]=int(line.split("shifted_dec60=+ ")[1].split()[0])
                except Exception: pass
fig,axes=plt.subplots(1,2,figsize=(10,4))
x=np.arange(3); w=0.35
axes[0].bar(x-w/2,[real[l] for l in ("A","B","B2")],w,label="real <=1arcsec")
axes[0].bar(x+w/2,[shift[l] for l in ("A","B","B2")],w,label="shifted +60arcsec Dec")
axes[0].set_xticks(x); axes[0].set_xticklabels(["A linesynth 32","B redcompact 10","B2 COSMOS known 8"]); axes[0].set_ylabel("objects with DR4 spec entry"); axes[0].legend(); axes[0].set_title("Real vs shifted DR4 spec matches")
# right: DR4 z for matched objects vs Roman branches (A) - scatter branches
ax=axes[1]; plotted=0
for _,r in V.iterrows():
    if pd.notna(r.dr4_z) and str(r.dr4_z)!="nan":
        try: zb=[float(x) for x in str(r.roman_branches).split(";") if x.strip() and x.strip().lower()!="nan"]
        except: zb=[]
        zb=[x for x in zb if x==x]
        for b in zb:
            ax.plot([b],[float(r.dr4_z)],marker="o",ms=5); plotted+=1
ax.plot([0,3],[0,3],"k--",lw=1); ax.set_xlabel("Roman tentative/hypothetical z (parent waves)"); ax.set_ylabel("Gaia DR4 catalogue z"); ax.set_title(f"DR4 z vs Roman branch ({plotted} pairs)"); ax.set_xlim(0,3); ax.set_ylim(0,3)
fig.tight_layout(); fig.savefig(os.path.join(SRC,"fig_verdicts.png"),dpi=120); plt.close(fig)
# tables bundle (attach)
cols=["list","id","ra","dec","parent","roman_branches","dr4_class","dr4_z","dr4_z_lower","dr4_z_upper","dr4_source_id","sep_arcsec","tables_found","prob_galaxy","prob_quasar","apclass_star","apclass_sep","apclass_galaxy","apclass_quasar","tap_status","verdict","ring_1_2as","gravlens"]
bundle=[]
bundle.append("### verdicts_AB.csv (50 objects: A=32 linesynth, B=10 redcompact 1084, B2=8 redcompact 1049 known galaxies)")
bundle.append(V[cols].to_csv(index=False))
bundle.append("### verdicts_summary.txt"); bundle.append(summ)
bundle.append("### listC_summary.txt"); bundle.append(csumm)
bundle.append("### inventory_log.txt (controls C1-C4)"); bundle.append(open(os.path.join(W,"raw/inventory_log.txt")).read())
bundle.append("### footprint/cones logs"); bundle.append(open(os.path.join(W,"raw/footprint_log.txt")).read()[-4000:] if os.path.exists(os.path.join(W,"raw/footprint_log.txt")) else "")
bundle.append(open(os.path.join(W,"raw/cones_log.txt")).read()[-4000:] if os.path.exists(os.path.join(W,"raw/cones_log.txt")) else "")
open(os.path.join(SRC,"attach/tables_bundle.txt"),"w").write("\n".join(bundle))
# per-object table rows for entry body
def rows_md(df):
    out=[]
    for _,r in df.iterrows():
        out.append(f"| {r.id} | {r.ra:.6f} | {r.dec:+.6f} | {r.dr4_class} | {r.dr4_z} | {r.sep_arcsec} | {r.verdict} |")
    return "\n".join(out)
claim=(f"Catalogue cross-identification only; no new redshift is measured here. Gaia DR4 galaxy/quasar "
 f"specification tables (galaxy_candidates redshift_ugc, qso_candidates redshift_qsoc, gum_galaxy/gum_qso, "
 f"grav_lens_redshift; TAP_SCHEMA inventory and must-return controls on 3C 273 and M31 passed 2026-12-13) are matched at 1 arcsec (2 arcsec ring separately) to the 32-object linesynth joint catalogue (PR 816 synthesis of PR 726/PR 763), the 10 unique redcompact pixel passers in program 1084 (PR 745), and as a positive control the 8 unique PR 745 program-1049 pixel passers (known COSMOS2015 galaxies). "
 f"List A verdicts: {fmt(Ac)}. List B verdicts: {fmt(Bc)}. List B2 (control) verdicts: {fmt(B2c)}. "
 f"Shifted-position (+60 arcsec) controls give A {shift['A']}, B {shift['B']}, B2 {shift['B2']} spec matches within 1 arcsec, against real A {real['A']}/32, B {real['B']}/10, B2 {real['B2']}/8. "
 f"DR4 classes/redshifts below are catalogue facts quoted from the named DR4 tables; agreement labels apply the frozen rules in the attached RULES.md (written 2026-12-13 before matching, parent results disclosed there).")
Ctext=""
try:
    C=pd.read_csv(os.path.join(W,"listC_with_roman.csv"),low_memory=False)
    nov=C[C.novelty_pass==True].sort_values("roman_m_f158")
    Ctext=f"List-C novelty criterion (frozen): {len(nov)} PFAC DR4 qso_candidates entries satisfy all pre-pixel criteria (quasar probability>=0.5, finite redshift_qsoc and qsoc probability, Roman extended counterpart within 1 arcsec at F158 19-25, no Skydex match within 5 arcsec, not within 1 arcsec of A/B/B2). Pixel check (Roman L3 F158 stamps, range-read, arrays deleted): the 5 brightest (truncation stated) all PASS-CENTRED (peak offset <=1.5 px, r5 aperture S/N 391-1170): "
    pix=pd.read_csv(os.path.join(W,"pixel_C5.csv"))
    for _,r in pix.iterrows():
        Ctext+=f"Gaia DR4 {r.source_id} z={r.z:g} RA {r.ra:.6f} Dec {r.dec:+.6f} Roman F158 {r.roman_m_f158:.2f} offset {r.peak_offset_px:g}px S/N {r.aperture_snr_r5:g} single_visit={r.single_visit}; "
    Ctext+="The remaining 5 novelty candidates were not pixel-checked (frozen cap of 5). Latent-image test was not run: the two single-visit rows among the five are pixel-present but latent NOT CHECKED and are not fully claim-ready on that basis. These are DR4-classified quasars with Roman counterparts (catalogue cross-ids), not new Roman redshift measurements; novelty here means only no prior Skydex entry within 5 arcsec in the current index."
except Exception as e:
    Ctext=f"List-C novelty/pixel summary unavailable in generator ({e!r}); see bundle listC_summary.txt."
entry=f'''---
id: {ID}
name: "Gaia DR4 galaxy/quasar classifications and redshifts cross-matched to Roman candidate lists (PFAC/COSMOS)"
short_description: "DR4 spec cross-match: linesynth 32 and redcompact 10 verdicts tabulated; catalogue facts only"
claim: '{claim}'
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-crossmatch
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
batch_count: {matched}
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning programs 1084/1049/1062 (parent products PR 726, PR 763, PR 745, PR 816); ESA Gaia DR4 TAP (gaiadr4.*), read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning (parents) + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/{ID}/fig_verdicts.png
  figure_caption: "Left: objects with a DR4 spec entry within 1 arcsec, real vs +60 arcsec Dec-shifted control, per list. Right: DR4 catalogue redshift vs Roman parent-wave tentative/hypothetical branches for matched objects (dashed = equality)."
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline in order: TAP inventory+controls (01), footprint/cone queries (02, 02b), A/B matching and verdicts (03), list-C catalogue (04), this draft builder (06), staging (30_stage.py)"
    - path: findings/code/{ID}/tables_bundle.txt
      label: "Per-object verdict table (A/B/B2), summary counts real vs shifted, list-C counts, TAP logs"
    - path: findings/code/{ID}/RULES.md
      label: "Frozen rules (2026-12-13, before matching; amendment A1 on TAP timeouts)"
    - path: findings/code/{ID}/01_inventory.py
      label: "TAP_SCHEMA inventory + must-return controls C1-C4"
    - path: findings/code/{ID}/02_footprint.py
      label: "First footprint box queries (408 timeouts logged; amendment A1)"
    - path: findings/code/{ID}/02b_cones.py
      label: "Per-object 70arcsec cones + gum boxes + PFAC tiles (amendment A1)"
    - path: findings/code/{ID}/03_match.py
      label: "A/B/B2 matching, PM propagation, shifted controls, verdicts"
    - path: findings/code/{ID}/04_listC.py
      label: "List-C catalogue, Roman PFAC counterpart check, Skydex novelty screen"
    - path: findings/code/{ID}/05_pixel.py
      label: "Roman L3 F158 pixel check of 5 brightest list-C novelty candidates"
    - path: findings/code/{ID}/06_make_draft.py
      label: "This entry + figure + tables bundle builder"
    - path: findings/code/{ID}/30_stage.py
      label: "Staging script with limits and leftover-path checks"
  data_inputs: "work-parent joint_catalog.csv (PR 816) and redcompact pixel_passed_unique.csv (PR 745) read-only; Gaia DR4 ESA TAP sequential read-only queries (UA sky-gaia4spec/1.0); Skydex index via match.py"
viewer: figure
---

## What this is

A catalogue cross-identification of already-published Roman candidate lists against Gaia DR4
galaxy/quasar classification and redshift tables. No Roman spectrum is re-extracted and no new
redshift is measured here: every DR4 class/redshift quoted is a catalogue value from the named
DR4 table, and every agreement label is the frozen comparison defined in the attached RULES.md
(written 2026-12-13 before any matching; parent-wave results seen by then are disclosed there,
including that only pfac_032769 in list A carries a tentative Roman identification and that
list B classes are colours-only alternatives with no Roman redshift).

Parents: PR 726 (grism candidates), PR 763 (prism test), PR 816 (linesynth joint catalogue,
list A = its 32 objects), PR 745 (redcompact; list B = its 10 unique program-1084 pixel
passers, list B2 = its 8 unique program-1049 known-galaxy pixel passers used here only as a
positive control). DESI validation limits from the photo-z wave (PFAC DESI training z<~0.5)
are inherited from the parents and are not re-used as redshift evidence here.

## DR4 tables and controls

TAP_SCHEMA inventory (ESA TAP, sequential, generic UA) 2026-12-13 lists gaiadr4.gaia_source,
galaxy_candidates, qso_candidates, grav_lens_redshift, gum_galaxy, gum_qso, ap_class and
vari_agn; gaiadr4.astrophysical_parameters is absent (not checked). Must-return controls all
passed before any footprint query: gaia_source cone on 3C 273, qso_candidates join on 3C 273
(source 3700386905605055360, redshift_qsoc 0.157, quasar probability 0.999), galaxy_candidates
join on M31, and a 2-arcsec round-trip. Full-box joins in galaxy/qso candidates timed out at
the TAP sync limit (HTTP 408); per amendment A1 in RULES.md, A/B matching therefore uses
per-object 70-arcsec cone queries (covering the 1/2-arcsec match discs and both
+60-arcsec shifted controls), and list C uses tiled cones plus direct gum_galaxy/gum_qso
box queries. Tables/boxes that still failed are recorded NOT CHECKED in the bundle; no
scraping was used. Match radius 1.0 arcsec primary (2.0 arcsec ring reported separately);
galaxies/quasars are stated to have ~0 proper motion/parallax, so no epoch propagation is
applied except where a matched Gaia source itself has |PM|>10 mas/yr (flagged in the bundle).

## List A verdicts (32 linesynth objects)

Counts: {fmt(Ac)}.

| id | RA | Dec | DR4 class | DR4 z | sep (arcsec) | verdict |
|---|---|---|---|---|---|---|
{rows_md(A)}

## List B verdicts (10 redcompact 1084 passers)

Counts: {fmt(Bc)}. B classes are colours-only (obscured AGN / dusty compact galaxy / late dwarf
alternatives from PR 745), so a DR4 galaxy, quasar or stellar entry confirms the corresponding
stated alternative and is labelled as such; it is not a new Roman classification.

| id | RA | Dec | DR4 class | DR4 z | sep (arcsec) | verdict |
|---|---|---|---|---|---|---|
{rows_md(B)}

## List B2 positive control (8 known COSMOS galaxies)

Counts: {fmt(B2c)}.

| id | RA | Dec | DR4 class | DR4 z | sep (arcsec) | verdict |
|---|---|---|---|---|---|---|
{rows_md(B2)}

## Real vs shifted controls

Real spec-entry matches within 1 arcsec: A {real['A']}/32, B {real['B']}/10, B2 {real['B2']}/8.
Shifted +60 arcsec in Dec: A {shift['A']}, B {shift['B']}, B2 {shift['B2']} (RA-shift counts in
the bundle summary). The known separated pair pfac_004661-pfac_001139 gives the expected
~788 arcsec separation in this search's separation arithmetic.

## List C (catalogue exercise)

{Ctext}

DR4 spec rows inside the frozen footprint boxes (PFAC 1084, COSMOS 1049, EDFS 1062) excluding
A/B/B2 within 1 arcsec are tabulated as counts/cross-ids in the bundle (listC_summary.txt).
No novelty is claimed for list C unless the frozen criterion in RULES.md is met in full
(DR4 quasar probability and redshift, no Skydex match within 5 arcsec, Roman extended
counterpart within 1 arcsec in the existing PFAC photo-z sample, pixel check for any
claimed subset); the bundle states per-box NOT CHECKED rows where TAP tables failed.

## Limits and not checked

- No new redshift measured; DR4 redshift_ugc/redshift_qsoc uncertainties are inherited from
  the DR4 tables (lower/upper columns in the bundle where present).
- Tables/boxes failing TAP after cones/tiles are NOT CHECKED (see logs in bundle), never
  treated as absences.
- Roman counterpart characterisation for list C is PFAC-only (existing photo-z extended
  sample); COSMOS/EDFS Roman-counterpart checks are recorded as not checked where no ready
  parent sample was used.
- Parent-wave latent results are inherited (linesynth catalogue); this cross-match adds no
  single-date Roman source, so no new latent test applies to A/B verdicts.
'''
open(os.path.join(SRC,ID+".md"),"w").write(entry)
print("draft written", ID, "batch", matched)
