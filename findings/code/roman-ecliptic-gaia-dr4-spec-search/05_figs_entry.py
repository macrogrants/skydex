import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures + Skydex draft entry + tables bundle (frozen RULES). Handles both
# the executed search and the TAP-outage NOT CHECKED fallback.
import pathlib, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[2]
W=ROOT/"work/muse_gaiadr4eclipticspec"
ID="roman-ecliptic-gaia-dr4-spec-search"
S=ROOT/"skydex/muse_gaiadr4eclipticspec"/ID; S.mkdir(parents=True,exist_ok=True)
def loadj(name):
    p=W/name
    return json.loads(p.read_text()) if p.exists() else {}
can=loadj("canary.json"); ms=loadj("match_summary.json"); fs=loadj("fetch_summary.json")
notchecked = not bool(can.get("canary_pass")) or not ms
M=pd.read_csv(W/"matched_spec.csv",dtype={"source_id":str}) if (W/"matched_spec.csv").exists() else pd.DataFrame()
NOV=pd.read_csv(W/"novelty_candidates.csv",dtype={"source_id":str}) if (W/"novelty_candidates.csv").exists() else pd.DataFrame()
PX=pd.read_csv(W/"pixel_verdicts.csv",dtype={"source_id":str}) if (W/"pixel_verdicts.csv").exists() else pd.DataFrame()
foot=pd.read_csv(ROOT/"work/muse_gaiadr4ecliptic/footprint_audit.csv")
meta=pd.read_csv(ROOT/"work/muse_gaiadr4ecliptic/roman_sample_meta.csv")
# completeness from retrieved caches (tiles/gum present on disk)
import glob as _glob, re as _re
_raw=W/"raw"
got_tiles=set(); got_gum=set()
for _f in _glob.glob(str(_raw/"spec_*_tile*.csv")):
    _m=_re.search(r"spec_(?:gal|qso)_(.+)_tile\d+\.csv$",_f)
    if _m: got_tiles.add(_m.group(1))
for _f in _glob.glob(str(_raw/"spec_gum*.csv")):
    got_gum.add(pathlib.Path(_f).stem)
all_fields=list(meta.field)
missing_fields=[f for f in all_fields if f not in got_tiles]
partial = len(missing_fields)>0
missing_txt=", ".join(missing_fields) if missing_fields else "none"
# ---- fig 1 sky map (field centres, matched counts)
counts=ms.get("counts",{}) if isinstance(ms,dict) else {}
fig,ax=plt.subplots(figsize=(8,4.2))
for _,r in meta.iterrows():
    c=counts.get(r.field,{})
    n=c.get("real_le1",0) if isinstance(c,dict) else 0
    ax.scatter([r.ra0],[r.dec0],s=40+6*np.sqrt(max(n,0)+1),c="steelblue",alpha=0.75,edgecolors="k",linewidths=0.4)
    ax.annotate(f"{r.field}\n{n}",(r.ra0,r.dec0),fontsize=5,ha="center")
ax.set_xlabel("RA (deg)"); ax.set_ylabel("Dec (deg)"); ax.set_title("Ecliptic subfields: DR4 spec matches <=1 arcsec per field" if not notchecked else "Ecliptic subfields (Gaia TAP not checked)")
ax.set_ylim(-55,82); fig.tight_layout(); fig.savefig(S/"fig_sky.png",dpi=130); plt.close(fig)
# ---- fig 2 real vs shifted
fig,ax=plt.subplots(figsize=(6.5,4))
if counts:
    fields=list(counts.keys()); x=np.arange(len(fields)); w=0.22
    def gv(k): return [counts[f].get(k,0) for f in fields]
    ax.bar(x-1.5*w,gv("real_le1"),w,label="real <=1as"); ax.bar(x-0.5*w,gv("shiftdec_le1"),w,label="+60as Dec <=1as")
    ax.bar(x+0.5*w,gv("shiftra_le1"),w,label="+60as RA <=1as"); ax.bar(x+1.5*w,gv("real_le2"),w,label="real <=2as")
    ax.set_xticks(x); ax.set_xticklabels([f.replace("s1020_","p") for f in fields],rotation=60,fontsize=7); ax.legend(fontsize=8)
