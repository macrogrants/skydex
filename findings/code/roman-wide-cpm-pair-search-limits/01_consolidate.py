import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Consolidate pm vetted lists (read-only) into unified tables + provenance hashes. No pair matching here.
import csv, hashlib, pathlib
ROOT=pathlib.Path("the project root"); W=ROOT/"work/muse_widepairs"; T=W/"tables"; T.mkdir(parents=True,exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<20),b''): h.update(c)
    return h.hexdigest()[:16]
def read(p):
    with open(p,newline='') as f: return list(csv.DictReader(f))
def fl(x):
    try: return float(x)
    except: return float('nan')
prov=[]; primary=[]; secondary=[]; bulk=[]
def provadd(p,rows):
    prov.append(f"{p.relative_to(ROOT)} rows={len(rows)} sha256[:16]={sha(p)}")
# COSMOS final 76 -> primary (flag unverified/known-object components)
p=ROOT/"work/pm/cosmos/products/cosmos_candidates_final.csv"; rows=read(p); provadd(p,rows)
for r in rows:
    pool="primary"
    comp_flag=""
    if r.get('status')=='unverified': comp_flag="cosmos_unverified"
    elif r.get('status')=='known object': comp_flag="cosmos_known_object"
    primary.append(dict(sample="COSMOS_final",pool=pool,name=r['name'],ra=fl(r['ra']),dec=fl(r['dec']),t_roman=fl(r['t_roman']),
        pmra=fl(r['pmra']),pmdec=fl(r['pmdec']),err_ra=fl(r['pm_err']),err_dec=fl(r['pm_err']),
        mag_band="F158",mag=fl(r.get('F158')),cls=r.get('cls',''),dist_pm=fl(r.get('d_pc')),dist_note=r.get('dist_note',''),
        status=r.get('status',''),known=r.get('known',''),comp_flag=comp_flag,source_file=str(p.relative_to(ROOT))))
# EDFS 15 -> 10 primary + 2 secondary, 3 rejected dropped
p=ROOT/"work/pm/edfs1062/products/edfs_candidates.csv"; rows=read(p); provadd(p,rows)
for r in rows:
    rec=dict(sample="EDFS",pool="primary" if r.get('status')=='candidate' else ("secondary" if r.get('status','').startswith('mover outside') else "excluded_rejected"),
        name=r['name'],ra=fl(r['ra_roman']),dec=fl(r['dec_roman']),t_roman=fl(r['t_roman']),
        pmra=fl(r['comb_pmx']),pmdec=fl(r['comb_pmy']),err_ra=fl(r['comb_err']),err_dec=fl(r['comb_err']),
        mag_band="F158",mag=fl(r.get('F158')),cls=r.get('cls',''),dist_pm=fl(r.get('dist_pc')),dist_note=r.get('dist_assumption',''),
        status=r.get('status',''),known=r.get('gaia_dr3',''),comp_flag="",source_file=str(p.relative_to(ROOT)))
    if rec['pool']=="primary": primary.append(rec)
    elif rec['pool']=="secondary": secondary.append(rec)
# Kepler 772 second pass -> primary
p=ROOT/"work/pm/kepler_p1/products/kepler_candidates.csv"; rows=read(p); provadd(p,rows)
for r in rows:
    primary.append(dict(sample="Kepler772",pool="primary",name=r['name'],ra=fl(r['rra']),dec=fl(r['rdec']),t_roman=fl(r['tR']),
        pmra=fl(r['pmE']),pmdec=fl(r['pmN']),err_ra=fl(r['sE']),err_dec=fl(r['sN']),
        mag_band="F146",mag=fl(r.get('mag')),cls=r.get('class',''),dist_pm=fl(r.get('d_ms')),dist_note="MS photometric d_ms (pm); WD/UCD rows: MS-locus upper-bound distance per runaway A1/A3",
        status=r.get('status',''),known="",comp_flag="",source_file=str(p.relative_to(ROOT)),channel=r.get('channel','')))
# BULK (context only)
p=ROOT/"work/pm/cosmos/products/cosmos_pm_stars.csv"; rows=read(p); provadd(p,rows)
for r in rows:
    bulk.append(dict(sample="COSMOS_pmstars_BULK",pool="bulk",name=r['name'],ra=fl(r['ra_roman']),dec=fl(r['dec_roman']),t_roman=fl(r['t_roman']),
        pmra=fl(r['pmra_cosdec']),pmdec=fl(r['pmdec']),err_ra=fl(r['pm_err']),err_dec=fl(r['pm_err']),
        mag_band="F158",mag=fl(r.get('F158')),cls=("WD" if r.get('cls_WD')=='True' else ("FAST" if r.get('cls_FAST')=='True' else ("UCD" if r.get('cls_UCD')=='True' else "MS"))),
        dist_pm=fl(r.get('d_ms_pc')),dist_note="solar-sequence d_ms (not class-appropriate for WD/FAST)",status="",known=("gaia" if r.get('gaia_dr3') else ""),comp_flag="",source_file=str(p.relative_to(ROOT))))
p=ROOT/"work/pm/kepler_p1/products/kepler_confirmed_all.csv"; rows=read(p); provadd(p,rows)
for r in rows:
    bulk.append(dict(sample="Kepler8342_BULK",pool="bulk",name=r.get('name',''),ra=fl(r['rra']),dec=fl(r['rdec']),t_roman=fl(r.get('tR')) if r.get('tR') else 2026.8393,
        pmra=fl(r['pmE']),pmdec=fl(r['pmN']),err_ra=fl(r['sE']),err_dec=fl(r['sN']),
        mag_band="F146",mag=fl(r.get('mag')),cls=r.get('class',''),dist_pm=float('nan'),dist_note="no per-row distance in bulk file",
        status=r.get('status',''),known="",comp_flag="",source_file=str(p.relative_to(ROOT)),channel=r.get('channel','')))
def write(recs,fn):
    if not recs: return
    fields=[]
    for r in recs:
        for k in r:
            if k not in fields: fields.append(k)
    with open(T/fn,"w",newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for r in recs: w.writerow(r)
    print(fn,len(recs))
write(primary,"primary_pool.csv"); write(secondary,"secondary_pool.csv"); write(bulk,"bulk_pool.csv")
# error missing check + medians
import statistics,collections
for s in sorted(set(r['sample'] for r in primary+bulk)):
    rs=[r for r in primary+bulk if r['sample']==s]
    for c in ('err_ra','err_dec'):
        miss=sum(1 for r in rs if not (r[c]==r[c]))
        vals=[r[c] for r in rs if r[c]==r[c]]
        print(s,c,f"n={len(rs)} miss={miss} med={statistics.median(vals):.3f} min={min(vals):.3f} max={max(vals):.3f}")
print("component flags primary:",collections.Counter(r['comp_flag'] for r in primary))
with open(W/"PROVENANCE.txt","w") as f:
    f.write("Copied read-only from work/pm (no pm files edited). Read 2026-12-12.\n"+"\n".join(prov)+"\n")
    f.write("Primary: COSMOS_final status all 76 (47 candidate/22 unverified flagged/7 known-object flagged); EDFS status=candidate 10; Kepler772 second pass 772.\n")
    f.write(f"Secondary: EDFS outside-list {len(secondary)}. Bulk context only: COSMOS_pmstars + Kepler8342.\n")
print("\n".join(prov))
