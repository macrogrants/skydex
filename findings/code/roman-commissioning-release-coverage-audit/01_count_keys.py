#!/usr/bin/env python3
# muse_coverage 01: streaming count of data/index/keys.tsv per frozen RULES.md (2026-12-12)
import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import re, csv, json, sys
from collections import Counter, defaultdict

KEYS = "data/index/keys.tsv"
OUTDIR = "work/muse_coverage"
os.makedirs(OUTDIR, exist_ok=True)

pat_det = re.compile(r"^(r\d+)_(\d+)_wfi(\d+)_(\w+)_(\w+)$")
pat_l3  = re.compile(r"^(r\d+)_p_(\w+)_(\d+[mp]\d+x\d+y\d+)_(\w+)_(\w+)$")

progs = {}
def P(prog):
    if prog not in progs:
        progs[prog] = dict(
            files=Counter(), suffix_files=Counter(),
            l2cal_detexp=set(), l2_bases=set(), l2_visits=set(), l2_filters=set(), l2_dets=set(),
            l2_base_det=defaultdict(set), l2_base_filt={}, l2_suf_by_det=defaultdict(set),
            l4cat_detexp=set(), l4_bases=set(), l4_filters=set(), l4_dets=set(), l4_suf_by_det=defaultdict(set),
            l3_cells=set(), l3_coadd_cf=set(), l3_asn_cf=set(), l3_filters=set(), l3_vtok=set(),
            l3_coadd_cells=set(),
            filt_detexp_l2=defaultdict(set), filt_detexp_l4=defaultdict(set),
            l4cell_cat_cf=set(), l4cell_files=Counter(),
        )
    return progs[prog]

unparsed = Counter(); unparsed_ex = []
total = 0
with open(KEYS) as fh:
    for line in fh:
        total += 1
        key = line.split("\t",1)[0].strip()
        parts = key.split("/")
        if len(parts) != 5 or parts[0]!="roman" or parts[2] not in parts:
            unparsed["badpath"] += 1
            if len(unparsed_ex)<20: unparsed_ex.append(key)
            continue
        prog, level, fname = parts[2], parts[3], parts[4]
        stem = fname.rsplit(".",1)[0]
        d = P(prog); d["files"][level]+=1
        if level in ("L2","L4"):
            m = pat_det.match(stem)
            if not m:
                if level=="L4":
                    m3 = pat_l3.match(stem)
                    if m3:
                        _r, vtok, cell, filt, suf = m3.group(1), m3.group(2), m3.group(3), m3.group(4).upper(), m3.group(5)
                        d["suffix_files"][(level,suf)]+=1; d["l4cell_files"][suf]+=1
                        if suf=="cat": d["l4cell_cat_cf"].add((cell,filt))
                        continue
                unparsed[level] += 1
                if len(unparsed_ex)<20: unparsed_ex.append(key)
                continue
            visit, seq, det, filt, suf = m.group(1), m.group(2), "wfi"+m.group(3), m.group(4).upper(), m.group(5)
            base = visit+"_"+seq
            d["suffix_files"][(level,suf)]+=1
            dk = (base,det)
            if level=="L2":
                d["l2_suf_by_det"][dk].add(suf)
                if suf=="cal":
                    d["l2cal_detexp"].add(dk); d["l2_bases"].add(base); d["l2_visits"].add(visit)
                    d["l2_filters"].add(filt); d["l2_dets"].add(det)
                    d["l2_base_det"][base].add(det); d["l2_base_filt"][base]=filt
                    d["filt_detexp_l2"][filt].add(dk)
            else:
                d["l4_suf_by_det"][dk].add(suf)
                if suf=="cat":
                    d["l4cat_detexp"].add(dk); d["l4_bases"].add(base)
                    d["l4_filters"].add(filt); d["l4_dets"].add(det)
                    d["filt_detexp_l4"][filt].add(dk)
        elif level=="L3":
            m = pat_l3.match(stem)
            if not m:
                unparsed[level] += 1
                if len(unparsed_ex)<20: unparsed_ex.append(key)
                continue
            _r, vtok, cell, filt, suf = m.group(1), m.group(2), m.group(3), m.group(4).upper(), m.group(5)
            d["suffix_files"][(level,suf)]+=1
            d["l3_cells"].add(cell); d["l3_vtok"].add(vtok)
            if suf=="coadd":
                d["l3_coadd_cf"].add((cell,filt)); d["l3_coadd_cells"].add(cell); d["l3_filters"].add(filt)
            elif suf=="asn":
                d["l3_asn_cf"].add((cell,filt))
        else:
            unparsed["level:"+level]+=1
            if len(unparsed_ex)<20: unparsed_ex.append(key)

print(f"total lines {total} programs {len(progs)} unparsed {dict(unparsed)}")

