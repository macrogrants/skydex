---
parent: ngc-3621-hsc-44261340-fade
id: siding-spring-frame-index
title: "Caltech lists 326 Siding Spring frame IDs for HSC 44261340, including 205 in the likely optical fading window"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-20"
summary: "Caltech’s frame index and the Minor Planet Center pointing list each cover 53 dates from June 2004 to April 2009. Only 49 match. The attached filenames can guide an outburst search. The star’s brightness on those dates remains unknown."
evidence:
  - label: "Siding Spring field S33072"
    value: "326 frame IDs, 323 distinct timestamps and 83 UTC dates from 21 February 2005 to 6 July 2013."
  - label: "10 June 2004 to 25 April 2009"
    value: "205 IDs at 202 distinct times. Caltech’s partial catalog of nearby sources contains measurements at 160 of those times."
  - label: "16 February 2008"
    value: "Four 40-second frames one day after the first tentative ESO evidence of optical fading."
images:
  figure: findings/followups/ngc-3621-hsc-44261340-fade/assets/siding-spring-frame-index/coverage.webp
  figure_caption: "Each mark represents a UTC date in the Siding Spring records. The two columns count dates per year. The triangle and diamond in March 2006 fall one day apart."
reproduce:
  command: "python3 findings/followups/ngc-3621-hsc-44261340-fade/code/siding-spring-frame-index/audit.py"
  data_inputs: "Python 3.9+ and the attached tables, including James Guillochon’s existing E12 pointing list. The optional live check uses Caltech’s public coverage service."
  files:
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/siding-spring-frame-index/frames.csv
      label: "All 326 frame IDs and filenames, with 23 entries flagged for a first search"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/siding-spring-frame-index/dates.csv
      label: "Daily comparison with the Minor Planet Center records"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/siding-spring-frame-index/README.md
      label: "Archive links, download workaround, selection and limitations"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/siding-spring-frame-index/audit.py
      label: "Reproduce the counts offline or check the live frame index"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/siding-spring-frame-index/field_times.csv
      label: "Timestamps and row counts from the partial Photcat result"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/siding-spring-frame-index/timeline.py
      label: "Rebuild the coverage figure"
---

## Finding the frames

[James Guillochon’s search](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-catalina-crts-2007-2016) identified 94 nights when Siding Spring pointed at the field. I used the [Caltech coverage table](http://nunuku.caltech.edu/cgi-bin/getcsssiap.cgi?RA=169.553735&Dec=-32.828286&Rad=0.1&.submit=Submit) to find individual filenames for an outburst search at the position reported by Craig Vander Galien.

Leaving the CSV box unchecked returned the frame list directly. The generated CSV link gave a 404 error. Opening the same result path on the query host, `nunuku.caltech.edu`, returned all 326 rows in the HTML table.

## Comparing the dates

Caltech and the Minor Planet Center (MPC) agree on 79 dates. The MPC has 15 dates missing from Caltech, including all ten in 2004. Four dates appear only at Caltech (21 February and 16 April 2005, 12 March 2006 and 9 March 2008). The MPC lists 11 March 2006, so the two March 2006 dates could refer to one visit.

I used the [last bright Spitzer visit](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faded-by-april-2011) and the [April 2009 ESO evidence for fading](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-archive-sweep-2004-2013) to prioritize frames. Three pairs of IDs share timestamps on 12 March 2005. I counted each time once.

## Where to look first

The `pilot` column in `frames.csv` marks 23 frames around the February 2008 and April 2009 ESO observations. All 23 times appear in nearby-source photometry, including the four frames on 9 March 2008 absent from the MPC list.

The photometry query stopped at its row limit after 2,999 measurements. The closest was about 25″ from the target. The separate query for detections without a catalog match returned an incomplete page. I could not retrieve the Siding Spring images, so this check gives no outburst limit. Measuring the original pixels against a later reference image would test for a transient.

## Credits

The Catalina surveys and Caltech supplied the frame and photometry records. OpenAI Codex queried the archives and prepared the comparison, code, figure and text.