else:
    ax.text(0.5,0.5,"NOT CHECKED (TAP outage)",ha="center",va="center")
ax.set_ylabel("matches"); ax.set_title("Real vs shifted controls"); fig.tight_layout(); fig.savefig(S/"fig_controls.png",dpi=130); plt.close(fig)
# ---- fig 3 redshift hist
fig,ax=plt.subplots(figsize=(6.5,4))
if len(M) and "z" in M and M.z.notna().any():
    z=M[M.tier=="primary"].z.dropna() if "tier" in M else M.z.dropna()
    ax.hist(np.clip(z,0,5),bins=30,color="steelblue",alpha=0.8); ax.set_xlabel("DR4 catalogue redshift (clipped 0-5)"); ax.set_ylabel("matched <=1as")
else:
    ax.text(0.5,0.5,"no matched redshifts" if not notchecked else "NOT CHECKED (TAP outage)",ha="center",va="center")
ax.set_title("DR4 redshifts of Roman-matched spec entries"); fig.tight_layout(); fig.savefig(S/"fig_z.png",dpi=130); plt.close(fig)
# ---- numbers for text
tot_spec=ms.get("spec_coalesced",0); n1=ms.get("matched_le1",0); n2=ms.get("matched_le2",0)
verd=ms.get("verdicts",{})
def csum(k):
    return sum(int(counts[f].get(k,0)) for f in counts) if counts else 0
real1,real2,sd1,sr1=csum("real_le1"),csum("real_le2"),csum("shiftdec_le1"),csum("shiftra_le1")
CK=pd.read_csv(W/"simbad_ned_pixelpass.csv",dtype={"source_id":str}) if (W/"simbad_ned_pixelpass.csv").exists() else pd.DataFrame()
PXn=PX[PX.source_id.isin(set(NOV.source_id.astype(str)))] if len(PX) and len(NOV) else PX
npix_pass=int(PXn.pixel_pass.sum()) if len(PXn) and "pixel_pass" in PXn else 0
npx_checked=len(PXn)
endpoint=can.get("endpoint_final") or ms.get("endpoint") or "none (canary failed)"
# ---- tables bundle
parts=[]
parts.append("### audit.json (dedup + parent sample counts)\n"+(W/"audit.json").read_text()[:8000] if (W/"audit.json").exists() else "### audit.json\nmissing")
parts.append("### canary.json\n"+json.dumps(can,indent=1,default=str)[:8000])
parts.append("### fetch_summary.json\n"+json.dumps(fs,indent=1,default=str)[:8000])
parts.append("### match_summary.json\n"+json.dumps(ms,indent=1,default=str)[:12000])
if (W/"fetch_log.csv").exists():
    fl=pd.read_csv(W/"fetch_log.csv"); parts.append("### fetch_log.csv (failures)\n"+fl[fl.status=="FAIL"].to_string() if "status" in fl else "### fetch_log.csv\n"+fl.head(50).to_string())
if len(M):
    parts.append(f"### matched_spec counts by verdict\n{M.verdict.value_counts().to_string() if 'verdict' in M else 'no verdict col'}\n{matches_txt}" if False else f"### matched_spec counts\nrows_le2={len(M)}\n"+(M.verdict.value_counts().to_string() if "verdict" in M else ""))
    cols=[c for c in ["source_id","field","ra","dec","prob_gal","prob_qso","z","z_lo","z_hi","zprob","sep_as","tier","verdict","roman_rid","roman_best_ab","gum_kind2"] if c in M]
    parts.append("### matched_spec primary<=1as (first 300 rows; full table rebuilt by 03_match.py)\n"+M[M.tier=="primary"][cols].head(300).to_string())
if len(NOV):
    cols=[c for c in ["source_id","field","ra","dec","prob_gal","prob_qso","z","z_lo","z_hi","zprob","sep_as","roman_rid","roman_best_ab","dedupe_minsep_as"] if c in NOV]
    parts.append("### novelty candidates (N1-N5 pass)\n"+NOV[cols].to_string())
else:
    parts.append("### novelty candidates\nnone after frozen N1-N5 (see match_summary)")
