from combine import *

d = tm.make(src="correct", clock=1)
rows = []
for fg, fr in [(0, 0), (0.052, 0.08)]:
    for m in np.arange(0.5, 1.001, 0.01):
        r = solve(d, fg, fr, m)
        rows.append([fg, m, *r])
np.savetxt(
    "profile.csv",
    rows,
    delimiter=",",
    header="G,m,objective,ast,tess,rvs,delay,K,P,a,i,node,phase,plx,gamma,m1,m2,df1,df2,df3",
)
for v in np.split(np.array(rows), 2):
    for level in (1, 4):
        print(v[v[:, 2] < v[:, 2].min() + level, 1][[0, -1]])
