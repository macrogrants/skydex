import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code/muse_smoothpfsc")
from PIL import Image
R = "work/muse_smoothpfsc/results"; F = "work/muse_smoothpfsc/figs"
W6CELLS = set(f"261p72x{x}y{y}" for x in range(34, 38) for y in range(64, 68))
EID_LIM = "roman-pfac-full-footprint-smoothed-lsb-dwarf-search-limits"
cells = pd.read_csv(f"{R}/cells.csv", dtype={"prog": str, "cell": str})
counts = pd.read_csv(f"{R}/counts.csv", dtype={"prog": str, "cell": str})
surv = pd.read_csv(f"{R}/survivors.csv", dtype={"prog": str}) if os.path.exists(f"{R}/survivors.csv") else pd.DataFrame()
pix = pd.read_csv(f"{R}/pixel_classifications.csv", dtype={"prog": str}) if os.path.exists(f"{R}/pixel_classifications.csv") else pd.DataFrame()
sf = pd.read_csv(f"{R}/second_filter.csv", dtype={"prog": str}) if os.path.exists(f"{R}/second_filter.csv") else pd.DataFrame()
try:
    known = pd.read_csv(f"{R}/known_checks.csv") if os.path.getsize(f"{R}/known_checks.csv") > 10 else pd.DataFrame()
except Exception:
    known = pd.DataFrame()
fin = pd.read_csv(f"{R}/final_candidates.csv", dtype={"prog": str}) if os.path.exists(f"{R}/final_candidates.csv") else pd.DataFrame()
# final = extension, class D (final), C1, C5
final = fin[fin.is_extension == True] if len(fin) and "is_extension" in fin.columns else fin
is_cand = len(final) > 0
EID = EID_LIM if not is_cand else "roman-pfac-full-footprint-smoothed-lsb-dwarf-candidates"
outdir = f"skydex/muse_smoothpfsc/{EID}"; os.makedirs(outdir, exist_ok=True)
def to_webp(src, dst, maxw=1200):
    im = Image.open(src).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)))
    im.save(dst, "WEBP", quality=82)
    return os.path.getsize(dst)
imgs = []
for name, src in [("counts_real_vs_control.png", f"{F}/counts_real_vs_control.png"), ("recovery_grid.png", f"{F}/recovery_grid.png")]:
    if os.path.exists(src):
        dst = f"{outdir}/{name.replace('.png', '.webp')}"; sz = to_webp(src, dst)
        imgs.append((f"findings/assets/{EID}/{os.path.basename(dst)}", sz, name))
extpix = pix[pix.is_extension == True] if len(pix) and "is_extension" in pix.columns else pix
if len(extpix):
    for _, t in extpix.sort_values("sn_dedup", ascending=False).iterrows():
        pid = str(t.pid) if "pid" in extpix.columns else ""
        src = f"{F}/stamps/{pid}.png"
        if pid and os.path.exists(src):
            dst = f"{outdir}/{pid}_stamp.webp"; sz = to_webp(src, dst, 900)
            imgs.append((f"findings/assets/{EID}/{os.path.basename(dst)}", sz, f"stamp_{pid}"))
            break
for p, sz, n in imgs:
    assert sz <= 150000, (p, sz)
okcells = cells[cells.status == "ok"] if len(cells) and "status" in cells else cells
area_ext = float(okcells[~okcells.cell.isin(W6CELLS)].valid_area_deg2.sum()) if len(okcells) else np.nan
area_tot = float(okcells.valid_area_deg2.sum()) if len(okcells) else np.nan
ncell_ext = int((~okcells.cell.isin(W6CELLS)).sum()) if len(okcells) else 0
ncell_tot = int(len(okcells))
def ded_piv(sub):
    d = sub[sub.kernel == "dedup"]
    return d.groupby(["mode", "thresh"])["n"].sum().unstack(0) if len(d) else pd.DataFrame()
ext_counts = counts[~counts.cell.isin(W6CELLS)] if len(counts) else counts
pool_counts = counts
de = ded_piv(ext_counts); dp = ded_piv(pool_counts)
def n_at(piv, mode, t):
    try:
        return int(piv.loc[t, mode])
    except Exception:
        return -1
