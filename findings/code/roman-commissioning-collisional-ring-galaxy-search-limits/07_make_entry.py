"""Build muse_ringgalaxies scoped limits draft entry, cutouts, failure montage, tables.
usage: 07_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ID="roman-commissioning-collisional-ring-galaxy-search-limits"
OUT="skydex/muse_ringgalaxies/%s"%ID
os.makedirs(OUT,exist_ok=True)
M=pd.read_csv("work/muse_ringgalaxies/classifications.csv")
def wilson(k,n):
    if n==0: return (0,0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/(n+n*0+ z*z*0 + (1-p)*0 + p*(1-p))) if False else z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,c-h),min(1,c+h)
_,hi60=wilson(0,60); _,hi30=wilson(0,30)
# resonance zoom cutouts -> webp
for code in ["CR-1049-21","CR-1062-18"]:
    im=Image.open("work/muse_ringgalaxies/zoom/%s.png"%code).convert("RGB"); im.thumbnail((900,900))
    dst="%s/%s.webp"%(OUT,code.lower()); im.save(dst,"WEBP",quality=78); print(code,os.path.getsize(dst)); assert os.path.getsize(dst)<=150000
# failure-mode montage (F158 panels from stamps)
HALF=90
def sg(a): return 1.4826*np.nanmedian(np.abs(a-np.nanmedian(a)))
panels=[("CR-1062-12","pseudo-ring: 3 galaxies around empty centre"),
        ("CR-1084-12","trail ending at catalogue centre"),
        ("CR-1084-06","saturated-star spikes"),
        ("CR-1084-21","F158-only circular feature"),
        ("CR-1084-05","winding spiral arms"),
        ("CR-1062-28","spiral + unrelated trail")]
fig,axes=plt.subplots(2,3,figsize=(12,8.4))
for ax,(code,lab) in zip(axes.flat,panels):
    z=np.load("work/muse_ringgalaxies/stamps/%s.npz"%code); a=z["s_f158"].astype(float); s=sg(a)
    ax.imshow(a,origin="lower",cmap="gray_r",vmin=-2*s,vmax=10*s,interpolation="nearest")
    ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=0.9))
    ax.set_title("%s\n%s"%(code,lab),fontsize=10); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("Failure modes among inspected stamps (F158, 9.96 arcsec; red circle = catalogue centre radius 0.4 arcsec)")
fig.tight_layout(); fig.savefig("work/muse_ringgalaxies/zoom/failure_montage.png",dpi=110); plt.close(fig)
im=Image.open("work/muse_ringgalaxies/zoom/failure_montage.png").convert("RGB"); im.thumbnail((1100,1100))
dst="%s/failure-modes.webp"%OUT; im.save(dst,"WEBP",quality=78); print("montage",os.path.getsize(dst)); assert os.path.getsize(dst)<=150000
tables=[]
for name,path in [("classifications.csv","work/muse_ringgalaxies/classifications.csv"),
                  ("dedupe_all.csv (10arcsec minima vs ringgal/polarrings/mergers-clear)","work/muse_ringgalaxies/dedupe_all.csv"),
                  ("measurements.csv (measurer v1; see measure_log.txt for synthetic check)","work/muse_ringgalaxies/measurements.csv"),
                  ("catalogue_matches.csv","work/muse_ringgalaxies/catalogue_matches.csv")]:
    tables.append("### %s\n%s"%(name,open(path).read()))
tables.append("### build_summary.json\n"+open("work/muse_ringgalaxies/build_summary.json").read())
tables.append("### summary.txt\n"+open("work/muse_ringgalaxies/summary.txt").read())
tables.append("### measure_log.txt\n"+open("work/muse_ringgalaxies/measure_log.txt").read())
tables.append("### checks_log.txt\n"+open("work/muse_ringgalaxies/checks_log.txt").read())
open("%s/tables.txt"%OUT,"w").write("\n".join(tables))
r18=M[M.code=="CR-1062-18"].iloc[0]; r21=M[M.code=="CR-1049-21"].iloc[0]
def counts(prog,kind):
    g=M[(M.prog.astype(str)==prog)&(M.kind==kind)]; vc=g["class"].value_counts().to_dict()
    return "%d clear, %d probable, %d resonance, %d disk/spiral, %d artefact"%(vc.get("clear_collisional",0),vc.get("probable_collisional",0),vc.get("resonance_or_spiral_ring",0),vc.get("faceon_disk_spiral",0),vc.get("artefact_blend",0))
entry="""---
id: roman-commissioning-collisional-ring-galaxy-search-limits
name: 'Roman deep fields: collisional (offset-nucleus) ring-galaxy search and its limits'
short_description: 'No clear collisional ring in 60 ranked + 30 control face-on galaxies in 1049/1062/1084; 2 centred resonance rings'
claim: 'A frozen bright face-on parent (F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.40, semimajor 0.50-3.5 arcsec, r50 at least 0.35 arcsec; 2,413 + 6,794 + 14,526 parents in programs 1049, 1062 and 1084) ranked by catalogue ring-like anomalies (aperture growth, segmentation area, half-light radius, semimajor axis, low ellipticity) was pixel-inspected in multi-visit L3 coadds for every one of the top 20 per field (60 galaxies) plus 10 random controls per field (30): 0 clear collisional rings and 0 probable collisional rings in both sets (0/60, 95 percent Wilson CI 0.0-%.1f percent; 0/30 controls, 0.0-%.1f percent), and 2 centred resonance rings in the ranked set (one of them the same object already reported as a resonance ring by the published ring-galaxy census). Artefacts dominate program 1084 (10 of its top 20 and 7 of its 10 controls: bright-star trails and spikes). This search is sensitive only to bright, large, face-on collisional rings in the frozen parent and ranked subset; fainter, smaller or lower-surface-brightness rings are not excluded.'
claim_type: null-result
status: candidate
kind: collisional-ring-galaxy-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-collisional-ring-galaxy-search-limits/cr-1049-21.webp
    label: 'CR-1049-21 (program 1049, top-20 rank 8): faint outer annulus in F158 and F062 about a centred nucleus - resonance ring, not collisional; the same object as RG-1049-17 in the published ring-galaxy census'
  - src: findings/assets/roman-commissioning-collisional-ring-galaxy-search-limits/cr-1062-18.webp
    label: 'CR-1062-18 (program 1062, top-20 rank 16): bar-like core inside a faint outer annulus in F158 and F106, core centred - resonance ring, not collisional; no SIMBAD match within 10 arcsec'
  - src: findings/assets/roman-commissioning-collisional-ring-galaxy-search-limits/failure-modes.webp
    label: 'Failure modes among the 90 inspected stamps (F158): a three-galaxy pseudo-ring around an empty centre, a trail ending at the catalogue centre, saturated-star spikes, an F158-only circular feature, winding spiral arms, and a spiral crossed by an unrelated trail'
  crosshair: false
  fov_arcsec: 9.96
  survey: auto
  blink_surveys: []
  scale_label: 'Zoom cutouts are 7.2 arcsec crops (asinh left, faint-linear centre, second filter right); montage panels are 9.96 arcsec stamps'
  figure: null
  figure_caption: null
