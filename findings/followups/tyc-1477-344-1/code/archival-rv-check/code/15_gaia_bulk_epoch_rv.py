"""Gaia DR4 epoch RVs (rvs_epoch_parameters_single) from the ESA bulk-download repository, for use while the DataLink server is degraded.
Files are VOParquet, partitioned by HEALPix 'region'.  Only the row groups whose source_id range contains the target are read (HTTP range requests).
Runs on a machine with pyarrow + fsspec:  python 15_gaia_bulk_epoch_rv.py gaia_bulk_files.json outdir [name ...]"""
import sys, json, os, csv, time
import pyarrow.parquet as pq, pyarrow.compute as pc, fsspec
BASE="https://cdn.gea.esac.esa.int/Gaia/gdr4/Spectroscopy/RvsEpochParametersSingle/"
cfg=json.load(open(sys.argv[1])); outdir=sys.argv[2]; os.makedirs(outdir,exist_ok=True); names=sys.argv[3:] or list(cfg)
fs=fsspec.filesystem("https",headers={"User-Agent":"archival-rv-check/1.0"},block_size=4*1024*1024)
for name in names:
    sid=int(cfg[name]["source_id"]); rows=[]; log=[]
    for path,size in cfg[name]["files"]:
        url=BASE+path.lstrip("./"); t0=time.time()
        try:
            with fs.open(url,"rb",cache_type="readahead") as fh:
                pf=pq.ParquetFile(fh); md=pf.metadata; ci=pf.schema_arrow.names.index("source_id"); groups=[]
                for g in range(md.num_row_groups):
                    st=md.row_group(g).column(ci).statistics
                    if st is None or (st.min<=sid<=st.max): groups.append(g)
                n=0
                for g in groups:
                    tb=pf.read_row_group(g); tb=tb.filter(pc.equal(tb["source_id"],sid)); n+=tb.num_rows; rows+=tb.to_pylist()
                log.append(dict(url=url,size=size,status="OK",row_groups=md.num_row_groups,row_groups_read=len(groups),rows=n,seconds=round(time.time()-t0,1),columns=pf.schema_arrow.names))
        except Exception as e:
            log.append(dict(url=url,size=size,status="FAIL: "+repr(e)[:200]))
        print(name,log[-1]["status"],{k:v for k,v in log[-1].items() if k in("row_groups","row_groups_read","rows","seconds")},flush=True)
    json.dump(dict(source_id=str(sid),files=log,n_rows=len(rows),when=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())),open(f"{outdir}/{name}_bulk_log.json","w"),indent=1,default=str)
    if rows:
        keys=list(rows[0].keys())
        with open(f"{outdir}/{name}_rvs_epoch_parameters_single.csv","w",newline="") as fh:
            w=csv.DictWriter(fh,fieldnames=keys); w.writeheader()
            for r in sorted(rows,key=lambda r:(r.get("obs_time_rv") is None, r.get("obs_time_rv") or 0)): w.writerow({k:("" if v is None else v) for k,v in r.items()})