extsurv = surv[surv.is_extension == True] if len(surv) and "is_extension" in surv.columns else surv
cls_ext = extpix["class_op"].value_counts().to_dict() if len(extpix) else {}
cls_pool = pix["class_op"].value_counts().to_dict() if len(pix) else {}
# wave-6 cited injections
try:
    inj6 = pd.read_csv("work/muse_smoothdwarfs/results/injections.csv")
    piv6 = inj6.pivot_table(index="Re", columns="mu_e", values="rec5", aggfunc="mean")
except Exception:
    piv6 = pd.DataFrame()
def rec6(Re, mu):
    try:
        return round(float(piv6.loc[Re, mu]), 2)
    except Exception:
        return None
subset_note = "none run"
if os.path.exists(f"{R}/injections_subset.csv") and os.path.getsize(f"{R}/injections_subset.csv") > 10:
    try:
        si = pd.read_csv(f"{R}/injections_subset.csv")
        sp = si.pivot_table(index="Re", columns="mu_e", values="rec5", aggfunc="mean")
        subset_note = f"extension subset (5/config, 8 cells): Re8 mu24 {round(float(sp.loc[8,24]),2)}, mu26 {round(float(sp.loc[8,26]),2)}, mu28 {round(float(sp.loc[8,28]),2)}; Re16 mu26 {round(float(sp.loc[16,26]),2)}"
    except Exception as e:
        subset_note = f"subset file present but unreadable ({type(e).__name__})"
nprov_ext = int(((extpix.class_op05 == "D") & (extpix.C1_pass == True)).sum()) if len(extpix) and "class_op05" in extpix.columns else int(((extpix.class_op == "D") & (extpix.C1_pass == True)).sum()) if len(extpix) else 0
claim = (f"This is an extension of the wave-6 smoothed low-surface-brightness dwarf search (entry roman-edfs-pfac-smoothed-lsb-dwarf-search-limits, PR 914) from its 4x4 PFAC block to the full usable program-1084 F158 footprint, with the identical frozen masking, background, smoothing and detection statistic. "
 f"Footprint: one F158 coadd per distinct sky cell (918 cells with a cached catalogue; wave-6 visit v02002001001001 preferred), of which {ncell_tot} cells ({area_tot:.3f} deg2 usable) were searched in this pipeline including a rerun of the 16 wave-6 block cells; the extension area excluding those blocks is {ncell_ext} cells ({area_ext:.3f} deg2). "
 f"Extension deduped detections at S/N>=6: real {n_at(de,'real',6)} against rot180 {n_at(de,'rot180',6)} and sign-inverted {n_at(de,'invert',6)}; at S/N>=7: real {n_at(de,'real',7)} against {n_at(de,'rot180',7)} and {n_at(de,'invert',7)}. "
 f"Every extension S/N>=6 survivor ({len(extsurv)}) was pixel-classified with the wave-6 operational classes (A artefact / H halo-wing / G galaxy / D diffuse dwarf-like / U unclear): {cls_ext}. Provisional diffuse (pre-adjudication D + C1) extension survivors numbered {nprov_ext}; they were adjudicated with the wave-6 Amendment-6 core-dominance test using F106 second-filter coadds, and the six that then passed C1+C5 were finally reclassified out of D under Amendment 3 (native stamps show core/spike/wing domination in every case). The chosen coadds overlap on the sky across visit tessellations: unique covered area is about 1.253 deg2 (per-cell sum 2.4785 deg2 in the extension). "
 f"Sensitivity is the wave-6 injection grid cited here (exponentials Re 2-16 arcsec, mu_e 24-28, 10 per configuration, superpixel-level disk-max recovery): complete at S/N>=5 for mu_e 24-25 at all Re and mu26 for Re>=4, falling at mu27-28. A small rerun subset on extension cells is tabulated separately ({subset_note}). "
 + ("No NEW extension survivor passes all frozen candidate rules C1-C6 (numerical, size/profile, wing rejection, native class D after Amendment-6 adjudication, F106 second-filter confirmation, catalogue novelty). The result is therefore a scoped limits extension: no new smoothed LSB dwarf passes the frozen checks in the extension area at the cited injected sensitivity. No distance or membership is claimed." if not is_cand else "New candidate(s) passing all frozen checks in the extension area are listed in the tables and summary rows. No distance or membership is claimed."))
