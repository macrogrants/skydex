---
id: roman-gaia-dr4-vari-agn-crossmatch
name: "Gaia DR4 vari_agn variable-AGN sources cross-matched to Roman footprints (1049/1062/1084 + 1018 LMC cone)"
short_description: "DR4 vari_agn x Roman: recovery vs qsolocus/agnexpoch/dualagn + dispositioned unknown-objects table"
claim: 'Catalogue cross-identification only; no AGN is claimed by this search beyond DR4 gaiadr4.vari_agn table membership plus the frozen tiers in RULES.md (2026-12-13, before counts). vari_agn sources in the frozen boxes/cones (1084 PFAC 262-266/+72.5-73.7, 1049 COSMOS 149-153/+1.5-3.0, 1062 EDFS 57.5-60.5/-49.8--48.2, 1018 LMC cone 80.2826/-69.4822 r=0.65deg) are PM-propagated to 2026.8 and matched at 1.0 arcsec (1-2 arcsec ring separate) to on-disk Roman masters (highz masters 1062/1084, redcompact sample_1049, LMC ref catalogues 1018), with +60 arcsec shifted controls and a planted 20-point test per field. UNKNOWN-OBJECTS = (vari_agn_membership_score>=0.5 OR qso_variability>non_qso_variability) tier with a Roman counterpart outside qsolocus (PR931), agnexpoch and dualagn-pixel (PR1027) selections (Amendment A3), each dispositioned by fresh Harvard-SIMBAD/NED 10 arcsec cones (canaries logged). Headline counts, tiers, recoveries and every unknown verdict are in the attached tables_bundle.txt; figures fig_sky.png, fig_varscatter.png and fig_cmd.png are attached. Staged files: entry roman-gaia-dr4-vari-agn-crossmatch.md plus attach/ copies listed under reproduce.files (all code, RULES.md, tables_bundle.txt incl. the query-cache manifest naming every raw TAP cache, and the three PNG figures).'
claim_type: measurement
status: candidate
kind: gaia-dr4-vari-agn-crossmatch
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
batch_count: 10
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning programs 1084/1049/1062/1018 (parent products); ESA Gaia DR4 TAP (gaiadr4.vari_agn, gaiadr4.qso_candidates), read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-gaia-dr4-vari-agn-crossmatch/fig_sky.png
  figure_caption: "Per-field sky positions of DR4 vari_agn sources: Roman-matched vs unmatched, UNKNOWNs ringed in red (see tables_bundle.txt for counts and shifted controls)."
reproduce:
  command: "sh findings/code/roman-gaia-dr4-vari-agn-crossmatch/run_all.sh"
  files:
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/01_tap.py
      label: "staged file 01_tap.py"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/02_match.py
      label: "staged file 02_match.py"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/03_known.py
      label: "staged file 03_known.py"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/04_figs.py
      label: "staged file 04_figs.py"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/05_make_draft.py
      label: "staged file 05_make_draft.py"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/30_stage.py
      label: "staged file 30_stage.py"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/RULES.md
      label: "staged file RULES.md"
    - path: findings/assets/roman-gaia-dr4-vari-agn-crossmatch/fig_cmd.png
      label: "staged file fig_cmd.png"
    - path: findings/assets/roman-gaia-dr4-vari-agn-crossmatch/fig_sky.png
      label: "staged file fig_sky.png"
    - path: findings/assets/roman-gaia-dr4-vari-agn-crossmatch/fig_varscatter.png
      label: "staged file fig_varscatter.png"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/run_all.sh
      label: "staged file run_all.sh"
    - path: findings/code/roman-gaia-dr4-vari-agn-crossmatch/tables_bundle.txt
      label: "staged file tables_bundle.txt"
  data_inputs: "ESA Gaia DR4 TAP sequential read-only (UA sky-gaiadr4agnvar/1.0); on-disk Roman masters and parent catalogues read-only (qsolocus passers, agnexpoch targets/epochmeans, dualagn pixel members, activeast verdicts); Harvard SIMBAD and NED TAP cones for unknowns; Skydex match.py (no rebuild)"
viewer: figure
---

## Headline: unknown-objects verdicts

UNKNOWN-OBJECTS under the frozen definition as amended A3 (T_STRONG membership>=0.5 OR T_QSODOM + Roman match <=1 arcsec + outside qsolocus/agnexpoch/dualagn-pixel; QSODOM-only sub-tier n=1 in summary.txt): n=75, of which UNCATED dispositioned UNCATALOGUED-CANDIDATE=3 (see per-row dispositions; KNOWN-* rows are catalogue cross-ids, not unknowns).

