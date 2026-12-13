import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcwdseq figures + tables bundle + Skydex draft entry (limits draft).
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcwdseq"); R=os.path.join(W,"results"); F=os.path.join(W,"figs")
ID="roman-lmc-wd-sequence-cmd-search-limits"
S=os.path.join(ROOT,"skydex/muse_lmcwdseq",ID); os.makedirs(S,exist_ok=True); os.makedirs(F,exist_ok=True)
counts=pd.read_csv(os.path.join(R,"counts.csv"))
def N(lab):
    r=counts[counts.label==lab]; return int(r.n.iloc[0]) if len(r) else -1
theory=pd.read_csv(os.path.join(R,"theory_wd_mags.csv"))
boxO=pd.read_csv(os.path.join(R,"boxO_passers.csv")); boxT=pd.read_csv(os.path.join(R,"boxT_passers.csv"))
gaia=pd.read_csv(os.path.join(R,"gaia_subset_matches.csv"))
sky=pd.read_csv(os.path.join(R,"skydex_boxo.csv")) if os.path.exists(os.path.join(R,"skydex_boxo.csv")) else pd.DataFrame()
sky_distinct=int(sky["query"].nunique()) if len(sky) else 0
sky_findings=sky.finding_id.value_counts().to_dict() if len(sky) else {}
# --- clean subsample for CMD figure (replicate frozen clean cuts, sample) ---
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"),columns=["common","n1","n2","m_f062","m_f106","m_f129","m_f158","sn_f062","sn_f106","sn_f129","sn_f158","sharp","ext","sat1","sat2","c106_158"])
clean=(df.common.values.astype(bool)&(df.n1.values>=150)&(df.n2.values>=450)&np.isfinite(df.m_f062.values)&np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)&(df.sn_f062.values>=10)&(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)&(df.sharp.values>=0.35)&(df.sharp.values<=1.10)&(df.ext.values<0.5)&(df.sat1.values<=0.2)&(df.sat2.values<=0.2))
sub=df[clean].copy()
rng=np.random.default_rng(20261213); samp=sub.iloc[rng.choice(len(sub),size=min(200000,len(sub)),replace=False)]
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
ax=axes[0]
ax.hexbin(samp.c106_158.values,samp.m_f158.values,gridsize=90,mincnt=1,extent=[-1.2,1.2,17.5,26],bins="log",cmap="viridis")
ax.invert_yaxis(); ax.set_xlim(-1.2,1.2); ax.set_ylim(26,17.5)
ax.add_patch(plt.Rectangle((-0.95,23.0),0.75,1.0,fill=False,edgecolor="red",lw=1.8,label="Box O diagnostic (23-24)"))
ax.axvspan(-0.95,-0.20,color="red",alpha=0.12)
ax.set_xlabel("F106-F158 (1006 colours)"); ax.set_ylabel("F158"); ax.set_title("1018 footprint CMD (clean sample, 200k)"); ax.legend(fontsize=7,loc="lower left")
ax.text(-1.15,25.3,"Box T (LMC WD locus)\nF158 27.5-34: off-scale\nbelow, 0 clean sources",fontsize=7,color="white",bbox=dict(facecolor="black",alpha=0.55,pad=2))
ax=axes[1]
bins=np.arange(17.5,28.01,0.5); h,_=np.histogram(sub.m_f158.values,bins=bins)
ax.bar((bins[:-1]+bins[1:])/2,h,width=0.45,color="steelblue")
ax.set_yscale("log"); ax.set_xlabel("F158"); ax.set_ylabel("clean sources per 0.5 mag"); ax.set_title("Catalogue depth vs LMC WD locus")
ax.axvline(24.0,color="red",ls="--",lw=1.2); ax.text(24.1,2e5,"S/N>=10 limit\n~24.0",fontsize=7,color="red")
ax.axvspan(27.8,34,color="orange",alpha=0.35); ax.text(28.2,2e5,"theoretical LMC WD\nF158 27.8-34.7",fontsize=7)
ax.set_xlim(17.5,28.5)
fig.tight_layout(); fig.savefig(os.path.join(F,"cmd_depth.png"),dpi=110); plt.close(fig)
# fig2 controls
labs=["BoxT real","BoxT +0.3 shift","BoxT -0.3 shift","BoxO real\n(diagnostic)","BoxO +0.3","BoxO -0.3","BoxO +0.7","BoxO -0.7","mag 21-23\nWD colours","mag 24-26\nWD colours","BoxO red\nmirror","BoxO ext>=0.5"]
vals=[N("BoxT_real_clean_[27.5,34]"),N("BoxT_shiftC106+0.3"),N("BoxT_shiftC106-0.3"),N("BoxO_real_clean_[23,24]"),N("BoxO_shiftC106+0.3"),N("BoxO_shiftC106-0.3"),N("BoxO_shiftC106+0.7"),N("BoxO_shiftC106-0.7"),N("magshift_[21,23]_WDcolours"),N("magshift_[24,26]_WDcolours"),N("BoxO_redmirror"),N("BoxO_extgauge_ext>=0.5")]
fig,ax=plt.subplots(figsize=(10,3.8))
ax.bar(range(len(vals)),[max(v,0.4) for v in vals],color="darkcyan")
ax.set_yscale("log"); ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs,fontsize=7,rotation=30,ha="left")
ax.set_ylabel("clean sources (log; zeros plotted at 0.4)")
for i,v in enumerate(vals): ax.text(i,max(v,0.4)*1.3,str(v),fontsize=7,ha="center")
ax.set_title("Frozen WD colours: real vs shifted/mirror/magnitude controls")
fig.tight_layout(); fig.savefig(os.path.join(F,"controls.png"),dpi=110); plt.close(fig)
for fn in ["cmd_depth.png","controls.png"]:
    src=os.path.join(F,fn); dst=os.path.join(S,fn)
    import shutil; shutil.copy(src,dst); print(fn,os.path.getsize(dst))
