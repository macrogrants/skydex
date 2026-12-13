"""Build classifications.csv from the blind visual classifications recorded here
(sheets viewed 2026-12-13; zooms for SG-1049-05/09/10). Classes per frozen RULES.
failed renders (no stamp after A1/A2 retries + replacements) recorded as render_fail
with the replacement code noted in comment where applicable."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd

C = {
 # 1049
 "SG-1049-01": ("smooth_no_shell", "inclined disk/elliptical, smooth, no arcs"),
 "SG-1049-02": ("smooth_no_shell", "inclined elongated body; small knot at SE tip disconnected"),
 "SG-1049-03": ("smooth_no_shell", "chain of 3 aligned galaxies, target middle body, clear gaps, no arcs"),
 "SG-1049-04": ("smooth_no_shell", "faint edge-on disk, no arcs"),
 "SG-1049-05": ("tidal", "ZOOM: disk-axis extension NE and SW companion knot at ~3.5 arcsec with faint bridge along disk axis; radial bump from disk ends, not concentric arcs"),
 "SG-1049-06": ("smooth_no_shell", "inclined disk; N coverage-edge band in stamp (partial)"),
 "SG-1049-07": ("smooth_no_shell", "inclined smooth body, no arcs"),
 "SG-1049-08": ("smooth_no_shell", "small faint inclined centre, no arcs"),
 "SG-1049-09": ("merger", "ZOOM: faint centre surrounded by discrete companion knots/bodies at 2-5 arcsec (N/W/S), bumps are companion annulus crossings; no continuous sharp arcs; centre weak in F062"),
 "SG-1049-10": ("tidal", "ZOOM: inclined disk with thin one-sided SE streak (and NE companion); bumps from streak/companion, not shell"),
 "SG-1049-11": ("smooth_no_shell", "large inclined smooth body, no arcs"),
 "SG-1049-12": ("smooth_no_shell", "tiny faint clumpy centre, no arcs"),
 "SG-1049-13": ("artefact", "coverage edge: N half of stamp NaN, galaxy cut at edge (partial coverage)"),
 "SG-1049-15": ("smooth_no_shell", "inclined smooth body, no arcs"),
 "SG-1049-16": ("smooth_no_shell", "inclined body with detached field knots, no arcs"),
 "SG-1049-17": ("artefact", "straight bright diagonal streak across stamp in both filters; small galaxy west of streak"),
 "SG-1049-18": ("smooth_no_shell", "faint small elongated centre, no arcs"),
 "SG-1049-19": ("smooth_no_shell", "inclined body with separated companions, no arcs"),
 "SG-1049-20": ("artefact", "coverage diagonal edge NE (white) plus repeated ring artefacts NE; centre galaxy small, no shell"),
 "SG-1049-21": ("smooth_no_shell", "small faint elongated centre among field galaxies, no arcs"),
 "SG-1049-22": ("smooth_no_shell", "inclined body + NE companion with clear gap, no arcs"),
 "SG-1049-23": ("smooth_no_shell", "large inclined/elliptical smooth body, no arcs"),
 "SG-1049-24": ("smooth_no_shell", "inclined smooth body, no arcs"),
 "SG-1049-26": ("artefact", "coverage edge: W half NaN, galaxy cut at boundary (partial)"),
 "SG-1049-27": ("smooth_no_shell", "inclined smooth body, no arcs"),
 "SG-1049-28": ("artefact", "bright spiky saturated star NW; E coverage edge truncates target galaxy"),
 "SG-1049-29": ("smooth_no_shell", "inclined smooth body, no arcs"),
 "SG-1049-30": ("smooth_no_shell", "inclined smooth body fully in frame; E edge white beyond galaxy (partial stamp)"),
 "SG-1049-14": ("smooth_no_shell", "REPLACEMENT for render-failed rank-8 target (replacements.csv, replacement parent rank 21): inclined smooth body, faint SW extension along axis, no arcs"),
 "SG-1049-25": ("artefact", "REPLACEMENT for render-failed rank-20 target (replacement parent rank 22): coverage edge E half white, galaxy cut at boundary (partial coverage)"),
 # 1062
 "SG-1062-01": ("artefact", "coverage edge: S half white/NaN, galaxy cut at boundary (partial coverage)"),
 "SG-1062-02": ("merger", "double-lobed vertical system with common envelope; NE curved segment attached to system, not detached concentric shell arcs"),
 "SG-1062-03": ("merger", "close pair centre (round + elongated NE) with faint common light; no detached arcs"),
 "SG-1062-04": ("smooth_no_shell", "large inclined disk; faint diagonal lines SE are artefacts, not target shell"),
 "SG-1062-06": ("merger", "two touching comparable round bodies W-E, common envelope"),
 "SG-1062-07": ("tidal", "horizontal body with attached elongated extension to E"),
 "SG-1062-08": ("artefact", "saturated spiky star at stamp centre"),
 "SG-1062-09": ("smooth_no_shell", "small faint inclined centre, no arcs"),
 "SG-1062-10": ("tidal", "centre body with hooked tail extending E"),
 "SG-1062-11": ("merger", "double-nucleus clump centre"),
 "SG-1062-12": ("smooth_no_shell", "ZOOM CHECK: round saturated-looking core, steep smooth profile, no arcs or shoulders at any radius; bumps beyond 3.8 arcsec are tiny field sources (control)"),
 "SG-1062-13": ("merger", "clump of three bodies centre"),
 "SG-1062-14": ("smooth_no_shell", "ZOOM CHECK: round body offset E of centre with diffuse asymmetric halo extending W (no sharp edge, no concentric arc); bump at 3.7 arcsec is SW neighbour; NOTE F158 single visit (n=1)"),
 "SG-1062-15": ("smooth_no_shell", "vertical chain of 3 round bodies with gaps, no arcs"),
 "SG-1062-16": ("merger", "double nucleus touching horizontally"),
 "SG-1062-17": ("smooth_no_shell", "small faint elongated centre, no arcs"),
 "SG-1062-18": ("smooth_no_shell", "small vertical centre + knot N (close pair), no arcs"),
 "SG-1062-20": ("artefact", "saturated star SE with spikes crossing most of stamp"),
 "SG-1062-21": ("smooth_no_shell", "small faint clumpy centre; faint diagonal artefact line"),
 "SG-1062-24": ("tidal", "comma/hooked body centre with SW tail extension; N body separate"),
 "SG-1062-25": ("merger", "peanut double body with W hook, common envelope"),
 "SG-1062-27": ("merger", "two round bodies diagonal with faint bridge"),
 "SG-1062-28": ("smooth_no_shell", "small faint inclined centre, no arcs"),
 "SG-1062-29": ("merger", "double round bodies with faint bridge"),
 "SG-1062-05": ("tidal", "REPLACEMENT (parent rank 21): hooked/comma distorted body centre curling S, two-lobe in F106; radius winds, not concentric shell arcs"),
 "SG-1062-19": ("tidal", "REPLACEMENT (parent rank 22): S-shaped winding filamentary body centre; spiky star NE corner is field; no constant-radius arcs"),
 "SG-1062-22": ("smooth_no_shell", "REPLACEMENT (parent rank 23): ZOOM CHECK: vertical oval smooth body, SE knot at ~2.5 arcsec causes bump; no arcs"),
 "SG-1062-23": ("smooth_no_shell", "REPLACEMENT (parent rank 24): pair of bodies (horizontal oval below centre + diffuse round above) with clear gap, no bridge, no arcs"),
 "SG-1062-26": ("tidal", "REPLACEMENT (parent rank 25): distorted S-body centre with curved arms curling N and S (radius winds), not concentric shell arcs"),
 "SG-1062-30": ("merger", "REPLACEMENT (parent rank 26): double round bodies touching vertically centre, common envelope"),
 # 1084
 "SG-1084-02": ("artefact", "saturated star NW corner, spikes cross whole stamp; centre empty of target"),
 "SG-1084-03": ("smooth_no_shell", "inclined halo galaxy; small segment N is a knot/companion, spiky star NE is field"),
 "SG-1084-04": ("smooth_no_shell", "ZOOM CHECK: small centre body among large NW/SE elongated neighbours; bumps at 1.9/2.9 arcsec are neighbour bodies, no arcs"),
 "SG-1084-05": ("merger", "two comparable round bodies touching vertically, common envelope"),
 "SG-1084-06": ("tidal", "centre round body with hooked SW tail curl; spiky star NE is field"),
 "SG-1084-07": ("artefact", "ZOOM CHECK: stamp centre empty (catalogue source absent in chosen visits); bumps at 2.3-4.9 arcsec are NW/SE neighbour bodies; NOTE F158 single visit (n=1)"),
 "SG-1084-08": ("artefact", "saturated star SW corner spikes dominate; NE coverage white corner"),
 "SG-1084-09": ("artefact", "saturated spiky star at stamp centre"),
 "SG-1084-10": ("smooth_no_shell", "big round centre, smooth halo, no arcs; NOTE n158=1 and n106=1 (single visit)"),
 "SG-1084-11": ("artefact", "giant bright elongated object/trail across top dominates stamp; centre pale, target not assessable"),
 "SG-1084-12": ("artefact", "saturated spiky star centre"),
 "SG-1084-13": ("merger", "triple clump diagonal centre, common faint envelope"),
 "SG-1084-14": ("smooth_no_shell", "ZOOM CHECK: centre body offset W of stamp centre, N and SE neighbours at 4-6 arcsec cause bumps; no arcs; spiky stars NE corner are field"),
 "SG-1084-15": ("merger", "compact clump of 4 bodies centre with faint connecting light"),
 "SG-1084-16": ("smooth_no_shell", "big round centre with smooth halo, no arcs"),
 "SG-1084-17": ("smooth_no_shell", "centre elongated body; SW pair knots separated by gap"),
 "SG-1084-18": ("smooth_no_shell", "centre small elongated body; spiky stars at corners are field"),
 "SG-1084-19": ("artefact", "bright diagonal streak crosses target centre"),
 "SG-1084-20": ("artefact", "saturated spiky star at centre-NW, spikes cross stamp; elongated galaxy S lies on a spike"),
 "SG-1084-21": ("smooth_no_shell", "oval smooth centre, no arcs"),
 "SG-1084-22": ("artefact", "coverage N white band + bright spiky object SE with spikes crossing stamp; centre empty"),
 "SG-1084-23": ("smooth_no_shell", "ZOOM CHECK: round body offset NW of stamp centre, small spiky star SE at ~2.5 arcsec causes bump; diagonal streak SE does not cross body; no arcs"),
 "SG-1084-24": ("artefact", "small round centre on bright diagonal streak"),
 "SG-1084-25": ("merger", "double-lobed horizontal pair touching, common envelope"),
 "SG-1084-26": ("smooth_no_shell", "ZOOM CHECK: round body offset W of stamp centre + NE companion at ~4 arcsec causes bump; profile otherwise smooth; no arcs"),
 "SG-1084-28": ("smooth_no_shell", "large oval smooth centre, no arcs; SW edge knot minor"),
 "SG-1084-30": ("merger", "double-lobed pair touching centre; faint spike lines from out-of-frame bright objects do not cross bodies"),
 "SG-1084-01": ("artefact", "REPLACEMENT (parent rank 22): small clump centre crossed by bright horizontal spike/trail through centre, diagonal streaks also present"),
 "SG-1084-27": ("merger", "REPLACEMENT (parent rank 23): double-lobed body centre touching vertically; small spiky star touches E edge but body clear"),
 "SG-1084-29": ("merger", "REPLACEMENT (parent rank 24): elongated diagonal double-lobed body centre with faint NW extension, common envelope"),
}

T = pd.read_csv("work/muse_shellgal/targets.csv")
status = {}
for f in ["work/muse_shellgal/stamp_status_1049.csv", "work/muse_shellgal/stamp_status_1062.csv", "work/muse_shellgal/stamp_status_1084.csv",
          "work/muse_shellgal/stamp_status_1049c.csv", "work/muse_shellgal/stamp_status_1062c.csv", "work/muse_shellgal/stamp_status_1084c.csv"]:
    if os.path.exists(f):
        d = pd.read_csv(f, dtype={"prog": str})
        for r in d.itertuples():
            status[r.code] = r.status

rows = []
for t in T.itertuples():
    code = t.code
    has_stamp = os.path.exists("work/muse_shellgal/stamps/%s.npz" % code)
    if code in C:
        cls, com = C[code]
        assert has_stamp, code
    elif not has_stamp:
        cls, com = "render_fail", "no stamp rendered (see stamp_status logs / replacements)"
    else:
        raise SystemExit("UNCLASSIFIED stamped code: %s" % code)
    rows.append(dict(code=code, prog=str(t.prog), kind=t.kind, rank=int(t.rank),
                     ra=float(t.ra), dec=float(t.dec), m158=float(t.m158), ellipticity=float(t.ellipticity),
                     semimajor=float(t.semimajor), r50=float(t.r50), segment_area=float(t.segment_area),
                     growth=float(t.growth), score=float(t.score), has_stamp=has_stamp,
                     stamp_status=status.get(code, ""), **{"class": cls, "comment": com}))
R = pd.DataFrame(rows)
R.to_csv("work/muse_shellgal/classifications.csv", index=False)
print(R.groupby(["prog", "kind", "class"]).size().to_string())
print("total", len(R), "stamped+classified", int(R.has_stamp.sum()))