short = "Full-footprint PFAC smoothed LSB dwarf extension: no new candidate passes frozen checks" if not is_cand else "Full-footprint PFAC smoothed LSB dwarf extension candidate(s) passing frozen checks"
assert len(short) <= 120, len(short)
def q(s):
    return json.dumps(str(s))
series = []
if len(piv6):
    cols = ["#257de0", "#f47230", "#3aa655", "#7d3ac1"]
    for k, Re in enumerate(piv6.index):
        pts = [[float(mu), round(float(piv6.loc[Re, mu]), 3), 0.0] for mu in piv6.columns]
        series.append(f"""    - label: "Re {int(Re)} arcsec"
      color: "{cols[k%4]}"
      points:
""" + "".join(f"      - [{x}, {y}, {z}]\n" for x, y, z in pts))
series_txt = "".join(series)
img_yaml = ""
for src, sz, name in imgs:
    lab = "Extension real vs rotated/inverted control counts" if "counts" in src else ("Wave-6 cited injection recovery grid (S/N>=5)" if "recovery" in src else f"Strongest extension survivor stamp ({name})")
    img_yaml += f"  - src: {src}\n    label: {q(lab)}\n"
coords_ra = coords_dec = "null"
if is_cand and len(final):
    t = final.sort_values("sn_dedup", ascending=False).iloc[0]; coords_ra = f"{float(t.ra):.5f}"; coords_dec = f"{float(t.dec):.5f}"