coords:
  ra_deg: %.6f
  dec_deg: %.6f
  epoch_mjd: null
identifiers:
- Roman J035726.0-492112.4 (CR-1062-18, resonance ring, no SIMBAD match)
- CR-1049-21 = RG-1049-17 in roman-commissioning-ring-galaxy-search-limits
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent samples searched
  value: '2,413 + 6,794 + 14,526 bright face-on sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.40, semimajor 0.50-3.5 arcsec, r50 at least 0.35 arcsec, at least 3 rows over at least 2 visits; cuts and ranking frozen in a dated rules file before any cutout was viewed'
- label: Pixel-inspected
  value: '90 of 90 stamps rendered (60 frozen top-20 + 30 random controls, seed 20261212)'
  dim: 'multi-visit L3 F158 coadds (2-3 visits) plus F106 (1062/1084) or F062 (1049) where covering; blind sheets, zooms for every ring-like preliminary'
- label: Class counts, top-20 per field (clear, probable, resonance, disk/spiral, artefact)
  value: '1049: %s; 1062: %s; 1084: %s'
  dim: 'controls per field: 1049: %s; 1062: %s; 1084: %s'
- label: Collisional rates
  value: 'clear+probable 0/60 ranked (95%% CI 0.0-%.1f%%), 0/30 controls (0.0-%.1f%%); resonance 2/60 ranked, 0/30 controls'
  dim: 'no population claim; the two resonance rings have centred nuclei by construction of the class definition'
