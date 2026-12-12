"""All-fields extension, amendment 6b: open clusters as a class.  Scrambles that move only a cluster's own members.

A cluster is where chance co-moving groups concentrate, and the field-wide controls (C2, C3) mix cluster and field
stars.  Here, for every Hunt & Reffert (2023) object with at least 20 listed members inside a searched footprint, only
the cluster's members are moved and everything else stays in place:
  CM-R   each listed member is rotated about the cluster centre by its own random angle (keeps the radial profile);
  CM-P   sky positions are permuted among the listed members within 1 mag bins of G (keeps the set of positions);
  CM-RK  as CM-R, with the listed members plus every other five/six-parameter Gaia source inside the radius holding
         90% of the listed members whose parallax and proper motion agree with the cluster means (chi2 <= 11.345,
         3 degrees of freedom, 2 km/s floor), because the published lists are incomplete at the faint end.
Each realisation goes through the unchanged standard-mode cut flow on the tiles that hold (or can receive) members.

Modes
  list                         fetch the cluster table and the member lists, keep clusters with >= 20 members in a footprint
  run N [part k n] [seeds a b] [names...]   N realisations per cluster and control, or only realisations a..b, written
                               to their own file (appends; realisations already on disk are skipped)
  summary                      tables in deliverables/allfields/

Inputs : VizieR J/A+A/673/A114 (clusters, members) through the mirror named in vz.py; work/trapezium/allfields/{tiles.csv,
         fields_plan.csv, masks/, gaia/, results/real_*_K1_std.parquet}
Outputs: work/trapezium/allfields/clusters/{clusters_in_fields.csv, members.parquet, cm_<name>.jsonl};
         deliverables/allfields/cluster_controls.csv, cluster_controls_summary.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/42_cluster_controls.py list | run 200 | summary
"""
import os, sys, json, time, glob
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allfields import *
import qlog, vz
CD = os.path.join(AF, "clusters"); os.makedirs(CD, exist_ok=True); RD = os.path.join(AF, "results")
DEL = os.path.join(W, "deliverables", "allfields")
a = sys.argv[1:]; mode = a.pop(0)
plan = pd.read_csv(os.path.join(AF, "fields_plan.csv")); plan = plan[plan.run == 1].set_index("field")
TL = pd.read_csv(os.path.join(AF, "tiles.csv")); TL = TL[TL.field.isin(plan.index)]
TSET = {}
for u in TL.itertuples(): TSET.setdefault((int(u.i), int(u.j)), []).append(int(u.field))
SEED0 = 600000; OFF = {"CM-R": 0, "CM-P": 100000, "CM-RK": 200000}
_masks = {}


def mask_of(f, i, j):
    if (f, i, j) not in _masks: _masks[(f, i, j)] = TileMask(i, j, path=os.path.join(AF, "masks", "mask_%d_%d_%d.npz" % (f, i, j)), pad=PAD_WIDE)
    return _masks[(f, i, j)]


def in_footprint(ra, dec):
    """(inside a searched footprint, field, tile i, tile j) for each position."""
    ra = np.atleast_1d(ra); dec = np.atleast_1d(dec); ti, tj = tile_of(ra, dec)
    ok = np.zeros(len(ra), bool); fld = np.zeros(len(ra), int)
    for (i, j) in set(zip(ti.tolist(), tj.tolist())):
        s = (ti == i) & (tj == j)
        for f in TSET.get((i, j), []):
            m = mask_of(f, i, j); X, Y = local_xy(ra[s], dec[s], *m.tangent); c = m.contains_xy(X, Y)
            k = np.flatnonzero(s)[c]; ok[k] = True; fld[k] = f
    return ok, fld, ti, tj


def sep_deg(ra1, dec1, ra2, dec2):
    r = np.radians; d = np.sin(r(dec1)) * np.sin(r(dec2)) + np.cos(r(dec1)) * np.cos(r(dec2)) * np.cos(r(ra1 - ra2))
    return np.degrees(np.arccos(np.clip(d, -1, 1)))


