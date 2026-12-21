---
id: roman-j173322-grism
name: "Roman J173322.183+730554.98"
short_description: "Spectroscopic follow-up of a disputed Roman gravitational lens candidate."
claim: "Roman grism data show emission near 1.60 µm toward the northern arc of this published lens candidate at two orientations. The identification as [O III] λ5008 at z ≈ 2.20 is tentative, and the southern feature failed a predefined position test."
claim_type: recovery
kind: strong-gravitational-lens-candidate
status: candidate
uat:
  - Strong gravitational lensing
  - Spectroscopy
hunt: strong-lenses-roman
moving: false
discoverer: "@whoynes"
discovered_date: "2026-12-20"
viewer: data-plot
coords:
  ra_deg: 263.342433
  dec_deg: 73.098607
identifiers:
  - "J173322.183+730554.98"
  - "J173322+730554"
  - "Cao et al. 1084 grading row v0139"
images:
  cutout: findings/assets/roman-j173322-grism/roman.webp
  cutout_label: "Roman WFI 1084 · F184 / F158 / F106 · north up, east left"
  crosshair: false
  fov_arcsec: 6.4
  scale_label: "6.4″ across"
  cutouts:
    - src: findings/assets/roman-j173322-grism/roman.webp
      label: "Roman F184 / F158 / F106 in red / green / blue. Look for the long green arc just above the central galaxy."
    - src: findings/assets/roman-j173322-grism/residual.webp
      label: "F158 minus a 180° rotation. White marks excess light. Dark mirror features are created by subtraction."
summary_rows:
  - label: "Previous classification"
    value: "Probable in Lines (2026) · N in the Cao search"
    dim: "Same target within 0.017″. This analysis adds spectroscopy."
  - label: "Northern emission"
    value: "Near 1.60 µm at two angles"
    dim: "First extraction S/N 39.8 and 9.1 at the same bin. Repeat S/N 26.0 and 9.8 at its own peaks."
  - label: "Interpretation"
    value: "Tentative z ≈ 2.20 if [O III] λ5008"
    dim: "Only one line passed. The wavelength scales differ by about 105 Å."
  - label: "What remains open"
    value: "Are these two images of a single source?"
    dim: "The southern signal misses the chosen position by 0.17″ (2.9σ). Central galaxy redshift unverified."
