---
id: atlas-known-black-holes-neutron-stars-gaia-dr4
name: An atlas of known black holes and neutron stars, with their Gaia DR4 counterparts
batch_count: 6993
short_description: 'One machine-readable table of 6,993 known neutron-star and black-hole entries, 831 with a Gaia DR4 source'
subtitle: Catalogue · 33 public catalogue releases plus individual papers · class, status, discovery method, mass and mass method · Gaia DR4 identifications
claim: 'One machine-readable table of 6,993 neutron-star and black-hole entries, each with its class, status, discovery method, mass and mass method, with the Gaia DR4 source (the companion, donor or host nucleus, not the compact object) identified for 831 of them, 748 of which are confirmed objects or live candidates. The paper title gives the version-1 counts (7,146 entries, 901 with a DR4 source); every change is accounted for. 6,296 entries are confirmed objects and 613 are published candidates; 14 are published claims that a later paper refuted and 70 are solutions that Gaia DR4 itself rejected, both kept as a record. Upper limits without a detection are not entries. A gravitational-wave merger gives one entry per component and one for its remnant where a final mass is published (876 entries from 297 events); without them, 5,440 entries are confirmed. By class: 5,184 neutron stars, 1,066 stellar-mass black holes, 155 that are one or the other, 34 intermediate-mass black holes, 134 dwarf-galaxy nuclei of intermediate or low supermassive mass, and 420 supermassive black holes. Of the DR4 identifications, 332 belong to confirmed objects. If no target had a true counterpart in DR4, the matching rule would accept about 6.5 unrelated field sources (an expected number under a Poisson field model; 4.3 of them for stellar targets) over all 965 positional searches, which yielded 373 positional matches. Class and status follow the source catalogues and the literature under stated rules. A separately written program re-derives the counts and the ESA archive confirms every DR4 identifier. Paper, table and code: doi:10.5281/zenodo.25167077.'
claim_type: catalogue (compilation of published objects with Gaia DR4 cross-identification)
kind: compact-object-catalogue
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 266.41683
  dec_deg: -29.00781
identifiers:
- 6,993 atlas entries (full list in the released table); position above = Sgr A*, one of the 420 supermassive black holes
- doi:10.5281/zenodo.25167077
images:
  figure: findings/assets/atlas-known-black-holes-neutron-stars-gaia-dr4/figure.webp
  figure_caption: 'Contents of the atlas. Left: all 6,993 entries by class, split into confirmed objects, published candidates, published claims later refuted, and Gaia DR4 solutions that Gaia itself rejected. Right: the 831 entries with an identified Gaia DR4 source, with the same split. The number at the end of each bar is the class total; the two panels have different horizontal scales.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Entries
  value: 6,993 (6,296 confirmed, 613 candidates, 14 refuted, 70 rejected by Gaia DR4)
  dim: gravitational-wave mergers give one entry per component and remnant (876 entries from 297 events); upper limits are not entries
- label: By class
  value: 5,184 NS; 1,066 stellar BH; 155 NS or BH; 34 IMBH; 134 IMBH or SMBH; 420 SMBH
  dim: class and status follow the source catalogues and the literature, under rules stated in the paper
- label: Gaia DR4 counterparts
  value: 831 entries (748 confirmed or live candidates; 332 confirmed)
  dim: about 6.5 chance matches expected (Poisson field model; 4.3 for stellar targets) over 965 positional searches (373 positional matches)
- label: Checks
  value: counts re-derived by a second program; every DR4 identifier confirmed in the ESA archive
  dim: version 1 (7,146 entries, 901 with a DR4 source) changes are listed row by row
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'ATNF Pulsar Catalogue 2.9.0; FAST GPPS and CRAFTS, MeerKAT TRAPUM and MMGPS discovery lists; McGill magnetar catalogue; Freire neutron-star mass compilation; BlackCAT; WATCHDOG; Avakyan et al. 2023, Neumann et al. 2023, Fortin et al. 2023 and 2024; GWOSC catalogues; van den Bosch 2016; AGN Black Hole Mass Database; Gaia DR4 (including bh_two_body_orbit) and the individual papers named in the paper (retrieved 2026-12-12). Table and code: compact_object_atlas_code.zip at doi:10.5281/zenodo.25167077.'
credit:
  observed_by: The surveys and observers behind every source catalogue; ESA Gaia (DPAC); LIGO, Virgo and KAGRA (GWOSC)
  measured_by: Varun Mathur (compilation and Gaia DR4 identification; analysis with Claude via Claude Code)
  found_by: 'Every object was found and weighed by others: credited per entry in the table (earliest claiming paper for discovery). Main sources: Manchester et al. 2005 (ATNF), Olausen & Kaspi 2014, Haberl 2007, Freire 2026, Corral-Santana et al. 2016, Tetarenko et al. 2016, Avakyan et al. 2023, Neumann et al. 2023, Fortin et al. 2023 and 2024, the LIGO-Virgo-KAGRA GWTC catalogues, van den Bosch 2016, Bentz & Katz 2015, Gaia Collaboration 2026 (DR4 black-hole table). The atlas is a compilation, not a discovery.'
data:
  survey: Gaia DR4 + public compact-object catalogues
  release: Gaia DR4 (Dec 2026); catalogues retrieved 2026-12-12
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Existing class-specific catalogues (ATNF, BlackCAT, WATCHDOG, X-ray binary catalogues, GWOSC, van den Bosch 2016) and Gaia counterpart lists for pulsars (Jennings et al. 2018; Antoniadis 2021) and X-ray binaries (Gandhi et al. 2019; Arnason et al. 2021; Fortin et al. 2023, 2024)
  - Reviews compiling masses for parts of the population (Ozel & Freire 2016; de Sa et al. 2023)
  result: 'No earlier single table across all neutron-star and black-hole classes with Gaia DR4 counterparts was found. The atlas joins existing catalogues; it adds no new objects.'
---