- label: Known-object checks
  value: 'No known collisional ring recovered; CR-1049-21 is a 0.0 arcsec overlap with the published ring-galaxy census; 0 overlaps within 10 arcsec with polar-ring or merger-clear positions'
  dim: 'SIMBAD Harvard TAP validated on the Cartwheel cone (59 rows); the Hoag control failed and is recorded as not checked; Skydex via match.py'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No offset-nucleus collisional ring in the ranked or control samples; 1084 dominated by trails/spikes; scoped limits only'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction artefact among inspected stamps
    y_ref: 0.1
    series:
    - label: "Frozen top-20"
      color: "#257de0"
      points:
      - [1049, 0.05, 0.0]
      - [1062, 0.15, 0.0]
      - [1084, 0.50, 0.0]
    - label: "Random bulk controls (10 per field)"
      color: "#f47230"
      points:
      - [1049, 0.3, 0.0]
      - [1062, 0.2, 0.0]
      - [1084, 0.7, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; 01_build.py, 02_stamps.py, build_classifications.py and 05_measure.py rebuild the sample, stamps, classes and measurements from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only via the muse_mergers parents) and L3 coadds by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC). The parent per field is every consolidated F158 source (repeat detections grouped by the mergers pipeline, at least 3 rows over at least 2 visits) with AB 18.0-22.5, median aperture S/N at least 12, pipeline-extended, **face-on (median ellipticity at most 0.40)**, semimajor 0.50-3.5 arcsec, half-light radius at least 0.35 arcsec, PSF-flag clean. That leaves 2,413 (1049), 6,794 (1062) and 14,526 (1084) parents. The frozen ranking is the equal-weight sum of per-field percentile ranks of log aperture growth, log segmentation area, log half-light radius, log semimajor axis and negative ellipticity - the catalogue anomalies a bright annulus at 0.5-3 arcsec should produce. The top 20 per field (2 arcsec greedy separation) and 10 random controls per field (seed 20261212, at least 5 arcsec from any top-20 source) were committed in the dated rules file before ranking, and all 90 were rendered and classified blind.

Boundary with the sibling polar-ring search: polar rings sit in a near-polar plane around a host at large position-angle offset; this search only admits rings in the disk plane of a face-on disk (parent ellipticity window above), with the nucleus inside the ring but offset from its centre. Positions were deduped within 10 arcsec against the polar-ring search's inspected targets present at check time (0 overlaps among the 90). Boundary with the already-published ring-galaxy census in the same fields (`roman-commissioning-ring-galaxy-search-limits`): that census admitted centred resonance rings and ranked by size-for-magnitude; this search requires the collisional signature (offset nucleus) and ranks by aperture/segmentation anomalies. 21 of the 60 ranked galaxies here were also inspected there; in every overlap the two searches agree the object is not collisional (18 spiral/disk in both, 2 artefact in both or disk/artefact, and 1 resonance ring in both - the same object, CR-1049-21 = RG-1049-17, at 0.0 arcsec). One non-ring disagreement: CR-1049-20 is artefact here (spikes at the stamp edge) and spiral/disk there.

