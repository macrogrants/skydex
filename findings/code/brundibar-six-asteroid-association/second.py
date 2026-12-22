"""Run after measure.py and before make_lean.py."""
import measure as m
x,t=m.load('target10')
assert len(t)==10001
m.trials=[];m.joint=[];m.encounters=[]
m.target(x,t,'target10')
m.passes('target10')
m.write('targeted10.csv',m.trials)
m.write('joint10.csv',m.joint)
m.write('encounters10.csv',m.encounters)
for r in m.trials:
 if r['window_kyr']==20:print(r['metric'],r['member'],r['pattern'],round(r['T5'],5),round(r['R5'],4),round(r['holdout_at_T5'],4))
