import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, requests, io, re, json
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters"); PD = os.path.join(OUT, "pixels_preview"); os.makedirs(PD, exist_ok=True)
H = {"User-Agent": "sky-search-agent (public research)"}
B = "https://stpubdata.s3.amazonaws.com/"
cand = pd.read_csv(os.path.join(OUT, "candidates_known.csv")).reset_index(drop=True)
# cell geometry from asn.json skycell_wcs_info (all 1018 L3 cells from local keys index)
keys = []
for line in open(os.path.join(ROOT, "data/index/keys.tsv")):
    k = line.split("\t")[0]
    if "/1018/L3/" in k and k.endswith("_asn.json"): keys.append(k)
print("asn keys", len(keys), flush=True)
cells = {}
for k in keys:
    m = re.search(r"_(\d{3}[mp]\d{2})x(\d+)y(\d+)_", k)
    if m: cells.setdefault(f"{m.group(1)}x{int(m.group(2)):02d}y{int(m.group(3)):02d}", k)
def info(key):
    return requests.get(B+key, headers=H, timeout=60).json()["skycell_wcs_info"]
W = {}
for name, k in sorted(cells.items()):
    try: W[name] = info(k)
    except Exception as e: print("asn fail", name, e, flush=True)
print("cells with WCS", len(W), flush=True)
def assign(ra, dec):
    a, d = np.radians(ra), np.radians(dec); best=None
    for name, w in W.items():
        a0, d0 = np.radians(w["ra_center"]), np.radians(w["dec_center"])
        cc = np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
        if cc < 0.99: continue
        xi = np.degrees(np.cos(d)*np.sin(a-a0)/cc)*3600; eta = np.degrees((np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/cc)*3600
        dist = float(np.hypot(xi,eta)); half = 0.5*w["nx"]*w["pixel_scale"]*3600
        if dist < half*1.45 and (best is None or dist < best[1]):
            t_ = np.radians(w["orientat"]); u = xi*np.cos(t_)-eta*np.sin(t_); v = xi*np.sin(t_)+eta*np.cos(t_)
            margin = half-max(abs(u),abs(v)); best = (name, dist, xi, eta, w, margin)
    if best is None: return None
    name, dist, xi, eta, w, margin = best
    return (name, margin, xi, eta, w)
rows = []
for idx, r in cand.iterrows():
    b = assign(float(r.ra), float(r.dec))
    if b is None: rows.append(dict(idx=int(idx), cell="", margin_arcsec=np.nan, px=np.nan, py=np.nan)); continue
    name, margin, xi, eta, w = b
    # pixel coords: try both orientation signs, pick one inside [0,nx]x[0,ny]
    px = py = np.nan
    for sgn in (1,-1):
        t = np.radians(sgn*w["orientat"]); u = xi*np.cos(t)-eta*np.sin(t); v = xi*np.sin(t)+eta*np.cos(t)
        cx = w["nx"]/2 + u/(w["pixel_scale"]*3600); cy = w["ny"] - (w["ny"]/2 - v/(w["pixel_scale"]*3600))
        # y axis sign ambiguous in tangent approx; previews script in wave5 used px/5000 scaling only, verified visually by known clusters
        if 0 <= cx <= w["nx"]*1.2 and 0 <= cy <= w["ny"]*1.2: px, py = cx, cy; break
    rows.append(dict(idx=int(idx), cell=name, margin_arcsec=float(margin), px=float(px), py=float(py)))
assign_df = pd.DataFrame(rows); assign_df.to_csv(os.path.join(OUT, "candidates_cells_preview.csv"), index=False)
print(assign_df.to_string()); print("unassigned", int(assign_df.cell.isna().sum() + (assign_df.cell=="").sum()))
# preview cutouts per cell: pixel placement in preview is approximate (tangent-plane rotation);
# classification uses preview as a finder chart; full coadd script (06) uses each file GWCS exactly for survivors.
merged = cand.reset_index(drop=True)
for cell, grp in merged.assign(cell=assign_df.cell.values, px=assign_df.px.values, py=assign_df.py.values).groupby("cell"):
    if not cell or (isinstance(cell,float) and np.isnan(cell)): continue
    key = f"roman/public/1018/L3/r01018_p_v01003001001001_{cell}_f146_preview.png"
    try:
        r = requests.get(B+key, headers=H, timeout=120); r.raise_for_status()
    except Exception as e:
        print("preview fail", cell, e, flush=True); continue
    im = Image.open(io.BytesIO(r.content)).convert("RGB"); Wp, Hp = im.size
    for idx, row in grp.iterrows():
        if pd.isna(row.px): print("no px", idx); continue
        px = row.px/5000.0*Wp; py = row.py/5000.0*Hp
        half = int(75/275.0*Wp)
        x0,x1 = int(max(px-half,0)), int(min(px+half,Wp)); y0,y1 = int(max(py-half,0)), int(min(py+half,Hp))
        cut = im.crop((x0,y0,x1,y1)).copy(); d = ImageDraw.Draw(cut); cx, cy = px-x0, py-y0
        d.line([(cx-7,cy),(cx+7,cy)], fill=(255,0,0), width=2); d.line([(cx,cy-7),(cx,cy+7)], fill=(255,0,0), width=2)
        known = row.SIMBAD_nearest if isinstance(row.SIMBAD_nearest,str) else ""
        d.text((4,4), f"#{idx} {row.channel} R{int(row.R_arcsec)} S={row.S:.1f} {known[:16]}", fill=(255,255,0))
        cut.save(os.path.join(PD, f"cand{idx:02d}.png"))
    print(cell, "done", flush=True)
print("DONE")