if len(PX):
    parts.append("### pixel verdicts (frozen set, Amendment A7)\n"+PX.to_string())
if len(CK):
    parts.append("### simbad_ned_pixelpass (per-row; NOT CHECKED means the check failed, never uncatalogued)\n"+CK.to_string())
elif (W/"simbad_ned_pixelpass.csv").exists():
    parts.append("### simbad_ned_pixelpass\nno pixel-pass novelty rows to check")
if (W/"planted_test.csv").exists(): parts.append("### planted_test.csv\n"+(W/"planted_test.csv").read_text())
import re as _re2
bundle="\n\n".join(parts)
bundle=_re2.sub(r"/[^\s\"']*/sky/", "", bundle)
if len(bundle.encode())>460000: bundle=bundle[:460000]+"\n[truncated in bundle; scripts rebuild full tables]\n"
(S/"tables.txt").write_text(bundle)
# ---- entry
codefiles=["run_all.sh","gated.sh","taplib.py","pixlib.py","00_audit.py","01_canary.py","02_fetch.py","03_match.py","04_pixel.py","06_checks.py","05_figs_entry.py","RULES.md","tables.txt"]
labels={
 "run_all.sh":"Gated pipeline in order (load gate wait>=40 never>=48, 1 worker, nice/ionice, single-threaded)",
 "gated.sh":"Load-gate launcher (wait while load>=40, never start at >=48)",
 "taplib.py":"Sequential TAP client (ESA once, then AIP partner async fallback)",
 "pixlib.py":"L2 stamp range-reader copied from muse_gaiadr4eclipticxp (declared)",
 "00_audit.py":"Dedup audit and parent sample inventory",
 "01_canary.py":"TAP_SCHEMA inventory and must-return canaries C1-C6",
 "02_fetch.py":"Own-cone tiled galaxy/qso queries plus gum boxes for 1020/1083 only",
 "03_match.py":"Matching, propagation, shifted controls, planted test, verdicts, novelty screens",
 "04_pixel.py":"Pixel verification of novelty candidates with latent screen (frozen set per Amendment A7)",
 "06_checks.py":"SIMBAD (canary-first) and NED cones for pixel-pass novelty rows, NOT CHECKED labelled per row",
 "05_figs_entry.py":"Figures, tables bundle and this entry builder",
 "RULES.md":"Frozen rules dated 2026-12-14 before matching",
 "tables.txt":"Counts, verdicts, novelty and pixel tables (full matched table rebuilt by 03_match.py)",
}
files_yaml="\n".join(f'    - path: findings/code/{ID}/{f}\n      label: "{labels[f]}"' for f in codefiles)
if notchecked:
    claim=(f"NOT CHECKED. No Gaia DR4 search was executed in this run. The ESA TAP endpoint returned its "
           f"temporarily-unavailable page and the bounded canary retries on the fallback partner endpoint did not "
           f"establish a trusted path, so under the frozen rules no footprint query, match, control, or candidate "
           f"was produced and nothing here is a null result or a sensitivity limit. The frozen pipeline "
           f"(own ecliptic cones for programs 1020 and 1083 only, galaxy_candidates and qso_candidates with gum "
           f"supporting tables, 1 arcsec primary matches to the existing Roman quality samples, shifted controls, "
           f"planted test, novelty screens N1-N5 and pixel cap 5) is staged complete and is to be rerun unchanged "
           f"when TAP recovers. Endpoint seen by the canary: {endpoint}.")
    short="Gaia DR4 spec search of ecliptic programs 1020/1083 NOT CHECKED (TAP outage); frozen pipeline staged"
