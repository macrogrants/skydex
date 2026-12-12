"""Live cone queries of the parent catalogues around every field (VizieR mirrors). One CSV per field and catalogue in
work/qsopair/cat/<field>_<cat>.csv; every query is logged in work/qsopair/queries.log. Re-runnable (skips existing files).
usage: 03_parents.py [field ...]"""
import os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catq import *
warnings.simplefilter("ignore")
os.chdir(ROOT)
F = pd.read_csv(WORK + "/fields.csv")
geo = json.load(open(WORK + "/fp_geometry.json"))
# largest angular distance of any detector corner from the wfi01 reference direction
rfp = max(np.degrees(np.arccos(np.clip(np.array(c)[:, 0], -1, 1))).max() for c in geo.values())
print("focal-plane reach from the wfi01 reference point: %.3f deg" % rfp)
CATS = dict(
    dr16q=("VII/289/dr16q", "SDSS,RAJ2000,DEJ2000,z,r_z,Plate,MJD,Fiber,gmag,imag", None),
    milliquas=("VII/294/catalog", "Name,RAJ2000,DEJ2000,Type,Rmag,Bmag,z,rName,rz,XName,RName", None),
    gaia=("I/355/gaiadr3", "Source,RA_ICRS,DE_ICRS,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,epsi,sepsi,IPDfmp,RUWE,Gmag,BP-RP,QSO,Gal,PQSO,PGal,PSS,Dup", None),
    gaiaqso=("I/356/qsocand", "Source,RA_ICRS,DE_ICRS,GCS,Class,ClassSc,PQSO,PGal,ClassDSCC,ClassDCSSA,z,flagsQSOC,HostDet", None),
    quaia=("J/ApJ/964/69/quaiag200", "**", None),
    wise_r90=("J/ApJS/234/23/r90cat", "WISEA,RAJ2000,DEJ2000,W1mag,e_W1mag,W2mag,e_W2mag,W3mag,W4mag", None),
    wise_c75=("J/ApJS/234/23/c75cat", "WISEA,RAJ2000,DEJ2000,W1mag,e_W1mag,W2mag,e_W2mag,W3mag,W4mag", None),
    csc21=("IX/70/csc21mas", "2CXO,RAICRS,DEICRS,r0,r1,PA,signi,fe,fc,Fluxb,Fluxs,Fluxh", None),
    xmm=("IX/69/xmm4d13s", "4XMM,RA_ICRS,DE_ICRS,ePos,srcML,Flux8,e_Flux8,ext,extML", None),
    erass1=("J/A+A/682/A34/erass1-m", "IAUName,RA_ICRS,DE_ICRS,posErr,DetLike0,EXT,EXTLike,MLFlux1,e_MLFlux1", None),
    first=("VIII/92/first14", "FIRST,RAJ2000,DEJ2000,p(S),Fpeak,Fint,Rms,Maj,Min", None),
    vlass=("J/ApJS/255/30/comp", "CompName,RAJ2000,DEJ2000,Ftot,e_Ftot,Fpeak,e_Fpeak,DCMaj,DupFlag,QualFlag,PeakToRing,MainSample", None),
    desi=("V/161/zcatdr1", "TargetID,RAICRS,DEICRS,Survey,Prog,z,e_z,ZWARN,OType,SubType,delChi2,MType,Fg,Fr,Fz,F3.4,F4.6", None),
    cls=("J/ApJ/819/62/table5", "ID,RAJ2000,DEJ2000,PosErr,F0.5-10,F0.5-2,F2-10,SN0.5-7,HR", "F19"),
    marchesi=("J/ApJ/817/34/catalog", "ID,RAJ2000,DEJ2000,RAOdeg,DEOdeg,imag,RAKdeg,DEKdeg,Kmag,Flag,Star,zbest,zspec,q_zspec,Clsp,zphot,Clph,L2-10,NH", "F19"),
    vla3=("J/A+A/602/A2/table1", "VLA,RAJ2000,DEJ2000,Multi,CatCtp,RAcdeg,DEcdeg,Sep,Pfalse,zbest,F3GHz,XrayAGN,MIRAGN,SEDAGN,QMLAGN,SFG,HLAGN,MLAGN,RExcess", "F19"),
)
os.makedirs(WORK + "/cat", exist_ok=True)
want = sys.argv[1:]
for _, f in F.iterrows():
    if want and f["name"] not in want:
        continue
    rad = f.rad_exp + rfp + 0.02
    for cname, (table, cols, only) in CATS.items():
        if only and f["name"] != only:
            continue
        out = WORK + "/cat/%s_%s.csv" % (f["name"], cname)
        if os.path.exists(out):
            continue
        try:
            d = vizier(table, f.ra, f.dec, rad, cols=cols + ",_RAJ,_DEJ" if cols != "**" else "**,_RAJ,_DEJ")
            d.to_csv(out, index=False)
            print(f["name"], cname, len(d), flush=True)
        except Exception as e:
            print(f["name"], cname, "FAILED", repr(e)[:200], flush=True)
            open(out + ".failed", "w").write(repr(e))