viewer_data:
  export_pill: "Roman J173322 · northern emission · lens candidate"
  plot:
    mode: spectrum
    x_label: "Wavelength (µm) · first extraction, northern aperture"
    y_label: "Signal-to-noise ratio"
    highlight_x: 1.603
    series:
      - label: "176° · program 1088"
        color: "#16779a"
        points: [[1.55,-1.6130974292755127],[1.551,-0.7842767238616943],[1.552,0.3976682126522064],[1.553,1.9647207260131836],[1.554,3.7726593017578125],[1.555,5.412613391876221],[1.556,6.2738518714904785],[1.557,5.990612030029297],[1.558,4.754579067230225],[1.559,3.127244710922241],[1.56,1.6050560474395752],[1.561,0.41133108735084534],[1.562,-0.3957905173301697],[1.563,-0.8867572546005249],[1.564,-0.09687157720327377],[1.565,0.24625031650066376],[1.566,0.38812750577926636],[1.567,-0.0913299098610878],[1.568,-0.7028283476829529],[1.569,-0.9523356556892395],[1.57,-1.2881863117218018],[1.571,-1.6936697959899902],[1.572,-2.318767547607422],[1.573,-3.23748779296875],[1.574,-4.199310302734375],[1.575,-4.924720764160156],[1.576,-5.798726558685303],[1.577,-6.054309368133545],[1.578,-6.10680627822876],[1.579,-5.467045307159424],[1.58,-4.9428277015686035],[1.581,-4.312244415283203],[1.582,-3.609184741973877],[1.583,-2.6867218017578125],[1.584,-1.2675753831863403],[1.585,0.7662855386734009],[1.586,3.1796131134033203],[1.587,5.335503101348877],[1.588,6.519960880279541],[1.589,6.319004058837891],[1.59,4.81705379486084],[1.591,2.6848175525665283],[1.592,0.5836871862411499],[1.593,-1.0472320318222046],[1.594,-2.036867380142212],[1.595,-2.8367276191711426],[1.596,-1.7491627931594849],[1.597,0.13442392647266388],[1.598,3.452141761779785],[1.599,8.28442668914795],[1.6,17.355257034301758],[1.601,27.327125549316406],[1.602,36.31974792480469],[1.603,39.79470443725586],[1.604,37.897464752197266],[1.605,28.64431381225586],[1.606,17.883371353149414],[1.607,9.064520835876465],[1.608,4.77537727355957],[1.609,1.1023309230804443],[1.61,-0.3680974841117859],[1.611,-0.44242894649505615],[1.612,0.467514306306839],[1.613,2.30352783203125],[1.614,5.0129265785217285],[1.615,8.141311645507812],[1.616,10.624772071838379],[1.617,11.403144836425781],[1.618,10.058106422424316],[1.619,7.003955364227295],[1.62,3.3994300365448],[1.621,0.23331692814826965],[1.622,-2.028965950012207],[1.623,-3.4279208183288574],[1.624,-4.2928242683410645],[1.625,-4.851788520812988],[1.626,-5.332952976226807],[1.627,-5.776231288909912],[1.628,-6.04221773147583],[1.629,-6.127376079559326],[1.63,-5.919895648956299],[1.631,-5.343888282775879],[1.632,-4.337116718292236],[1.633,-3.182502269744873],[1.634,-2.3050010204315186],[1.635,-1.9579788446426392],[1.636,-2.0613796710968018],[1.637,-2.2131364345550537],[1.638,-1.6595699787139893],[1.639,-1.8650325536727905],[1.64,-1.4586739540100098]]
      - label: "150° · program 1033"
        color: "#cc5435"
        points: [[1.55,1.7168810367584229],[1.551,1.5858694314956665],[1.552,1.3365931510925293],[1.553,1.0367684364318848],[1.554,0.7631112933158875],[1.555,0.6412585973739624],[1.556,0.7644415497779846],[1.557,1.101876139640808],[1.558,1.4483659267425537],[1.559,1.580230474472046],[1.56,1.3203483819961548],[1.561,0.704663097858429],[1.562,-0.04964647814631462],[1.563,-0.7367895245552063],[1.564,-1.3034772872924805],[1.565,-1.6692405939102173],[1.566,-1.7658182382583618],[1.567,-1.711230993270874],[1.568,-1.6739797592163086],[1.569,-1.6263034343719482],[1.57,-1.5140093564987183],[1.571,-1.2574777603149414],[1.572,-0.840720534324646],[1.573,-0.39343568682670593],[1.574,-0.18068429827690125],[1.575,-0.4364066421985626],[1.576,-1.1624083518981934],[1.577,-2.0757036209106445],[1.578,-2.824383020401001],[1.579,-3.1520447731018066],[1.58,-3.0062050819396973],[1.581,-2.667945146560669],[1.582,-2.4362523555755615],[1.583,-2.3591039180755615],[1.584,-2.2124035358428955],[1.585,-1.8400065898895264],[1.586,-1.2600260972976685],[1.587,-0.6146546006202698],[1.588,0.07282881438732147],[1.589,0.8318876028060913],[1.59,1.5452251434326172],[1.591,2.016523838043213],[1.592,2.2679808139801025],[1.593,2.383897542953491],[1.594,2.407285213470459],[1.595,2.4506735801696777],[1.596,2.666574001312256],[1.597,3.1891393661499023],[1.598,4.084860801696777],[1.599,5.4050469398498535],[1.6,7.06495475769043],[1.601,6.9594197273254395],[1.602,8.103792190551758],[1.603,9.066340446472168],[1.604,10.951338768005371],[1.605,10.083390235900879],[1.606,8.46263599395752],[1.607,6.283071517944336],[1.608,3.9788403511047363],[1.609,2.0038468837738037],[1.61,0.5879637598991394],[1.611,-0.18289628624916077],[1.612,-0.357196182012558],[1.613,-0.09025311470031738],[1.614,0.37276870012283325],[1.615,0.6951598525047302],[1.616,0.6613567471504211],[1.617,0.27734893560409546],[1.618,-0.28903713822364807],[1.619,-0.8830904364585876],[1.62,-1.3837337493896484],[1.621,-1.733610987663269],[1.622,-1.940811276435852],[1.623,-2.0244812965393066],[1.624,-2.000959634780884],[1.625,-1.9014363288879395],[1.626,-1.6755708456039429],[1.627,-1.3038358688354492],[1.628,-0.9390499591827393],[1.629,-0.7481876015663147],[1.63,-0.6478344798088074],[1.631,-0.5613228678703308],[1.632,-0.574129581451416],[1.633,-0.7163652181625366],[1.634,-0.8448799252510071],[1.635,-0.8673309087753296],[1.636,-0.856264054775238],[1.637,-0.8890812397003174],[1.638,-0.9781007766723633],[1.639,-1.1125948429107666],[1.64,-1.3004597425460815]]