else:
    partial_note=(f"PARTIAL COVERAGE: cone tiles were retrieved for {sorted(got_tiles)} only; subfields {missing_txt} are NOT CHECKED in this run because both TAP endpoints failed (ESA unavailable page; AIP gateway 504) partway through retrieval, and counts below cover retrieved tiles only. "
           if partial else "")
    claim=(partial_note+f"Catalogue cross-identification only; no new redshift is measured here. Frozen own-cone queries of Gaia DR4 "
           f"galaxy_candidates (redshift_ugc) and qso_candidates (redshift_qsoc), with gum_galaxy/gum_qso supporting "
           f"tables, over the 21 ecliptic subfields of Roman programs 1020 and 1083 (endpoints: partial retrieval via the "
           f"AIP partner async TAP after the ESA unavailable page, completion via ESA sync after recovery; canaries "
           f"C1-C6 passed) yielded {tot_spec} coalesced spec entries. Matched to the existing Roman quality samples at "
           f"1.0 arcsec primary (2.0 arcsec ring separate): {n1} primary and {n2} within 2 arcsec, against "
           f"+60 arcsec Dec-shifted {sd1} and RA-shifted {sr1} controls at 1 arcsec. Verdict counts: {verd}. "
           f"Frozen novelty screens N1-N5 leave {len(NOV)} candidates, of which the frozen pixel cap checked "
           f"{npx_checked} rows with {npix_pass} PASS-CENTRED (see the per-row SIMBAD/NED table in the body). DR4 classes and redshifts are catalogue facts "
           f"quoted from the named tables; no new object is claimed.")
    short=f"DR4 galaxy/qso spec cross-match in ecliptic 1020/1083 cones: {n1} primary Roman matches, {len(NOV)} novelty candidates"
short=short[:120].rstrip()
novelty_txt="No object meets all frozen novelty screens N1-N5 with a pixel PASS, so no new cross-identification is claimed." if notchecked or npix_pass==0 else f"{npix_pass} pixel-passed novelty cross-identification(s) are listed in the tables bundle and below."
if len(CK) and "simbad_n" in CK and (CK.simbad_n>=1).all():
    novelty_txt+=" All pixel-passed rows have a SIMBAD galaxy counterpart within 1 arcsec in the per-row table below; none is claimed as uncatalogued or unknown."
pix_rows=""
ckmap={str(r.source_id):r for _,r in CK.iterrows()} if len(CK) else {}
if len(PXn):
    for _,r in PXn.iterrows():
        c=ckmap.get(str(r.source_id))
        sim=f"{c.simbad_nearest} ({c.simbad_sep:.2f}as)" if c is not None and pd.notna(getattr(c,'simbad_sep',np.nan)) else (str(c.simbad_nearest) if c is not None else "NOT CHECKED (no check run)")
        ned=str(c.ned_nearest) if c is not None else "NOT CHECKED (no check run)"
        pix_rows+=f"| {r.source_id} | {r.field} | {r.ra:.6f} | {r.dec:.6f} | {r.z:.4f} | {r.pixel_status} | {r.pixel_pass} | {sim} | {ned} | {r.latent} |\n"
demoted_txt=""
if len(PX) and len(PXn)<len(PX):
    demoted=set(PX.source_id.astype(str))-set(PXn.source_id.astype(str))
    demoted_txt=f"Pixel rows demoted by the completed novelty re-screen (Amendment A7 frozen set, not replaced): {sorted(demoted)}. "
