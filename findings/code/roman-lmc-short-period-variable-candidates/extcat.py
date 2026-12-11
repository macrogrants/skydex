"""Uniform view of the external variable-star lists downloaded by 02_fetch_catalogs.py.
load_all() -> DataFrame(cat, name, ra, dec, vtype, period [d], mag, band); positions in degrees (ICRS/J2000)."""
import os, re, io
import numpy as np, pandas as pd
import vlib as V

EXT = os.path.join(V.W, "ext")
BOX = (79.30, 81.26, -70.05, -69.06)
SIMBAD_VAR = {"LP*", "LP?", "EB*", "EB?", "RR*", "RR?", "cC*", "cC?", "dS*", "Mi*", "Mi?", "El*", "V*", "V*?", "Ce*", "Ce?", "Pu*", "WV*", "WV?",
              "Ev*", "DNe", "RV*", "No*", "CV*", "CV?", "BY*", "Ro*", "Er*", "Ir*", "SX*", "bC*", "gD*", "RC*", "RC?", "s*r", "s*b", "Or*", "TT*",
              "HB*", "Sy*", "XB*", "HXB", "LXB", "HX?", "Be*", "Be?", "Y*O", "Y*?", "a2*", "Psr", "AB*", "pA*", "pA?", "WR*", "Em*"}


def _sex(ra, dec):
    a = [float(x) for x in re.split(r"[:\s]+", ra.strip())]; d = re.split(r"[:\s]+", dec.strip().lstrip("+-"))
    d = [float(x) for x in d]; sg = -1 if dec.strip().startswith("-") else 1
    return 15 * (a[0] + a[1] / 60 + a[2] / 3600), sg * (d[0] + d[1] / 60 + d[2] / 3600)


_coord = re.compile(r"(\d{1,2}[: ]\s?\d{1,2}[: ]\s?\d{1,2}\.\d+)\s+([+-]\d{1,2}[: ]\s?\d{1,2}[: ]\s?\d{1,2}\.\d+)")


def _ident(path, cat, cls):
    rows = []
    for line in open(path):
        m = _coord.search(line)
        if not m: continue
        ra, dec = _sex(m.group(1), m.group(2))
        head = line[:m.start()].split()
        sub = " ".join(h for h in head[1:] if not re.match(r"^(LMC\d+\.\d+|\d+)$", h))
        rows.append((cat, head[0], ra, dec, cls + ("/" + sub if sub else "")))
    return pd.DataFrame(rows, columns=["cat", "name", "ra", "dec", "vtype"])


def _params(path, pcol, icol=1):
    d = {}
    for line in open(path):
        p = line.split()
        try: d[p[0]] = (float(p[pcol]), float(p[icol]))
        except Exception: pass
    return d


def ogle4():
    o = os.path.join(EXT, "ogle4"); out = []
    spec = {"rrlyr": [("RRab.dat", 3), ("RRc.dat", 3), ("RRd.dat", 3), ("aRRd.dat", 3)], "dsct": [("dsct.dat", 3)], "ecl": [("ecl.dat", 3), ("ell.dat", 3)],
            "cep": [("cepF.dat", 3), ("cep1O.dat", 3)], "acep": [("acepF.dat", 3), ("acep1O.dat", 3)], "t2cep": [("t2cep.dat", 3)], "hb": [("hb.dat", 3)]}
    for cls, files in spec.items():
        t = _ident(os.path.join(o, f"{cls}_ident.dat"), "OGLE4", cls)
        par = {}
        for f, pc in files: par.update(_params(os.path.join(o, f"{cls}_{f}"), pc))
        # ellipsoidal variables are listed in ecl_ident under ECL ids but in ell.dat under ELL ids
        t["period"] = [par.get(n, par.get(n.replace("-ECL-", "-ELL-"), (np.nan, np.nan)))[0] for n in t.name]
        t["mag"] = [par.get(n, par.get(n.replace("-ECL-", "-ELL-"), (np.nan, np.nan)))[1] for n in t.name]
        out.append(t)
    t = pd.concat(out, ignore_index=True); t["band"] = "I"
    return t


def ogle3():
    out = []
    for cls in ("lpv", "dpv", "rcb", "dsct", "ecl", "rrlyr"):
        p = os.path.join(EXT, f"ogle3_{cls}_ident.dat")
        if os.path.exists(p): out.append(_ident(p, "OGLE3", cls))
    t = pd.concat(out, ignore_index=True); t["period"] = np.nan; t["mag"] = np.nan; t["band"] = ""
    return t


