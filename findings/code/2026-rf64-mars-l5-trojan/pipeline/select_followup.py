"""First-pass selection of the follow-up set (46 objects): not MPC-listed Mars Trojans, and either a
one-sided (tadpole-region) stretch of phi containing today of >= 1,000 yr, or >= 30% of 1.5-kyr windows
spent on one side (classify.py output). Writes ../data/followup_list.json."""
import json
C = json.load(open('../data/screen20k_class.json'))
known = {'5261', '101429', '121514', '311999', '385250', '816688', '2009 SE', '2011 SL25', '2011 SP189', '2011 UN63', '2011 UB256',
         '2015 TL144', '2016 AA165', '2016 CP31', '2018 EC4', '2018 FC4', '2018 FM29', '2023 FW14'}
sel = [o['pdes'] for o in C if o['pdes'] not in known and
       (max([v[1] - v[0] for v in o['now'].values()] + [0]) >= 1000 or o['tad_frac'] >= 0.3)]
json.dump(sel, open('../data/followup_list.json', 'w')); print(len(sel))
