"""Keep the SBDB query columns this pipeline uses, as CSV (the raw JSON is over the 500 KB limit)."""
import json, csv, sys
d = json.load(open(sys.argv[1])); keep = ['pdes', 'a', 'e', 'i', 'om', 'w', 'ma', 'epoch', 'H', 'data_arc', 'n_obs_used', 'condition_code', 'class']
ix = {f: k for k, f in enumerate(d['fields'])}
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f); w.writerow(keep)
    for r in d['data']: w.writerow([r[ix[k]] for k in keep])