reproduce:
  command: python3 findings/code/roman-j173322-grism/check.py
  files:
    - path: findings/code/roman-j173322-grism/check.py
      label: "Recompute repeat peak strengths and check the derived tables offline"
    - path: findings/code/roman-j173322-grism/methods.txt
      label: "Products, extraction, controls, amendments and limits"
    - path: findings/code/roman-j173322-grism/exposures.csv
      label: "52 Roman exposure IDs with retained grism frames"
    - path: findings/code/roman-j173322-grism/rolls.csv
      label: "First extraction spectrum by orientation"
    - path: findings/code/roman-j173322-grism/lines.csv
      label: "Four proposed lines and the first extraction's quality flags"
    - path: findings/code/roman-j173322-grism/repeat1.csv
      label: "Repeat 176° spectrum before wavelength filtering and matched noise"
    - path: findings/code/roman-j173322-grism/repeat2.csv
      label: "Repeat 150° spectrum before wavelength filtering and matched noise"
    - path: findings/code/roman-j173322-grism/pixel-check.csv
      label: "Detector coordinates of the repeat bins for inspection in each frame"
    - path: findings/code/roman-j173322-grism/tests.json
      label: "Control statistics and position checks"
    - path: findings/code/roman-j173322-grism/pairs.csv
      label: "Six positional matches between the public tables"
  data_inputs: "Public STScI/MAST Roman WFI level 2 files by fileSetName in exposures.csv, level 3 coadd IDs in methods.txt. The script starts from derived spectra. It does not rerun registration or extract raw pixels."
credit:
  observed_by: "NASA Nancy Grace Roman Space Telescope, Wide Field Instrument. Public STScI/MAST commissioning observations."
  found_by: "Natalie E. P. Lines catalogued the candidate. The Cao team also graded its position in their public 1084 search."
  measured_by: "@whoynes directed the follow-up. Claude agents used Skylog and Python for analysis. Codex agents checked the measurements and helped write this report."
data:
  survey: "NASA Roman WFI · imaging 1084, grism 1088 and 1033, prism 1028, 1033, 1084 and 1088"
  release: "Public commissioning products accessed December 2026"
  usage_rules: "Public archival products via STScI/MAST. Mission and program attribution above."
known_check:
  date: "2026-12-20"
  sources:
    - "N. E. P. Lines, arXiv:2612.29317, Fig. 1 and Zenodo 25235257"
    - "Skydex catalogue and follow-ups, Cao et al. graded_1084.csv v0139, PFAC joint grism and prism synthesis"
    - "NED search on December 20. Nearby WISEA J173322.23+730555.0 has no listed redshift in the returned record."
    - "arXiv, OpenAlex and Zenodo name searches. Direct SIMBAD, VizieR and ExoFOP checks incomplete."
  result: "Previously catalogued candidate. No earlier source-redshift measurement identified in the resources checked. No priority claim."
reported_to: "not yet"
---

## Plain-language summary

Is Roman seeing the same galaxy twice? A bright stripe of light above the central galaxy shows a strong emission line at two telescope angles, but a fainter signal below it missed the spot where we expected a second image.

## Introduction

[Lines (2026)](https://arxiv.org/pdf/2612.29317#page=2) classified this object as a probable gravitational lens, while the [Cao team's grading table](https://github.com/macrogrants/skydex/blob/5d7b5ff775e06f8affb3c9dcd122a5cc1acda391/findings/code/roman-j173416p731800-lens-candidate/graded_1084.csv#L140) favoured a group containing a disc galaxy. Matching 300 real targets from that search against [579 Roman candidates](https://doi.org/10.5281/zenodo.25235257) within 1″ yielded six matches, including this one, so we asked whether the two arcs share a spectrum.

## Methods

We examined 34 public Roman grism exposures at 176° and 150° because rotating the telescope changes which neighbouring spectra overlap. A second AI agent used separate code on the same observations, dropping ten poorly aligned exposures and recording its result before comparing the two reductions. None of 200 off-target positions passed the repeat's two-angle test, though those positions also set its threshold, and a known-redshift comparison galaxy failed the first reduction's two-angle rule.

## Results

One line near 1.60 µm passed the detection and spatial checks toward the northern arc. At 150° the signal lies 4.95 ± 0.36 detector pixels across the spectrum from the central galaxy's trace, close to the 4.41 predicted for the arc.

| Extraction | Signal-to-noise at 176° | At 150° |
| --- | ---: | ---: |
| Original, same 1.603 µm bin | 39.8 | 9.1 |
| Repeat, own peak in each orientation | 26.0 | 9.8 |

If the line is [O III] λ5008, the northern emitter has **tentative z ≈ 2.20**. Hα would give z ≈ 1.44 on the original scale.

## Discussion

**What could be wrong?** Three weaker features favour oxygen but failed the original spatial checks, the wavelength scales differ by about 105 Å, and even matching emission could come from two star-forming regions in one galaxy.

After we changed the search window, a signal 1.36 ± 0.09″ south missed the preselected point by 0.17″ (2.9σ). The 18 prism exposures also failed the fixed-position test in the south, and the central galaxy lacks a reliable spectroscopic redshift.

**Can an independent spatially resolved spectrum identify a second line in both arcs and separate them from the central galaxy?** Different line patterns would challenge the shared-source interpretation. Matching patterns would still need a lens model that reproduces both arcs.

## Corrections

2026-12-21 UTC — Revised the headline to clarify that this is a spectroscopic follow-up of a previously reported candidate. The measurements and conclusions are unchanged.