if mode == "list":
    p = qlog.http_get(vz.HOSTS[0], "allfields/allfields_hr23_clusters", "tsv", params={"-source": "J/A+A/673/A114/clusters", "-out.max": "unlimited", "-out.all": "1"},
                      timeout=600, count=lambda t: sum(len(v) for v in vz.parse_tsv(t)[0].values()))
    C = list(vz.parse_tsv(open(p, encoding="utf8", errors="replace").read())[0].values())[0]
    C = C.apply(lambda c: c.str.strip())
    for c in ("RA_ICRS", "DE_ICRS", "r50", "rtot", "pmRA", "pmDE", "Plx", "dist50", "N", "logAge50"): C[c] = pd.to_numeric(C[c], errors="coerce")
    tc = TL[["rac", "decc"]].values; near = np.zeros(len(C), bool)
    for n_, r in enumerate(C.itertuples()):
        near[n_] = (sep_deg(r.RA_ICRS, r.DE_ICRS, tc[:, 0], tc[:, 1]) < r.rtot + 1.2).any()
    C = C[near].reset_index(drop=True); print(len(C), "clusters within reach of a tile", flush=True)
    keep = []; mem = []
    for r in C.itertuples():
        ok0, _, _, _ = in_footprint(np.array([r.RA_ICRS]), np.array([r.DE_ICRS]))
        # a cluster whose centre is outside every footprint can still have members inside: test a ring of points at r50
        th = np.radians(np.arange(0, 360, 30)); rr = np.r_[np.zeros(1), np.full(12, r.r50), np.full(12, min(r.rtot, 3 * r.r50))]
        ra_t = r.RA_ICRS + rr * np.r_[0, np.cos(th), np.cos(th)] / np.cos(np.radians(r.DE_ICRS)); de_t = r.DE_ICRS + rr * np.r_[0, np.sin(th), np.sin(th)]
        if not in_footprint(ra_t, de_t)[0].any(): continue
        tag = "allfields/hr23_members_" + "".join(ch if ch.isalnum() else "_" for ch in r.Name)
        params = {"-source": "J/A+A/673/A114/members", "-c": "%.6f %+.6f" % (r.RA_ICRS, r.DE_ICRS), "-c.rs": "%.1f" % (max(r.rtot, 0.02) * 3600 * 1.15 + 30), "-c.eq": "J2000",
                  "-out.max": "unlimited", "-out": "Name,ID,GaiaDR3,Prob,RA_ICRS,DE_ICRS,Gmag", "Name": "=" + r.Name}
        pth = qlog.http_get(vz.HOSTS[0], tag, "tsv", params=params, timeout=600, count=lambda t: sum(len(v) for v in vz.parse_tsv(t)[0].values())); time.sleep(0.5)
        tb = vz.parse_tsv(open(pth, encoding="utf8", errors="replace").read())[0]
        if not tb: print("no member table for", r.Name, flush=True); continue
        M = list(tb.values())[0].apply(lambda c: c.str.strip()); M = M[M.Name == r.Name]
        M = pd.DataFrame(dict(cluster=r.Name, source_id=M.GaiaDR3.astype(np.int64), prob=pd.to_numeric(M.Prob), ra=pd.to_numeric(M.RA_ICRS), dec=pd.to_numeric(M.DE_ICRS), G=pd.to_numeric(M.Gmag)))
        ok, fld, ti, tj = in_footprint(M.ra.values, M.dec.values); M["in_fp"] = ok; M["field"] = fld; M["i"] = ti; M["j"] = tj
        row = dict(name=r.Name, kind=r.Type, ra=r.RA_ICRS, dec=r.DE_ICRS, r50_deg=r.r50, rtot_deg=r.rtot, plx=r.Plx, pmra=r.pmRA, pmdec=r.pmDE, dist50_pc=r.dist50, logAge50=r.logAge50,
                   N_listed=int(r.N), N_fetched=len(M), N_in_footprint=int(ok.sum()), field=int(np.bincount(fld[ok]).argmax()) if ok.any() else 0)
        print(row["name"], row["kind"], row["N_listed"], row["N_fetched"], row["N_in_footprint"], row["field"], flush=True)
        if row["N_in_footprint"] >= 20: keep.append(row); mem.append(M)
    K = pd.DataFrame(keep); K.insert(0, "index", np.arange(len(K))); K.to_csv(os.path.join(CD, "clusters_in_fields.csv"), index=False)
    pd.concat(mem, ignore_index=True).to_parquet(os.path.join(CD, "members.parquet"))
    print(len(K), "clusters kept;", int(K.N_in_footprint.sum()), "members in footprints")

