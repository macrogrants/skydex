"""Sort the TESS-confirmed stars with no VSX period into: published period, reported variable without a tabulated
period, and no earlier report found. Sources: results/a3_candidates.csv (SIMBAD, Gaia DR3/DR4 tables),
results/a3_vizier_lit.csv (28 VizieR catalogues), results/a3_zenodo_openalex.csv, and Skydex/Zenodo entries found by
searching the Skydex repository for each Gaia id on 2026-12-17.
Usage: uv run --project ../pn-binaries python -I scripts/h18_classify.py
"""
import re
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
u = pd.read_csv(ROOT / "results/a3_vet.csv", dtype={"source_id": "int64"}, keep_default_na=False, na_values=[""])
v = pd.read_csv(ROOT / "results/a3_vizier_lit.csv", dtype={"source_id": "int64"}, keep_default_na=False).set_index("source_id").vizier
z = pd.read_csv(ROOT / "results/a3_zenodo_openalex.csv", dtype={"source_id": "int64"}, keep_default_na=False).set_index("source_id")
MANUAL = {  # found by Gaia id in the Skydex repository (origin/main, 2026-12-18)
    3788606324138190848: ("Skydex gaia-dr4-3788606324138190848-eclipse-period", np.nan),
    3341996555048041856: ("WeDe 1, known binary central star of a planetary nebula (0.5708 d)", 0.570772),
    5671975077144346112: ("known binary in the timing table of the hot-subdwarf entry (3.2673 d)", 3.267307),
    1879989790567353344: ("known binary in the timing table of the hot-subdwarf entry (0.7725 d)", 0.772499),
}
_sk = ROOT / "results/skydex_known.csv"   # stars already claimed on Skydex, found by searching the repository for each Gaia id: source_id,label,period_d
if _sk.exists():
    for _r in pd.read_csv(_sk, dtype={"source_id": "int64"}).itertuples():
        MANUAL[int(_r.source_id)] = (_r.label, float(_r.period_d))
# table -> (label, period column, unit in days)
PER = {"J/MNRAS/499/5508/table1": ("Sahoo+ 2020", "Period", 1), "J/MNRAS/499/5508/table3": ("Sahoo+ 2020", "Period", 1), "J/MNRAS/499/5508/table4": ("Sahoo+ 2020", "Period", 1),
       "J/MNRAS/499/5508/table5": ("Sahoo+ 2020", "Period", 1), "J/MNRAS/499/5508/table6": ("Sahoo+ 2020", "Period", 1), "J/MNRAS/499/5508/tablea1": ("Sahoo+ 2020", "Period", 1),
       "J/MNRAS/499/5508/tablea2": ("Sahoo+ 2020", "Period", 1), "J/MNRAS/499/5508/tablea3": ("Sahoo+ 2020", "Period", 1),
       "J/MNRAS/519/2486/table1": ("Sahoo+ 2023", "Per", 1), "J/MNRAS/519/2486/table6": ("Sahoo+ 2023", "Per", 1), "J/MNRAS/519/2486/table8": ("Sahoo+ 2023", "Per", 1),
       "J/MNRAS/519/2486/table13": ("Sahoo+ 2023", "Per", 1), "J/MNRAS/519/2486/table9": ("Sahoo+ 2023", "Per", 1), "J/MNRAS/519/2486/table7": ("Sahoo+ 2023", "Per", 1), "J/MNRAS/519/2486/table2": ("Sahoo+ 2023", "Per", 1), "J/MNRAS/519/2486/table3": ("Sahoo+ 2023", "Per", 1), "J/MNRAS/519/2486/table14": ("Sahoo+ 2023", "Per", 1),
       "J/A+A/693/A268/tablea4": ("Ranaivomanana+ 2025", "PerG", 1 / 24), "J/A+A/693/A268/tablea5": ("Ranaivomanana+ 2025", "PerG", 1 / 24),
       "J/A+A/693/A268/tablea6": ("Ranaivomanana+ 2025", "PerG", 1 / 24), "J/A+A/693/A268/tablea7": ("Ranaivomanana+ 2025", "PerG", 1 / 24),
       "J/MNRAS/522/29/table2": ("Green+ 2023", "Porb", 1), "J/ApJS/276/57/table5": ("Gao+ 2025", "Per", 1), "J/AJ/168/83/table1": ("Olmschenk+ 2024", "Per", 1),
       "J/ApJS/268/4/table1": ("Fetherolf+ 2023", "Pvar", 1), "J/AJ/156/241/table4": ("ATLAS, Heinze+ 2018", "ls-Pday", 1), "B/vsx/vsx": ("VSX (current)", "Period", 1), "J/ApJS/249/18": ("ZTF periodic catalogue, Chen+ 2020", "Per-g", 1),
       "II/366/catv2021": ("ASAS-SN", "Per", 1), "J/MNRAS/519/5271": ("ASAS-SN g", "Per", 1), "J/A+A/674/A22/catalog": ("Gavras+ 2023 compilation", "pPer", 1),
       "J/ApJS/279/50/table2": ("Kostov+ 2025 TESS eclipsing binaries", "Per", 1), "J/MNRAS/469/3688": ("CSS", "Per", 1), "J/ApJS/237/28": ("WISE, Chen+ 2018", "Per", 1),
       "J/MNRAS/503/3975": ("WISE, Petrosky+ 2021", "Per", 1), "J/A+A/652/A120/eb-cat": ("IJspeert+ 2021", "Per", 1), "J/A+A/691/A242/obaf-eb1": ("IJspeert+ 2024", "Per", 1)}