fm = f"""---
id: {EID}
name: {q('Roman PFAC full footprint: smoothed low-surface-brightness dwarf search extension and its limits' if not is_cand else 'Roman PFAC full footprint: smoothed low-surface-brightness dwarf candidates (extension)')}
short_description: {q(short)}
claim: {q(claim)}
claim_type: {'null-result' if not is_cand else 'candidate'}
status: candidate
kind: {'smoothed-lsb-dwarf-search-limits-extension' if not is_cand else 'smoothed-lsb-dwarf-candidates-extension'}
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
{img_yaml}  crosshair: false
  fov_arcsec: 480
  survey: auto
  blink_surveys: []
  scale_label: 480 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: {coords_ra}
  dec_deg: {coords_dec}
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- extends roman-edfs-pfac-smoothed-lsb-dwarf-search-limits
summary_rows:
- label: Searched (extension)
  value: {q(f"{ncell_ext} new F158 sky cells; extension usable area {area_ext:.3f} deg2 (pooled with rerun wave-6 block: {ncell_tot} cells, {area_tot:.3f} deg2)")}
  dim: "One F158 coadd per distinct cell (918 cached-catalogue cells; wave-6 visit preferred); finite+usable+edge-trimmed superpixels (0.55 arcsec)"
- label: Real vs control detections, extension (deduped)
  value: {q(f"S/N>=6: real {n_at(de,'real',6)}, rot180 {n_at(de,'rot180',6)}, inverted {n_at(de,'invert',6)}; S/N>=7: real {n_at(de,'real',7)}, rot180 {n_at(de,'rot180',7)}, inverted {n_at(de,'invert',7)}")}
  dim: "Counts at S/N>=4,5,6,7,8,10 in tables.txt; pooled counts also tabulated; controls identical pipeline"
- label: Survivors pixel-inspected, extension (S/N>=6)
  value: {q(f"{len(extsurv)} survivors; final classes {cls_ext}; provisional D+C1 {nprov_ext}")}
  dim: "Wave-6 operational classes (Amendment 4) then Amendment-6 core-dominance adjudication with F106; only D+C1+C5+novelty could be candidates"
- label: Injection recovery (wave-6 grid cited, S/N>=5)
  value: {q(f"Re2 mu24 {rec6(2,24)}, mu26 {rec6(2,26)}, mu28 {rec6(2,28)}; Re8 mu24 {rec6(8,24)}, mu26 {rec6(8,26)}, mu28 {rec6(8,28)}; Re16 mu26 {rec6(16,26)}")}
  dim: "Wave-6 superpixel-level grid (10/config, pooled 1062+1084); extension subset in tables.txt if run"
- label: Depth
  value: {q("per-cell robust residual sigma and per-kernel S/N sigma in tables.txt (cells.csv)")}
  dim: "Empirical MAD noise per cell/coadd; depths vary by chosen coadd (see cells.csv visit column)"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object checks: SIMBAD and NED TAP cones for finalists only; Skydex index via match.py.'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: {q('No new smoothed LSB dwarf candidate in the extension passes all frozen checks; sensitivity per cited wave-6 injection grid' if not is_cand else 'Smoothed LSB dwarf extension candidate(s); see claim')}
  plot:
    mode: line
    x_label: mu_e (mag/arcsec2, F158)
    y_label: Wave-6 recovery fraction at S/N>=5 (of 10)
    y_ref: 0.5
    series:
{series_txt}reproduce:
  command: "sh findings/code/{EID}/run_all.sh (see bundle; gated single-worker steps rebuild all tables from the public bucket)"
  data_inputs: 'Public Roman L3 coadd sky cells by HTTP range requests (data blocks only, nothing retained beyond binned superpixel maps); read-only merged/sample2 1084 catalogues from the clusters search outputs on the project machine; wave-6 binned maps for the 16 block cells copied read-only; SIMBAD/NED TAP (finalists only); Skydex index match.py on the existing index'
---
"""
body = f"""
# Full-footprint smoothed LSB dwarf search in PFAC (program 1084): extension of wave-6

## What was searched
Extension of the wave-6 entry roman-edfs-pfac-smoothed-lsb-dwarf-search-limits (PR 914), which searched one contiguous 4x4-cell block in PFAC (visit v02002001001001, cells 261p72 x34-37, y64-67) plus one EDFS block. This extension searches program 1084 only: one F158 coadd per distinct sky cell for the 918 distinct F158 cells that also have a cached catalogue (from which the read-only sample2/merged 1084 catalogues were built), choosing the wave-6 visit where available and otherwise the earliest visit containing the cell. Rules were frozen 2026-12-13 before any detection for this search (work RULES.md in the code bundle), disclosing that wave-6 block results had been seen; the 16 wave-6 cells were rerun identically and cross-checked, and extension counts exclude them and any survivor within 10 arcsec of a wave-6 PFAC survivor. Excluded: 22 cached cells with no F158 coadd, repeat coadds of already-chosen cells, all non-F158 filters except F106 second-filter checks, and 1062 entirely. Boundaries are as in wave-6: blind field search (not host-targeted as dwarfgal, not catalogue point-source clumps as satclumps, not catalogue sizes as sizeoutliers, not known-cluster centres as clusters/icl).

## Method (identical to wave-6, quoted in RULES.md)
Sample2-plus-bright catalogue mask with icl A4 radii (m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec), native binning to 0.55 arcsec superpixels over unmasked finite pixels, per-cell block-median background (8x8-superpixel blocks, 15x15 median filter), normalised Gaussian smoothing at sigma 1.5/3/6 arcsec, per-cell/kernel MAD noise, peaks deduped within 10 arcsec, survivor set S/N>=6. Controls: identical pipeline on 180-degree-rotated and sign-inverted maps. Pixel classes are the wave-6 Amendment-4 operational definitions (precedence A>H>G>D>U); provisional diffuse survivors were adjudicated by the wave-6 Amendment-6 core-dominance test (native r<0.55 arcsec excess >=1000 nJy/arcsec2 with both adjacent rings <=5% of it -> G if present in the second filter, else A), here with F106 second-filter coadds and the same C5 rule (S/N>=3.5 within 3 arcsec in any kernel). The chosen coadds come from several visit tessellations that overlap on the sky: per-cell area/count sums (2.4785 deg2 extension) double-count overlapping sky, whose unique covered area is about 1.253 deg2 (tangent-plane raster, approximate) with 24784 sky-unique extension survivors within 10 arcsec of 49849 per-cell survivors (Amendment 2, tabulated). Six extension survivors then passed C1+C5 as class D; under a dated Amendment 3 applying the frozen C4 text to their native stamps (core/spike/wing domination in every case, as wave-6 Amendment 6 did for its provisional survivors), all six were reclassified out of D (2 G, 3 H, 1 A; per-object reasons in the tables), leaving no candidate. Execution differed only in merging bin/detect/pixel per tile (one download per cell) with identical formulas; agreement on the 16 wave-6 cells is tabulated in the bundle (crosscheck).

## Results
Extension deduped counts (real / rot180 / inverted): S/N>=4: {n_at(de,"real",4)}/{n_at(de,"rot180",4)}/{n_at(de,"invert",4)}; >=5: {n_at(de,"real",5)}/{n_at(de,"rot180",5)}/{n_at(de,"invert",5)}; >=6: {n_at(de,"real",6)}/{n_at(de,"rot180",6)}/{n_at(de,"invert",6)}; >=7: {n_at(de,"real",7)}/{n_at(de,"rot180",7)}/{n_at(de,"invert",7)}; >=8: {n_at(de,"real",8)}/{n_at(de,"rot180",8)}/{n_at(de,"invert",8)}. Pooled with the rerun wave-6 block cells: S/N>=6 real {n_at(dp,'real',6)} / rot180 {n_at(dp,'rot180',6)} / inverted {n_at(dp,'invert',6)}. Every extension S/N>=6 survivor ({len(extsurv)}) was pixel-classified: final classes {cls_ext} (pooled {cls_pool}). Provisional D+C1 extension survivors: {nprov_ext}; after F106 Amendment-6 adjudication, final candidates passing C1-C6: {len(final)}. {'No survivor passes C1-C6 jointly in the extension.' if not is_cand else 'Final candidates are listed in the tables.'}

## Injections and sensitivity
Headline sensitivity is the wave-6 grid, cited rather than rerun in full: exponentials Re=2/4/8/16 arcsec, mu_e=24-28 mag/arcsec2, b/a=0.7, 10 per configuration pooled, superpixel-level disk-max recovery at S/N>=5 complete for mu24-25 at all Re and mu26 for Re>=4, falling at mu27 (Re2 0.2) and mu28 (mostly 0-0.1 except Re16 0.6). Extension subset rerun: {subset_note}. Native-pixel injection with masking re-run remains NOT DONE (stated limitation, as in wave-6).

## Latent-image test
Not applicable: all evidence is L3 multi-exposure coadds and no single-date/single-visit source is claimed (wave-6 rule C8, retained).

## Not checked / failed
SIMBAD/NED cones were run only for provisional finalists (class D after Amendment-6 adjudication + C1 + C5 + extension; six objects) after Abell 3128 controls on both services (348 and 4034 rows); no other survivor received cone queries. Skydex novelty for extension survivors was checked with match.py (existing index, 60 arcsec) and summarised in the tables; the full match dump is rebuilt by the scripts. Diffraction spikes: native spike-ratio diagnostic only. Distances/memberships: not measured. F106 second-filter cells were fetched only for provisional diffuse survivors; cells with no F106 coadd fail C5 (not checked as a pass).
"""
known_note = "SIMBAD/NED cone results for the six provisional finalists (before Amendment-3 adjudication) are in tables.txt (known_checks), with Abell 3128 controls OK on both services; failures would be recorded there as NOT CHECKED." if len(known) else "SIMBAD/NED: no extension provisional finalist reached the novelty stage; control-cone outcomes are logged in the bundle tables (known_log), failed paths = NOT CHECKED."
body += known_note + "\n"
body += f"""
## Reproduce
```
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/01_inventory.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/02_tile.py <start> <end>
.venv/bin/python code/muse_smoothpfsc/03_aggregate.py
.venv/bin/python code/muse_smoothpfsc/04_crosscheck_wave6.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/05_secondfilter.py
.venv/bin/python code/muse_smoothpfsc/05b_adjudicate.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/10_unique.py
.venv/bin/python code/muse_smoothpfsc/06_checks.py
.venv/bin/python code/muse_smoothpfsc/11_adjudicate_final.py
.venv/bin/python code/muse_smoothpfsc/07_figs.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/08_inject_subset.py
.venv/bin/python code/muse_smoothpfsc/09_make_entry.py
```
The gated launcher starts the single worker only below 1-minute load 35 (nothing at >=40), nice/ionice, single-threaded libraries. Tile slices partition footprint.csv in order; rerunning a slice skips cells with completed parts. Read-only inputs: public bucket L3 coadds (range-fetched data blocks), project-machine sample2/merged catalogues and cached-catalogue cell list, wave-6 binned maps/counts/injections (read-only copies cited), existing Skydex index (no rebuild), SIMBAD/NED TAP for finalists with controls.
"""
open(f"{outdir}/{EID}.md", "w").write(fm + body)
parts = []
def add(name, obj):
    parts.append(f"### {name}\n" + (obj if isinstance(obj, str) else json.dumps(obj, indent=1, default=str)))