- pfac1084 1651888544241887872 prog=1084 Gaia 1651888544241887872 sep=0.05" phot_g=19.44 qso_var=-0.436 nonqso_var=1.125 strong=YES probQ=1.000 Roman ra=262.324053 dec=+72.534908 m158=19.40 c106_158=0.03 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=Gaia DR3 1651888544241887872 type=AGN z=2.256 NED=WISEA J172917.73+723205.7 type=* z=2.225 DISPOSITION=KNOWN-QSO/AGN
- pfac1084 1651952655217567616 prog=1084 Gaia 1651952655217567616 sep=0.01" phot_g=20.68 qso_var=-0.275 nonqso_var=0.192 strong=YES probQ=0.258 Roman ra=262.010904 dec=+72.701337 m158=19.84 c106_158=0.32 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J172802.62+724204.7 type=* z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652261965879184384 prog=1084 Gaia 1652261965879184384 sep=0.08" phot_g=20.66 qso_var=0.071 nonqso_var=0.412 strong=YES probQ=0.993 Roman ra=263.152554 dec=+72.577023 m158=21.62 c106_158=0.74 ext158=1.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173236.85+723437.6 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651905376217556864 prog=1084 Gaia 1651905376217556864 sep=0.05" phot_g=20.18 qso_var=-0.030 nonqso_var=0.430 strong=YES probQ=0.991 Roman ra=262.054933 dec=+72.667788 m158=20.30 c106_158=0.10 ext158=1.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J172813.21+724003.9 type=* z=2.165 DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652333326759563392 prog=1084 Gaia 1652333326759563392 sep=0.06" phot_g=19.24 qso_var=-0.264 nonqso_var=1.038 strong=YES probQ=1.000 Roman ra=262.484944 dec=+72.923382 m158=18.96 c106_158=0.01 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J172956.38+725524.1 type=* z=1.155 DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651904517224087040 prog=1084 Gaia 1651904517224087040 sep=0.01" phot_g=20.35 qso_var=-0.245 nonqso_var=0.614 strong=YES probQ=1.000 Roman ra=262.133678 dec=+72.643478 m158=20.30 c106_158=-0.11 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J172832.07+723836.4 type=* z=1.955 DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651904933836289664 prog=1084 Gaia 1651904933836289664 sep=0.01" phot_g=20.66 qso_var=-0.112 nonqso_var=0.521 strong=YES probQ=1.000 Roman ra=262.239857 dec=+72.664525 m158=20.39 c106_158=-0.01 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J172857.50+723952.4 type=* z=2.195 DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652259938654153472 prog=1084 Gaia 1652259938654153472 sep=0.01" phot_g=20.63 qso_var=0.026 nonqso_var=0.706 strong=YES probQ=1.000 Roman ra=262.870404 dec=+72.521427 m158=NA c106_158=NA ext158=NA ndet158=0 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173129.01+723116.2 type=* z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652276873708908032 prog=1084 Gaia 1652276873708908032 sep=0.02" phot_g=20.54 qso_var=-0.234 nonqso_var=0.529 strong=YES probQ=1.000 Roman ra=262.411977 dec=+72.645796 m158=20.57 c106_158=0.07 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=SDSS J172938.89+723844.8 type=* z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651904242346168192 prog=1084 Gaia 1651904242346168192 sep=0.01" phot_g=19.17 qso_var=-0.727 nonqso_var=1.275 strong=YES probQ=1.000 Roman ra=262.108233 dec=+72.614693 m158=19.21 c106_158=-0.19 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J172825.91+723652.9 type=* z=2.315 DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652278660415158400 prog=1084 Gaia 1652278660415158400 sep=0.01" phot_g=20.47 qso_var=0.143 nonqso_var=0.591 strong=YES probQ=1.000 Roman ra=263.182545 dec=+72.754696 m158=20.56 c106_158=0.04 ext158=1.00 ndet158=4 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173243.81+724516.9 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652183312141716736 prog=1084 Gaia 1652183312141716736 sep=0.02" phot_g=20.49 qso_var=-0.373 nonqso_var=0.822 strong=YES probQ=1.000 Roman ra=262.012617 dec=+73.387469 m158=20.19 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=Gaia DR3 1652183312141716736 type=* z=nan NED=WISEA J172802.99+732314.7 type=* z=1.585 DISPOSITION=KNOWN-STAR
- pfac1084 1652559448197400448 prog=1084 Gaia 1652559448197400448 sep=0.03" phot_g=20.03 qso_var=-0.350 nonqso_var=0.530 strong=YES probQ=1.000 Roman ra=262.591703 dec=+73.427303 m158=20.14 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173022.00+732538.2 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652558211246819584 prog=1084 Gaia 1652558211246819584 sep=0.03" phot_g=19.67 qso_var=-0.256 nonqso_var=0.626 strong=YES probQ=1.000 Roman ra=262.444880 dec=+73.427121 m158=19.67 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=Gaia DR3 1652558211246819584 type=* z=nan NED=WISEA J172946.78+732536.6 type=nan z=nan DISPOSITION=KNOWN-STAR
- pfac1084 1652558932801329792 prog=1084 Gaia 1652558932801329792 sep=0.03" phot_g=20.76 qso_var=-0.419 nonqso_var=0.257 strong=YES probQ=0.069 Roman ra=262.371005 dec=+73.437501 m158=20.09 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J172929.01+732615.2 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652549282010971008 prog=1084 Gaia 1652549282010971008 sep=0.03" phot_g=20.68 qso_var=-0.251 nonqso_var=0.825 strong=YES probQ=0.999 Roman ra=263.316095 dec=+73.404310 m158=21.19 c106_158=0.48 ext158=1.00 ndet158=13 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173315.78+732415.7 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652567694534777728 prog=1084 Gaia 1652567694534777728 sep=0.02" phot_g=19.33 qso_var=-0.119 nonqso_var=0.536 strong=YES probQ=1.000 Roman ra=263.216405 dec=+73.612279 m158=18.91 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=1RXS J173252.7+733642 type=X z=nan NED=WISEA J173251.90+733643.5 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652270585876794752 prog=1084 Gaia 1652270585876794752 sep=0.03" phot_g=20.65 qso_var=-0.194 nonqso_var=0.188 strong=YES probQ=0.994 Roman ra=263.840757 dec=+72.767936 m158=19.91 c106_158=0.33 ext158=1.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173521.78+724604.5 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651518141966676224 prog=1084 Gaia 1651518141966676224 sep=0.11" phot_g=20.15 qso_var=-0.350 nonqso_var=0.490 strong=YES probQ=1.000 Roman ra=263.861245 dec=+72.638281 m158=20.17 c106_158=0.68 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173526.81+723817.2 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652357034979242624 prog=1084 Gaia 1652357034979242624 sep=0.02" phot_g=20.59 qso_var=-0.229 nonqso_var=0.220 strong=YES probQ=0.999 Roman ra=263.566301 dec=+73.300976 m158=20.39 c106_158=0.19 ext158=0.00 ndet158=41 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173416.72+731801.4 type=nan z=nan DISPOSITION=FIELD-NEIGHBOUR (>2as only)
- pfac1084 1652290961202183936 prog=1084 Gaia 1652290961202183936 sep=0.02" phot_g=20.70 qso_var=0.177 nonqso_var=0.344 strong=YES probQ=1.000 Roman ra=263.626206 dec=+73.002137 m158=19.53 c106_158=0.45 ext158=1.00 ndet158=37 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173430.27+730007.6 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652551201860297472 prog=1084 Gaia 1652551201860297472 sep=0.01" phot_g=19.35 qso_var=-0.443 nonqso_var=1.229 strong=YES probQ=1.000 Roman ra=263.760828 dec=+73.468411 m158=19.29 c106_158=0.23 ext158=0.00 ndet158=8 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173502.59+732806.1 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652568798342210688 prog=1084 Gaia 1652568798342210688 sep=0.01" phot_g=18.42 qso_var=-0.377 nonqso_var=1.683 strong=YES probQ=1.000 Roman ra=263.727703 dec=+73.665379 m158=18.54 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2000] J173456.1+734003 type=QSO z=1.1207 NED=WISEA J173454.63+733955.3 type=nan z=nan DISPOSITION=KNOWN-QSO/AGN
- pfac1084 1652292271166756480 prog=1084 Gaia 1652292271166756480 sep=0.02" phot_g=20.32 qso_var=-0.053 nonqso_var=0.775 strong=YES probQ=1.000 Roman ra=263.692820 dec=+73.010533 m158=19.85 c106_158=0.32 ext158=1.00 ndet158=35 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=no match within 10as DISPOSITION=UNCATALOGUED-CANDIDATE
- pfac1084 1652297695710229248 prog=1084 Gaia 1652297695710229248 sep=0.04" phot_g=20.37 qso_var=-0.267 nonqso_var=0.524 strong=YES probQ=1.000 Roman ra=264.243446 dec=+72.857174 m158=20.44 c106_158=-0.17 ext158=0.00 ndet158=7 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173658.50+725125.8 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652293469462393344 prog=1084 Gaia 1652293469462393344 sep=0.01" phot_g=19.83 qso_var=-0.183 nonqso_var=1.480 strong=YES probQ=1.000 Roman ra=264.426707 dec=+72.802619 m158=19.71 c106_158=-0.10 ext158=0.00 ndet158=6 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173742.40+724809.8 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652557116031732608 prog=1084 Gaia 1652557116031732608 sep=0.01" phot_g=20.57 qso_var=-0.118 nonqso_var=0.395 strong=YES probQ=1.000 Roman ra=263.834674 dec=+73.653703 m158=20.54 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173520.37+733913.0 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652387653801318272 prog=1084 Gaia 1652387653801318272 sep=0.01" phot_g=20.58 qso_var=-0.079 nonqso_var=0.275 strong=YES probQ=1.000 Roman ra=264.292728 dec=+73.546365 m158=21.30 c106_158=-0.19 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173710.14+733246.5 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652576116965622016 prog=1084 Gaia 1652576116965622016 sep=0.01" phot_g=20.69 qso_var=-0.435 nonqso_var=0.440 strong=YES probQ=0.973 Roman ra=264.185423 dec=+73.599180 m158=20.54 c106_158=0.04 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173644.47+733557.1 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651540407076829568 prog=1084 Gaia 1651540407076829568 sep=0.02" phot_g=19.29 qso_var=-0.120 nonqso_var=0.996 strong=YES probQ=1.000 Roman ra=264.784820 dec=+72.752562 m158=19.53 c106_158=0.04 ext158=0.92 ndet158=6 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=Gaia DR3 1651540407076829568 type=AGN z=0.7288 NED=WISEA J173908.36+724509.1 type=nan z=nan DISPOSITION=KNOWN-QSO/AGN
- pfac1084 1651542129360844672 prog=1084 Gaia 1651542129360844672 sep=0.02" phot_g=20.27 qso_var=0.136 nonqso_var=0.309 strong=YES probQ=1.000 Roman ra=264.505322 dec=+72.759392 m158=19.70 c106_158=0.38 ext158=1.00 ndet158=6 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173801.29+724533.8 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651501516148698752 prog=1084 Gaia 1651501516148698752 sep=0.02" phot_g=20.69 qso_var=-0.293 nonqso_var=0.637 strong=YES probQ=0.999 Roman ra=264.215892 dec=+72.529100 m158=21.12 c106_158=NA ext158=1.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173651.74+723145.5 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652366518267154432 prog=1084 Gaia 1652366518267154432 sep=0.09" phot_g=20.15 qso_var=-0.223 nonqso_var=0.604 strong=YES probQ=1.000 Roman ra=264.931991 dec=+73.300498 m158=20.84 c106_158=-0.39 ext158=0.70 ndet158=33 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=no match within 10as DISPOSITION=UNCATALOGUED-CANDIDATE
- pfac1084 1652319548504217984 prog=1084 Gaia 1652319548504217984 sep=0.04" phot_g=19.95 qso_var=0.159 nonqso_var=0.748 strong=YES probQ=0.988 Roman ra=264.995144 dec=+73.276677 m158=18.46 c106_158=0.69 ext158=0.90 ndet158=39 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173958.81+731636.0 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652370778874743808 prog=1084 Gaia 1652370778874743808 sep=0.30" phot_g=20.52 qso_var=-0.086 nonqso_var=0.559 strong=YES probQ=0.958 Roman ra=264.729821 dec=+73.384323 m158=21.56 c106_158=0.99 ext158=1.00 ndet158=37 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173855.19+732303.4 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652371534789057280 prog=1084 Gaia 1652371534789057280 sep=0.03" phot_g=19.94 qso_var=-0.177 nonqso_var=1.111 strong=YES probQ=1.000 Roman ra=264.756620 dec=+73.410794 m158=19.80 c106_158=0.17 ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=NVSS J173902+732429 type=Rad z=nan NED=WISEA J173901.56+732438.8 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652316353049098496 prog=1084 Gaia 1652316353049098496 sep=0.09" phot_g=20.29 qso_var=0.238 nonqso_var=0.758 strong=YES probQ=0.978 Roman ra=264.565222 dec=+73.153862 m158=20.45 c106_158=0.36 ext158=1.00 ndet158=44 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173815.65+730913.8 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652389470572471552 prog=1084 Gaia 1652389470572471552 sep=0.01" phot_g=19.88 qso_var=0.011 nonqso_var=1.042 strong=YES probQ=1.000 Roman ra=264.684662 dec=+73.624814 m158=19.58 c106_158=0.28 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173844.30+733729.5 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652300341410720256 prog=1084 Gaia 1652300341410720256 sep=0.04" phot_g=20.00 qso_var=0.029 nonqso_var=0.403 strong=YES probQ=1.000 Roman ra=264.843499 dec=+73.011321 m158=19.45 c106_158=0.13 ext158=1.00 ndet158=26 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=6C 174029+730211 type=BLL z=nan NED=WISEA J173922.44+730040.7 type=QSO z=nan DISPOSITION=KNOWN-QSO/AGN
- pfac1084 1651526255162187008 prog=1084 Gaia 1651526255162187008 sep=0.03" phot_g=20.04 qso_var=-0.210 nonqso_var=0.894 strong=YES probQ=1.000 Roman ra=264.899574 dec=+72.622182 m158=20.31 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J173935.92+723719.8 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651523094064523392 prog=1084 Gaia 1651523094064523392 sep=0.02" phot_g=20.75 qso_var=-0.115 nonqso_var=0.112 strong=YES probQ=1.000 Roman ra=265.071632 dec=+72.582413 m158=20.83 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174017.22+723456.6 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652320789751690880 prog=1084 Gaia 1652320789751690880 sep=0.01" phot_g=19.70 qso_var=-0.064 nonqso_var=0.692 strong=YES probQ=1.000 Roman ra=265.103113 dec=+73.181755 m158=19.58 c106_158=0.10 ext158=0.00 ndet158=39 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174024.76+731054.0 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652325428316391424 prog=1084 Gaia 1652325428316391424 sep=0.06" phot_g=20.53 qso_var=-0.093 nonqso_var=0.647 strong=YES probQ=1.000 Roman ra=265.275622 dec=+73.321369 m158=20.11 c106_158=0.42 ext158=1.00 ndet158=29 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174106.17+731916.9 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652394525749831040 prog=1084 Gaia 1652394525749831040 sep=0.01" phot_g=20.57 qso_var=-0.039 nonqso_var=0.784 strong=YES probQ=0.995 Roman ra=265.026358 dec=+73.614403 m158=20.38 c106_158=0.20 ext158=1.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174006.33+733651.8 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652390883616744576 prog=1084 Gaia 1652390883616744576 sep=0.04" phot_g=20.58 qso_var=-0.449 nonqso_var=0.170 strong=YES probQ=1.000 Roman ra=265.242970 dec=+73.574434 m158=20.74 c106_158=-0.03 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174058.29+733428.5 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651547347744674816 prog=1084 Gaia 1651547347744674816 sep=0.01" phot_g=19.34 qso_var=-0.300 nonqso_var=0.797 strong=YES probQ=1.000 Roman ra=265.431992 dec=+72.873557 m158=19.85 c106_158=-0.04 ext158=0.00 ndet158=4 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=Gaia DR3 1651547347744674816 type=AGN z=1.8481 NED=WISEA J174143.68+725224.7 type=nan z=nan DISPOSITION=KNOWN-QSO/AGN
- pfac1084 1652309859057973888 prog=1084 Gaia 1652309859057973888 sep=0.01" phot_g=18.76 qso_var=-0.548 nonqso_var=1.118 strong=YES probQ=1.000 Roman ra=265.611036 dec=+73.197485 m158=18.74 c106_158=0.05 ext158=0.00 ndet158=30 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=Gaia DR3 1652309859057973888 type=AGN z=1.8646 NED=WISEA J174226.64+731150.9 type=nan z=nan DISPOSITION=KNOWN-QSO/AGN
- pfac1084 1652322743959898752 prog=1084 Gaia 1652322743959898752 sep=0.01" phot_g=19.98 qso_var=-0.180 nonqso_var=0.435 strong=YES probQ=1.000 Roman ra=265.890153 dec=+73.310297 m158=20.22 c106_158=-0.11 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174333.64+731837.1 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652310580612505984 prog=1084 Gaia 1652310580612505984 sep=0.05" phot_g=19.19 qso_var=0.120 nonqso_var=0.685 strong=YES probQ=1.000 Roman ra=265.996999 dec=+73.274765 m158=18.34 c106_158=-0.12 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174359.51+731629.2 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652303983542676608 prog=1084 Gaia 1652303983542676608 sep=0.01" phot_g=18.18 qso_var=-0.632 nonqso_var=1.266 strong=YES probQ=1.000 Roman ra=265.577298 dec=+73.090395 m158=18.44 c106_158=0.18 ext158=0.00 ndet158=20 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174218.55+730525.4 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1652323396794933888 prog=1084 Gaia 1652323396794933888 sep=0.01" phot_g=19.22 qso_var=-0.348 nonqso_var=0.762 strong=YES probQ=1.000 Roman ra=265.726323 dec=+73.331120 m158=19.65 c106_158=-0.11 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174254.27+731952.0 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- pfac1084 1651530790646102656 prog=1084 Gaia 1651530790646102656 sep=0.07" phot_g=20.76 qso_var=0.272 nonqso_var=0.266 strong=no probQ=0.999 Roman ra=265.990095 dec=+72.722579 m158=20.40 c106_158=NA ext158=1.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=TYC 4436-421-1 type=* z=6.971513890619008e-06 NED=WISEA J174355.63+724325.1 type=nan z=nan DISPOSITION=FIELD-NEIGHBOUR (>2as only)
- pfac1084 1651554150973288320 prog=1084 Gaia 1651554150973288320 sep=0.02" phot_g=19.74 qso_var=-0.225 nonqso_var=0.737 strong=YES probQ=1.000 Roman ra=265.914152 dec=+73.076683 m158=20.03 c106_158=0.25 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J174339.41+730435.9 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- cosmos1049 3836226821276725632 prog=1049 Gaia 3836226821276725632 sep=0.00" phot_g=18.52 qso_var=-0.397 nonqso_var=1.600 strong=YES probQ=1.000 Roman ra=149.851951 dec=+1.998418 m158=18.78 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J095924.5+015953 type=QSO z=1.236 NED=WISEA J095924.46+015954.4 type=QSO z=1.23883 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836249601783328896 prog=1049 Gaia 3836249601783328896 sep=0.01" phot_g=20.17 qso_var=-0.005 nonqso_var=1.119 strong=YES probQ=0.919 Roman ra=149.827939 dec=+2.164303 m158=19.23 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J095918.7+020951 type=QSO z=1.1544 NED=WISEA J095918.68+020951.6 type=QSO z=1.15505 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836257092206356864 prog=1049 Gaia 3836257092206356864 sep=0.03" phot_g=19.09 qso_var=0.281 nonqso_var=1.247 strong=YES probQ=1.000 Roman ra=149.761512 dec=+2.318435 m158=18.07 c106_158=NA ext158=1.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=2MASS J09590277+0219067 type=QSO z=0.34557 NED=WISEA J095902.75+021906.3 type=QSO z=0.345426 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836262933361849088 prog=1049 Gaia 3836262933361849088 sep=0.00" phot_g=19.73 qso_var=-0.587 nonqso_var=0.359 strong=YES probQ=0.819 Roman ra=150.037184 dec=+2.244619 m158=18.85 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=COSMOS2015 624284 type=QSO z=2.67 NED=WISEA J100008.92+021440.6 type=G z=0.514244 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836290318072886656 prog=1049 Gaia 3836290318072886656 sep=0.00" phot_g=18.74 qso_var=-0.265 nonqso_var=1.111 strong=YES probQ=1.000 Roman ra=150.053788 dec=+2.589674 m158=18.74 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J100012.9+023523 type=QSO z=0.6986 NED=SDSS J100012.91+023522.8 type=QSO z=0.699069 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836044650238816768 prog=1049 Gaia 3836044650238816768 sep=0.01" phot_g=18.97 qso_var=0.184 nonqso_var=1.502 strong=YES probQ=1.000 Roman ra=150.105202 dec=+1.981134 m158=18.56 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J100025.2+015851 type=QSO z=0.3751 NED=WISEA J100025.25+015852.0 type=QSO z=0.372423 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836069041358275200 prog=1049 Gaia 3836069041358275200 sep=0.00" phot_g=19.56 qso_var=-0.502 nonqso_var=0.798 strong=YES probQ=0.967 Roman ra=150.207968 dec=+2.083335 m158=18.47 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=SDSS J100049.91+020459.9 type=QSO z=1.2373 NED=WISEA J100049.90+020500.0 type=G z=1.23598 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836053648195461632 prog=1049 Gaia 3836053648195461632 sep=0.01" phot_g=20.37 qso_var=-0.129 nonqso_var=0.401 strong=YES probQ=0.993 Roman ra=150.462965 dec=+2.009011 m158=20.54 c106_158=NA ext158=1.00 ndet158=3 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J100151.1+020032 type=QSO z=0.9644 NED=WISEA J100151.11+020032.4 type=QSO z=0.967225 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836051895849891712 prog=1049 Gaia 3836051895849891712 sep=0.03" phot_g=19.23 qso_var=-0.384 nonqso_var=0.913 strong=YES probQ=1.000 Roman ra=150.420659 dec=+1.945291 m158=18.90 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=SDSS J100140.95+015643.1 type=QSO z=2.1811 NED=SDSS J1001+0156 type=G z=2.2019925 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836258191717526144 prog=1049 Gaia 3836258191717526144 sep=0.03" phot_g=20.39 qso_var=-0.191 nonqso_var=0.554 strong=YES probQ=0.965 Roman ra=150.158401 dec=+2.139561 m158=20.55 c106_158=NA ext158=1.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J100038.0+020822 type=QSO z=1.8347 NED=WISEA J100038.01+020822.6 type=QSO z=1.8264 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836060833675603840 prog=1049 Gaia 3836060833675603840 sep=0.06" phot_g=18.61 qso_var=-0.670 nonqso_var=1.569 strong=YES probQ=0.994 Roman ra=150.506296 dec=+2.058176 m158=18.82 c106_158=NA ext158=0.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J100201.5+020329 type=QSO z=2.0077 NED=WISEA J100201.51+020329.2 type=QSO z=0.284198 DISPOSITION=KNOWN-QSO/AGN
- cosmos1049 3836160678780471040 prog=1049 Gaia 3836160678780471040 sep=0.01" phot_g=20.06 qso_var=-0.331 nonqso_var=1.069 strong=YES probQ=1.000 Roman ra=150.788372 dec=+2.343974 m158=20.13 c106_158=NA ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=[VV2006] J100309.2+022038 type=QSO z=1.9555 NED=SDSS J100309.20+022038.3 type=QSO z=1.96142 DISPOSITION=KNOWN-QSO/AGN
- edfs1062 4829997316297617152 prog=1062 Gaia 4829997316297617152 sep=0.06" phot_g=20.81 qso_var=-0.019 nonqso_var=0.350 strong=YES probQ=0.000 Roman ra=58.222210 dec=-49.184978 m158=19.63 c106_158=0.57 ext158=1.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035253.32-491105.9 type=G z=nan DISPOSITION=KNOWN-GALAXY
- edfs1062 4829979414873843328 prog=1062 Gaia 4829979414873843328 sep=0.12" phot_g=20.75 qso_var=0.226 nonqso_var=0.370 strong=YES probQ=0.376 Roman ra=58.507974 dec=-49.401648 m158=20.46 c106_158=0.19 ext158=1.00 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035401.96-492406.4 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- edfs1062 4829984087798305664 prog=1062 Gaia 4829984087798305664 sep=0.02" phot_g=20.85 qso_var=-0.482 nonqso_var=0.224 strong=YES probQ=0.995 Roman ra=58.344604 dec=-49.295297 m158=21.27 c106_158=0.00 ext158=0.50 ndet158=4 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035322.87-491745.4 type=nan z=nan DISPOSITION=FIELD-NEIGHBOUR (>2as only)
- edfs1062 4829787859333126272 prog=1062 Gaia 4829787859333126272 sep=0.04" phot_g=20.72 qso_var=0.092 nonqso_var=0.406 strong=YES probQ=0.996 Roman ra=58.790626 dec=-49.520914 m158=21.04 c106_158=0.20 ext158=1.00 ndet158=3 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035509.75-493115.3 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- edfs1062 4829780059672318720 prog=1062 Gaia 4829780059672318720 sep=0.01" phot_g=20.51 qso_var=-0.093 nonqso_var=0.740 strong=YES probQ=1.000 Roman ra=58.584270 dec=-49.684303 m158=21.16 c106_158=0.64 ext158=0.59 ndet158=2 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035420.23-494103.6 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- edfs1062 4829986011943686784 prog=1062 Gaia 4829986011943686784 sep=0.04" phot_g=20.47 qso_var=-0.458 nonqso_var=0.370 strong=YES probQ=0.999 Roman ra=58.445901 dec=-49.209653 m158=20.79 c106_158=0.05 ext158=1.00 ndet158=3 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035347.01-491234.7 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- edfs1062 4830022742504051456 prog=1062 Gaia 4830022742504051456 sep=0.01" phot_g=20.54 qso_var=-0.067 nonqso_var=0.342 strong=YES probQ=0.998 Roman ra=58.349618 dec=-49.085538 m158=19.99 c106_158=0.33 ext158=1.00 ndet158=3 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035323.90-490507.9 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as
- edfs1062 4829798270333935104 prog=1062 Gaia 4829798270333935104 sep=0.03" phot_g=20.28 qso_var=-0.228 nonqso_var=0.492 strong=YES probQ=1.000 Roman ra=59.171971 dec=-49.428747 m158=20.57 c106_158=-0.16 ext158=0.31 ndet158=4 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=no match within 10as DISPOSITION=UNCATALOGUED-CANDIDATE
- edfs1062 4829809883925617280 prog=1062 Gaia 4829809883925617280 sep=0.03" phot_g=20.24 qso_var=-0.257 nonqso_var=0.382 strong=YES probQ=1.000 Roman ra=59.274065 dec=-49.245502 m158=20.16 c106_158=0.51 ext158=0.00 ndet158=4 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=WISEA J035705.34-491446.9 type=G z=nan DISPOSITION=FIELD-NEIGHBOUR (>2as only)
- edfs1062 4829751403650637568 prog=1062 Gaia 4829751403650637568 sep=0.02" phot_g=20.48 qso_var=0.038 nonqso_var=0.732 strong=YES probQ=1.000 Roman ra=59.457893 dec=-49.596078 m158=20.57 c106_158=0.01 ext158=0.00 ndet158=1 epoch_var=NOT CHECKED (no ready per-epoch product for this field) SIMBAD=no match within 10as NED=GALEXASC J035749.99-493546.4 type=nan z=nan DISPOSITION=KNOWN-OTHER<=2as

