"""Union of JPL SBDB and MPC Distant.txt objects with heliocentric a in the Uranus (17.5-21 au) and
Neptune (28.5-31.8 au) zones. Writes data/candidates.json with elements and sources."""
import json, re, sys
out = {}
for P in 'UN':
    d = json.load(open(f'data/sbdb_{P}.json')); f = d['fields']
    for r in d['data']:
        r = dict(zip(f, r)); r['zone'] = P; r['src'] = 'sbdb'
        out[r['pdes']] = r
def unpack_name(nm):
    m = re.match(r'\((\d+)\)', nm)
    return m.group(1) if m else nm
mpc_only = []
for L in open('data/Distant.txt'):
    if len(L) < 160: continue
    try: a = float(L[92:103])
    except ValueError: continue
    zone = 'U' if 17.5 <= a <= 21 else 'N' if 28.5 <= a <= 31.8 else None
    if not zone: continue
    nm = L[166:194].strip(); key = unpack_name(nm)
    rec = dict(full_name=nm, pdes=key, a=a, e=float(L[70:79]), i=float(L[59:68]), om=float(L[48:57]),
               w=float(L[37:46]), ma=float(L[26:35]), epoch_packed=L[20:25], U=L[105:106].strip(),
               n_obs_used=L[117:122].strip(), arc=L[127:136].strip(), zone=zone, src='mpc')
    if key in out:
        out[key]['mpc_a'] = a; out[key]['mpc_U'] = rec['U']
    else:
        out[key] = rec; mpc_only.append(nm)
print('total', len(out), 'MPC only', len(mpc_only), mpc_only)
json.dump(out, open('data/candidates.json', 'w'), indent=0)