add("cells.csv", cells.to_csv(index=False))
add("counts_dedup_extension.csv", de.reset_index().to_csv(index=False) if len(de) else "none")
add("counts_dedup_pooled.csv", dp.reset_index().to_csv(index=False) if len(dp) else "none")
if len(piv6):
    add("wave6_injections_pivot_rec5_CITED.csv", piv6.to_csv())
    add("wave6_injections_rec567_by_config_CITED.csv", inj6.groupby(["Re", "mu_e"])[["rec5", "rec6", "rec7"]].mean().round(2).to_csv())
if os.path.exists(f"{R}/injections_subset.csv"):
    try:
        si = pd.read_csv(f"{R}/injections_subset.csv")
        add("injections_subset_rec567_by_config.csv", si.groupby(["Re", "mu_e"])[["rec5", "rec6", "rec7"]].mean().round(2).to_csv())
    except Exception:
        pass
add("second_filter.csv", sf.to_csv(index=False) if len(sf) else "none (no provisional D+C1 survivors)" if len(pix) else "none")
for _fn in ("unique_sky.txt",):
    _p = f"{R}/{_fn}"
    if os.path.exists(_p):
        add(_fn, open(_p).read())
if os.path.exists(f"{R}/final_adjudication.csv"):
    add("final_adjudication.csv (Amendment 3)", pd.read_csv(f"{R}/final_adjudication.csv").to_csv(index=False))