## Recovery, controls, tiers (counts frozen in RULES.md 2026-12-13)

```
unit sanity known pair sep=788.0 arcsec (expect ~788)
pfac1084 vari_agn n=84
cosmos1049 vari_agn n=322
edfs1062 vari_agn n=213
lmc1018cone vari_agn n=0
---
pfac1084 1084 real matched<=1as n=82
pfac1084 1084 shift_dec60 matched<=1as n=24
pfac1084 1084 shift_ra60 matched<=1as n=27
pfac1084 PLANTED 0.3as-offset recovered<=1as 20/20 ; shifted60as recovered 1/20
pfac1084 tiers: n=84 QSODOM=1 NONQSODOM=83 STRONGyes=77 STRONGno=7 STRONGnc=0 matched=82 matchedQSODOM=1 ring=0
pfac1084 recovery among matched: qsolocus=25 agnexpoch=0 dualagn=0 activeast=0 any_prior=25
cosmos1049 1049 real matched<=1as n=40
cosmos1049 1049 shift_dec60 matched<=1as n=2
cosmos1049 1049 shift_ra60 matched<=1as n=2
cosmos1049 PLANTED 0.3as-offset recovered<=1as 20/20 ; shifted60as recovered 2/20
cosmos1049 tiers: n=322 QSODOM=2 NONQSODOM=320 STRONGyes=307 STRONGno=15 STRONGnc=0 matched=40 matchedQSODOM=0 ring=0
cosmos1049 recovery among matched: qsolocus=28 agnexpoch=0 dualagn=0 activeast=0 any_prior=28
edfs1062 1062 real matched<=1as n=56
edfs1062 1062 shift_dec60 matched<=1as n=16
edfs1062 1062 shift_ra60 matched<=1as n=11
edfs1062 PLANTED 0.3as-offset recovered<=1as 20/20 ; shifted60as recovered 6/20
edfs1062 tiers: n=213 QSODOM=4 NONQSODOM=209 STRONGyes=198 STRONGno=15 STRONGnc=0 matched=56 matchedQSODOM=1 ring=1
edfs1062 recovery among matched: qsolocus=25 agnexpoch=39 dualagn=0 activeast=0 any_prior=46
lmc1018cone 1018 vari_agn n=0
UNKNOWN pre-SIMBAD (STRONG-or-QSODOM, Amendment A3) n=75
UNKNOWN QSODOM-only sub-tier n=1
 unknown prog=1049 n=12 STRONGyes=12
 unknown prog=1062 n=10 STRONGyes=10
 unknown prog=1084 n=53 STRONGyes=52
```

