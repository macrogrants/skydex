"""Fetch filter curves from live sources (nothing is typed in from memory).
 - Roman WFI effective areas per detector: RomanSpaceTelescope/roman-technical-information (GitHub), Roman_effarea_v8_SCAnn_20240301.ecsv
 - the same filters from the SVO Filter Profile Service (cross-check)
 - Euclid VIS/Y/J/H, VISTA Z/Y/J/H/Ks, DECam i/z/Y, WISE W1/W2, IRAC 1/2, HSC z/y, JWST NIRCam wide filters, 2MASS (SVO)
Output: work/ucd/filters/*.csv (wavelength in Angstrom, response), filters/README_sources.txt
"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import re
from astropy.table import Table
from astropy.io.votable import parse_single_table
F = W + "/filters"; os.makedirs(F + "/raw", exist_ok=True)
src = ["Fetched (UTC) " + time.strftime("%Y-%m-%d %H:%M", time.gmtime())]
RAWGH = "https://raw.githubusercontent.com/RomanSpaceTelescope/roman-technical-information/main/roman_technical_information/data/WideFieldInstrument/Imaging/"
acc = {}
for sca in range(1, 19):
    fn = F + "/raw/Roman_effarea_v8_SCA%02d_20240301.ecsv" % sca
    http_get(RAWGH + "EffectiveAreas/Roman_effarea_v8_SCA%02d_20240301.ecsv" % sca, fn, ctx="roman_effarea")
    t = pd.read_csv(fn, comment="#", skipinitialspace=True)      # the yaml header of these files does not parse as ECSV; the body is plain CSV
    if sca == 1: print(list(t.columns), len(t), t.Wave.min(), t.Wave.max())
    for c in t.columns[1:]:
        acc.setdefault(c, []).append(np.asarray(t[c], float))
    wl = np.asarray(t.Wave, float)
assert 0.3 < wl.min() < 0.6 and 2.0 < wl.max() < 3.0      # the header gives no unit; the range (0.4-2.6) identifies micron
wl_A = wl * 1e4
for c, v in acc.items():
    v = np.array(v); m = v.mean(0)
    pd.DataFrame({"wl_A": wl_A, "resp": m, "resp_min_sca": v.min(0), "resp_max_sca": v.max(0)}).to_csv(F + "/roman_%s.csv" % c.lower(), index=False)
src.append("roman_<filter>.csv: mean over 18 detectors of the effective area (m^2) in Roman_effarea_v8_SCAnn_20240301.ecsv, " + RAWGH + "EffectiveAreas/ (photon-counting response)")
http_get(RAWGH + "ZeroPoints/Roman_zeropoints_20240301.ecsv", F + "/raw/Roman_zeropoints_20240301.ecsv", ctx="roman_zp")
http_get(RAWGH + "FiltersSummary/filter_parameters.ecsv", F + "/raw/filter_parameters.ecsv", ctx="roman_fp")

SVO = "https://svo2.cab.inta-csic.es/theory/fps/fps.php"
ids = {"svo_roman_f062": "Roman/WFI.F062", "svo_roman_f087": "Roman/WFI.F087", "svo_roman_f106": "Roman/WFI.F106", "svo_roman_f129": "Roman/WFI.F129",
       "svo_roman_f146": "Roman/WFI.F146", "svo_roman_f158": "Roman/WFI.F158", "svo_roman_f184": "Roman/WFI.F184", "svo_roman_f213": "Roman/WFI.F213",
       "euclid_vis": "Euclid/VIS.vis", "euclid_y": "Euclid/NISP.Y", "euclid_j": "Euclid/NISP.J", "euclid_h": "Euclid/NISP.H",
       "vista_z": "Paranal/VISTA.Z", "vista_y": "Paranal/VISTA.Y", "vista_j": "Paranal/VISTA.J", "vista_h": "Paranal/VISTA.H", "vista_ks": "Paranal/VISTA.Ks",
       "decam_i": "CTIO/DECam.i", "decam_z": "CTIO/DECam.z", "decam_y": "CTIO/DECam.Y", "wise_w1": "WISE/WISE.W1", "wise_w2": "WISE/WISE.W2",
       "irac_1": "Spitzer/IRAC.I1", "irac_2": "Spitzer/IRAC.I2", "hsc_z": "Subaru/HSC.z", "hsc_y": "Subaru/HSC.Y", "hsc_i": "Subaru/HSC.i",
       "acs_f814w": "HST/ACS_WFC.F814W", "twomass_j": "2MASS/2MASS.J", "twomass_h": "2MASS/2MASS.H", "twomass_ks": "2MASS/2MASS.Ks",
       "nircam_f115w": "JWST/NIRCam.F115W", "nircam_f150w": "JWST/NIRCam.F150W", "nircam_f277w": "JWST/NIRCam.F277W", "nircam_f444w": "JWST/NIRCam.F444W"}
meta = []
for name, sid in ids.items():
    fn = F + "/raw/svo_%s.xml" % sid.replace("/", "_")
    try:
        http_get(SVO, fn, ctx="svo_fps", params={"ID": sid})
        txt = open(fn).read()
        t = parse_single_table(fn).to_table()
        w = np.asarray(t["Wavelength"], float); r = np.asarray(t["Transmission"], float)
        if len(w) < 5: raise RuntimeError("empty profile")
        pd.DataFrame({"wl_A": w, "resp": r}).to_csv(F + "/%s.csv" % name, index=False)
        g = lambda k: (re.search(r'<PARAM name="%s" value="([^"]*)"' % k, txt) or [None, ""])[1]
        meta.append(dict(name=name, svo_id=sid, n=len(w), wl_eff=g("WavelengthEff"), wl_mean=g("WavelengthMean"), zp_vega_jy=g("ZeroPoint"), dettype=g("DetectorType"), descr=g("Description")))
    except Exception as e:
        meta.append(dict(name=name, svo_id=sid, n=0, descr="FAILED: %s" % str(e)[:100])); print("FAILED", sid, e)
M = pd.DataFrame(meta); M.to_csv(F + "/svo_meta.csv", index=False); print(M.to_string())
src.append("other curves: SVO Filter Profile Service " + SVO + "?ID=<id>, ids in svo_meta.csv (DetectorType 1 = photon counter, 0 = energy counter)")
open(F + "/README_sources.txt", "w").write("\n".join(src) + "\n")