elif mode == "run":
    N = int(a.pop(0)); part = (0, 1)
    if a and a[0] == "part": part = (int(a[1]), int(a[2])); a = a[3:]
    seeds = None
    if a and a[0] == "seeds": seeds = (int(a[1]), int(a[2])); a = a[3:]
    CD_OUT = CD
    if a and a[0].startswith("out="): CD_OUT = a[0][4:]; os.makedirs(CD_OUT, exist_ok=True); a = a[1:]      # out=<dir>: write there (used to test a code change against saved realisations)
    KL = pd.read_csv(os.path.join(CD, "clusters_in_fields.csv")); MB = pd.read_parquet(os.path.join(CD, "members.parquet"))
    if a: KL = KL[KL.name.isin(a)]
    KL = KL.iloc[part[0]::part[1]]
    for r in KL.itertuples():
        M = MB[MB.cluster == r.name].drop_duplicates("source_id").reset_index(drop=True)
        cen = (r.ra, r.dec); mx, my = local_xy(M.ra.values, M.dec.values, *cen); mr = np.hypot(mx, my)
        # tiles that hold a member or can receive one under a rotation
        th = np.radians(np.arange(0, 360, 15)); px = (mr[:, None] * np.cos(th)).ravel(); py = (mr[:, None] * np.sin(th)).ravel()
        pra, pdec = tan_inverse(px / 3600.0, py / 3600.0, cen); ti, tj = tile_of(np.r_[pra, M.ra.values], np.r_[pdec, M.dec.values])
        tiles = sorted({(f, i, j) for i, j in set(zip(ti.tolist(), tj.tolist())) for f in TSET.get((i, j), [])})
        need = [(f, i, j) for f, i, j in tiles if not os.path.exists(os.path.join(RD, "real_%d_%d_%d.json" % (f, i, j)))]
        if need: print(r.name, "skipped: tiles not searched yet", need, flush=True); continue
        base = os.path.join(CD, "cm_%s" % "".join(ch if ch.isalnum() else "_" for ch in r.name)); done = set()
        out = base + ".jsonl" if seeds is None else base + ".s%d-%d.jsonl" % seeds
        if CD_OUT != CD: out = os.path.join(CD_OUT, os.path.basename(out)); base = os.path.join(CD_OUT, os.path.basename(base))
        for p_ in glob.glob(base + ".jsonl") + glob.glob(base + ".s*.jsonl"):
            for line in open(p_):
                try: d = json.loads(line); done.add((d["control"], d["seed"]))
                except ValueError: pass
        jobs = [(c, s) for s in (range(1, N + 1) if seeds is None else range(seeds[0], seeds[1] + 1)) for c in ("CM-R", "CM-P", "CM-RK") if (c, s) not in done]
        if not jobs: continue
        t0 = time.time(); r90 = float(np.quantile(mr, 0.9))

        def tile_rows(f, i, j):
            # only the neighbourhood of the cluster can change: keep the Gaia rows within the largest member radius + 300 arcsec
            # (cut I1 looks out to 2.5 R4 and cut F1 to 12 R4 <= 180 arcsec in the standard mode)
            g0 = load_tile_frame(i, j, field=f, stream=bool(plan.loc[f, "stream"])); x0, y0 = local_xy(g0.ra.values, g0.dec.values, *cen); d0 = np.hypot(x0, y0)
            return g0[d0 <= mr.max() + 300.0].reset_index(drop=True), d0[d0 <= mr.max() + 300.0]

        # kinematic list: other Gaia sources inside the radius of 90% of the listed members that agree with the cluster means
        parts = []
        for f, i, j in tiles:
            g0, d0 = tile_rows(f, i, j); parts.append(g0[d0 <= r90])
        g = pd.concat(parts, ignore_index=True).drop_duplicates("source_id"); del parts, g0
        g = g[np.isin(g.astrometric_params_solved, (31, 95)) & np.isfinite(g.parallax) & np.isfinite(g.pmra) & ~g.source_id.isin(M.source_id)]
        s = SIGV * r.plx / K                                # 2 km/s in mas/yr at the cluster distance
        dx = np.c_[g.parallax.values - r.plx, g.pmra.values - r.pmra, g.pmdec.values - r.pmdec]; Cv = np.zeros((len(g), 3, 3))
        Cv[:, 0, 0] = g.parallax_error ** 2; Cv[:, 1, 1] = g.pmra_error ** 2 + s ** 2; Cv[:, 2, 2] = g.pmdec_error ** 2 + s ** 2
        Cv[:, 0, 1] = Cv[:, 1, 0] = g.parallax_pmra_corr * g.parallax_error * g.pmra_error; Cv[:, 0, 2] = Cv[:, 2, 0] = g.parallax_pmdec_corr * g.parallax_error * g.pmdec_error
        Cv[:, 1, 2] = Cv[:, 2, 1] = g.pmra_pmdec_corr * g.pmra_error * g.pmdec_error
        kin = g[np.einsum("ni,nij,nj->n", dx, np.linalg.inv(Cv), dx) <= CHI2_3] if len(g) else g
        MK = pd.concat([M[["source_id", "ra", "dec", "G"]], kin[["source_id", "ra", "dec"]].assign(G=kin.phot_g_mean_mag.values)], ignore_index=True)
        cidx = int(r.index); ids = {False: set(M.source_id.values.tolist()), True: set(MK.source_id.values.tolist())}

        def moved(c, sd):
            """New positions of the listed stars in realisation sd of control c (the same for every tile)."""
            rng = np.random.default_rng(SEED0 + 1000 * cidx + sd + OFF[c]); L = MK if c == "CM-RK" else M
            if c in ("CM-R", "CM-RK"):
                x, y = local_xy(L.ra.values, L.dec.values, *cen); ang = rng.uniform(0, 2 * np.pi, len(L))
                nx = x * np.cos(ang) - y * np.sin(ang); ny = x * np.sin(ang) + y * np.cos(ang); return tan_inverse(nx / 3600.0, ny / 3600.0, cen)
            nra = L.ra.values.copy(); ndec = L.dec.values.copy(); b = np.floor(np.nan_to_num(L.G.values, nan=99.0)).astype(int)
            for bb in np.unique(b):
                k = np.flatnonzero(b == bb); pm_ = rng.permutation(k); nra[k] = L.ra.values[pm_]; ndec[k] = L.dec.values[pm_]
            return nra, ndec

        recs = {(c, sd): dict(cluster=r.name, control=c, seed=sd, n_list=len(MK if c == "CM-RK" else M), tiles=len(tiles), K1=0, I1=0, FINAL=0, survivors=[], near_only=True) for c, sd in jobs}
        # one tile at a time (a cluster several degrees across touches dozens of tiles): the tile catalogue is built once and
        # a realisation only replaces the positions of the listed stars (as the C3 control does)
        for f, i, j in tiles:
            g0, d0 = tile_rows(f, i, j)
            if not len(g0): continue
            # rows inside the tile's mask square, plus the listed stars wherever they are (they can be moved into it)
            m = mask_of(f, i, j); x0, y0 = local_xy(g0.ra.values, g0.dec.values, *m.tangent)
            c0 = cat_from_frame(g0[((np.abs(x0) <= m.half) & (np.abs(y0) <= m.half)) | g0.source_id.isin(MK.source_id).values], m, cut=False); del g0, d0, x0, y0
            sidx = pd.Index(c0.sid); posl = {False: sidx.get_indexer(M.source_id.values), True: sidx.get_indexer(MK.source_id.values)}
            for c, sd in jobs:
                nra, ndec = moved(c, sd); pos = posl[c == "CM-RK"]; ok = pos >= 0; rec = recs[(c, sd)]
                xn, yn = local_xy(nra[ok], ndec[ok], *m.tangent)
                if not ((np.abs(xn) <= m.half) & (np.abs(yn) <= m.half)).any(): continue          # no listed star lands on this tile: nothing can differ here
                cat = Cat.__new__(Cat); cat.__dict__.update(c0.__dict__); X = c0.X.copy(); Y = c0.Y.copy(); X[pos[ok]] = xn; Y[pos[ok]] = yn
                cat.X = X; cat.Y = Y; cat.finish(); cat.tree2 = None; cat.i2 = None; strict(cat)
                # only quartets with a listed star can differ from the real catalogue, and all four stars of such a quartet lie
                # within 15 arcsec of that star: quartets are formed from the stars within 15 arcsec of a listed star
                near = np.zeros(cat.n, bool); pk = pos[ok]; ie = np.flatnonzero(cat.s2 & cat.inb)
                if len(pk) and len(ie):
                    nb_ = cKDTree(np.c_[X[ie], Y[ie]]).query_ball_point(np.c_[X[pk], Y[pk]], RMAX + 1e-6); nb_ = np.concatenate([np.asarray(v, int) for v in nb_]) if len(nb_) else np.zeros(0, int)
                    near[ie[nb_]] = True
                cf, Tc = run(cat, m, "std", sel=near)
                rec["K1"] += cf["K1_chi2"]; rec["I1"] += cf["I1_isolated"]; rec["FINAL"] += cf["FINAL"]
                if len(Tc) and Tc.pass_F1.any():
                    for x_ in Tc[Tc.pass_F1].itertuples():
                        sid = [int(cat.sid[getattr(x_, "i%d" % q)]) for q in range(4)]
                        rec["survivors"].append([float(x_.P3), float(x_.d6), float(x_.dpc), int(x_.N_ann), int(sum(s_ in ids[c == "CM-RK"] for s_ in sid))])
            del c0; _masks.pop((f, i, j), None)
        with open(out, "a") as fo:
            for c, sd in jobs: fo.write(json.dumps(recs[(c, sd)]) + "\n")
        print("cluster", r.name, "tiles", len(tiles), "members", len(M), "kinematic extra", len(kin), "r90 %.0f\"" % r90, len(jobs), "runs %.0fs" % (time.time() - t0), flush=True)

