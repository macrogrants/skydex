---
parent: sdss-j123646-434917-white-dwarf-dimmed-15pct
id: 2012-dimming
title: SDSS J1236+4349 also dimmed in 2012, more deeply than in 2018
kind: follow-up
author: Haden Wasserbaech (@spartanhaden)
date: '2026-12-17'
summary: Pan-STARRS and PTF, two ground surveys, have this white dwarf 0.33 to 0.64 mag below normal on 16 of 17 nights from 15 January to 29 May 2012, six years before the 2018 dimming in the parent entry. It was normal in g and i in March 2011 and again by March 2013.
reproduce:
  command: cd findings/followups/sdss-j123646-434917-white-dwarf-dimmed-15pct/code/2012-dimming/ && uv run --with numpy --with pandas --with matplotlib python make_figure.py
  files:
  - path: findings/followups/sdss-j123646-434917-white-dwarf-dimmed-15pct/code/2012-dimming/README.md
    label: What each file is
  - path: findings/followups/sdss-j123646-434917-white-dwarf-dimmed-15pct/code/2012-dimming/epochs.csv
    label: All measurements plotted
  - path: findings/followups/sdss-j123646-434917-white-dwarf-dimmed-15pct/code/2012-dimming/numbers.json
    label: Quoted numbers
  - path: findings/followups/sdss-j123646-434917-white-dwarf-dimmed-15pct/code/2012-dimming/make_figure.py
    label: Makes the figure
  - path: findings/followups/sdss-j123646-434917-white-dwarf-dimmed-15pct/code/2012-dimming/assemble.py
    label: How the table was made (needs the raw data)
  data_inputs: Pan-STARRS1 DR2 detections (MAST); PTF light-curve table (IRSA); Gaia DR4 epoch photometry
images:
  figure: findings/followups/sdss-j123646-434917-white-dwarf-dimmed-15pct/assets/2012-dimming/figure.webp
  figure_caption: 'Change in brightness against time, fainter downwards. Top: 2009 to 2020 in PTF (orange), Pan-STARRS (green) and Gaia DR4 (blue). Bottom: the 2012 event, night by night.'
evidence:
- label: Pan-STARRS
  value: 0.59 ± 0.11 mag faint (z, 2012-01-15) and 0.64 ± 0.05 (i, 2012-02-11)
- label: PTF
  value: 0.33 to 0.62 mag faint in R on 14 of 15 nights, 2012-03-31 to 2012-05-29
- label: Duration
  value: at least 135 days; start and end not observed
---

## Findings
- **Pan-STARRS** has the star 0.59 ± 0.11 mag fainter than normal in z on 15 January 2012 and 0.64 ± 0.05 fainter in i on 11 February 2012 (two detections each night, in agreement), while 44 and 18 stars of similar brightness on the same exposures scatter by 0.10 and 0.04.
- **PTF** then has it 0.33 to 0.62 mag fainter in R on 14 of 15 nights from 31 March to 29 May 2012 (median 0.43) than on its 11 nights of 2009-2010. 32 comparison stars treated the same way change by 0.07 (robust scatter); one erratic star changes by as much as the target.
- **Before and after:** Pan-STARRS has the star at its normal level in g and i on 11-13 March 2011 (r reads 0.12 faint that week) and in g, r and i from 29 March 2013 on. So it was faint for at least 135 days; when the event began and ended is not observed.
- **Against 2018:** the event in the parent entry was 0.16 to 0.19 mag deep, so 2012 was deeper, and it lasted longer than the 43 days demonstrated for 2018.
- **Not claimed:** a cause, a recurrence time (two events of different depth), or a colour (the bands were taken weeks apart).

Credit: the star and its 2018 dimming are Varun Mathur's finding. The 2012 event was measured by Haden Wasserbaech, working with Claude AI agents. Data: Pan-STARRS1 DR2 (Chambers et al. 2016; Flewelling et al. 2016; MAST), Palomar Transient Factory (Law et al. 2009; Rau et al. 2009; IRSA, doi:10.26131/IRSA647), Gaia DR4 (ESA/Gaia/DPAC).
