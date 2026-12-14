import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Build Skydex draft entry + tables bundle from verdicts (numbers read
# from result CSVs). Handles UNKNOWN count 0 / 1 / >=2 for batch_count.
import json, shutil, numpy as np, pandas as pd
from PIL import Image
OUT = "work/muse_1061orphan"; ID = "roman-1061-bright-point-sources-gaia-orphans"
SD = f"skydex/muse_1061orphan/{ID}"; os.makedirs(SD, exist_ok=True)
T = pd.read_csv(f"{OUT}/verdicts.csv")
U = pd.read_csv(f"{OUT}/unknown_objects.csv") if os.path.exists(f"{OUT}/unknown_objects.csv") else T[T.verdict.str.startswith("UNKNOWN")]
real = pd.read_csv(f"{OUT}/rates_real.csv"); sh = pd.read_csv(f"{OUT}/rates_shifts.csv")
S = json.load(open(f"{OUT}/select_summary.json"))
def rate(s):
    r = real.set_index("stratum").loc[s]; return f"{int(r.orphan1)}/{int(r.n)} ({100*r.orphan_rate1:.2f}%)"
lines = []
lines.append("### rates_real.csv (orphan = no Gaia DR3 and no Gaia DR4 within 1.0as, PM-propagated)")
lines.append(real.to_csv(index=False))
lines.append("### rates_shifts.csv (+-30as shifted controls, identical radii)")
lines.append(sh.to_csv(index=False))
cols = ["rid", "ra", "dec", "mag158", "stratum", "sn158", "dist_cl_as", "dr3_dprop", "dr4_dprop",
        "dr3_dcat", "dr4_dcat", "pixel_auto", "visual", "simbad_minsep", "ned_minsep", "skydex_hits",
        "dedupe_min_d", "latent", "verdict"]
lines.append("### UNKNOWN headline table (UNKNOWN-PIXEL-PASS-SINGLEVISIT rows)")
lines.append(U[cols].to_csv(index=False) if len(U) else "(empty)\n")
lines.append("### verdicts.csv (all cap-40 finalists)")
lines.append(T[cols + ["f158_snr", "f062_snr", "f158_off", "f062_off", "f158_morph", "f062_morph",
                        "simbad_verdict", "ned_verdict", "visual_note"]].to_csv(index=False))
lines.append("### orphans_bright.csv gate summary (gate_counts are marginal pass counts among bright orphans)")
lines.append(json.dumps({k: S[k] for k in ("bright_parents", "bright_orphan1", "bright_orphan05", "bright_orphan2",
                                           "gate_counts", "eligible", "cap_n", "orphan_inner600", "bright_inner600",
                                           "pm_suspect_bright", "near_gaia_bright")}, indent=2))
for fn in ("cones_log.txt", "skydex_stdout.txt"):
    try: lines.append(f"### {fn}\n" + open(f"{OUT}/{fn}").read())
    except Exception: pass
try: lines.append("### latent_check.csv\n" + pd.read_csv(f"{OUT}/latent_check.csv").to_csv(index=False))
except Exception: pass
try: lines.append("### pixel_verdicts.csv\n" + pd.read_csv(f"{OUT}/pixel_verdicts.csv").to_csv(index=False))
except Exception: pass
open(f"{SD}/tables.txt", "w").write("\n".join(lines))
# figures: copy rates/funnel; recompress pixel contact pages to <=150KB
staged_figs = []
for f in ("fig_rates.png", "fig_funnel.png"):
    src = f"{OUT}/figs/{f}"
    if os.path.exists(src):
        shutil.copy(src, f"{SD}/{f}"); staged_figs.append(f)
import glob
for src in sorted(glob.glob(f"{OUT}/figs/fig_pixel_contact_*.png")):
    im = Image.open(src).convert("RGB")
    if os.path.getsize(src) > 145000:
        w, h = im.size; im = im.resize((max(1, w // 2), max(1, h // 2)))
    out = f"{SD}/{os.path.basename(src)}"
    im.save(out, optimize=True)
    staged_figs.append(os.path.basename(src))
    print(out, os.path.getsize(out))
nU = len(U)
batch_line = f"batch_count: {nU}\n" if nU not in (0, 1) else ""
claim = (f"Of {S['bright_parents']} bright point-like Roman sources (EE-corrected F158<=20, S/N>=10, ext flag point-like) in the "
         f"program 1061 Abell 3128 field (one visit per filter, 2026-10-26/27, span 0.282 d, so no Roman proper motion is "
         f"measurable), {S['bright_orphan1']} have no Gaia DR3 and no Gaia DR4 counterpart within 1.0 arcsec at PM-propagated "
         f"positions ({rate('S1<=18')} at <=18, {rate('S2 18-19')}, {rate('S3 19-19.5')}, {rate('S4 19.5-20')}; the 20-21.5 "
         f"control stratum gives {rate('F20-21.5')}). Shifted +-30 arcsec controls give no matches, i.e. a ~0% chance-match "
         f"rate at 1 arcsec in this field. The frozen 40 brightest gate-passing orphans were pixel-vetted on L3 F158+F062 "
         f"coadd stamps and checked with fresh SIMBAD/NED cones, the Skydex index, position dedupe and a catalogue-level "
         f"latent check; {nU} pass every completed check and are tabled as UNKNOWN-OBJECTS (single-visit qualified) with "
         f"no physical class claimed.")
short = f"{nU} pixel-verified bright 1061 Roman sources with no Gaia DR3/DR4 counterpart (single visit)"
if len(short) > 120: short = short[:117] + "..."
fig_entries = "\n".join(f"    - path: findings/assets/{ID}/{f}\n      label: \"{f}\"" for f in staged_figs)
code_files = [("run_all.sh", "Gated pipeline in order (manual pixel-visual step between 05_figs.py and 06_verdicts.py)"),
              ("RULES.md", "Frozen rules with Amendments A1 (latent cache columns), A2 (SIMBAD canary criterion), A3 (chord-radius bug fix and rerun)"),
              ("HANDOFF.md", "Handover note: state, bug record, next steps"),
              ("pixel_visual.csv", "Manual visual adjudication of viewed pixel montages (PASS/UNCLEAR/FAIL per finalist)"),
              ("00_stepzero.py", "Step-zero parent aggregates (no Gaia matching)"),
              ("01_match.py", "PM-propagated DR3+DR4 matching, shifted controls (Amendment A3 chord fix)"),
              ("02_select.py", "Frozen gates G1-G6, cap-40 ranking, strata rates"),
              ("03_latent.py", "Catalogue-level predecessor-exposure latent check"),
              ("04_pixels.py", "L3 coadd F158+F062 pixel stamps and contact montages"),
              ("03_cones.py", "Fresh SIMBAD/NED TAP cones with canaries"),
              ("03d_ned_retry.py", "NED retry; honest NOT CHECKED if still unreachable"),
              ("03b_skydex_dedupe.py", "Skydex index cones and position dedupe"),
              ("05_figs.py", "Rates and funnel figures"),
              ("06_verdicts.py", "Verdict merge and UNKNOWN headline table"),
              ("07_draft.py", "This entry generator")]
code_entries = "\n".join(f"    - path: findings/code/{ID}/{f}\n      label: \"{lab}\"" for f, lab in code_files)
entry = f"""---
id: {ID}
name: 'Bright program 1061 Roman point sources with no Gaia DR3 or DR4 counterpart: {nU} pixel-verified unknowns (single visit)'
{batch_line}short_description: '{short}'
claim: '{claim}'
claim_type: candidate
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1061 (Abell 3128 field, one visit per filter 2026-10-26/27), public products via STScI (L3 coadd stamps and deduped master catalogue from the compact-galaxy search cache); Gaia DR3 and Gaia DR4 cone caches from the 1061 F213-excess search (ESA TAP), both PM-propagated to the Roman epoch 2026.82; SIMBAD Harvard TAP mirror and NED TAP cones queried fresh with canaries; Skydex index via match.py'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
{code_entries}
    - path: findings/assets/{ID}/tables.txt
      label: "Rates real vs shifted per stratum, UNKNOWN headline table, all finalist verdicts, cone/Skydex logs, latent and pixel tables"
{fig_entries}
  data_inputs: "Program 1061 L3 coadds and compactgal deduped master (read-only sibling caches, provenance in RULES.md); Gaia DR3/DR4 1061 cone caches read-only (matching redone here with frozen radii); SIMBAD TAP and NED TAP fresh cones (generic client name, canary-checked, failures recorded as NOT CHECKED); Skydex index. Frozen RULES.md dated 2026-12-13 with Amendments A1 (latent cache column mapping), A2 (SIMBAD canary criterion), A3 (chord-radius bug fix and full rerun; buggy-run products discarded)."
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: 'Gaia DR3+DR4 orphan fraction per F158 stratum (real vs +-30 arcsec shifted controls) in program 1061.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1061 (Abell 3128 field)
- Gaia DR3 and Gaia DR4 1061 cone caches (read-only reuse)
- Abell 3128 cluster field (inner-600-arcsec split in tables)
summary_rows:
- label: headline result
  value: '{nU} UNKNOWN rows pass pixel vetting, cones, Skydex, dedupe and latent check (single-visit qualified; see tables.txt for NOT CHECKED services)'
  dim: 'No physical class claimed.'
- label: orphan rates
  value: 'S1<=18: {rate("S1<=18")}; S2 18-19: {rate("S2 18-19")}; S3: {rate("S3 19-19.5")}; S4: {rate("S4 19.5-20")}; faint 20-21.5: {rate("F20-21.5")}'
  dim: 'Shifted controls: no matches at 1 arcsec in any stratum.'
---
# Bright program 1061 Roman point sources with no Gaia DR3 or DR4 counterpart

## Evidence

Frozen rules (RULES.md, staged) were written on 2026-12-13 before any Gaia
matching in this search, after step-zero aggregates only and a novelty gate:
muse_romanredorphan is the faint/red deep-field+LMC remainder (different
tier and fields); muse_gaiaorphans (PR825) covers deep fields 1049/1062/1084
bright sources against DR3 only; muse_keporphanx (PR1372) is the Kepler tile;
muse_1061varnative (PR1373) is a native-variable search in this field;
muse_roman213excess 1061 pivot is an F213-excess colour census (deduped by
position here, never re-claimed). The parent sample is 1,985 point-like
sources (EE-corrected F158<=20, S/N>=10) from the deduped-mosaic master of
program 1061 (single visit per filter on 2026-10-26/27). Program 1061 has one
visit per filter (span 0.282 d), so **no Roman proper motion is measured or
possible**; Gaia DR3 (9,813 cached cone rows, epoch 2016.0) and DR4 (10,309
rows, epoch 2017.5) were propagated to the single Roman epoch 2026.82 and
matched at a frozen 1.0 arcsec primary radius (0.5/2.0 arcsec sensitivities
and catalogue-position distances in tables.txt).

## Measured

Orphan counts (no DR3 and no DR4 within 1.0 arcsec propagated):
{rate('S1<=18')} at F158<=18; {rate('S2 18-19')}; {rate('S3 19-19.5')};
{rate('S4 19.5-20')}; and {rate('F20-21.5')} in the faint control stratum.
Four +-30 arcsec shifted controls give zero matches at 1 arcsec in every
stratum, so the real matched fractions measure catalogue completeness in
this cluster field directly (bright cluster members are expected in Gaia;
{S['orphan_inner600']} of the bright orphans lie within 600 arcsec of
Abell 3128 centre against {S['bright_inner600']} bright parents there).
Frozen gates (nearest propagated Gaia >2 arcsec, no catalogue-position
match <=1 arcsec, neighbour >=2 arcsec, cell-edge interior, coverage)
leave {S['eligible']} eligible orphans (gate counts in tables.txt are
marginal); the frozen cap of the 40 brightest were pixel-vetted on L3
F158+F062 coadd stamps viewed individually (contact sheets staged).
Per-row SIMBAD/NED cones (30 arcsec query, 2 arcsec identity radius,
canaries), Skydex index cones (10 arcsec), 2-arcsec position dedupe and
the catalogue-level latent check are recorded in tables.txt; {nU} rows
pass every completed check and form the UNKNOWN-OBJECTS table. Every
headline row carries the SINGLEVISIT qualifier: program 1061 has one
visit per filter, the full L2 predecessor-pixel latent test was not run
(catalogue-level attempt only), and no class, distance or redshift is
claimed for any row.

## Limits and not checked

Single visit per filter: no Roman PM and no latent exclusion (see above).
Gaia completeness is colour- and crowding-dependent (Abell 3128 cluster
field), so orphanhood is a catalogue statement, not a class; very red
sources faint in G are an expected population. Pixel vetting covers the
frozen cap of 40 brightest eligible orphans; the remaining eligible
orphans are catalogue-level only. The parent catalogue and Gaia cones are
sibling caches reused read-only (provenance in tables.txt); a
synthetic-source injection through Gaia catalogues is impossible and none
is claimed. SIMBAD/NED status per row is in tables.txt: any service that
was unreachable is recorded as NOT CHECKED for that row (with attempts
logged), never inferred from an empty result.
"""
open(f"{SD}/{ID}.md", "w").write(entry)
print("wrote", f"{SD}/{ID}.md", "UNKNOWN", nU, "figs", staged_figs)
print("short_len", len(short))