def _tsv(name):
    p = os.path.join(EXT, name + ".tsv")
    if not os.path.exists(p): return None
    lines = [l for l in open(p) if l.strip() and not l.startswith("#")]
    hdr = lines[0].rstrip("\n").split("\t")
    rows = [l.rstrip("\n").split("\t") for l in lines[3:]]
    return pd.DataFrame([r for r in rows if len(r) == len(hdr)], columns=hdr).apply(lambda c: c.str.strip())


def _num(s): return pd.to_numeric(s, errors="coerce")


def load_all():
    out = [ogle4(), ogle3()]
    g = pd.read_csv(os.path.join(EXT, "gaia_vari.csv"))
    per = np.where(g.pf.notna(), g.pf, np.where(g.p1_o.notna(), g.p1_o, np.where(g.eb_freq.notna(), 1 / g.eb_freq, np.where(g.st_freq.notna(), 1 / g.st_freq,
                   np.where(g.ms_freq.notna(), 1 / g.ms_freq, np.nan)))))
    out.append(pd.DataFrame(dict(cat="GaiaDR3var", name="Gaia DR3 " + g.source_id.astype(str), ra=g.ra, dec=g.dec, vtype=g.best_class_name.fillna("vari_summary"),
                                 period=per, mag=g.phot_g_mean_mag, band="G")))
    t = _tsv("vsx")
    if t is not None:
        out.append(pd.DataFrame(dict(cat="VSX", name=t.Name, ra=_num(t.RAJ2000), dec=_num(t.DEJ2000), vtype=t.Type, period=_num(t.Period), mag=_num(t["max"]), band=t.n_max)))
    t = _tsv("eros2_kim2014")
    if t is not None:
        out.append(pd.DataFrame(dict(cat="EROS2", name=t["EROS-ID"], ra=_num(t.RAJ2000), dec=_num(t.DEJ2000), vtype=t.Vclass, period=_num(t.Per), mag=_num(t.Bmag), band="B_E")))
    t = _tsv("macho_var")
    if t is not None:
        out.append(pd.DataFrame(dict(cat="MACHO", name=t.Field + "." + t.Tile + "." + t.Seqn, ra=_num(t._RAJ2000), dec=_num(t._DEJ2000), vtype="class" + t.Class, period=_num(t.rPer),
                                     mag=_num(t.Vmag), band="V")))
    for nm, lab in (("macho_eb_faccioli2007", "MACHO_EB_F07"), ("macho_eb_derekas2007", "MACHO_EB_D07")):
        t = _tsv(nm)
        if t is not None:
            out.append(pd.DataFrame(dict(cat="MACHO", name=t.MACHO, ra=_num(t._RAJ2000), dec=_num(t._DEJ2000), vtype=lab, period=_num(t.Per), mag=_num(t.Vmag), band="V")))
    t = _tsv("vmc_rrl_cusano2021")
    if t is not None:
        out.append(pd.DataFrame(dict(cat="VMC", name="VMC " + t.VMC, ra=_num(t.RAJ2000), dec=_num(t.DEJ2000), vtype="RRL/" + t.Pmod, period=_num(t.Per), mag=_num(t["<Ksmag>"]), band="Ks")))
    t = _tsv("vmc_cep_ripepi2022")
    if t is not None:
        out.append(pd.DataFrame(dict(cat="VMC", name=t.Name, ra=_num(t.RAJ2000), dec=_num(t.DEJ2000), vtype="CEP/" + t.Mode, period=_num(t.Per), mag=_num(t.Ksmag), band="Ks")))
    p = os.path.join(EXT, "simbad.csv")
    if os.path.exists(p):
        s = pd.read_csv(p); s = s[s.otype.isin(SIMBAD_VAR)]
        out.append(pd.DataFrame(dict(cat="SIMBAD", name=s.main_id, ra=s.ra, dec=s.dec, vtype=s.otype, period=np.nan, mag=s.V, band="V")))
    a = pd.concat(out, ignore_index=True)
    a = a[(a.ra > BOX[0]) & (a.ra < BOX[1]) & (a.dec > BOX[2]) & (a.dec < BOX[3])].reset_index(drop=True)
    return a


if __name__ == "__main__":
    a = load_all()
    print(a.groupby("cat").size()); print(a.groupby(["cat", a.vtype.str.split("/").str[0]]).size().to_string()[:4000])
    a.to_parquet(os.path.join(EXT, "ext_all.parquet"))