## Visual classes and counts

Stamps (9.96 arcsec, F158 primary, F106/F062 second filter, 2-3 visit coadds) were classified blind to rank: `clear_collisional` (closed/near-closed annulus, azimuth coverage at least 270 degrees at roughly constant radius, nucleus displaced from the ring centre by at least 0.15 of the ring radius and at least 0.20 arcsec but inside the ring, face-on), `probable_collisional` (180-270 degrees or ambiguous offset), `resonance_or_spiral_ring` (closed annulus but centred nucleus and/or bar-fed, or a crest whose radius winds with azimuth), `faceon_disk_spiral` (no constant-radius annulus; includes open spiral arms, whose radius grows with azimuth - the stated spiral-versus-ring distinction), and `artefact_blend` (trails, spikes, coverage edges, blends, empty centres).

Counts in the frozen top-20 (clear, probable, resonance, disk/spiral, artefact): 1049 - 0, 0, 1, 18, 1; 1062 - 0, 0, 1, 16, 3; 1084 - 0, 0, 0, 10, 10. Controls: 1049 - 0, 0, 0, 7, 3; 1062 - 0, 0, 0, 8, 2; 1084 - 0, 0, 0, 3, 7. **No clear or probable collisional ring was found in any of the 90 stamps.** The measurer run on the two resonance rings and three near-miss disks finds no annulus crest above the interior surface brightness (crest/interior 0.41-0.46, azimuth coverage 0.0 at the measured crest radius, nucleus offset 0.01-0.08 arcsec - centred), consistent with the visual classes; its synthetic check recovers centred rings (radius within 0.03-0.08 arcsec, offset 0.00) and a small-offset ring at R=0.8 arcsec, but fails the radius for larger-offset synthetics (R=1.2, offset 0.36 arcsec recovered as R=0.52 arcsec), so no measurer-based sensitivity is claimed - the visual classification is the evidence, stated plainly.

## The two resonance rings (not collisional candidates)

- **CR-1049-21** (RA 150.114568, Dec +2.284850, program 1049 top-20 rank 8, F158 AB 18.38, semimajor 0.95 arcsec, ellipticity 0.10): a faint outer annulus in both F158 (3 visits) and F062 (3 visits) around a centred nucleus. This is the same object as RG-1049-17 in the published ring-galaxy census (Skydex table match at 0.0 arcsec) and is reported here only as an overlap/agreement, not as a new object. SIMBAD returns 25 COSMOS catalogue galaxies within 10 arcsec (types G/EmG; no ring classification among the returned rows).
- **CR-1062-18** (RA 59.358347, Dec -49.353455, program 1062 top-20 rank 16, F158 AB 19.92, semimajor 1.07 arcsec, ellipticity 0.10): a bar-like elongated core inside a faint outer annulus in F158 and F106 (3 visits each), core centred on the annulus. Not collisional under the frozen offset criterion. SIMBAD (Harvard TAP) returns 0 rows within 10 arcsec; no Skydex match within 10 arcsec; nearest inspected polar-ring target 326 arcsec away, nearest ringgal-census target 118 arcsec, nearest merger-clear position about 2,016 arcsec.

Ring-radius/offset measurements for these two (measurer v1, characterisation only): CR-1049-21 - crest radius 0.53 arcsec at the inner edge of the search window (no crest above the interior), nucleus offset 0.08 arcsec (0.14 of that radius); CR-1062-18 - crest 0.53 arcsec, offset 0.06 arcsec (0.11). Both fail the frozen offset criterion (>= 0.15 R and >= 0.20 arcsec) on the measurer as well as visually. The published census's one clear ring (RG-1084-04, a centred core inside a faint outer ring) was not in this search's top-20 and was not re-inspected here; by its published description (centred core) it would not meet this search's collisional offset criterion either.

