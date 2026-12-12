"""Contact-sheet cutouts for the batch: each 512 x 512 WebP holds 8 candidates (rows) in the six Roman filters F062 to F184
(columns), every cell 64 px = 3.4 arcsec across, north up and east left, median of all exposures of that filter (each
resampled with the local transform stored by 20_forced.py), grey scale inverted (sources dark), -1 to +15 sigma, asinh.
A short tick left of and below the centre marks the catalogue position. A grey cell means the filter was not observed.
To the right of each row: running number, short name, F129 magnitude and best type (if the list has m_f129, type_best).
usage: 51_sheets.py <tag> <candidates.csv> <outdir> [first_sheet_number [max_bytes_per_sheet [rows_per_sheet]]]
   candidates.csv needs name, field and is used in the given order; writes sheet_NN.webp and sheets_index.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import io, glob
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
tag, cfile, outdir = sys.argv[1:4]; n0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1; MAXB = int(sys.argv[5]) if len(sys.argv) > 5 else 150_000
C = pd.read_csv(cfile); os.makedirs(outdir, exist_ok=True)
NR = int(sys.argv[6]) if len(sys.argv) > 6 else 8
FILT = ["f062", "f087", "f106", "f129", "f158", "f184"]; NP = 512 // NR if NR > 6 else 85; FOV = 3.4; sc = FOV / NP
jj, ii = np.mgrid[0:NP, 0:NP]; xi = -(ii - NP / 2 + 0.5) * sc; eta = -(jj - NP / 2 + 0.5) * sc
cache = {}


def field_data(field):
    if field not in cache:
        D = W + "/" + field
        F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "/forced_%s_*.parquet" % tag))], ignore_index=True)
        F = F[F.kind == "cand"].drop_duplicates(["name", "ie", "det"]); cuts = {}
        for f in sorted(glob.glob(D + "/cut_%s_*.npz" % tag)):
            z = np.load(f); cuts.update({k: z[k] for k in z.files if "#" not in k})
        cache.clear(); cache[field] = (F, cuts)
    return cache[field]


def stretch(img):
    v = img[np.isfinite(img)]
    if not len(v): return np.full(img.shape, 215, np.uint8)
    lo = np.median(v); s = mad_sigma(v); s = s if s > 0 else 1.0
    z = np.arcsinh(np.clip((img - lo) / s, -3, None) / 3.0); z = (z - np.arcsinh(-1.0 / 3)) / (np.arcsinh(15.0 / 3) - np.arcsinh(-1.0 / 3))
    return (255 * (1 - np.clip(np.nan_to_num(z, nan=0.15), 0, 1))).astype(np.uint8)


def cell(F, cuts, name, f):
    q = F[(F.name == name) & (F.filt == f)]; st = []
    for _, r in q.iterrows():
        v = cuts.get("%s|%d|%d" % (name, r.ie, r.det))
        if v is None: continue
        n2 = 41 * 41; im = v[:n2].reshape(41, 41).astype(float); cx, cy = v[n2], v[n2 + 1]; px = v[n2 + 2:n2 + 5]; py = v[n2 + 5:n2 + 8]
        x = cx + px[1] * xi + px[2] * eta; y = cy + py[1] * xi + py[2] * eta
        bad = ~np.isfinite(im); im2 = np.where(bad, np.nanmedian(im), im)
        o = map_coordinates(im2, [y, x], order=1, cval=np.nan); b = map_coordinates(bad.astype(float), [y, x], order=1, cval=1.0)
        o[b > 0.3] = np.nan; st.append(o - np.nanmedian(o))
    if not st: return None
    with np.errstate(all="ignore"): return stretch(np.nanmedian(np.array(st), axis=0))


idx = []
for s in range(0, len(C), NR):
    canvas = Image.new("RGB", (512, 512), (255, 255, 255)); d = ImageDraw.Draw(canvas)
    for r, (_, c) in enumerate(C.iloc[s:s + NR].iterrows()):
        F, cuts = field_data(c.field)
        for k, f in enumerate(FILT):
            x0 = 1 + k * NP; y0 = 1 + r * NP; im8 = cell(F, cuts, c["name"], f)
            canvas.paste(Image.fromarray(im8 if im8 is not None else np.full((NP, NP), 215, np.uint8)).convert("RGB"), (x0, y0))
            cxp = x0 + NP / 2 - 0.5; cyp = y0 + NP / 2 - 0.5; g = 0.45 / sc; l = 0.35 / sc
            for dx, dy in [(-1, 0), (0, 1)]: d.line([cxp + dx * g, cyp + dy * g, cxp + dx * (g + l), cyp + dy * (g + l)], fill=(0, 150, 220), width=1)
            d.rectangle([x0, y0, x0 + NP - 1, y0 + NP - 1], outline=(120, 120, 120))
            if r == 0: d.text((x0 + 3, y0 + NP - 13), f.upper(), fill=(180, 0, 0))
        if NR > 6:
            xl = 6 * NP + 6; yl = 3 + r * NP; nm = c["name"].split(" ")[1]
            d.text((xl, yl), "no. %d" % (s + r + 1), fill=(180, 0, 0)); d.text((xl, yl + 12), nm[:10], fill=(0, 0, 0)); d.text((xl, yl + 23), nm[10:], fill=(0, 0, 0))
            if "m_f129" in c and "type_best" in c: d.text((xl, yl + 36), "F129 %.2f" % c.m_f129, fill=(0, 0, 0)); d.text((xl, yl + 48), str(c.type_best) if str(c.type_best).startswith("T") else "model fit", fill=(0, 0, 0))
        else: d.text((4, 3 + r * NP), "%d  %s" % (s + r + 1, c["name"].split(" ")[1]), fill=(180, 0, 0))
        idx.append(dict(sheet=n0 + s // NR, row=r + 1, number=s + r + 1, name=c["name"], field=c.field))
    q = 88
    while True:
        b = io.BytesIO(); canvas.save(b, "WEBP", quality=q)
        if b.tell() < MAXB or q <= 30: break
        q -= 8
    fn = "%s/sheet_%02d.webp" % (outdir, n0 + s // NR); open(fn, "wb").write(b.getvalue()); print(fn, b.tell(), "bytes, quality", q, flush=True)
pd.DataFrame(idx).to_csv(outdir + "/sheets_index.csv", index=False)
