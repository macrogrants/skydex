---
id: "skyhunt-g018-g013"
name: "Skyhunt G018 and G013"
batch_count: 2
short_description: "Two possible asteroids connect 21 nights of observations. Three older images show one moving as predicted."
claim: "Two candidate main-belt linkages fit 70 archival positions with radial RMS residuals of 0.147 and 0.225 arcseconds."
claim_type: "link"
uat: ["Main belt asteroids"]
kind: "Main-belt asteroid candidates"
moving: true
discoverer: "David Hodge (@davidhodge)"
github: ["davidhodge"]
discovered_date: "2026-12-15"
viewer: "solar-orbit"
coords: {"ra_deg":35.43566666666666,"dec_deg":0.9180277777777778,"epoch_mjd":53994.41646}
identifiers: ["0ea7ce","0ebdbe","0f3a3c","100c01","104673","UDA36C3","P10GRYx","P11kJe5","P21lWWA","P21CRKZ","P21D9cx","P22pRpQ","P12qpZG","TDA9859","P10dWoi","P10eEgE","P10oADN","P10GvSs","ZFAB22B","C3C48J2","C3DJDZ2","C08FA65","P21CQ8Z","C0FPJN5","P11RV6a","P22pRPW","X90727"]
summary_rows: [{"label":"Proposed links","value":"2"},{"label":"G018","value":"32 positions over 11 nights"},{"label":"G013","value":"38 positions over 10 nights"},{"label":"Outside both fits","value":"23 survey positions"}]
viewer_data: {"el":{"label":"G018","a":2.9497405356658515,"e":0.1456500034468826,"i":8.934986350237693,"node":126.07870021052355,"peri":313.0807175667573,"M0":299.7758360840729,"epoch":2459466.9867414897,"n":0.19454870726832496},"orbits":[{"label":"G018","a":2.9497405356658515,"e":0.1456500034468826,"i":8.934986350237693,"node":126.07870021052355,"peri":313.0807175667573,"M0":299.7758360840729,"epoch":2459466.9867414897,"n":0.19454870726832496},{"label":"G013","a":3.221285758772342,"e":0.12090665933314529,"i":10.889713899694584,"node":325.31712528968296,"peri":308.4998975384976,"M0":53.15716870588636,"epoch":2456891.9198387396,"n":0.17047480212107757}],"obs_jd":[2453994.91646,2453994.91729,2453995.94203,2453995.94286,2454000.87781,2454000.87865,2454009.8491,2454009.84992,2454010.85025,2454010.85109,2459466.99906,2459467.00981,2459467.02053,2459489.85745,2459489.86886,2459489.88025,2459489.89172,2459959.057509,2459959.070492,2459959.096389,2459966.9012660002,2459966.914878,2459966.928466,2459966.942167,2461294.962875,2461294.973772,2461294.984698,2461294.995615,2461303.977847,2461303.989218,2461304.00076,2461304.012071]}
reproduce: {"command":"cd findings/code/skyhunt-g018-g013 && python reproduce.py","files":[{"path":"findings/code/skyhunt-g018-g013/catalog.json","label":"Orbits, tracklet IDs and fit selections"},{"path":"findings/code/skyhunt-g018-g013/decam.json","label":"G018 DECam calibration and motion"},{"path":"findings/code/skyhunt-g018-g013/REPRODUCE.md","label":"Data sources and verification steps"},{"path":"findings/code/skyhunt-g018-g013/reproduce.py","label":"Reproduce fits and omissions"}]}
credit: {"observed_by":"Apache Point (705), Pan-STARRS (F51 and F52), Mt. Lemmon Survey (G96), Kitt Peak–Bok (V00), Purple Mountain Observatory, XuYi (D29) and CTIO DECam (W84).","measured_by":"Survey teams for all MPC positions. Archival DECam check by David Hodge with Codex, using Gaia DR3 and the NOIRLab Source Catalog.","found_by":"David Hodge (@davidhodge) with Skyhunt and OpenAI Codex. This credit refers to the linkage analysis. Discovery priority is unknown."}
data: {"survey":"Minor Planet Center ITF, NOIRLab DECam, Gaia DR3","release":"MPC ITF checked 2026-12-18 UTC, NSC DR2","usage_rules":"Public datasets. Survey measurements are referenced by tracklet. The archive check is separate."}
known_check: {"date":"2026-12-19","sources":["MPCORB","MPC ITF","MPC obs_sbn via LIneA","Skydex"],"result":"No match flagged by the nominal orbit search. All 93 survey observations were isolated in the mirror. No matching tracklet identifier found in the Skydex findings reviewed. Pending submissions and uncertain orbits remain possible."}
reported_to: "MPC identification service, 2026-12-19 00:13 UTC. Receipt acknowledged for both proposed links. Decisions pending."
---

## Plain-language summary

Two sets of observations that surveys reported separately may each trace one asteroid. Three images from 2016 show a faint source moving in the direction expected for the first candidate, G018.

## Introduction

A short series of positions from one night records motion across the sky. Linking these series across years can recover a much longer orbit, but a plausible fit can join unrelated objects.

## Methods

Skyhunt searched 237,709 overlapping fields in the [Minor Planet Center Isolated Tracklet File](https://minorplanetcenter.net/iau/ITF/itf.txt.gz). From 386 leads we examined 19 in detail, retaining only observing seasons with at least two nights for the proposed links. We refitted with ASSIST and REBOUND, then repeated each fit with one season removed.

## Results

For G018, 32 positions on 11 nights from 2006 to 2026 give a radial RMS residual of 0.147″. Three DECam exposures on 2016 October 1, outside that fit, show 2.164″ of motion in 239 seconds. The observed and predicted displacement vectors differ by 0.041″.

For G013, 38 positions on 10 nights from 2014 to 2026 give 0.225″ RMS. With both 2026 nights removed, all seven positions on those nights fall within 0.324″ of prediction. One Mt. Lemmon position in 2018 misses the full proposed fit by 0.742″.

## Discussion

The chief weakness is G018’s sensitivity to the 2023 season. Omitting that season gives a maximum error of 20.34″, within a broad modeled uncertainty. Eight additional positions from single-night seasons miss the proposed orbit by up to 0.973″. For G013 the corresponding maximum across 15 excluded positions is 0.496″.

The images and archival checks were selected with orbit guidance. Neither the fits nor the [MPCORB](https://minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz) check establishes novelty. The MPC acknowledged the two proposals. Further observations on distinct nights and the MPC’s assessment can test the links.
