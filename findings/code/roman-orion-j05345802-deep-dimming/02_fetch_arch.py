"""Fetch archival catalogues for one field from VizieR (CfA mirror, IDIA fallback) inside the field's bounding box.
usage: 02_fetch_arch.py <field> [cat ...]
Outputs: work/irvar/arch/<field>/<name>.parquet (all VizieR columns, numeric where possible) and query log.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import vz, pandas as pd

CATS = {  # name: (VizieR table, columns)
    "tmass": ("II/246/out", "**"),
    "vision": ("J/A+A/587/A153/science", "**"),
    "gcs": ("II/319/gcs9", "**"),
    "gps": ("II/316/gps6", "UGPS,m,RAICRS,DEICRS,Jmag,e_Jmag,Hmag,e_Hmag,Kmag1,e_Kmag1,Kmag2,e_Kmag2,Epoch,cl,p*,Jflags,Hflags,Kflag1,Kflag2"),
    "vhs": ("II/367/vhs_dr5", "**"),
    "vvv": ("II/348/vvv2", "RAJ2000,DEJ2000,iauname,mClass,Zmag3,e_Zmag3,Zperrbits,Ymag3,e_Ymag3,Yperrbits,Jmag3,e_Jmag3,Jperrbits,Hmag3,e_Hmag3,Hperrbits,Ksmag3,e_Ksmag3,Ksperrbits"),
    "virac2": ("II/387/virac2", "srcid,RAJ2000,DEJ2000,Nep,pmRA,e_pmRA,pmDE,e_pmDE,UWE,Zmag,e_Zmag,Ymag,e_Ymag,Jmag,e_Jmag,o_Jmag,Hmag,e_Hmag,o_Hmag,Ksmag,e_Ksmag,o_Ksmag,KsEp1,KsEpl,MedKsmag,SIKsmag,etaKs"),
    "denis": ("B/denis/denis", "**"),
    "allwise": ("II/328/allwise", "*,W1mag,e_W1mag,W2mag,e_W2mag,W3mag,e_W3mag,W4mag,e_W4mag,ccf,ex,var,qph,pmRA,pmDE,d2M"),
    "catwise": ("II/365/catwise", "*"),
    "unwise": ("II/363/unwise", "*"),
    "megeath": ("J/AJ/144/192/table1", "**"),
    "hst_robberto": ("J/ApJS/207/10", "**"),
    "gaia": ("I/355/gaiadr3", "Source,RA_ICRS,DE_ICRS,Plx,e_Plx,PM,pmRA,e_pmRA,pmDE,e_pmDE,RUWE,Gmag,BPmag,RPmag,VarFlag,Dup,NSS"),
    "gaiavar": ("I/358/vclassre", "**"),
    "vsx": ("B/vsx/vsx", "**"),
    "gcvs": ("B/gcvs/gcvs_cat", "**"),
    "glimpse": ("II/293/glimpse", "**"),
    "vcns": ("J/A+A/572/A116/catalog", "**"),
    "povich": ("J/ApJS/194/14/catalog", "**"),
    "ps1": ("II/349/ps1", "RAJ2000,DEJ2000,objID,Qual,Epoch,Ns,Nd,gmag,rmag,imag,zmag,ymag,e_zmag,e_ymag,yKmag"),
}
FIELD_CATS = {
    "orion": ["tmass", "vision", "gcs", "vhs", "denis", "allwise", "catwise", "megeath", "hst_robberto", "gaia", "gaiavar", "vsx", "gcvs", "ps1"],
    "carina": ["tmass", "vcns", "gaia", "denis", "allwise", "glimpse", "povich", "gaiavar", "vsx", "gcvs"],
    "p1019": ["tmass", "virac2", "gaia", "vvv", "allwise", "glimpse", "gaiavar", "vsx", "gcvs"],
    "p1053": ["tmass", "gps", "gaia", "allwise", "glimpse", "gaiavar", "vsx", "gcvs"],
}


def field_boxes(field, pad=0.02):
    """Bounding boxes (ra0, ra1, dec0, dec1), one per sky-separated group of pointings, from the L4 index."""
    ix = pd.read_csv(os.path.join(W, "l4", field + "_index.csv"))
    P = []
    for s in ix["wcsinfo.s_region"]:
        v = np.array(s.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2); P.append(v)
    P = np.array(P); cen = P.mean(1)
    # group by 1.5 deg cells
    key = np.round(cen[:, 0] / 3.0).astype(int) * 1000 + np.round(cen[:, 1] / 3.0).astype(int)
    out = []
    for k in np.unique(key):
        q = P[key == k].reshape(-1, 2); dc = q[:, 1].mean()
        out.append((q[:, 0].min() - pad / np.cos(np.radians(dc)), q[:, 0].max() + pad / np.cos(np.radians(dc)), q[:, 1].min() - pad, q[:, 1].max() + pad))
    return out


if __name__ == "__main__":
    field = sys.argv[1]; names = sys.argv[2:] or FIELD_CATS[field]
    OUT = os.path.join(W, "arch", field); os.makedirs(OUT, exist_ok=True)
    boxes = field_boxes(field)
    print(field, "boxes:", [tuple(round(x, 3) for x in b) for b in boxes], flush=True)
    for nm in names:
        dest = os.path.join(OUT, nm + ".parquet")
        if os.path.exists(dest): print(nm, "exists"); continue
        src, cols = CATS[nm]; parts = []
        try:
            for ib, b in enumerate(boxes):
                # split wide boxes into declination strips of <= 0.5 deg to keep responses modest
                nd = max(1, int(np.ceil((b[3] - b[2]) / 0.5)))
                edges = np.linspace(b[2], b[3], nd + 1)
                for j in range(nd):
                    tabs = vz.box(src, b[0], b[1], edges[j], edges[j + 1], "%s_%s_b%d_s%d" % (field, nm, ib, j), cols=cols)
                    for tn, df in tabs:
                        df["_table"] = tn; parts.append(df)
            if not parts: print(nm, "NO ROWS"); continue
            d = pd.concat(parts, ignore_index=True)
            d = vz.num(d, [c for c in d.columns if c != "_table"])
            d = d.drop_duplicates()
            d.to_parquet(dest)
            print(nm, src, len(d), "rows", list(d.columns)[:12], flush=True)
        except Exception as e:
            print(nm, "FAILED", str(e)[:200], flush=True)
