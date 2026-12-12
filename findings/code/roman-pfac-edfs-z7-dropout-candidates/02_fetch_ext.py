"""Fetch filter curves and spectral templates from live public sources and record a manifest (URL, date, bytes, status).
Nothing is taken from memory: a source that cannot be reached is recorded as FAILED and is not used.
  filters   : SVO Filter Profile Service (ascii transmission curves, wavelength in Angstrom)
  galaxies  : EAZY tweak_fsps_QSF_12_v3 (12 FSPS templates, with emission lines), eazy-photoz GitHub repository
  IGM       : Inoue et al. 2014 coefficient tables (LAFcoeff.txt, DLAcoeff.txt) shipped with eazy-photoz
  quasar    : Selsing et al. 2016 X-shooter composite (GitHub jselsing/QuasarComposite)
  dwarfs    : SpeX Prism Library spectra distributed with SPLAT (GitHub aburgasser/splat), best three per subtype M6..T9
              ATMO 2020 chemical-equilibrium models and BT-Settl (CIFIST) models, SVO theoretical spectra service
usage: 02_fetch_ext.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import re, io, csv, time, datetime, requests, pandas as pd
O = "work/highz/ext"; os.makedirs(O + "/filters", exist_ok=True); os.makedirs(O + "/templates", exist_ok=True)
for d in ("eazy", "spex", "atmo2020", "btsettl", "qso"): os.makedirs(O + "/templates/" + d, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "python-requests"
man = []
def get(url, dest, minbytes=200, binary=True):
    if os.path.exists(dest) and os.path.getsize(dest) >= minbytes:
        man.append(dict(file=dest[len(O) + 1:], url=url, bytes=os.path.getsize(dest), status="cached", utc=datetime.datetime.utcfromtimestamp(os.path.getmtime(dest)).isoformat(timespec="seconds"))); return True
    err = ""
    for t in range(4):
        try:
            r = S.get(url, timeout=120)
            if r.status_code == 200 and len(r.content) >= minbytes:
                open(dest, "wb").write(r.content)
                man.append(dict(file=dest[len(O) + 1:], url=url, bytes=len(r.content), status="OK", utc=datetime.datetime.utcnow().isoformat(timespec="seconds"))); return True
            err = "HTTP %d, %d bytes" % (r.status_code, len(r.content))
        except Exception as e:
            err = repr(e)[:80]
        time.sleep(2)
    man.append(dict(file=dest[len(O) + 1:], url=url, bytes=0, status="FAILED " + err, utc=datetime.datetime.utcnow().isoformat(timespec="seconds"))); return False

# ---------------- filters
FILT = ["Roman/WFI.F062", "Roman/WFI.F087", "Roman/WFI.F106", "Roman/WFI.F129", "Roman/WFI.F146", "Roman/WFI.F158", "Roman/WFI.F184", "Roman/WFI.F213",
        "Euclid/VIS.vis", "Euclid/NISP.Y", "Euclid/NISP.J", "Euclid/NISP.H",
        "CTIO/DECam.g", "CTIO/DECam.r", "CTIO/DECam.i", "CTIO/DECam.z", "CTIO/DECam.Y",
        "Subaru/HSC.g", "Subaru/HSC.r", "Subaru/HSC.i", "Subaru/HSC.z", "Subaru/HSC.Y",
        "Paranal/VISTA.Y", "Paranal/VISTA.J", "Paranal/VISTA.H", "Paranal/VISTA.Ks",
        "WISE/WISE.W1", "WISE/WISE.W2", "Spitzer/IRAC.I1", "Spitzer/IRAC.I2",
        "PAN-STARRS/PS1.g", "PAN-STARRS/PS1.r", "PAN-STARRS/PS1.i", "PAN-STARRS/PS1.z", "PAN-STARRS/PS1.y",
        "BOK/BASS.g", "BOK/BASS.r", "KPNO/MzLS.z",
        "HST/ACS_WFC.F606W", "HST/ACS_WFC.F814W", "HST/WFC3_IR.F125W", "HST/WFC3_IR.F140W", "HST/WFC3_IR.F160W",
        "JWST/NIRCam.F115W", "JWST/NIRCam.F150W", "JWST/NIRCam.F277W", "JWST/NIRCam.F444W", "CFHT/MegaCam.u"]
for f in FILT:
    get("https://svo2.cab.inta-csic.es/theory/fps/getdata.php?format=ascii&id=" + f, "%s/filters/%s.dat" % (O, f.replace("/", "_")), minbytes=100)

# ---------------- EAZY templates and IGM coefficients
G = "https://raw.githubusercontent.com/gbrammer/eazy-photoz/master/templates/"
for i in range(1, 13):
    get(G + "fsps_full/tweak_fsps_QSF_12_v3_%03d.dat" % i, "%s/templates/eazy/tweak_fsps_QSF_12_v3_%03d.dat" % (O, i), 10000)
get(G + "fsps_full/tweak_fsps_QSF_12_v3.param", O + "/templates/eazy/tweak_fsps_QSF_12_v3.param", 100)
get(G + "LAFcoeff.txt", O + "/templates/eazy/LAFcoeff.txt", 500)
get(G + "DLAcoeff.txt", O + "/templates/eazy/DLAcoeff.txt", 500)
get(G + "erb2010_highEW.dat", O + "/templates/eazy/erb2010_highEW.dat", 1000)

# ---------------- quasar composite
get("https://raw.githubusercontent.com/jselsing/QuasarComposite/master/Selsing2015.dat", O + "/templates/qso/Selsing2015.dat", 10000)

# ---------------- SpeX prism spectra via SPLAT
db = O + "/templates/spex/spectral_data.csv"
if get("https://raw.githubusercontent.com/aburgasser/splat/HEAD/src/splat/db/spectral_data.csv", db, 10000):
    D = pd.read_csv(db, encoding="utf-8-sig")
    D = D[(D.INSTRUMENT == "SPEX-PRISM") & (D.QUALITY_FLAG == "OK") & (D.PUBLISHED == "Y")].copy()
    def num(t):
        m = re.match(r"^([MLT])(\d(?:\.\d)?)$", str(t).strip())
        return None if not m else {"M": 0, "L": 10, "T": 20}[m.group(1)] + float(m.group(2))
    D["st"] = D.SPEX_TYPE.map(num); D = D[D.st.notna() & (D.st >= 6)]
    D["MEDIAN_SNR"] = pd.to_numeric(D.MEDIAN_SNR, errors="coerce")
    D = D[~D.SPEX_GRAVITY_CLASSIFICATION.fillna("").isin(["VL-G", "INT-G"])]
    D["sti"] = D.st.round().astype(int)
    pick = D.sort_values("MEDIAN_SNR", ascending=False).groupby("sti").head(3).sort_values(["sti", "MEDIAN_SNR"], ascending=[True, False])
    rows = []
    for r in pick.itertuples():
        fn = r.DATA_FILE + ".gz"
        ok = get("https://raw.githubusercontent.com/aburgasser/splat/HEAD/src/splat/resources/Spectra/Public/SPEX-PRISM/" + fn, "%s/templates/spex/%s" % (O, fn), 2000)
        rows.append(dict(file=fn, spex_type=r.SPEX_TYPE, st_num=r.st, snr=r.MEDIAN_SNR, source_key=r.SOURCE_KEY, bibcode=r.BIBCODE, ok=ok))
    pd.DataFrame(rows).to_csv(O + "/templates/spex/picked.csv", index=False)

# ---------------- model atmospheres from the SVO theory server
def svo_models(model, sel, sub):
    url = "https://svo2.cab.inta-csic.es/theory/newov2/ssap.php?model=%s&REQUEST=queryData" % model
    try:
        x = S.get(url, timeout=180).text
    except Exception as e:
        man.append(dict(file="templates/%s/(listing)" % sub, url=url, bytes=0, status="FAILED " + repr(e)[:80], utc=datetime.datetime.utcnow().isoformat(timespec="seconds"))); return
    names = re.findall(r'<FIELD ID="([^"]+)"', x)
    rows = []
    for tr in re.findall(r"<TR>\s*(.*?)</TR>", x, re.S):
        td = [re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", v) for v in re.findall(r"<TD>(.*?)</TD>", tr, re.S)]
        rows.append(dict(zip(names, td)))
    L = pd.DataFrame(rows)
    man.append(dict(file="templates/%s/(listing %d models)" % (sub, len(L)), url=url, bytes=len(x), status="OK" if len(L) else "FAILED empty", utc=datetime.datetime.utcnow().isoformat(timespec="seconds")))
    if not len(L): return
    for c in ("teff", "logg", "meta"):
        if c in L: L[c] = pd.to_numeric(L[c], errors="coerce")
    L = sel(L); out = []
    for r in L.itertuples():
        fn = "%s_t%04d_g%.1f.txt" % (sub, r.teff, r.logg)
        ok = get(getattr(r, "_%d" % (list(L.columns).index("Access.Reference") + 1)) + "&format=ascii", "%s/templates/%s/%s" % (O, sub, fn), 5000)
        out.append(dict(file=fn, teff=r.teff, logg=r.logg, ok=ok))
    pd.DataFrame(out).to_csv("%s/templates/%s/picked.csv" % (O, sub), index=False)

def sel_atmo(L):
    L = L[L.logg.isin([4.5, 5.0])]
    return L[L.teff.isin([250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000, 1200, 1400, 1600, 1800, 2000])]
def sel_bt(L):
    if "meta" in L: L = L[L.meta == 0]
    L = L[L.logg.isin([5.0])]
    return L[L.teff.isin([1200, 1400, 1600, 1800, 2000, 2200, 2400, 2600, 2800, 3000, 3200, 3500, 3800, 4200, 5000, 6000])]
svo_models("atmo2020_ceq", sel_atmo, "atmo2020")
svo_models("bt-settl-cifist", sel_bt, "btsettl")

M = pd.DataFrame(man); M.to_csv(O + "/manifest.csv", index=False)
print(M.status.str.split().str[0].value_counts().to_string())
print(M[M.status.str.startswith("FAILED")].to_string())
