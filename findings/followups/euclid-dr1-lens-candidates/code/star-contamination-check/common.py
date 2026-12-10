"""Shared helpers: plain TAP sync queries with a generic User-Agent. Stdlib only."""
import urllib.request, urllib.parse, csv, io, time, sys, os, math, json
UA={"User-Agent":"Mozilla/5.0 (generic-archive-client)"}
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,"..","out"); RAW=os.path.join(HERE,"..","raw")
TAPS={"irsa":"https://irsa.ipac.caltech.edu/TAP/sync",
      "gaia":"https://gea.esac.esa.int/tap-server/tap/sync",
      "vizier":"https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
      "datalab":"https://datalab.noirlab.edu/tap/sync",
      "simbad":"https://simbad.cds.unistra.fr/simbad/sim-tap/sync"}
class LookupFailed(Exception): pass
def tap(svc,q,timeout=120,tries=3,maxrec=None):
    """Return list of dict rows. Raises LookupFailed (never returns [] on error)."""
    d={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}
    if maxrec: d["MAXREC"]=str(maxrec)
    last=""
    for i in range(tries):
        try:
            req=urllib.request.Request(TAPS[svc],data=urllib.parse.urlencode(d).encode(),headers=UA)
            t=urllib.request.urlopen(req,timeout=timeout).read().decode("utf-8","replace")
            if t.lstrip().startswith("<"):
                last=t[:300]; time.sleep(3); continue
            return list(csv.DictReader(io.StringIO(t)))
        except Exception as e:
            last=repr(e)[:300]
            try: last+=" | "+e.read().decode()[:300]
            except Exception: pass
            time.sleep(3)
    raise LookupFailed(f"{svc}: {last}")
def sep_arcsec(ra1,de1,ra2,de2):
    r=math.radians; a=math.sin(r(de2-de1)/2)**2+math.cos(r(de1))*math.cos(r(de2))*math.sin(r(ra2-ra1)/2)**2
    return math.degrees(2*math.asin(math.sqrt(a)))*3600
def pairs():
    p=os.path.join(HERE,"..","raw","catalog.csv")
    return [r for r in csv.DictReader(open(p)) if r["kind"]=="pair"]
def f(x):
    try: return float(x)
    except Exception: return float("nan")
def wcsv(path,rows,cols=None):
    cols=cols or list(rows[0].keys())
    with open(path,"w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=cols,extrasaction="ignore"); w.writeheader(); w.writerows(rows)
