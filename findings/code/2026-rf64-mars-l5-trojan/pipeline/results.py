"""Collect every number quoted in the write-up into results.json."""
import json, numpy as np
R = {}
S = json.load(open('../data/screen20k_lib.json')); N = json.load(open('../data/screen20k_nomars_lib.json'))
known = ['5261', '101429', '121514', '311999', '385250', '816688', '2009 SE', '2011 SL25', '2011 SP189', '2011 UN63', '2011 UB256',
         '2015 TL144', '2016 AA165', '2016 CP31', '2018 EC4', '2018 FC4', '2018 FM29', '2023 FW14']
R['screen'] = dict(n_objects=len(S), a_range_au=[1.47, 1.58], span_yr=[-20000, 20000], integrator='WHFast dt 4 d, Sun + 8 planet systems (DE441 states via Horizons)',
    known_recovered={k: S[k]['now'] for k in known}, known_massless_mars={k: N[k]['now'] for k in known},
    librating_today_P900=[k for k in S if S[k]['now'] and S[k]['now'][6] >= 900],
    librating_today_P900_massless=[k for k in N if N[k]['now'] and N[k]['now'][6] >= 900],
    any_episode_P900=sum(1 for k in S if any(e[6] >= 900 for e in S[k]['eps'])),
    any_episode_P900_massless=sum(1 for k in N if any(e[6] >= 900 for e in N[k]['eps'])))
R['clones_20kyr'] = json.load(open('../data/cl20k_stats.json'))
R['clones_20kyr_massless_mars'] = json.load(open('../data/cl20k_nomars_stats.json'))
R['clones_200kyr'] = json.load(open('../data/long200k_stats.json'))
R['ias15_check'] = json.load(open('../data/ias15_check.json'))
H = json.load(open('../data/horizons_rf64.json')); R['horizons_phi_1600_2500'] = dict(min=min(H['phi']), max=max(H['phi']), header=H['hdr'])
F = json.load(open('../data/fink_rf64.json')); C = json.load(open('../data/fink_rf64_coverage.json'))
R['rubin_fink'] = dict(path_queries=F['queries'], alerts=len(F['alerts']), nights=len(C), nights_with_any_alert_within_30arcmin=sum(1 for x in C if x['n_alerts_in_30arcmin'] > 0))
json.dump(R, open('../data/results.json', 'w'), indent=1, default=float)
print('ok', R['screen']['librating_today_P900_massless'], R['rubin_fink'])
