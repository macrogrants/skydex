"""Tables, cutouts and plot series for the Skydex draft entry (run from the project root, after 21_followup.py, 23_twocomp.py and 24_summary.py).
-> skydex/wd/<ID>/ : attached tables (each under 500 KB), minor_tables.txt (small tables concatenated, each after a '### <name>' line),
   figures, assets/*.webp (512 x 512 cutouts), plot_series.json, numbers.json (every number quoted in the entry, with its source file)."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json, shutil, glob
from PIL import Image
from wdexcess import ALLF, IR, RED
import wdmodel as wm
ID = "roman-white-dwarf-infrared-excess-search"; D = "skydex/wd/" + ID; os.makedirs(D + "/assets", exist_ok=True); os.makedirs(D + "/code", exist_ok=True)
def sig(df, n=5):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f" and c not in ("ra", "dec"): df[c] = df[c].map(lambda v: float("%.*g" % (n, v)) if np.isfinite(v) else v)
    for c in ("ra", "dec"):
        if c in df: df[c] = df[c].round(6)
    return df
T = pd.read_csv(W + "/wd_table.csv"); TA = pd.read_csv(W + "/wd_table_all.csv", low_memory=False); FT = pd.read_csv(W + "/wd_filter.csv")
keep = T.status.eq("searched") | T.status.str.startswith("vetoed"); ids = set(T[keep].iwd)
c1 = ["iwd", "wd", "gaia", "ra", "dec", "sample", "Pwd", "G", "bprp", "plx", "e_plx", "pm", "TeffH", "loggH", "meanAV", "progs", "filters", "n_ir", "n_anchor", "mkind", "pkind", "T_used", "fit_p", "P1_red", "v7", "status", "tier_raw", "tier", "f_i", "second", "single", "vetoes",
      "mirror_tier_raw", "mirror_tier", "mirror_single", "p_blend", "offset_veto_frac"] + ["A_" + f for f in IR] + ["fx_" + f for f in ALLF]
sig(T[keep][c1]).to_csv(D + "/objects_searched.csv", index=False)
rest = TA[~TA.iwd.isin(ids)][["iwd", "wd", "gaia", "ra", "dec", "sample", "Pwd", "G", "progs", "status", "P1_red"]].copy(); rest["G"] = rest.G.round(3); rest["Pwd"] = rest.Pwd.round(3); rest["P1_red"] = rest.P1_red.round(3); rest["ra"] = rest.ra.round(6); rest["dec"] = rest.dec.round(6)
codes = {s: "S%02d" % k for k, s in enumerate(sorted(rest.status.unique()))}; rest["status"] = rest.status.map(codes); rest.to_csv(D + "/objects_not_searched.csv", index=False)
open(D + "/objects_not_searched_status_codes.txt", "w").write("status codes of objects_not_searched.csv\n" + "".join("%s\t%s\n" % (v, k) for k, v in codes.items()))
sig(FT[FT.iwd.isin(ids)][["iwd", "wd", "filt", "ab", "flux", "err", "pred", "sig_pred", "frac_excess", "A", "B", "anchor", "n_used", "n_visit", "progs", "sep", "q04", "star_q04", "P1"]]).to_csv(D + "/filter_measurements.csv", index=False)
LOC = pd.read_csv(W + "/locus.csv"); sig(LOC[LOC.iwd.isin(ids)][["iwd", "filt", "col", "bprp", "locus", "locus_rsd", "z_locus", "outside"]], 4).to_csv(D + "/locus.csv", index=False)
RN = pd.read_csv(W + "/resolved_neighbours.csv"); sig(RN[RN.passes_R1]).to_csv(D + "/resolved_neighbours_R1.csv", index=False)
for f in ("limits.csv", "limits_summary.csv", "inject_summary.json", "inject_disc.csv", "candidates.csv", "followup.csv", "followup_summary.json", "twocomp.csv", "calib_wd.csv", "calib_zp.csv", "controls.json", "summary.json", "program_filter.csv", "mirror_tail_blind.csv",
          "known_in_sample.csv", "reported_objects.csv", "twocomp_3230.png", "twocomp_1400.png", "locus.png"):
    shutil.copy(W + "/" + f, D + "/" + f)
minor = ["calib_zp_visits.csv", "calib_wd_trends.csv", "deficit_tail_by_group.csv", "crowded_programs.csv", "phot_yield_by_program.csv", "searched_by_program_filter.csv", "skydex_match_30arcsec.csv", "skydex_match_sample_5arcsec.csv", "fetch_summary.json", "calib_bright.json", "calib_flags.json",
         "calib_psfq.json", "controls_blind.json", "known_excess_in_sample.csv", "program_titles.json", "calib_zp_vhs.csv"] + sorted("literature/" + os.path.basename(x) for x in glob.glob(W + "/literature/*"))
with open(D + "/minor_tables.txt", "w") as fo:
    fo.write("Minor tables of this entry, concatenated to keep the number of files down. Each table follows a line '### <original file name>'.\n")
    for n in minor:
        if os.path.exists(W + "/" + n): s = open(W + "/" + n).read(); fo.write("\n### %s\n" % n); fo.write(s if s.endswith("\n") else s + "\n")
shutil.copy(W + "/RULES_preregistered_2026-12-11.txt", D + "/PREREG_2026-12-11.txt")
for f in sorted(glob.glob("code/wd/*.py")) + ["code/wd/run_all.sh"]: shutil.copy(f, D + "/code/" + os.path.basename(f))
# ---- cutouts: 512 x 512 WebP. One exposure per filter; single-filter stamps of the lead object, and a 3 x 3 grid of filters per object (row-major in the order listed in grid_order)
def stamp(img, size=512):
    v = np.nan_to_num(np.asarray(img, float)); sky = np.median(v); rms = 1.4826 * np.median(np.abs(v - sky)); a = np.arcsinh((v - sky) / (3 * rms)); hi = np.arcsinh((v.max() - sky) / (3 * rms)); a = np.clip((a + 1.0) / (hi + 1.0), 0, 1)
    return Image.fromarray((255 * a).astype(np.uint8)).resize((size, size), Image.NEAREST)
assets = {}
def webp(im, name):
    for q in (82, 70, 55, 40):
        im.save(D + "/assets/" + name, "WEBP", quality=q)
        if os.path.getsize(D + "/assets/" + name) <= 150000: break
    return os.path.getsize(D + "/assets/" + name)
E = pd.read_parquet(W + "/phot_exposure.parquet", columns=["key", "start", "exptime", "jyear", "prog"]).drop_duplicates("key").set_index("key")
for i, tag in ((3230, "J1701+3435"), (1400, "J1346+4949"), (4699, "J2020-2953"), (1309, "J1755+6445"), (1150, "J1740+7344"), (100015, "J1657+3426")):
    z = np.load(W + "/cutouts/cut_%d.npz" % i, allow_pickle=True); filt = [str(x) for x in z["filt"]]; keys = [str(x) for x in z["key"]]; first = {}
    for k, f in enumerate(filt): first.setdefault(f, k)
    order = [f for f in FILTS if f in first]; g = Image.new("L", (512, 512), 0); cell = 170
    for n, f in enumerate(order[:9]): g.paste(stamp(z["data"][first[f]], cell), ((n % 3) * 171, (n // 3) * 171))
    assets[tag] = dict(iwd=i, grid="%s_filters.webp" % tag.replace("+", "p").replace("-", "m"), grid_order=[f.upper() for f in order], exposures={f.upper(): keys[first[f]] for f in order}, npix=int(z["data"].shape[-1]), fov_arcsec=round(float(z["data"].shape[-1]) * 0.11, 2))
    assets[tag]["grid_bytes"] = webp(g, assets[tag]["grid"])
    if i == 3230:
        assets[tag]["single"] = {}
        for f in ("f062", "f106", "f158", "f213"):
            nm = "J1701p3435_%s.webp" % f; b = webp(stamp(z["data"][first[f]]), nm); k = keys[first[f]]; assets[tag]["single"][f.upper()] = dict(file=nm, bytes=b, exposure=k, start=str(E.start.get(k)), exptime=float(E.exptime.get(k)), mjd=float((E.jyear.get(k) - 2000.0) * 365.25 + 51544.5))
json.dump(assets, open(D + "/assets.json", "w"), indent=1)
# ---- plot series of the lead object (two-component description)
tc = pd.read_csv(W + "/twocomp.csv").set_index("iwd"); r = tc.loc[3230]; bands = r.bands.split(); piv = lambda b: wm.PIVOT[b.upper() if b.startswith("f") else b] / 1e4; o = sorted(bands, key=piv)
ser = [dict(label="Gaia BP, G, RP and Roman F062 to F213 (Roman on the white-dwarf ensemble scale)", color="#111111", style="points", points=[[round(piv(b), 4), round(r["obs_" + b] / 1e3, 3), round(r["err_" + b] / 1e3, 3)] for b in o]),
       dict(label="Hydrogen-atmosphere white dwarf model, %.0f K, log g %.2f (published spectroscopic values, fixed)" % (r.T_fixed, r.logg), color="#257de0", style="line", points=[[round(piv(b), 4), round(r["wdmodel_" + b] / 1e3, 3)] for b in o]),
       dict(label="%s dwarf of the mean sequence, flux scale free" % r["wd_plus_dwarf.spt"], color="#d1495b", style="line", points=[[round(piv(b), 4), round(r["dwarf_" + b] / 1e3, 3)] for b in o]),
       dict(label="Sum of the two", color="#8a8a8a", style="line", points=[[round(piv(b), 4), round((r["wdmodel_" + b] + r["dwarf_" + b]) / 1e3, 3)] for b in o])]
json.dump(dict(mode="spectrum", x_log=True, x_label="Pivot wavelength (micron)", y_label="Flux density (microJy)", series=ser), open(D + "/plot_series.json", "w"), indent=1)
n = sum(len(fs) for _, _, fs in os.walk(D)); tot = sum(os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(D) for f in fs); big = [(f, os.path.getsize(os.path.join(p, f))) for p, _, fs in os.walk(D) for f in fs if os.path.getsize(os.path.join(p, f)) > (150000 if f.endswith(".webp") else 500000)]
print("draft directory:", n, "files,", tot // 1024, "KB; over the per-file limit:", big); print(json.dumps(assets, indent=1)[:1500])
