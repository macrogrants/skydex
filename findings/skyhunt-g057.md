---
id: "skyhunt-g057"
name: "Skyhunt G057"
short_description: "One proposed asteroid orbit connects 12 nights over nearly 13 years and predicts both nights in 2026."
claim: "A candidate main-belt linkage fits 44 archival positions with a radial RMS of 0.187″. Every omitted season is predicted within 0.457″."
claim_type: "link"
uat: ["Main belt asteroids"]
kind: "Main-belt asteroid candidate"
moving: true
discoverer: "David Hodge (@davidhodge)"
github: ["davidhodge"]
discovered_date: "2026-12-19"
viewer: "solar-orbit"
coords: {"ra_deg":349.00722916666666,"dec_deg":2.611563888888889,"epoch_mjd":56519.49806}
identifiers: ["TEBC03F","P1084en","P108mpt","P10hzQs","P10NnNF","P10OzMl","P21sfll","P21sCM5","P11Joow","C9HPKX2","C0JAYL5","C10DPJ5","P125VfK","P12nG1m","P12onPt"]
summary_rows: [{"label":"Proposed link","value":"44 positions over 12 nights"},{"label":"Observing span","value":"2013 to 2026"},{"label":"Fit RMS","value":"0.187″"},{"label":"Outside the fit","value":"11 positions"}]
viewer_data: {"el":{"label":"G057","a":2.2269661760814863,"e":0.07800579616866689,"i":4.3210512859110395,"node":275.1807844763381,"peri":338.4977393325581,"M0":75.82327306281218,"epoch":2456519.990384713,"n":0.2965743878003195},"obs_jd":[2456519.99806,2456520.01361,2456520.02918,2456520.04472,2456538.92134,2456538.93622,2456538.95112,2456538.96601,2458604.93034,2458604.94264,2458604.95491,2458604.96718,2458636.81223,2458636.82331,2458636.83439,2458636.84546,2459641.972751,2459641.985117,2459641.997475,2459649.84222,2459649.85425,2459649.866406,2459649.878513,2460200.888975,2460200.901891,2460200.914775,2460200.927726,2460206.819182,2460206.824686,2460206.830184,2460206.835682,2460693.903057,2460693.908674,2460693.914279,2460693.919886,2460697.859589,2460697.87278,2460697.886039,2461212.990294,2461213.013913,2461213.029683,2461236.884932,2461236.892771,2461236.896696]}
reproduce: {"command":"cd findings/code/skyhunt-g057 && python reproduce.py","files":[{"path":"findings/code/skyhunt-g057/catalog.json","label":"Orbit and tracklet selection"},{"path":"findings/code/skyhunt-g057/REPRODUCE.md","label":"Data sources and verification steps"},{"path":"findings/code/skyhunt-g057/reproduce.py","label":"Reproduce orbit and season tests"}]}
credit: {"observed_by":"Pan-STARRS (F51 and F52), Kitt Peak–Bok (V00) and Mt. Lemmon Survey (G96, comparison only).","measured_by":"The original survey teams.","found_by":"David Hodge (@davidhodge) with Skyhunt and OpenAI Codex. Credit is for the proposed linkage. Discovery priority is unresolved."}
data: {"survey":"Minor Planet Center Isolated Tracklet File","release":"MPC ITF checked 2026-12-21 UTC","usage_rules":"Public observations referenced by survey identifiers. Retrieve measurements from the MPC."}
known_check: {"date":"2026-12-21","sources":["MPCORB","MPC ITF","MPC obs_sbn via LIneA","Skydex"],"result":"No nominal orbit match flagged. All 55 measurements were isolated in the mirror. No submitted tracklet label found in the Skydex findings reviewed. Pending submissions and uncertain matches remain possible."}
reported_to: "MPC identification service, 2026-12-21 00:50 UTC. Receipt acknowledged. Decision pending."
---

## Plain-language summary

A faint moving object recorded in 2013 may have returned to survey images five more times over nearly thirteen years. An orbit fitted without either night in 2026 predicts all six positions that year to within 0.27 arcseconds.

## Introduction

A survey can follow a point of light across the sky for an hour and still lose track of it by the next night. The [Minor Planet Center Isolated Tracklet File](https://minorplanetcenter.net/iau/ITF/itf.txt.gz) preserves these short sequences, or tracklets, for later identification.

## Methods

Skyhunt linked twelve tracklets from Pan-STARRS and Kitt Peak, two nights in each of six observing seasons. We fitted a single orbit with ASSIST and REBOUND, then removed each season in turn and used the other five to predict the missing measurements. We also checked whether any nominal orbit in MPCORB explained the positions.

## Results

The 44 measurements from August 2013 through July 2026 fit a main-belt orbit with a semimajor axis of 2.227 au and a radial RMS residual of 0.187″. The largest error across all six season tests was 0.457″, in January 2025. Eleven additional positions outside the proposed link, including four from Mt. Lemmon in March 2012, lie within 0.574″ of prediction.

## Discussion

The survey data informed the initial selection and starting orbit, so these tests measure consistency after selection. Our screen found no match among 1,602,447 catalog entries, though uncertain orbits and pending identifications remain possible. The Minor Planet Center acknowledged receipt of the twelve-tracklet proposal and has yet to determine the identification or priority.
