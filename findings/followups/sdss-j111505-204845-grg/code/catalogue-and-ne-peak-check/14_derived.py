"""Derived comparison numbers quoted in followup.md (no new data): offsets of the LoTSS-DR3 NE Gaussian from the two galaxies,
photo-z pulls relative to the host redshift, and what the VLASS 1.2 limit means as a core fraction."""
import json, csv, numpy as np
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
out = {}
g = Table.read("tables/lotss_dr3_gaussians.csv"); g = g[g["source_name"] == "ILTJ111510.54+205004.9"][0]
G = SkyCoord(g["ra"]*u.deg, g["dec"]*u.deg)
A = SkyCoord(168.7938003732498*u.deg, 20.83534368834301*u.deg); B = SkyCoord(168.7921111137939*u.deg, 20.83472503623826*u.deg)
# e_ra / e_dec are in the catalogue's units: detect arcsec vs deg
era, ede = float(g["e_ra"]), float(g["e_dec"])
out["lotss_NE_gaussian"] = dict(name=str(g["source_name"]), ra=float(g["ra"]), dec=float(g["dec"]), e_ra_catalogue=era, e_dec_catalogue=ede, total_flux_mJy=float(g["total_flux"]), peak_flux_mJy_beam=float(g["peak_flux"]),
                                majax_arcsec=float(g["majax"]), minax_arcsec=float(g["minax"]), pa_deg=float(g["pa"]), dc_maj_arcsec=float(g["dc_maj"]), dc_min_arcsec=float(g["dc_min"]),
                                sep_galA_arcsec=round(float(G.separation(A).arcsec), 2), sep_galB_arcsec=round(float(G.separation(B).arcsec), 2), pa_to_galA_deg=round(float(G.position_angle(A).deg), 1), pa_to_galB_deg=round(float(G.position_angle(B).deg), 1))
out["galA_galB_separation_arcsec"] = round(float(A.separation(B).arcsec), 2)
pz = []
for dr in ["ls_dr9", "ls_dr10", "ls_dr11"]:
    t = Table.read(f"tables/{dr}_tractor_photoz_NE.csv")
    for nm, c in [("A", A), ("B", B)]:
        s = SkyCoord(np.array(t["ra"])*u.deg, np.array(t["dec"])*u.deg).separation(c).arcsec; r = t[int(np.argmin(s))]
        assert s.min() < 0.3
        pz.append(dict(galaxy=nm, source=dr + ".photo_z", id=str(r[t.colnames[0]]), mag_r=round(float(r["mag_r"]), 2), mag_z=round(float(r["mag_z"]), 2), type=str(r["type"]), z_phot_mean=round(float(r["z_phot_mean"]), 3), z_phot_std=round(float(r["z_phot_std"]), 3),
                       z_phot_l68=round(float(r["z_phot_l68"]), 3), z_phot_u68=round(float(r["z_phot_u68"]), 3), z_phot_l95=round(float(r["z_phot_l95"]), 3), z_phot_u95=round(float(r["z_phot_u95"]), 3), z_spec=float(r["z_spec"]),
                       pull_vs_host=round((float(r["z_phot_mean"]) - HOST_Z)/float(r["z_phot_std"]), 2), host_z_inside_68=bool(r["z_phot_l68"] <= HOST_Z <= r["z_phot_u68"]), host_z_inside_95=bool(r["z_phot_l95"] <= HOST_Z <= r["z_phot_u95"])))
t = Table.read("tables/sdss_dr17_photoobj_NE.csv")
for nm, oid in [("A", 1237667733965373744), ("B", 1237667733965373743)]:
    r = t[t["objID"] == oid][0]
    pz.append(dict(galaxy=nm, source="SDSS DR17 Photoz", id=str(oid), mag_r=round(float(r["modelMag_r"]), 2), z_phot_mean=float(r["photoz"]), z_phot_std=float(r["photozErr"]), photoErrorClass=int(r["photoErrorClass"]), nnCount=int(r["nnCount"]),
                   pull_vs_host=round((float(r["photoz"]) - HOST_Z)/float(r["photozErr"]), 2)))
out["photo_z"] = pz
keys = []; [keys.append(k) for r in pz for k in r if k not in keys]
with open("tables/ne_galaxies_photoz.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in pz]
# core-fraction reading of the VLASS limit (NVSS catalogue fluxes, VIII/65: 111509+204957 S1.4=5.1+-0.4 mJy; 111504+204818 S1.4=20.9+-1.1 mJy)
rc = {r["target"][:8] + "|" + r["image"]: r for r in csv.DictReader(open("tables/radio_core_check.csv")) if r.get("value_at_position_mJy")}
lim = float(rc["galaxy A|vlass1.2_legacyviewer.fits"]["limit_3sigma_mJy"]); core = float(rc["host (po|vlass1.2_legacyviewer.fits"]["value_at_position_mJy"])
cf = {}
for a in (-0.7, -1.0):
    ne3 = 5.1*(3000/1400)**a; tot3 = (5.1 + 20.9)*(3000/1400)**a
    cf[f"alpha_{a}"] = dict(NE_component_3GHz_extrapolated_mJy=round(ne3, 2), vlass_3sigma_limit_over_NE=round(lim/ne3, 2), whole_source_3GHz_extrapolated_mJy=round(tot3, 2), host_core_over_whole_source=round(core/tot3, 3),
                            core_at_host_fraction_of_NE_mJy=round(core/tot3*ne3, 3))
out["vlass1p2_core_fraction"] = dict(limit_3sigma_mJy=lim, host_core_vlass1p2_mJy=core, by_alpha=cf)
json.dump(out, open("tables/derived.json", "w"), indent=1); print(json.dumps(out, indent=1))
