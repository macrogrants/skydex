"""TYC 1477-344-1: assemble every public RV epoch and compare with the Gaia DR4 RVS statistics the parent quotes.
No orbit is fitted (the parent has none)."""
import json, csv, os, zipfile, io, glob, numpy as np
OUT="../out"; SID="1234430539252391168"
JD_J2010=2455197.5
def yr(jd): return 2000.0+(jd-2451545.0)/365.25
ep=[]
# --- SDSS-V APOGEE (DR19 apred 1.3; DR20 apred 1.5 gives 35.588)
a=json.load(open(f"{OUT}/sdss/tyc1477_dr19_skyserver_allvisit.json"))["rows"][0]
s20=json.load(open(f"{OUT}/sdss/tyc1477_DR20_pipe_apogee_59926302_obstype_star.json"))
ep.append(dict(source="SDSS-V APOGEE DR19 (apo25m, plate 10089, fibre 141)",jd=float(a["JD"]),rv=float(a["VRAD"]),err=float(a["VRELERR"]),snr=float(a["SNR"]),
               note=f"visit STARFLAG={a['STARFLAG']}, star-level flag RV_SUSPECT, N_COMPONENTS={a['N_COMPONENTS']}; DR20 reprocessing: {s20['vrad']:.3f}+/-{s20['verr']:.3f}",used_by_parent="no"))
# --- LAMOST DR10 v2.0 LRS (the parent used the DR7 values of the same two spectra)
for r in json.load(open(f"{OUT}/lamost/tyc-1477-344-1_dr10_v2.0_LRS_r3.json")):
    ep.append(dict(source=f"LAMOST DR10 v2.0 LRS obsid {r['obsid']}",jd=float(r["lmjd"])+2400000.5-0.5+0.3,rv=float(r["rv"]),err=float(r["rv_err"]),snr=float(r["snrr"]),
                   note=f"obsdate {r['obsdate']} (time of night not in catalogue; JD good to ~0.3 d); fibermask {r['fibermask']}",used_by_parent="yes (DR7 values)"))
# --- LAMOST MRS single visit, S/N < 3
m=[r for r in json.load(open(f"{OUT}/lamost/tyc-1477-344-1_dr10_v2.0_MRS_r3.json")) if r["coadd"]=="1" and r["band"]=="B"][0]
ep.append(dict(source=f"LAMOST DR10 v2.0 MRS obsid {m['obsid']} (coadd)",jd=float(m["lmjd"])+2400000.5-0.5+0.3,rv=float(m["rv_br1"]),err=float(m["rv_br1_err"]),snr=float(m["snr"]),
               note=f"NOT A STELLAR RV: S/N {m['snr']} on a G=10.4 star; Moon {m['moon_angle']} deg away, lunar day {m['lunardate']}; rv_br0={m['rv_br0']}, rv_b1={m['rv_b1']}",used_by_parent="rejected (S/N<10)"))
ep.sort(key=lambda e:e["jd"])
for e in ep: e["year"]=round(yr(e["jd"]),3)
# --- Gaia DR4 catalogue statistics
g=[r for r in json.load(open(f"{OUT}/gaia_tap/dr4_all_source_rvs.json"))["rows"] if r["source_id"]==SID][0]
G={k:float(g[k]) for k in ("radial_velocity_single","radial_velocity_single_error","rv_nb_transits","rv_min_robust","rv_max_robust","rv_amplitude_robust","rv_median_robust","rv_mean_robust","rv_std_dev_robust","rv_interquartile_range_robust","rv_pc05_robust","rv_pc95_robust","rv_mean_of_errors_robust","rv_skewness","rv_time_duration","rv_renormalised_gof")}
tr=[r for r in json.load(open(f"{OUT}/gaia_tap/dr4_rvs_transit_description.json"))["rows"] if r["source_id"]==SID]
OBMT_TO_J2010=1396.8426   # days; calibrated on the 20 HD 241325 transits whose TCB times the parent publishes (scatter 0.003 d)
tt=sorted(np.mean([int(x) for x in r["ccd_obs_times"].strip("()").split(",")])/1e9/86400+OBMT_TO_J2010+JD_J2010 for r in tr)
res=dict(gaia_dr4=G,gaia_rvs_transits_listed=len(tr),gaia_rvs_first_jd=tt[0],gaia_rvs_last_jd=tt[-1],gaia_rvs_first_year=yr(tt[0]),gaia_rvs_last_year=yr(tt[-1]))
ap=ep[[i for i,e in enumerate(ep) if "APOGEE" in e["source"]][0]]
res["apogee_minus_gaia_median"]=ap["rv"]-G["rv_median_robust"]
res["apogee_within_gaia_robust_range"]=bool(G["rv_min_robust"]<=ap["rv"]<=G["rv_max_robust"])
res["apogee_years_after_last_gaia_rvs_transit"]=(ap["jd"]-tt[-1])/365.25
res["apogee_depth_below_gaia_max_kms"]=G["rv_max_robust"]-ap["rv"]
# LAMOST LRS: literature zero-point offset (LAMOST LRS reads low by about 4.5-5 km/s: Anguiano+2018, Tsantaki+2022)
for e in ep:
    if "LRS" in e["source"]:
        e["rv_plus_4p7_zeropoint"]=round(e["rv"]+4.7,2); e["delta_vs_gaia_median_sigma"]=round((e["rv"]+4.7-G["rv_median_robust"])/np.hypot(e["err"],1.0),2)
# Moonlight test for the MRS epoch: scattered sunlight has ~0 geocentric velocity, so after the barycentric correction it appears at RV ~ BC.
bc=float(a["BC"])   # APOGEE barycentric correction on 2023-05-26; the LAMOST MRS visit is 2018-05-27, same Earth orbital phase to ~1 day
res["moonlight_test"]=dict(bc_same_calendar_date_kms=bc,bc_uncertainty_kms=1.5,lamost_mrs_rv_br1=float(m["rv_br1"]),lamost_mrs_rv_br1_err=float(m["rv_br1_err"]),
     sigma_from_moonlight=(float(m["rv_br1"])-bc)/np.hypot(float(m["rv_br1_err"]),1.5),sigma_from_gaia_min=(float(m["rv_br1"])-G["rv_min_robust"])/float(m["rv_br1_err"]),
     rv_br0=float(m["rv_br0"]),sigma_from_moonlight_br0=(float(m["rv_br0"])-bc)/np.hypot(float(m["rv_br0_err"]),1.5))
# --- Gaia DR4 epoch RVs, if the data server delivered them
z=glob.glob(f"{OUT}/gaia_epoch/EPOCH_PARAMETERS_RVS_SINGLE_{SID}.zip")
res["gaia_epoch_rvs_retrieved"]=bool(z)
json.dump(dict(epochs=ep,summary=res),open(f"{OUT}/tyc1477_result.json","w"),indent=1)
w=csv.DictWriter(open(f"{OUT}/tyc1477_rv_epochs.csv","w",newline=""),fieldnames=["source","jd","year","rv","err","snr","used_by_parent","rv_plus_4p7_zeropoint","delta_vs_gaia_median_sigma","note"]); w.writeheader(); w.writerows(ep)
for e in ep: print(e)
print(json.dumps(res,indent=1))