## Disposition log (SIMBAD/NED canaries and cones)

```
SIMBAD/NED cones for unknowns n=75 ; queries 2026-12-13T08:48:51+00:00 UTC
SIMBAD canary Sirius: PASS via https://simbad.harvard.edu/simbad/sim-tap/sync rows=47
NED canary ULAS field: PASS via https://ned.ipac.caltech.edu/tap/sync rows=40
pfac1084 1651888544241887872 disp=KNOWN-QSO/AGN SIMBAD[Gaia DR3 1651888544241887872 type=AGN z=2.256] NED[WISEA J172917.73+723205.7 type=* z=2.225]
pfac1084 1651952655217567616 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J172802.62+724204.7 type=* z=nan]
pfac1084 1652261965879184384 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173236.85+723437.6 type=nan z=nan]
pfac1084 1651905376217556864 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J172813.21+724003.9 type=* z=2.165]
pfac1084 1652333326759563392 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J172956.38+725524.1 type=* z=1.155]
pfac1084 1651904517224087040 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J172832.07+723836.4 type=* z=1.955]
pfac1084 1651904933836289664 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J172857.50+723952.4 type=* z=2.195]
pfac1084 1652259938654153472 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173129.01+723116.2 type=* z=nan]
pfac1084 1652276873708908032 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[SDSS J172938.89+723844.8 type=* z=nan]
pfac1084 1651904242346168192 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J172825.91+723652.9 type=* z=2.315]
pfac1084 1652278660415158400 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173243.81+724516.9 type=nan z=nan]
pfac1084 1652183312141716736 disp=KNOWN-STAR SIMBAD[Gaia DR3 1652183312141716736 type=* z=nan] NED[WISEA J172802.99+732314.7 type=* z=1.585]
pfac1084 1652559448197400448 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173022.00+732538.2 type=nan z=nan]
pfac1084 1652558211246819584 disp=KNOWN-STAR SIMBAD[Gaia DR3 1652558211246819584 type=* z=nan] NED[WISEA J172946.78+732536.6 type=nan z=nan]
pfac1084 1652558932801329792 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J172929.01+732615.2 type=nan z=nan]
pfac1084 1652549282010971008 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173315.78+732415.7 type=nan z=nan]
pfac1084 1652567694534777728 disp=KNOWN-OTHER<=2as SIMBAD[1RXS J173252.7+733642 type=X z=nan] NED[WISEA J173251.90+733643.5 type=nan z=nan]
pfac1084 1652270585876794752 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173521.78+724604.5 type=nan z=nan]
pfac1084 1651518141966676224 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173526.81+723817.2 type=nan z=nan]
pfac1084 1652357034979242624 disp=FIELD-NEIGHBOUR (>2as only) SIMBAD[no match within 10as] NED[WISEA J173416.72+731801.4 type=nan z=nan]
pfac1084 1652290961202183936 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173430.27+730007.6 type=nan z=nan]
pfac1084 1652551201860297472 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173502.59+732806.1 type=nan z=nan]
pfac1084 1652568798342210688 disp=KNOWN-QSO/AGN SIMBAD[[VV2000] J173456.1+734003 type=QSO z=1.1207] NED[WISEA J173454.63+733955.3 type=nan z=nan]
pfac1084 1652292271166756480 disp=UNCATALOGUED-CANDIDATE SIMBAD[no match within 10as] NED[no match within 10as]
pfac1084 1652297695710229248 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173658.50+725125.8 type=nan z=nan]
pfac1084 1652293469462393344 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173742.40+724809.8 type=nan z=nan]
pfac1084 1652557116031732608 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173520.37+733913.0 type=nan z=nan]
pfac1084 1652387653801318272 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173710.14+733246.5 type=nan z=nan]
pfac1084 1652576116965622016 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173644.47+733557.1 type=nan z=nan]
pfac1084 1651540407076829568 disp=KNOWN-QSO/AGN SIMBAD[Gaia DR3 1651540407076829568 type=AGN z=0.7288] NED[WISEA J173908.36+724509.1 type=nan z=nan]
pfac1084 1651542129360844672 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173801.29+724533.8 type=nan z=nan]
pfac1084 1651501516148698752 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173651.74+723145.5 type=nan z=nan]
pfac1084 1652366518267154432 disp=UNCATALOGUED-CANDIDATE SIMBAD[no match within 10as] NED[no match within 10as]
pfac1084 1652319548504217984 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173958.81+731636.0 type=nan z=nan]
pfac1084 1652370778874743808 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173855.19+732303.4 type=nan z=nan]
pfac1084 1652371534789057280 disp=KNOWN-OTHER<=2as SIMBAD[NVSS J173902+732429 type=Rad z=nan] NED[WISEA J173901.56+732438.8 type=nan z=nan]
pfac1084 1652316353049098496 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173815.65+730913.8 type=nan z=nan]
pfac1084 1652389470572471552 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173844.30+733729.5 type=nan z=nan]
pfac1084 1652300341410720256 disp=KNOWN-QSO/AGN SIMBAD[6C 174029+730211 type=BLL z=nan] NED[WISEA J173922.44+730040.7 type=QSO z=nan]
pfac1084 1651526255162187008 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J173935.92+723719.8 type=nan z=nan]
pfac1084 1651523094064523392 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J174017.22+723456.6 type=nan z=nan]
pfac1084 1652320789751690880 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J174024.76+731054.0 type=nan z=nan]
pfac1084 1652325428316391424 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J174106.17+731916.9 type=nan z=nan]
pfac1084 1652394525749831040 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J174006.33+733651.8 type=nan z=nan]
pfac1084 1652390883616744576 disp=KNOWN-OTHER<=2as SIMBAD[no match within 10as] NED[WISEA J174058.29+733428.5 
```

## Not checked / failed

- Per-field TAP tiles that timed out are recorded in raw/tap_log.txt (in tables_bundle.txt) as NOT CHECKED for that tile; fields with no cache contribute no counts.
- Roman epoch variability is reported only where a ready per-epoch product exists (agnexpoch 1062); otherwise NOT CHECKED (see epoch_var_note per row). No pixel/latent test is run: no single-epoch claim is made and masters are multi-exposure stacks.
- activeast is the published-mover comae sample on disk (not variable AGN); it is checked and expected null. The variable-AGN deep-field product checked here is agnexpoch (1062).
- No redshift is measured; catalogue redshifts in disposition strings are provenance only.

