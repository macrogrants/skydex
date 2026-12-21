from post import *

rows65 = []
for mode in ["parent", "pysis", "checkparent", "checkpysis"]:
    p = posterior(mode)
    for j in range(3):
        w = p["w"] * p["pe"] ** j
        if mode == "checkpysis":
            if j == 0:
                prob = np.linspace(0, 1, 2001)
                curve = {"prob": prob}
            curve["M" + str(j)] = quant(p["M"], w, prob)
        for q in ["M", "theta", "pe", "te", "fs", "sep", "pa"]:
            rows65.append([mode, j, q, *quant(p[q], w)])
pd.DataFrame(curve).to_csv("cdf.csv", index=False)
pd.DataFrame(
    rows65, columns=["run", "power", "quantity", "q16", "median", "q84"]
).to_csv("quantiles.csv", index=False)