add("known_checks.csv", known.to_csv(index=False) if len(known) else "none (no finalists; see known_log)")
for fn in ("known_log.txt", "crosscheck_wave6.txt"):
    p = f"{R}/{fn}"
    if os.path.exists(p):
        add(fn, open(p).read())
_mp = f"{R}/skydex_matches60_extension.csv"
if os.path.exists(_mp):
    _m = pd.read_csv(_mp)
    _summ = {"n_matches": int(len(_m)), "n_findings": int(_m.finding_id.nunique()) if "finding_id" in _m else None,
             "by_origin": _m.groupby("origin").size().to_dict() if "origin" in _m else {},
             "primary_matches": [{"query": str(r.query), "sep_arcsec": round(float(r.sep_arcsec), 1), "finding_id": r.finding_id} for r in _m[_m.origin == "primary"].sort_values("sep_arcsec").itertuples()] if "origin" in _m else [],
             "note": "full 60arcsec match list is rebuilt by 06_checks.py on the project machine; most matches are catalogue table rows within 60arcsec in dense deep fields."}
    add("skydex_matches60_extension_summary.json", _summ)
# slim survivor/class table for EXTENSION survivors only; keep under ~450KB by
# dropping to C1/D/G/U rows if needed and stating the rebuild (full dump in work/).
if len(extpix):
    slim = extpix.copy()
    cols = [c for c in ("sid", "cell", "visit", "ra", "dec", "sn_dedup", "sn15", "sn3", "sn6", "C1_pass", "C3_wing_reject", "class_op05", "class_op", "conn_r", "nat_r0_055", "nat_r1_3") if c in slim.columns]
    # Bundled slim table: only provisional-D rows (the adjudicated subset);
    # the full 49849-row dump is rebuilt by 02_tile.py+03_aggregate.py and
    # kept in work results on the project machine (500KB/file staging limit).
    keep = slim[slim.get("class_op05", slim.class_op) == "D"]
    txt = keep[cols].round(3).to_csv(index=False, float_format="%.3g")
    note = f"provisional-D rows only ({len(keep)} of {len(slim)} extension survivors); full row dump rebuilt by 02_tile.py+03_aggregate.py (work results on the project machine)"
    add(f"survivors_extension_provisionalD_slim.csv ({note})", txt)
add("footprint_summary.txt", f"footprint cells={len(cells)} ok={ncell_tot} extension_ok={ncell_ext} failed={int((cells.status!='ok').sum()) if len(cells) and 'status' in cells else '?'}\narea_extension_deg2={area_ext:.4f} area_pooled_deg2={area_tot:.4f}\nsee cells.csv for per-cell visit/status/area")
open(f"{outdir}/tables.txt", "w").write("\n".join(parts))
print("entry", EID, "candidates_final_extension", len(final), "images", imgs, "shortlen", len(short), "tables_bytes", os.path.getsize(f"{outdir}/tables.txt"))