elif mode == "summary":
    K = pd.read_csv(os.path.join(CD, "clusters_in_fields.csv")); MB = pd.read_parquet(os.path.join(CD, "members.parquet"))
    S = pd.read_csv(os.path.join(DEL, "survivors.csv")) if os.path.exists(os.path.join(DEL, "survivors.csv")) else pd.DataFrame()
    S = S[S["mode"] == "std"] if len(S) else S
    ids_all = {n_: set(g_.source_id.tolist()) for n_, g_ in MB.groupby("cluster")}
    rows = []; RALL = {}
    for r in K.itertuples():
        base = os.path.join(CD, "cm_%s" % "".join(ch if ch.isalnum() else "_" for ch in r.name)); outs = glob.glob(base + ".jsonl") + glob.glob(base + ".s*.jsonl")
        real = []                                           # real standard-mode survivors with at least two listed members
        for nm_, g_ in (S.groupby("name") if len(S) else []):
            n_m = sum(int(x) in ids_all[r.name] for x in g_.gaia_dr3_source_id)
            if n_m >= 2: real.append((nm_, float(g_.P_false.iloc[0]), n_m))
        base0 = dict(cluster=r.name, kind=r.kind, field=r.field, dist50_pc=r.dist50_pc, logAge50=r.logAge50, N_listed=r.N_listed, N_in_footprint=r.N_in_footprint,
                    real_survivors_with_2plus_members=len(real), real_names=" ".join(x[0] for x in real))
        if not outs: rows.append(dict(base0, control="not run")); continue
        R = pd.DataFrame([json.loads(l) for o_ in outs for l in open(o_)]); RALL[r.name] = R
        for c, g_ in R.groupby("control"):
            g_ = g_.drop_duplicates("seed"); n2 = np.array([sum(1 for x in sv if x[4] >= 2) for sv in g_.survivors])
            d = dict(base0, control=c, realisations=len(g_), n_scrambled=int(g_.n_list.iloc[0]), K1_mean=float(g_.K1.mean()), survivors_mean=float(g_.FINAL.mean()), frac_with_survivor=float((g_.FINAL > 0).mean()),
                     survivors_2plus_members_mean=float(n2.mean()), frac_with_2plus_member_survivor=float((n2 > 0).mean()),
                     min_P_false=min([x[0] for sv in g_.survivors for x in sv], default=np.nan))
            for nm, P, _ in real:
                d["frac_with_survivor_P<=%s" % nm] = float(np.mean([any(x[0] <= P and x[4] >= 2 for x in sv) for sv in g_.survivors]))
            rows.append(d)
    T = pd.DataFrame(rows); T.to_csv(os.path.join(DEL, "cluster_controls.csv"), index=False)
    tot = {}
    for c, g_ in T[T.control != "not run"].groupby("control"):
        tot[c] = dict(clusters=int(len(g_)), realisations_min=int(g_.realisations.min()), expected_survivors_sum=float(g_.survivors_mean.sum()), expected_2plus_member_survivors_sum=float(g_.survivors_2plus_members_mean.sum()),
                      P_at_least_one_2plus_member_survivor=float(1 - np.prod(1 - g_.frac_with_2plus_member_survivor.values)))
        for col in [x for x in g_.columns if x.startswith("frac_with_survivor_P<=")]:
            # class-wide chance of a survivor at least as good as the named one: each cluster's own rate at that threshold
            nm = col.split("<=")[1]; P = float(S[S.name == nm].P_false.iloc[0]); fr = []
            for r in K.itertuples():
                if r.name not in RALL: continue
                R = RALL[r.name]; R = R[R.control == c].drop_duplicates("seed")
                if len(R): fr.append(np.mean([any(x[0] <= P and x[4] >= 2 for x in sv) for sv in R.survivors]))
            tot[c]["P_at_least_one_as_good_as_%s" % nm] = float(1 - np.prod(1 - np.array(fr))); tot[c]["expected_as_good_as_%s" % nm] = float(np.sum(fr))
    tot["real_survivors_with_2plus_members"] = int(T.drop_duplicates("cluster").real_survivors_with_2plus_members.sum())
    tot["clusters_listed"] = int(len(K)); tot["clusters_not_run"] = T[T.control == "not run"].cluster.tolist()
    json.dump(tot, open(os.path.join(DEL, "cluster_controls_summary.json"), "w"), indent=1)
    print(T.to_string(index=False, max_colwidth=22)); print(json.dumps(tot, indent=1))