VAR = {"J/MNRAS/499/5508/table2": "Sahoo+ 2020 pulsator candidate", "J/MNRAS/499/5508/table7": "Sahoo+ 2020 TESS variable", "J/MNRAS/499/5508/tablea4": "Sahoo+ 2020 pulsator",
       "J/MNRAS/519/2486/table4": "Sahoo+ 2023 pulsator candidate", "J/MNRAS/519/2486/table11": "Sahoo+ 2023 TESS variable", "J/MNRAS/519/2486/table15": "Sahoo+ 2023 pulsator",
       "J/MNRAS/519/2486/table16": "Sahoo+ 2023 variable", "J/A+A/704/A317/tequila": "TEQUILA TESS variable (Ogunwale+ 2025)", "J/A+A/693/A268/tablea9": "Ranaivomanana+ 2025 candidate CV",
       "B/gcvs": "GCVS/NSV", "J/ApJ/928/20": "Barlow+ 2022"}
FLAG = {"J/A+A/648/A44/tabled1": "Gaia DR2 large-amplitude variable (Mowlavi+ 2021)", "J/A+A/699/A153": "white dwarf + main-sequence binary candidate (Rebassa-Mansergas+ 2025)"}
OA_VAR = ("Measuring White Dwarf Variability from Sparsely Sampled Gaia", "Gaia DR3 variable white dwarfs vetted by ZTF", "Photometric White Dwarf Rotation",
          "Magnetism, Rotation, Pulsations", "eclipsing white dwarf M dwarf", "Blue Short-period ATLAS Variable", "Short-Period Variable White Dwarfs",
          "Spurious Parallaxes Dominate", "symmetric about the stellar rotation", "search for close binary systems in the SALT survey", "DAe white dwarfs",
          "ultra-high excitation lines", "GW Vir Instability Strip", "Paradigma",
          "ELM Survey", "Redback and Black Widow", "Short-period Close White Dwarf Binary", "period-bounce population of cataclysmic")   # titles of variability papers that name the star (OpenAlex or Zenodo full text)