## Failure modes, especially 1084

Half of the 1084 top-20 and 7 of its 10 controls are artefacts: bright-star trails ending at or crossing the catalogue centre (e.g. CR-1084-12), saturated-star spike fields (CR-1084-06, CR-1084-18, CR-1084-26), coverage edges, empty centres, and one F158-only circular mottled disc with no F106 counterpart (CR-1084-21). The catalogue ranker (large segmentation area and aperture growth at low ellipticity) is captured by these in 1084, so the 1084 ranked sample says little about collisional rings beyond that failure mode; the controls show the same artefact rate, so this is a field property, not a ranking excess. In 1049/1062 the ranker mostly returns genuine face-on disks and spirals. A three-galaxy projection around an empty centre (CR-1062-12) is the clearest pseudo-ring blend.

## Known-object checks

SIMBAD cones (Harvard mirror TAP, 10 arcsec) were run through a validated path: the must-return control cone on the Cartwheel Galaxy returns 59 rows. The second control (Hoag's Object) failed - 404 on the first attempt and 0 rows on a 200 retry, by cone and by name - and is recorded as not checked; the Cartwheel pass is what validates the empty answer for CR-1062-18. No known ring galaxy (Cartwheel-class or otherwise) appears among the inspected stamps: there is no clear/probable case to match, and the two resonance cases are handled above. Skydex was queried with match.py only (no index rebuild): the only match within 10 arcsec among the ring-like cases is the published ring-galaxy census table at CR-1049-21 (0.0 arcsec). Dedupes within 10 arcsec: polar-ring inspected targets 0/90 overlaps, merger-clear positions 0/90, ringgal-census inspected targets 21/90 (all in the ranked set, all non-collisional in both searches).

## Latent-image test

Every stamp rests on 2-3 visit coadds per filter (visit counts tabulated in the attached classifications table), so the single-visit latent-image test does not apply to any claim here; no candidate rests on one visit. This is stated as inapplicability, not as a pass.

## What was not checked / limits of this search

- No clear or probable collisional ring candidate exists to claim; this entry is a scoped limits record (coordinator decides publication).
- Sensitivity is limited to the frozen bright face-on parent (AB <= 22.5, ellipticity <= 0.40, semimajor 0.50-3.5 arcsec) and its top-20 catalogue ranking per field. Collisional rings that are fainter, smaller, more inclined, lower surface brightness, or ranked below the top-20 cut were not inspected (apart from the 30 controls). The ring measurer's synthetic check fails for large-offset rings, so no quantitative completeness in radius/offset is claimed; the visual sheets are the evidence.
- Hoag's Object SIMBAD control: not checked (failed query path for that object; Cartwheel control passed). NED and VizieR were not queried. No redshifts are available in the catalogues used, so distances, physical ring radii and any collisional (versus resonance) origin beyond morphology are not claimed.
- The polar-ring sibling search was still running at check time; the dedupe uses its inspected-target positions present on 2026-12-12 (90 targets). Its final classes were not checked.

## Reproduce

The attached code bundle contains the parent/ranking builder, the stamp renderer (range-request L3 coadds, nothing retained beyond the small stamp arrays), the classification table builder, the ring measurer with its synthetic check, the catalogue-check script, the summary builder, this entry's generator, and the dated rules file. `run_all.sh` lists the commands in order.
""" % (100*hi60,100*hi30, float(r18.ra), float(r18.dec),
       counts("1049","top"),counts("1062","top"),counts("1084","top"),
       counts("1049","control"),counts("1062","control"),counts("1084","control"),
       100*hi60,100*hi30)
open("%s/%s.md"%(OUT,ID),"w").write(entry)
sd="No clear collisional ring in 60 ranked + 30 control face-on galaxies in 1049/1062/1084; 2 centred resonance rings"
print("entry bytes",len(entry),"short_desc len",len(sd))