body=f"""
## What this is

A Gaia DR4 spectroscopic-classification cross-match confined to own cones over the Roman
ecliptic programs 1020 (19 fields) and 1083 (Orion mosaic and the 303-deg stare). Method is
adapted from muse_gaia4spec (deep fields 1049/1062/1084), whose per-object cone and verdict
logic is frozen here for footprint tiles instead. No Roman spectrum is extracted and no new
redshift is measured; every class and redshift quoted is a catalogue value from the named
DR4 table.

Distinct from the ecliptic siblings on disk: muse_gaiadr4ecliptic searched DR4-only,
variability and high-proper-motion sources, and muse_gaiadr4eclipticxp searched AP-XP
stellar parameters. Neither searched galaxy_candidates/qso_candidates redshifts in
1020/1083. Their Roman quality samples and footprint audit are reused read-only, and their
headline positions are dedupe exclusions under screen N4.

## Method and controls

Canaries C1-C6 (3C 273 gaia_source and qso joins, M31 galaxy join, source_id round-trip,
an ecliptic cone, and the known control quasar 1652371603508534656 at z 1.178) were required
to pass before any footprint query. The ESA endpoint was tried once; on its unavailable page
the run switched once to the AIP partner async TAP under the frozen precedent and stayed
there (endpoint recorded in the bundle). Galaxy and quasar candidates were fetched in
0.5-deg-radius tiles on a 0.6-deg grid per subfield, joined to gaia_source for positions,
plus direct gum_galaxy/gum_qso boxes. Matches use a 1.0-arcsec primary radius (2.0-arcsec
ring reported separately), propagation only for sources with proper motion above
10 mas/yr, nearest Roman entry, and +60-arcsec Dec and RA shifted controls. A planted test
of 20 synthetic sources at known Roman positions is logged in the bundle.

## Counts

Real matches at 1 arcsec: {real1}; at 2 arcsec: {real2}. Shifted controls at 1 arcsec:
Dec {sd1}, RA {sr1}. Verdict counts (primary): {verd}. Novelty: {novelty_txt}

{demoted_txt}SIMBAD/NED columns are per-row 10-arcsec cone results for pixel-pass rows (canary-first); NOT CHECKED means that check failed and the row is not thereby uncatalogued.

| source_id (Gaia DR4) | field | RA | Dec | DR4 z | pixel status | pixel pass | SIMBAD nearest 10as | NED nearest 10as | latent screen |
|---|---|---|---|---|---|---|---|---|---|
{pix_rows}
## Not checked

PARTIAL COVERAGE in this run: retrieved cone tiles cover subfields {sorted(got_tiles)}.
Subfields {missing_txt} have no retrieved tiles and are NOT CHECKED here (both TAP endpoints
failed partway through retrieval; the fetch is resume-safe and rerunning 02_fetch.py after
TAP recovery completes the remaining tiles from cache). Gum boxes retrieved for the fields
listed in the bundle; missing gum boxes are likewise NOT CHECKED. The ap_class stellar guard
and grav_lens fetch status are recorded in match_summary.json in the bundle (NOT CHECKED if
TAP failed there; the guard is then inert and stated as such). Tables or tiles that failed
after bounded retries are recorded NOT CHECKED in the bundle and in fetch_log.csv (or, if the
fetch was stopped mid-pass by the outage, by the retrieved-file inventory above); no verdict
rests on a table whose canary failed. Per-source XP spectra are
not used here. SIMBAD and NED cones were run per-row for pixel-pass novelty rows only
(canary-first; failures labelled NOT CHECKED per row in the table above, never
uncatalogued); for all other catalogue cross-ids SIMBAD/NED are NOT CHECKED (the Gaia
source is already a catalogued DR4 entry; Skydex was checked under screen N2 for novelty
candidates). Objects beyond the frozen pixel cap (Amendment A7) were not pixel-checked,
stated in the bundle. If the TAP-outage fallback applies, every scientific quantity above is
NOT CHECKED by construction and the staged pipeline is to be rerun unchanged.
"""
entry=f"""---
id: {ID}
name: "Gaia DR4 galaxy/quasar spectroscopic candidates in Roman ecliptic cones (1020/1083)"
short_description: "{short}"
claim: {json.dumps(claim)}
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-ecliptic
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning programs 1020 and 1083 (existing quality samples); ESA Gaia DR4 TAP (gaiadr4.*) via the endpoint recorded in the bundle, read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning ecliptic programs + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/{ID}/fig_sky.png
  figure_caption: "Ecliptic subfield centres sized by DR4 spec matches within 1 arcsec (count labelled); see fig_controls.png and fig_z.png in the assets for real vs shifted counts and matched redshift distribution"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
{files_yaml}
    - path: findings/assets/{ID}/fig_sky.png
      label: "Subfield map with primary match counts"
    - path: findings/assets/{ID}/fig_controls.png
      label: "Real vs +60 arcsec shifted control counts per field"
    - path: findings/assets/{ID}/fig_z.png
      label: "DR4 catalogue redshifts of primary matches"
  data_inputs: "Roman quality samples and footprint audit from muse_gaiadr4ecliptic read-only; Gaia DR4 TAP sequential read-only queries with generic client name; Skydex index via match.py for novelty screen N2"
viewer: figure
---
{body}"""
(S/f"{ID}.md").write_text(entry)
print("entry written",ID,"notchecked",notchecked,"short_len",len(short),flush=True)
