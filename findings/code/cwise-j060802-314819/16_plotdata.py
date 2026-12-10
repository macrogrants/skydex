"""Viewer plot data: offset along the CatWISE motion direction vs epoch (AllWISE, DECam, VHS), per candidate. -> res/plotdata.json"""
import sys, os, csv, json, math
res = sys.argv[1]; names = sys.argv[2:]
s4 = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "stage4.csv")))}
aw = json.load(open(os.path.join(res, "allwise_pos.json")))
yr = lambda m: round(2000 + (m - 51544.5) / 365.25, 3)
out = {}
for n in names:
    r = s4[n]; pa, pd = float(r["pmra"]), float(r["pmdec"]); mu = math.hypot(pa, pd); ua, ud = pa / mu, pd / mu; vm = float(r["v_jmjd"])
    pts = {"VHS": [], "DECam": [], "AllWISE": []}
    for p in csv.DictReader(open(os.path.join(res, "astrom_%s.csv" % n))):
        k = "VHS" if p["src"].startswith("VHS") else "DECam"
        pts[k].append([yr(float(p["mjd"])), round(float(p["dE"]) * ua + float(p["dN"]) * ud, 3), float(p["err"])])
    for x in aw[n]["rows"]:
        pts["AllWISE"].append([2010.5, round(float(x["dE"]) * ua + float(x["dN"]) * ud, 3), round(math.hypot(float(x["sigra"]) * ua, float(x["sigdec"]) * ud), 3)])
    line = [[2010.0, round(mu * (2010.0 - yr(vm)), 3)], [2018.0, round(mu * (2018.0 - yr(vm)), 3)]]
    out[n] = dict(points=pts, catwise_line=line, mu=mu)
json.dump(out, open(os.path.join(res, "plotdata.json"), "w"), indent=1); print(json.dumps(out)[:1500])
