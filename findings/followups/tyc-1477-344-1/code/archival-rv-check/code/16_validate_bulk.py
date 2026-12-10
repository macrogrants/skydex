"""Validate the bulk-repository route: the epoch RVs it returns for HD 241325 and TYC 5538-1204-1 must equal those the parents published (from DataLink)."""
import csv, json, numpy as np
R=__import__("orbit").REPO_CODE; B="../out/gaia_bulk/"
def load(name):
    rows=list(csv.DictReader(open(B+name+"_rvs_epoch_parameters_single.csv")))
    return rows
b=load("hd-241325"); p={r["transit_id"]:r for r in csv.DictReader(open(R+"hd-241325/plot-epoch-rv.csv"))}
d=[(float(r["radial_velocity"])-float(p[r["transit_id"]]["rv_kms"]),float(r["obs_time_rv"])-float(p[r["transit_id"]]["t_days_from_J2010_TCB"]),float(r["radial_velocity_error"])-float(p[r["transit_id"]]["rv_err_kms"])) for r in b if r["transit_id"] in p]
print("HD 241325: bulk rows %d, matched by transit_id %d of %d; max |dRV| %.4f km/s, max |dt| %.6f d, max |derr| %.4f"%(len(b),len(d),len(p),max(abs(x[0]) for x in d),max(abs(x[1]) for x in d),max(abs(x[2]) for x in d)))
b=load("tyc-5538-1204-1"); q=json.load(open(R+"tyc-5538-1204-1/results.json"))["rv_epochs"]
bt=np.array([float(r["obs_time_rv"]) for r in b]); bv=np.array([float(r["radial_velocity"]) for r in b]); o=np.argsort(bt)
pt=np.array(q["obs_time_tcb_days_j2010"]); pv=np.array(q["radial_velocity_kms"]); o2=np.argsort(pt)
print("TYC 5538: bulk rows %d, parent %d; max |dt| %.4f d, max |dRV| %.4f km/s; validity flags:"%(len(b),len(pt),np.max(np.abs(bt[o]-pt[o2])),np.max(np.abs(bv[o]-pv[o2]))),sorted(set(r["rv_validity_flag"] for r in b)))
for n in ("gaia-bh-4041396","tyc-1477-344-1","gaia-dr4-5805568321200905728","desi-2305843022006328308"):
    b=load(n); print(n,"rows",len(b),"valid flags:",{k:sum(1 for r in b if r["rv_validity_flag"]==k) for k in set(r["rv_validity_flag"] for r in b)},"invalid reasons:",sorted(set(r["rv_invalid_reason"] for r in b)))
