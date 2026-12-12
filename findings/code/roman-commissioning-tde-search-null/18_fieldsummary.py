"""One row per field with the numbers quoted in the report and the draft entry, each read from a file written by an earlier step.
Also all_objects.csv: every tier-1/2 object of every field with its verdict.   usage: 18_fieldsummary.py <field> [...]
Output: work/tde/summary/fields_summary.csv, fields_summary.txt, all_objects.csv, known_recovery.csv"""
import sys, re, tdelib as L
from tdelib import np, pd, os, json
OUTD = L.WORK + "/summary"; os.makedirs(OUTD, exist_ok=True); rows = []; allobj = []; known = []; PR = pd.read_csv(L.WORK + "/programs.csv", dtype=str).set_index("program")
X = pd.read_csv(L.WORK + "/expected/expected.csv") if os.path.exists(L.WORK + "/expected/expected.csv") else pd.DataFrame(columns=["field"])
def eff_line(txt, key):
    m = [l for l in txt.split("\n") if l.startswith(key)]; return m[0] if m else ""
def num(pat, s):
    m = re.search(pat, s); return float(m.group(1)) if m and m.group(1) != "nan" else np.nan
for f in sys.argv[1:]:
    D = L.field_dir(f); F = L.FIELDS[f]; fb, fr = F["filts"]; M = json.load(open(D + "/sample_meta.json")); E = pd.read_csv(D + "/epochs.csv"); S = pd.read_parquet(D + "/sample.parquet")[["oid", "ext"]].merge(pd.read_parquet(D + "/sample_gaia.parquet")[["oid", "masked"]], on="oid", how="left")
    prog = re.sub(r"\D", "", f)[-4:]; d = dict(field=f, program=prog, program_title=PR.title.get(prog, ""), investigator=PR.investigator.get(prog, ""), ra0=M["ra0"], dec0=M["dec0"], filters="%s+%s" % (fb.upper(), fr.upper()))
    for fl in (fb, fr): d["dates_" + fl] = ";".join(E[E.filt == fl].sort_values("epoch").date)
    d.update(n_sample=len(S), n_extended=int((S.ext > 0.5).sum()), masked_fraction=float(S.masked.mean()))
    R = pd.read_parquet(D + "/pairs.parquet", columns=["oid", "kind", "filt", "ea", "eb", "z", "masked", "ext"]); R = R[R.kind == "real"]; um = R[~R.masked.fillna(False).astype(bool)]
    d.update(rows_all=len(R), rows_unmasked=len(um), galaxies_searched=int(um[um.ext > 0.5].oid.nunique()), compact_searched=int(um[um.ext <= 0.5].oid.nunique()), date_pairs=";".join(sorted(set("%d-%d" % (a, b) for a, b in zip(um.ea, um.eb)))))
    CF = pd.read_csv(D + "/cutflow.csv", index_col=0)
    for k in ("real", "scramble", "split"):
        if k not in CF: continue
        d.update({"S1_" + k: int(CF[k]["S1"]), "S7_" + k: int(CF[k]["S7"]), "tier1_" + k: int(CF[k]["objects tier 1"]), "tier2_" + k: int(CF[k]["objects tier 2"]), "tier1_ext_" + k: int(CF[k]["objects tier 1, extended"]), "tier2_ext_" + k: int(CF[k]["objects tier 2, extended"])})
    for sg in ("brightening", "fading"): d["tier12_ext_" + sg] = int(CF["real"]["objects tier 1, extended, " + sg] + CF["real"]["objects tier 2, extended, " + sg])
    T = open(D + "/eff_summary.txt").read(); o = eff_line(T, "object level, all"); d.update(n_injected_measured=num(r", (\d+) outside", T), eff_plateau=num(r"plateau ([\d.]+)", o), eff50_AB=num(r"50% at \w+ AB ([\d.na]+)", o), eff80_AB=num(r"80% at ([\d.na]+)", o), eff50_tier1_AB=num(r"tier 1 alone 50% at ([\d.na]+)", o))
    for fl in (fb, fr):
        l = eff_line(T, fl + " per-filter"); d.update({"eff50_%s_AB" % fl: num(r"50% at AB ([\d.na]+)", l), "eff80_%s_AB" % fl: num(r"80% at AB ([\d.na]+)", l), "eff_plateau_" + fl: num(r"plateau \(brightest three bins\) ([\d.]+)", l)})
    for key, tag in (("object level, nucleus < 22.5", "host_lt22p5"), ("object level, 22.5-24", "host_22p5_24"), ("object level, 24-25", "host_24_25"), ("object level, > 25", "host_gt25")): d["eff50_AB_" + tag] = num(r"50% at \w+ AB ([\d.na]+)", eff_line(T, key))
    NM = json.load(open(D + "/noise_model.json"))
    for fl in (fb, fr):
        cs = [v["c_sys"] for k, v in NM.get("sys", {}).items() if k.startswith(fl)]; d["cross_date_floor_" + fl] = max(cs) if cs else np.nan
    FLo = pd.read_csv(D + "/floor.csv"); g = FLo[(FLo.kind == "real") & (FLo.cls == "extended")]
    for fl in (fb, fr):
        for mb, tag in (("(19.0, 20.0]", "19_20"), ("(20.0, 21.0]", "20_21"), ("(21.0, 22.0]", "21_22")):
            q = g[(g.filt == fl) & (g.mb == mb)]; d["scatter_%s_ext_%s" % (fl, tag)] = float(q.scatter.iloc[0]) if len(q) else np.nan
    PS = pd.read_csv(D + "/psfcheck.csv")
    for fl in (fb, fr): d["rel_flux_by_date_" + fl] = ";".join("%.3f" % v for v in PS[PS.filt == fl].sort_values("date").rel_f03)
    PA = pd.read_csv(D + "/position_accuracy.csv")
    for fl in (fb, fr):
        q = PA[PA.filt == fl]
        for sb, tag in (("(12.0, 16.0]", "sn12_16"), ("(40.0, 1000000000.0]", "sn_gt40")):
            w = q[q.snb == sb]; d["pos_err68_%s_%s" % (fl, tag)] = float(w.err68.iloc[0]) if len(w) else np.nan; d["offhost95_%s_%s" % (fl, tag)] = float(w.refoffg95.iloc[0]) if len(w) else np.nan
    if os.path.exists(D + "/agn_recovery.csv"):
        A = pd.read_csv(D + "/agn_recovery.csv").set_index(["indicator", "cls"]); a = A.loc[("X-ray or Milliquas or WISE", "extended")]; b = A.loc[("none of X-ray, Milliquas, WISE", "extended")]
        d.update(agn_ext_n=int(a.n), agn_ext_z5=int(a.n_z5), agn_ext_selected=int(a.n_selected), nonagn_ext_n=int(b.n), nonagn_ext_z5=int(b.n_z5), nonagn_ext_selected=int(b.n_selected))
    x = X[(X.field == f) & X.model.str.startswith("baseline")] if len(X) else X
    if len(x): d.update(area_deg2=float(x.area_deg2.iloc[0]), N_expected_baseline=float(x.N_expected.iloc[0]), N_expected_z_lt_0p5=float(x.N_z_lt_0p5.iloc[0]), N_expected_min=float(X[X.field == f].N_expected.min()), N_expected_max=float(X[X.field == f].N_expected.max()))
    C = pd.read_csv(D + "/classification.csv"); C.insert(0, "field", f); allobj.append(C); d["n_objects_classified"] = len(C)
    K = pd.read_csv(L.WORK + "/known/known_%s.csv" % f); K.insert(0, "field", f); known.append(K[K.in_sample.astype(bool)])
    rows.append(d)
Rw = pd.DataFrame(rows); Rw.to_csv(OUTD + "/fields_summary.csv", index=False); A = pd.concat(allobj, ignore_index=True); A.to_csv(OUTD + "/all_objects.csv", index=False); pd.concat(known, ignore_index=True).to_csv(OUTD + "/known_recovery.csv", index=False)
with open(OUTD + "/fields_summary.txt", "w") as o:
    o.write(Rw.set_index("field").T.to_string() + "\n\nverdicts (all fields):\n" + A.groupby(["field", "galaxy"]).verdict.apply(lambda v: v.str[:90].value_counts().to_string()).to_string() + "\n")
    tot = Rw[["galaxies_searched", "n_objects_classified"] + [c for c in ("N_expected_baseline", "N_expected_z_lt_0p5", "area_deg2") if c in Rw]].sum(); o.write("\ntotals:\n" + tot.to_string() + "\n")
print(open(OUTD + "/fields_summary.txt").read())
