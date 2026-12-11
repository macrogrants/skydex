---
id: gaia-dr4-blended-2plus2-check
name: "Gaia DR4 check of 74 blended doubly eclipsing candidates"
batch_count: 74
short_description: "Gaia DR4 puts each blend's second eclipse period on the neighbour star"
claim: "For the 74 confirmed blends among Rowan et al. (2023) doubly eclipsing candidates (Zasche 2026), Gaia DR4 gives 117 of 148 stars their own eclipsing period and none their partner's, placing the second period on the neighbour in 60 pairs; DR4 epoch photometry alone cannot confirm a second period on one source."
claim_type: confirmation
kind: "eclipsing binaries (blend test of 2+2 candidates)"
moving: false
discoverer: "Jack Wallner (@4Jackle4), with Claude (Anthropic)"
discovered_date: "2026-12-08"
viewer: data-plot
viewer_data:
  plot:
    mode: scatter
    x_label: "Star's own eclipsing period (d)"
    y_label: "Gaia DR4 eclipsing-binary period (d)"
    x_log: true
    series:
      - label: "DR4 period at own period or simple multiple (117)"
        points: [[5.4477, 2.72401], [2.65416, 2.65424], [1.11032, 1.11029], [1.72199, 1.72211], [7.28532, 3.64306], [5.74313, 5.74183], [1.65236, 1.65237], [5.48488, 5.48524], [2.92794, 2.92793], [2.82074, 2.82051], [1.50213, 1.50214], [2.05251, 4.10502], [0.95706, 0.957062], [1.31021, 2.62041], [0.701689, 0.701658], [3.57675, 3.57675], [1.32546, 1.32549], [3.84388, 3.84401], [15.1115, 44.9252], [0.681354, 0.681331], [1.08448, 1.08446], [0.697395, 0.697385], [0.852635, 0.852648], [5.81137, 5.81124], [1.67197, 1.67197], [6.30392, 6.30304], [0.834206, 0.834203], [4.71174, 2.35571], [0.470837, 0.470836], [1.58269, 1.5827], [3.57276, 3.57268], [5.52876, 5.52922], [8.30195, 8.30019], [2.90641, 1.45309], [0.322355, 0.322357], [4.60135, 4.60118], [0.706788, 0.706789], [4.60726, 4.60728], [9.12209, 9.12366], [1.53135, 1.53134], [3.0203, 3.02013], [0.396292, 0.396294], [7.88715, 5.91543], [1.88152, 1.88152], [1.17097, 1.17097], [1.59086, 1.59091], [6.88071, 3.44024], [0.399559, 0.399564], [9.21388, 9.21452], [3.39824, 3.39828], [1.6363, 1.63626], [2.2928, 2.29278], [1.27809, 1.27808], [4.84113, 7.26182], [0.422195, 0.422193], [3.57245, 3.5725], [2.49118, 4.9824], [1.28304, 1.28304], [3.77723, 3.77677], [5.07035, 5.07231], [4.56396, 4.56512], [3.31369, 3.31347], [3.4471, 3.44767], [9.6573, 9.65728], [3.2389, 3.23889], [1.2857, 1.28569], [0.606428, 0.606428], [1.63717, 1.63717], [3.82909, 3.82915], [8.72677, 8.72661], [6.37137, 6.37094], [3.34785, 3.34784], [2.0373, 2.03728], [1.47576, 1.47579], [1.11481, 0.55741], [2.0338, 2.03395], [2.07347, 2.07338], [1.42751, 1.4275], [1.13381, 1.1337], [5.10128, 5.10115], [2.47176, 2.47178], [3.30403, 3.30377], [4.8821, 4.88253], [4.58908, 4.58908], [1.79773, 1.79784], [12.4366, 6.21752], [0.946134, 0.946136], [0.393351, 0.393352], [3.53539, 3.53572], [2.19674, 2.19674], [8.56861, 4.28514], [2.0389, 2.03859], [4.21445, 4.21443], [3.9864, 3.9864], [0.919671, 0.919671], [9.45559, 9.45579], [4.93136, 4.93136], [0.441669, 0.44167], [3.62398, 3.62414], [3.15882, 3.15883], [2.18007, 2.18], [1.96882, 1.96883], [3.71363, 3.71308], [2.27909, 2.27945], [1.49864, 1.49862], [1.91748, 1.91736], [8.9096, 8.91844], [1.76027, 1.76028], [2.0191, 2.01909], [3.39999, 3.39989], [2.09328, 2.09349], [4.34218, 4.34215], [0.786986, 1.57399], [2.55048, 2.55065], [5.20129, 2.60089], [0.471057, 0.471057], [7.2898, 7.2898]]
      - label: "DR4 period elsewhere (5)"
        points: [[3.3466, 1.37146], [5.02535, 8.06294], [1.94935, 2.6839], [5.44495, 0.544749], [9.52408, 18.4447]]
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords: null
identifiers: ["V994 Her"]
summary_rows:
  - label: "pairs"
    value: "74 (148 stars), 4 to 125 arcsec apart"
  - label: "DR4 EB period"
    value: "122 of 148: 117 own, 0 partner, 5 other"
  - label: "neighbour carries own period"
    value: "60 pairs (DR3 already 57)"
  - label: "fold test false positives"
    value: "6/145 raw, 10/121 after prewhitening"
reproduce:
  command: "Download code.zip from https://doi.org/10.5281/zenodo.24987943 and follow its README"
  files:
    - path: findings/code/gaia-dr4-blended-2plus2-check/verdicts.csv
      label: "Per-pair verdicts"
    - path: findings/code/gaia-dr4-blended-2plus2-check/stars.csv
      label: "Per-star DR4 and fold results"
  repo: "https://doi.org/10.5281/zenodo.24987943"
  data_inputs: "Gaia DR4 vari_eclipsing_binary and G epoch photometry; Gaia DR3 eclipsing-binary table; Zasche (2026) list of confirmed blends"
credit:
  observed_by: "ESA Gaia"
  measured_by: "Gaia DPAC (DR3 and DR4)"
  found_by: "Jack Wallner, with Claude (Anthropic) and OpenAI models as analysis agents"
data:
  survey: "Gaia"
  release: "Gaia DR3 and DR4"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-12-08"
  sources: ["Zasche (2026, arXiv:2608.25387)", "Rowan et al. (2023)", "Gaia DR3 eclipsing-binary table", "Skydex index (2026-12-11; later entries that list some of these stars are noted under Open questions)"]
  result: "The blends were found by Zasche (2026); this record tests what Gaia DR4 adds. Versions 1 and 1.1 had wrong counts (rounded source_ids); v1.2 and v1.3 fix them."
reported_to: "Zenodo doi:10.5281/zenodo.25023857 (v1.3, 2026-12-09); results sent to P. Zasche"
---

## Evidence
- Because the pairs are 4 to 125 arcsec apart, a partner's period in a star's photometry is a false positive, which calibrates the fold test.
- The known 2+2 quadruple V994 Her (control) shows its shallower period only after prewhitening.

## Measured
- DR4 G epoch photometry, usable for 145 stars and folded on both periods of each pair, shows the star's own period in 126.

## Inferred
- With about 100 epochs per star, DR4 folds cannot confirm a second period on one source.

## Confidence
Computed: counts reproduced by an independent review (v1.3).

## Left out
- Three pairs singled out in v1.2 were dropped after review.

## Open questions
- Whether DR5 epoch photometry (more epochs) can separate a true 2+2 from a blend.

## Corrections