TARGET_LISTS = ("J/A+A/650/A205", "J/A+A/652/A120/oba-cat", "J/A+A/691/A242/tessobaf", "J/A+A/691/A223", "J/A+A/707/A6", "J/A+A/686/A25", "J/A+A/699/A153")  # input or spectroscopic lists, no variability claim
unhandled = set()
D4 = pd.read_csv(ROOT / "results/dr4_periods.csv", dtype={"source_id": "int64"}).set_index("source_id")   # from w14_dr4_periods.py
rows = []
for r in u.itertuples():
    per, var, flag = [], [], []
    if r.source_id in MANUAL:
        per.append((MANUAL[r.source_id][0], MANUAL[r.source_id][1]))
    for c, lab in (("dr4_short_period", "Gaia DR4 short-timescale table"), ("dr4_rotation_modulation", "Gaia DR4 rotation-modulation table"), ("dr4_compact_companion", "Gaia DR4 compact-companion table")):
        x = D4.at[r.source_id, c] if r.source_id in D4.index else np.nan
        if x == x:
            per.append((lab, float(x)))
    for c, lab in (("dr4_eb", "Gaia DR4 eclipsing-binary table"), ("dr3_eb", "Gaia DR3 eclipsing-binary table"), ("dr3_short", "Gaia DR3 short-timescale table")):
        x = getattr(r, c)
        if pd.notna(x):
            per.append((lab, 1 / float(x)))
    for h in v.get(r.source_id, "").split(" || "):
        if not h or h == "?":
            continue
        t, body = h.split(": ", 1); kv = dict(p.split("=", 1) for p in body.split("; ") if "=" in p)
        key = t if t in PER else next((k for k in PER if t.startswith(k)), None)
        if key:
            lab, col, unit = PER[key]
            try:
                p = float(kv.get(col, "nan")) * unit
            except ValueError:
                p = np.nan
            if p > 0 and lab.startswith("ATLAS") and kv.get("Class") == "dubious" and min(abs(p / r.P_gaia / k - 1) for k in (1, 2, 0.5)) > 0.02:
                flag.append("ATLAS entry classed dubious, with an unrelated period"); continue   # same treatment as the hot-subdwarf entry
            if p > 0:
                per.append((lab, p)); continue
            if lab.startswith(("VSX", "ASAS-SN", "Kostov", "IJspeert", "CSS", "WISE")):
                var.append(lab + ", no period read"); continue
            if lab.startswith("Gavras"):
                if kv.get("pCat", "") and not kv.get("pCat", "").startswith(("COMP_VAR_VSX", "GAIA_WD")):
                    flag.append("in " + kv["pCat"])
                continue
        fk = None
        vk = t if t in VAR else next((k for k in VAR if t.startswith(k)), None)
        if vk:
            var.append(VAR[vk])
        fk = next((k for k in FLAG if t.startswith(k)), None)
        if fk:
            flag.append(FLAG[fk])
        if not key and not vk and not fk and not t.startswith(TARGET_LISTS):
            unhandled.add(t)
    oa = " ".join(str(z.at[r.source_id, c]) for c in ("openalex_id", "openalex_name", "zenodo_id", "zenodo_name")) if r.source_id in z.index else ""
    for s in OA_VAR:
        if s.lower() in oa.lower():
            var.append("named in: " + s)
    if r.simbad_otype in ("V*", "EB*", "CV*", "SB*", "Pu*", "El*", "RR*", "No*"):
        var.append("SIMBAD type " + r.simbad_otype)
    if isinstance(r.vsx_type, str) and r.vsx_type:
        var.append("VSX type " + r.vsx_type + ", no period")
    if isinstance(r.dr4_class, str) and r.dr4_class:
        flag.append("Gaia DR4 class " + r.dr4_class)
    lit = [p for _, p in per if p == p and p > 0]
    ratio = min((x / r.P_gaia for x in lit), key=lambda q: min(abs(q / k - 1) for k in (1, 2, 0.5)), default=np.nan)
    rows.append(dict(source_id=r.source_id, dr4_feature_period=D4.dr4_feature_period.get(r.source_id, np.nan), dr4_feature_matches=bool(D4.dr4_feature_matches.get(r.source_id, False)), verdict="published period" if per else "reported variable, no period" if var else "no published period found",
                     lit_period=" | ".join(f"{a}: {p:.5f} d" if p == p else a for a, p in dict(per).items()), lit_ratio=ratio,
                     lit_variable=" | ".join(dict.fromkeys(var)), lit_flag=" | ".join(dict.fromkeys(flag))))
o = u.merge(pd.DataFrame(rows), on="source_id")
o.to_csv(ROOT / "results/a3_final.csv", index=False)
print(o.verdict.value_counts().to_string()); print("tables with hits not used:", sorted(unhandled))
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150)
k = o[o.verdict == "published period"]
print(k[["source_id", "P_gaia", "lit_ratio", "lit_period"]].round(4).to_string(index=False))
n = o[o.verdict == "no published period found"]
print("no published period found:", len(n), "| with a Gaia DR4 class or Mowlavi flag:", int((n.lit_flag != "").sum()), "| by status:", n.status.value_counts().to_dict())
print("reported variable:", o[o.verdict == "reported variable, no period"].lit_variable.value_counts().head(12).to_string())