rows=[]
filt_rows=[]
anom = dict(detector_count_dist={}, suffix_missing=Counter(), examples={})
for prog in sorted(progs, key=lambda x: int(x) if x.isdigit() else x):
    d=progs[prog]
    sf = dict(d["suffix_files"])
    def sfget(l,s): return sf.get((l,s),0)
    rows.append(dict(
        program=prog,
        files_total=sum(d["files"].values()),
        files_L2=d["files"].get("L2",0), files_L3=d["files"].get("L3",0), files_L4=d["files"].get("L4",0),
        L2_cal_files=sfget("L2","cal"), L2_wcs_files=sfget("L2","wcs"), L2_preview_files=sfget("L2","preview"), L2_thumb_files=sfget("L2","thumb"),
        L2_suffixes=";".join(sorted({s for (l,s) in sf if l=="L2"})),
        L2_cal_detexp=len(d["l2cal_detexp"]), L2_exposures=len(d["l2_bases"]), L2_visits_keys=len(d["l2_visits"]),
        L2_filters=",".join(sorted(d["l2_filters"])), L2_nfilters=len(d["l2_filters"]),
        L2_detectors=",".join(sorted(d["l2_dets"])), L2_ndetectors=len(d["l2_dets"]),
        L4_cat_files=sfget("L4","cat"), L4_segm_files=sfget("L4","segm"),
        L4_suffixes=";".join(sorted({s for (l,s) in sf if l=="L4"})),
        L4_cat_detexp=len(d["l4cat_detexp"]), L4_exposures=len(d["l4_bases"]),
        L4_filters=",".join(sorted(d["l4_filters"])),
        L4_cell_cat_files=d["l4cell_files"].get("cat",0), L4_cell_segm_files=d["l4cell_files"].get("segm",0), L4_cell_cat_cellfilter=len(d["l4cell_cat_cf"]),
        L3_coadd_files=sfget("L3","coadd"), L3_asn_files=sfget("L3","asn"), L3_preview_files=sfget("L3","preview"), L3_thumb_files=sfget("L3","thumb"),
        L3_suffixes=";".join(sorted({s for (l,s) in sf if l=="L3"})),
        L3_cells_all=len(d["l3_cells"]), L3_cells_coadd=len(d["l3_coadd_cells"]), L3_cellfilter_coadd=len(d["l3_coadd_cf"]),
        L3_filters=",".join(sorted(d["l3_filters"])), L3_visittokens=len(d["l3_vtok"]),
    ))
    for filt in sorted(set(d["l2_filters"])|set(d["l4_filters"])|set(d["l3_filters"])):
        filt_rows.append(dict(program=prog, filter=filt,
            L2_cal_detexp=len(d["filt_detexp_l2"].get(filt,set())),
            L4_cat_detexp=len(d["filt_detexp_l4"].get(filt,set())),
            L3_coadd_cellfilt=sum(1 for (c,f) in d["l3_coadd_cf"] if f==filt),
            L3_asn_cellfilt=sum(1 for (c,f) in d["l3_asn_cf"] if f==filt),
        ))
    # A1 detector count distribution per base
    dist=Counter(len(v) for v in d["l2_base_det"].values())
    anom["detector_count_dist"][prog]=dict(sorted(dist.items()))
    ex=[b for b,v in d["l2_base_det"].items() if len(v)!=18][:5]
    if ex: anom["examples"].setdefault("detectors_ne_18",[]).append((prog,ex))
    # A2 suffix missing among cal detexp
    for dk in d["l2cal_detexp"]:
        s=d["l2_suf_by_det"].get(dk,set())
        for need in ("wcs","preview","thumb"):
            if need not in s: anom["suffix_missing"][f"L2cal_missing_{need}"]+=1
    for dk in d["l4cat_detexp"]:
        s=d["l4_suf_by_det"].get(dk,set())
        if "segm" not in s: anom["suffix_missing"]["L4cat_missing_segm"]+=1

with open(f"{OUTDIR}/per_program.csv","w",newline="") as fh:
    w=csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(f"{OUTDIR}/per_filter.csv","w",newline="") as fh:
    w=csv.DictWriter(fh, fieldnames=list(filt_rows[0].keys())); w.writeheader(); w.writerows(filt_rows)
anom["suffix_missing"]=dict(anom["suffix_missing"])
anom["unparsed"]=dict(unparsed); anom["unparsed_examples"]=unparsed_ex
anom["total_lines"]=total; anom["n_programs"]=len(progs)
anom["programs"]=sorted(progs, key=lambda x: int(x) if x.isdigit() else x)
with open(f"{OUTDIR}/anomalies_intermediate.json","w") as fh: json.dump(anom,fh,indent=1,default=str)
print(f"wrote per_program.csv {len(rows)} rows, per_filter.csv {len(filt_rows)} rows")
print("suffix_missing:", anom["suffix_missing"])
