"""Fetch spectral templates from live public sources.
 spex   : SpeX Prism Library as distributed in the SPLAT repository (aburgasser/splat, GitHub): metadata tables, the 30 dwarf
          standards (M0-T9) and every spectrum with QUALITY_FLAG OK whose source has a literature type M5 or later
 sonora : Sonora Bobcat cloud-free model spectra, solar metallicity (Marley et al. 2021, Zenodo 10.5281/zenodo.5063476, spectra_m+0.0.tar.gz)
 qso    : Selsing et al. 2016 quasar composite (jselsing/QuasarComposite, GitHub)
 eazy   : galaxy templates of EAZY (gbrammer/eazy-photoz, GitHub): tweak_fsps_QSF_12_v3 (12 FSPS templates incl. dusty and old)
usage: 02_fetch_templates.py [spex|sonora|qso|eazy ...]
"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import re, tarfile
T = W + "/templates"
what = sys.argv[1:] or ["spex", "qso", "eazy", "sonora"]


def rd(f):
    return pd.read_csv(io.StringIO(open(f, newline="").read().replace("\r\n", "\n").replace("\r", "\n")))


if "spex" in what:
    R = "https://raw.githubusercontent.com/aburgasser/splat/main/src/splat/resources/"
    D = T + "/spex"
    http_get(R + "Libraries/STANDARDS_DWARF_SPEX-PRISM.csv", D + "/STANDARDS_DWARF_SPEX-PRISM.csv", ctx="spex")
    http_get(R + "Spectra/Public/SPEX-PRISM/spectra.csv", D + "/spectra.csv", ctx="spex")
    http_get(R + "Spectra/Public/SPEX-PRISM/sources.csv", D + "/sources.csv", ctx="spex")
    st = rd(D + "/STANDARDS_DWARF_SPEX-PRISM.csv"); sp = rd(D + "/spectra.csv"); so = rd(D + "/sources.csv")
    m = sp.merge(so[["SOURCE_KEY", "LIT_TYPE", "OPT_TYPE", "NIR_TYPE", "OBJECT_TYPE", "LUMINOSITY_CLASS", "METALLICITY_CLASS", "GRAVITY_CLASS_OPTICAL", "GRAVITY_CLASS_NIR", "BINARY", "SBINARY", "DESIGNATION", "RA", "DEC"]], on="SOURCE_KEY", how="left")

    def num(s):
        g = re.match(r"\s*(sd|esd|usd|d/sd|d)?\s*([MLTY])\s*(\d+(\.\d+)?)", str(s))
        return np.nan if not g else {"M": 0, "L": 10, "T": 20, "Y": 30}[g.group(2)] + float(g.group(3))
    m["sptn"] = [num(a) if np.isfinite(num(a)) else num(b) for a, b in zip(m.LIT_TYPE, m.NIR_TYPE)]
    m["is_std"] = m.FILENAME.isin(st.FILENAME)
    sel = m[m.is_std | ((m.QUALITY_FLAG == "OK") & (m.sptn >= 5))].copy()
    print("spectra selected", len(sel), "standards", sel.is_std.sum(), flush=True)
    ok = []
    for i, fn in enumerate(sel.FILENAME):
        dest = D + "/fits/" + fn + ".gz"
        try:
            http_get(R + "Spectra/Public/SPEX-PRISM/" + fn + ".gz", dest, ctx="spex_spec", tries=2, timeout=60); ok.append(True)
        except Exception as e:
            ok.append(False)
        if i % 200 == 0: print(i, sum(ok), flush=True)
    sel["fetched"] = ok
    sel.to_csv(D + "/selected.csv", index=False); print("fetched", sum(ok), "of", len(sel))

if "qso" in what:
    http_get("https://raw.githubusercontent.com/jselsing/QuasarComposite/master/Selsing2015.dat", T + "/qso/Selsing2015.dat", ctx="qso")
    print(open(T + "/qso/Selsing2015.dat").read()[:400])

if "eazy" in what:
    R = "https://raw.githubusercontent.com/gbrammer/eazy-photoz/master/templates/fsps_full/"
    for i in range(1, 13):
        http_get(R + "tweak_fsps_QSF_12_v3_%03d.dat" % i, T + "/eazy/tweak_fsps_QSF_12_v3_%03d.dat" % i, ctx="eazy")
    http_get(R + "tweak_fsps_QSF_12_v3.param", T + "/eazy/tweak_fsps_QSF_12_v3.param", ctx="eazy")
    http_get(R + "fsps_QSF_12_v3.param", T + "/eazy/fsps_QSF_12_v3.param", ctx="eazy")
    print(open(T + "/eazy/tweak_fsps_QSF_12_v3.param").read())

if "sonora" in what:
    tar = T + "/sonora/spectra_m+0.0.tar.gz"
    http_get("https://zenodo.org/api/records/5063476/files/spectra_m+0.0.tar.gz/content", tar, ctx="sonora", timeout=3600)
    out = T + "/sonora/spectra_m+0.0"; os.makedirs(out, exist_ok=True); n = 0
    with tarfile.open(tar) as tf:
        for mem in tf:
            b = os.path.basename(mem.name)
            g = re.match(r"sp_t(\d+)g(\d+)nc_m0\.0", b)
            if not (mem.isfile() and g): continue
            if int(g.group(2)) not in (100, 316, 1000, 3160) or int(g.group(1)) > 2400: continue
            data = tf.extractfile(mem).read()        # read into memory and write under our own name: nothing from the archive chooses a path
            open(out + "/" + re.sub(r"[^A-Za-z0-9_.+-]", "_", b), "wb").write(data); n += 1
    print("sonora spectra extracted", n)
    os.remove(tar)
