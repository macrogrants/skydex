---
id: "skyhunt-g194-g113"
name: "Skyhunt G194 and G113"
batch_count: 2
short_description: "Two asteroid candidates each connect 11 nights. Both orbits predict every omitted season within 0.56″."
claim: "Two candidate main-belt linkages fit 76 archival positions with radial RMS residuals of 0.231 and 0.178 arcseconds."
claim_type: "link"
uat: ["Main belt asteroids"]
kind: "Main-belt asteroid candidates"
moving: true
discoverer: "David Hodge (@davidhodge)"
github: ["davidhodge"]
discovered_date: "2026-12-19"
viewer: "solar-orbit"
coords: {"ra_deg":127.1971,"dec_deg":30.671055555555558,"epoch_mjd":57020.560450000004}
identifiers: ["DkU71c","P10hdkj","P10iEh6","P10v7oc","C1NY6G2","C52MJV2","P11fETp","P11IPYg","C0JH7A5","P22315B","CCEUQH2","JKu189","P22mymu","C1EKDQ5","C1EKJ75","0ad303","0bbe09","0d4601","P10bH7K","P10nh8E","P111PxH","P112rka","P11jY1i","W015156","P21QH1b","P228pi1","P129Aen","P12nNJ4","P12owHn"]
summary_rows: [{"label":"Proposed links","value":"2"},{"label":"G194","value":"45 positions over 11 nights"},{"label":"G113","value":"31 positions over 11 nights"},{"label":"Outside both fits","value":"23 survey positions"}]
viewer_data: {"el":{"label":"G194","a":3.0159725259835084,"e":0.08524081293568674,"i":11.356871768854205,"node":72.23016068842509,"peri":60.99610515142575,"M0":51.66650019916028,"epoch":2459293.889167078,"n":0.1881754669465181},"orbits":[{"label":"G194","a":3.0159725259835084,"e":0.08524081293568674,"i":11.356871768854205,"node":72.23016068842509,"peri":60.99610515142575,"M0":51.66650019916028,"epoch":2459293.889167078,"n":0.1881754669465181},{"label":"G113","a":3.143742930712279,"e":0.09538718080529664,"i":11.020201287212842,"node":122.51572599168264,"peri":135.2765618502911,"M0":1.9219533460722005,"epoch":2459021.8447089107,"n":0.17682087493165}],"obs_jd":[2457021.06045,2457021.07228,2457021.08404,2457021.09586,2457049.96288,2457049.97511,2457049.98729,2457049.9994799998,2459293.901488,2459293.906632,2459293.911778,2459293.916918,2459322.92703,2459322.94214,2459322.95754,2459322.97298,2460195.9033,2460195.9151480002,2460195.926965,2460195.938769,2460207.841977,2460207.847502,2460207.853004,2460207.858506,2460647.838168,2460647.849624,2460647.86109,2460647.872666,2460648.780559,2460648.78569,2460648.790812,2460648.795975,2460970.104796,2460970.116064,2460970.120768,2460970.127342,2460970.132026,2460970.13859,2461109.892181,2461109.905037,2461109.917935,2461153.671119,2461153.676727,2461153.682316,2461153.687901]}
reproduce: {"command":"cd findings/code/skyhunt-g194-g113 && python reproduce.py","files":[{"path":"findings/code/skyhunt-g194-g113/catalog.json","label":"Orbits, tracklet IDs and fit selections"},{"path":"findings/code/skyhunt-g194-g113/REPRODUCE.md","label":"Data sources and verification steps"},{"path":"findings/code/skyhunt-g194-g113/reproduce.py","label":"Reproduce fits and omissions"}]}
credit: {"observed_by":"Apache Point (705), Pan-STARRS (F51 and F52), Mt. Lemmon Survey (G96), Kitt Peak–Bok (V00), Subaru Telescope (T09), Spacewatch II (291) and WFST at Lenghu (O18).","measured_by":"The original survey teams for all astrometry.","found_by":"David Hodge (@davidhodge) with Skyhunt and OpenAI Codex. Credit is for proposing these links. Discovery priority is unknown."}
data: {"survey":"Minor Planet Center Isolated Tracklet File","release":"MPC ITF checked 2026-12-19 UTC","usage_rules":"Public survey measurements referenced by tracklet. Fetch the data from the MPC."}
known_check: {"date":"2026-12-19","sources":["MPCORB","MPC ITF","MPC obs_sbn via LIneA","Skydex"],"result":"No match flagged by the nominal orbit search. All 99 survey observations were isolated in the mirror. No matching tracklet identifier found in the Skydex findings reviewed. Pending submissions and uncertain orbits remain possible."}
reported_to: "MPC identification service, 2026-12-19 05:06 UTC. Receipt acknowledged for both proposed links. Decisions pending."
---

## Plain-language summary

Two sets of observations may each trace a single asteroid. One proposed orbit predicts where the asteroid appeared on three nights in 2005 even when fitted using only the later observations.

## Introduction

A survey may record a moving point several times in one night without recovering it on another night. The question here is whether one orbit explains the motion across many years.

## Methods

Skyhunt searched the [Minor Planet Center Isolated Tracklet File](https://minorplanetcenter.net/iau/ITF/itf.txt.gz). For each proposed link we selected 11 nights across five observing seasons, with at least two nights per season. We refitted the astrometry with ASSIST and REBOUND. We then removed each season in turn, refitted the remaining four seasons and predicted the missing positions.

## Results

G194 fits 45 positions from December 2014 through April 2026 with a radial RMS residual of 0.231″. The largest error across the five omitted seasons was 0.558″. Three additional Spacewatch II positions from November 30, 2003 lie within 0.492″ of prediction. They are among 14 positions excluded from the proposal.

G113 fits 31 positions from October 2005 through July 2026 with a radial RMS residual of 0.178″. The largest error across the five omitted seasons was 0.535″. With the entire 2005 season removed, all six positions on its three nights fall within 0.219″ of prediction. Nine other positions were excluded from the proposal.

## Discussion

The search used archival observations to select the candidates. The season checks measure internal consistency. Telescope coverage also matters, especially for G113, where 22 of the 31 positions come from Pan-STARRS. We have no independent image confirmation for either proposal.

We found no match in our nominal [MPCORB](https://minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz) screen of 1,601,563 orbits. Uncertain known orbits, pending submissions and catalog lag remain possible. The MPC acknowledged receipt of both proposed links. Their identities and discovery priority remain unresolved.