# tables bundle
lines=[]
def add(fn,title):
    lines.append(f"### {fn}\n")
    try: lines.append(open(os.path.join(R,fn)).read())
    except Exception as ex: lines.append(f"(unavailable: {ex!r})\n")
    lines.append("\n")
for fn in ["counts.csv","select_summary.txt","inventory.txt","gaia_dedupe_summary.txt"]:
    add(fn,fn)
lines.append("### theory_wd_mags.csv (monochromatic, DM=18.49)\n"+theory.to_string(index=False)+"\n\n")
lines.append("### gaia_subset_matches.csv (brightest 200 Box O; canary PASS sep 0.08as; box truncated at 200000 rows)\n"+gaia.to_string(index=False)+"\n\n")
lines.append("### boxT_passers.csv (PRIMARY box, all rows)\n"+(boxT.to_string(index=False) if len(boxT) else "(empty: 0 clean passers)\n")+"\n")
lines.append("### boxO_passers_brightest20.csv (DIAGNOSTIC tier only, NOT candidates)\n"+boxO.sort_values("m_f158").head(20).to_string(index=False)+"\n\n")
lines.append(f"### skydex_boxo_summary.txt\nrows={len(sky)} distinct BoxO queries matched={sky_distinct} of {len(boxO)} by finding={sky_findings}\n")
open(os.path.join(S,"tables.txt"),"w").write("\n".join(lines))
# entry
short="LMC 1018 WD-sequence search: theory locus F158 27.8-34 vs limit 24.0; 0 in box, limits"
assert len(short)<=120, len(short)
claim=("A frozen white-dwarf-sequence CMD search was measured in the Roman LMC field (program 1018, F146 only; "
"colours from the cached program-1006 eight-filter catalogue on the 1018 footprint), with rules frozen on 2026-12-13 before any WD box was counted. "
"At the stated LMC distance-modulus assumption DM=18.49, a white dwarf of any temperature (4000-100000 K) and radius (0.008-0.02 solar radii) has "
"F158 27.8-34.7 (monochromatic blackbody AB magnitudes; the brightest extreme, 100000 K at 0.02 solar radii, is F158 27.8). The measured catalogue "
"limit is F158 ~24.0 at S/N>=10 (clean sample 465215 sources; 3 sources at 24.0-24.5, none at >=24.5), a gap of at least 3.8 mag (a factor >30 in flux) "
"below the brightest possible LMC white dwarf. The frozen primary box T (F158 27.5-34.0, F106-F158 -0.95..-0.20, F062-F158 -2.10..+0.30, F129-F158 -0.55..-0.05) "
"contains 0 clean sources, as do all its colour-shifted, red-mirror and magnitude-shifted controls fainter than F158 24, and the pure-1018 single-band version "
"(mean F146 in 27.5-34.0) contains 0 of 815526 finite rows. The reachable-window diagnostic box O (F158 23-24, same colours; absolute F158 4.5-5.5 at the LMC, "
"far too luminous for a white-dwarf radius) contains 3072 clean sources, comparable to its +0.3-mag colour-shifted control (3692), its independent-colour scramble "
"(2696 per permutation) and its extended-source gauge (565), i.e. it is the ordinary faint stellar locus, not a white-dwarf sequence; no source is claimed from it. "
"No LMC white-dwarf candidate is claimed and no population count is converted: the deliverable is the measured sensitivity bound. Crowding is severe in this field "
"(nearest-neighbour median 0.73 arcsec; catalogue recovery 0.906-0.960 at F146 20.25-23.75 from the read-only crowding measurement), and even a hypothetical "
"candidate would have required nn>=1 arcsec, a pixel check and a non-refuting Gaia check under the frozen rule; no pixel check was needed because no primary-box "
"source exists to check.")
md=f"""---
id: {ID}
name: "Roman commissioning LMC field (1018): white-dwarf sequence CMD search and sensitivity limits"
short_description: "{short}"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: lmc-wd-sequence-cmd-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/{ID}/cmd_depth.png
  figure_caption: "Left: clean-sample CMD (F106-F158 vs F158, program-1006 colours on the 1018 footprint; red = diagnostic Box O at F158 23-24). Right: clean-source counts per 0.5-mag bin (log) against the theoretical LMC white-dwarf locus (orange, F158 27.8-34.7 at DM 18.49) and the measured S/N>=10 catalogue limit near F158 24.0."
  cutouts:
  - src: findings/assets/{ID}/controls.png
    label: "Frozen WD colours at the same clean cuts: primary Box T counts are zero under every shift; the reachable Box O diagnostic counts (3072) are matched by colour-shifted (3692 at +0.3), scramble (2696) and extended (565) controls, while the same colours at F158 21-23 contain 279641 sources."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Primary Box T (theoretical LMC WD locus, DM=18.49)"
  value: "0 clean sources in F158 27.5-34.0 with WD colours; 0 under +-0.3/+-0.7 colour shifts, red mirror, and extended gauge"
  dim: "Single-band 1018 version: 0 of 815526 finite mean-F146 rows in 27.5-34.0 (max finite mean1018 26.61). Raw (non-clean) rows at F158>=27.5: 68, none at S/N>=10 in all four filters"
- label: "Measured depth vs theory"
  value: "Catalogue S/N>=10 limit F158 ~24.0 (clean max 24.02); brightest possible LMC WD F158 27.8 (100000 K, 0.02 Rsun); gap >=3.8 mag (>30x flux)"
  dim: "DM sensitivity +-0.05 mag moves theory by +-0.05 mag, negligible vs the gap. Reddening only moves a true WD fainter/redder"
- label: "Diagnostic Box O (reachable window, NOT candidates)"
  value: "3072 clean at F158 23-24 with WD colours: +0.3 shift 3692, -0.3 shift 15, +0.7 shift 1315, scramble mean 2696, red mirror 2, ext>=0.5 gauge 565"
  dim: "Magnitude-shifted same colours: F158 21-23: 279641; 24-26: 0 clean. Box O absolute mag 4.5-5.5 at LMC DM is >=5 mag too luminous for any WD radius, so no Box O source is claimed"
- label: "Gaia subset (canary-gated)"
  value: "Canary PASS (sep 0.08 arcsec, G 18.94, plx 3.746 mas). Brightest 200 Box O: 3 with a <2 arcsec Gaia DR3 counterpart (G 20.19-20.78), 197 no match in a box query truncated at 200000 rows (inconclusive)"
  dim: "A true LMC WD (G~28-33) is never in Gaia (complete to G~20-21, worse in the LMC bar); a real counterpart would refute LMC membership. Matched separations (0.97-1.84 arcsec, unpropagated) in a field with nn median 0.73 arcsec may be chance blends"
- label: "Dedupe and Skydex (Box O diagnostic)"
  value: "0 hits <2 arcsec vs lmcclusters (60), oldclusters (57) and lmc candidates_final (10) lists for Box T (empty) and Box O (3072). Skydex 2-arcsec cones: {len(sky)} rows / {sky_distinct} distinct Box O sources, mostly LMC variable tables"
  dim: "No per-source claim is made from Box O, so these are context counts, not candidate dispositions"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Colours, epoch means and saturation fractions are from earlier LMC products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: LMC WD-locus sensitivity bound; no LMC white-dwarf candidate claimed"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero inventory, frozen selection with controls, canary-gated Gaia subset and dedupe, figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only lmcrgb matched_all (1018 epoch means positional-joined to lmcvar 1006 eight-filter colours on date-B sid/det), read-only lmcclusters/oldclusters/lmc candidate lists, ESA Gaia DR3 TAP (canary-gated, one box query), and the local Skydex index via match.py."
---

## Evidence

Program 1018 has 865 exposures, all F146, centred near (80.35,-69.56), so 1018 alone provides no colour: the CMD here uses program-1006 colours joined on the 1018-footprint catalogue (the same matched flow as the earlier LMC RGB/AGB and horizontal-branch censuses), and the pure-1018 single-band statement is reported alongside (0 finite mean-F146 rows in the theoretical magnitude range). Rules were frozen on 2026-12-13 before any WD box was counted, after a step-zero inventory and a theory calculation. Novelty was gated first against the Skydex 1018 index and all muse_* LMC folders: the HB census (brighter window), RGB/AGB census (red box), crowding measurement, variability lists, and one foreground pulsating white dwarf at 267 pc exist, but no LMC-distance WD-sequence CMD search does.

The theory calculation is monochromatic blackbody AB magnitudes at filter pivots (Sun check M_F158 = 4.84). At DM = 18.49 (stated assumption; literature 18.48-18.49, sensitivity +-0.05 mag), white dwarfs span F158 27.8 (100000 K, 0.02 solar radii, an extreme bound) through 28.6-30.6 (50000 K), 30.8-32.8 (10000 K) and 31.8-33.7 (6000 K), with F106-F158 -0.84..-0.34 in the reachable-temperature range. The catalogue, measured the same way, ends at F158 ~24.0 for S/N>=10 sources (clean maximum 24.02; 429 sources at 23.5-24.0 in the S/N>=10 finite sample, 3 at 24.0-24.5, none beyond). The gap between the brightest conceivable LMC white dwarf and the catalogue limit is therefore at least 3.8 mag, a factor of more than 30 in flux, and it grows for every realistic temperature/radius. Foreground white dwarfs in this sightline are a different population (the known pulsating example is at 267 pc by Gaia parallax) and are not selected here: Box T is an LMC-distance locus, so a foreground WD is far too bright for it and a Gaia match would refute, not support, membership. Membership for any hypothetical passer would in any case be positional only.

## Measured

- **Primary box T.** Clean sample (common-valid both 1018 dates, finite S/N>=10 in F062/F106/F129/F158, sharpness 0.35-1.10, ext<0.5, both-epoch saturated fraction <=0.2): 465215 sources from the 1861129-row parent. Box T (F158 27.5-34.0; F106-F158 -0.95..-0.20; F062-F158 -2.10..+0.30; F129-F158 -0.55..-0.05): 0 sources. Controls at the same cuts: colour shifts +0.3/-0.3/+0.7/-0.7 all 0; red mirror 0; extended gauge 0; magnitude-shifted same-colour boxes at F158 24-26 and 26-27.5 also 0 clean. Raw rows (any S/N) at F158>=27.5 number 68 of 1.84M finite-F158 rows and none is S/N>=10 in all four filters, so the empty clean count is a depth statement, not a cut artefact. Single-band 1018: 0 of 815526 finite mean-F146 rows lie in 27.5-34.0 (maximum finite mean1018 is 26.61).
- **Diagnostic box O.** At F158 23-24 with the same colours (absolute magnitude 4.5-5.5 at the LMC, i.e. at least 5 mag too luminous for any white-dwarf radius in the theory grid): 3072 clean sources of a 4378-source tier (3068 at 23.0-23.5, 4 at 23.5-24.0; nearest-neighbour median 0.73 arcsec, 658 with nn>=1 arcsec). Controls: +0.3 colour shift 3692 (more than real), -0.3 shift 15, +0.7 shift 1315, -0.7 shift 0, independent C106 scramble mean 2696 (2682-2707 over 20 permutations), red mirror 2, extended (ext>=0.5) gauge 565. The same colours at F158 21-23 contain 279641 clean sources and at 18-21 contain 48232: the WD colours at reachable magnitudes are the blue tail of the ordinary faint stellar locus (med F106-F158 about -0.29 at F158 22-23), which is why the frozen claim rule forbids claiming any Box O source as an LMC white dwarf and forbids converting Box O counts into a white-dwarf population.
- **Gaia subset.** Canary cone on the foreground pulsating white dwarf (80.213913,-69.197687) passed (returned Gaia DR3 4658274112845803520 at 0.08 arcsec, G=18.94, parallax 3.746 mas). One box query (r=0.45 deg, G<=21.5) matched the brightest 200 Box O sources at <2 arcsec (unpropagated Gaia positions): 3 counterparts (G 20.19-20.78, separations 0.97-1.84 arcsec) and 197 without a match in the returned box, which was truncated at the 200000-row query cap, so non-matches are inconclusive rather than evidence of absence. Gaia completeness (complete to about G 20-21 in sparse fields, materially worse in the LMC bar) means a true LMC white dwarf at G~28-33 could never be matched; a genuine counterpart would refute LMC membership, and the three matched separations are large enough, in a field with 0.73-arcsec median neighbour distance, that chance blends cannot be excluded. No Gaia-supported LMC candidate exists in this search, by construction of the distances involved.
- **Dedupe / Skydex / pixels.** Zero <2-arcsec hits for Box T (empty) and Box O (3072) against the lmcclusters (60 rows), oldclusters (57) and lmc candidates_final (10) lists. Skydex 2-arcsec cones for Box O: {len(sky)} matched rows over {sky_distinct} distinct sources, dominated by the LMC short-period-variable tables already published for this field (context only, since no Box O source is claimed). Pixel checks: none run and none needed under the frozen rule, because the pixel stage is triggered only by a Box T passer meeting the catalogue-level claim criteria, and there are none; latent-image tests are likewise not applicable to these multi-epoch catalogue medians (no single-date source is claimed). SIMBAD: not checked (no claim rests on it).

## Inferred

The defensible result is a sensitivity bound with a measured gap. Roman commissioning catalogues for the 1018/1006 LMC field reach F158 about 24.0 at S/N>=10 in the deepest clean tier, while the brightest white dwarf that could exist at the LMC distance (100000 K, inflated 0.02-solar-radii radius, zero extinction, DM at the near end of its range) sits at F158 about 27.8. Every realistic LMC white dwarf is 4-10 mag below the catalogue limit. Therefore this field, in these products, contains no detectable LMC white-dwarf sequence, and the reachable blue point sources at F158 23-24 are ordinary stars whose absolute magnitudes exclude a white-dwarf radius at the LMC distance. A future detection would require roughly 4 mag deeper F158 photometry (about 40x the exposure time at fixed crowding, before crowding losses) or a bluer band where a hot white dwarf is relatively brighter, plus astrometry to separate foreground white dwarfs; neither is in hand here, and no total LMC white-dwarf population is inferred from the zero count.

## Confidence

High confidence in the depth and theory numbers (direct catalogue counts per magnitude bin and a closed-form blackbody calculation with a passing Sun check), and in the zero primary-box count under every frozen control. High confidence that Box O sources cannot be LMC white dwarfs (absolute-magnitude argument, radius-based, independent of colour-selection details). Low confidence in the three individual Gaia <2-arcsec counterparts as physical associations (unpropagated positions, truncated box query, crowded field); they are reported as subset outcomes, not as identifications. No completeness correction is applied anywhere: the crowding recovery (0.906-0.960 at F146 20.25-23.75, read-only) is a caveat scale, and at the theoretical magnitudes the recovery is effectively zero because the sources are absent from the catalogues, not merely incomplete.

## Left out

- Cool/red white dwarfs (below about 6000 K) as candidates: outside the frozen colour box by design and a further ~1-2 mag fainter, stated blindness rather than a null.
- Foreground (Galactic) white dwarfs in the 1018 sightline: a different, parallax-selected population (one pulsation-selected example is already published); Box T at LMC distance deliberately excludes them and no foreground claim is made.
- Pixel verification, latent-image tests and SIMBAD checks: not run, because no source meets the frozen claim trigger; the reasons are stated in Measured rather than recorded as passes.
- Sources outside the clean sample (failing common-valid epoch, S/N, sharpness, ext or saturation cuts) and magnitudes beyond the S/N>=10 catalogue: counted in the cutflow/raw counts; the 68 raw F158>=27.5 rows are noise-level catalogue entries with no four-filter S/N>=10 measurement and are not candidates.
- Any 1018-only colour claim: 1018 is F146-only, so a pure-1018 CMD does not exist; the single-band F146 statement (0 in range) is the honest pure-1018 result.

## Open questions

- What exposure depth in F062 (where a hot white dwarf is ~2 mag brighter relative to F158) would first reach the LMC white-dwarf locus, and does crowding in the bar permit a useful catalogue at that depth?
- Can Gaia DR4 proper motions separate the foreground white-dwarf population in this sightline cleanly enough to subtract it from a future deeper blue-band search?

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero inventory and theory grid, the frozen selection with shifted/mirror/magnitude/scramble controls, the canary-gated Gaia subset and dedupe, figures, and this entry generator. Every number in the entry is in the attached tables bundle; the scripts rebuild the full passer tables (boxT_passers.csv is empty by measurement, boxO_passers.csv has 3072 diagnostic rows).
"""
open(os.path.join(S,ID+".md"),"w").write(md)
print("entry written",ID+".md","short len",len(short))
print("fig sizes",[(f,os.path.getsize(os.path.join(S,f))) for f in ["cmd_depth.png","controls.png","tables.txt"]])
