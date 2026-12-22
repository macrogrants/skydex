"""Roman-LMC J052043.53-691331.8 / pixel replay, program 1018, WFI09 F146.

Run python replay.py for offline checks (NumPy + pandas). For complete refits
run python refit.py then python replay.py regenerated. See below for details.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path, default=here, nargs="?")
folder = parser.parse_args().folder
order = pd.read_csv(here / "sources.csv").tag.to_list()
samples = pd.read_csv(folder / "amplitudes.csv")
grid = pd.read_csv(folder / "sensitivity.csv")
tests = pd.read_csv(folder / "injections.csv")
assert len(order)==16 and len(grid)==28 and len(tests)==256
assert [int(k[-4:]) for k in order]==[j+i for j in [1105,1213,2100,2208] for i in range(4)]
assert set(samples.tag)==set(order)
assert set(tests.tag)==set(order[4:12])
assert (samples.amplitude>0).all()

def matrix(name):
    return samples.pivot(index="tag",columns="star",values=name).loc[order]

amp = matrix("amplitude")
dx,dy = matrix("dx_px"),matrix("dy_px")
assert amp.columns[0]==0 and amp[0].notna().all()
for g in range(2):
    # Use every source measured at all eight epochs of this visit.
    frames = amp.iloc[g*8:g*8+8].dropna(axis=1)
    ids = frames.columns[1:]
    flux = frames.to_numpy()
    bright, faint = np.arange(4), np.arange(4,8)
    if g==1:
        bright, faint = faint, bright
    scale = np.median(flux[:,1:]/flux[bright[0],1:],axis=1)
    f = flux/scale[:,None]
    loss = 1-np.median(f[faint],axis=0)/np.median(f[bright],axis=0)
    row = grid.query("group==@g and training=='bright' and radius==3 and plane==1").iloc[0]
    np.testing.assert_allclose([row.loss,row.largest_control_loss],[loss[0],max(loss[1:])])
    print(f"Visit {'AB'[g]}, {len(ids)} comparisons. Target loss {loss[0]:.4%}, maximum comparison loss {max(loss[1:]):.4%}")
    offsets = [m.loc[frames.index,frames.columns].to_numpy() for m in [dx,dy]]
    delta = np.median(np.hypot(*[d[bright]-d[faint] for d in offsets]),axis=0)
    q = np.percentile(delta[1:],[16,50,84])
    print(f"Median paired offset {delta[0]:.4f} px. Comparison p16/50/84 {q.round(4)}")
    inject = tests.loc[tests.tag.isin(frames.index[faint])]
    for k,batch in inject.groupby("injected_px"):
        directional = batch.groupby("degrees").response_px.median()
        print(f"  Assumed separation {k:.2f} px, median induced shift over directions {directional.min():.4f} to {directional.max():.4f} px")
print(f"Smallest sum across separate visit reductions {grid.groupby('group').loss.min().sum():.4%}")

# Main result. Tie all images to the same comparison set. Each star gets its
# own median reference, so arbitrary normalization of the two PSFs cancels.
complete = amp.dropna(axis=1)
ids = complete.columns[1:]
assert len(ids)==29
a = complete.to_numpy()
refs = np.r_[0:4,12:16]

def calibrate(mask):
    relative = a[:,1:]/np.median(a[refs,1:],axis=0)
    scaled = a/np.median(relative[:,mask],axis=1)[:,None]
    ar,ad,bd,br = [np.median(z,axis=0) for z in np.split(scaled,4)]
    return scaled,ar/br,np.array([ad,bd])/((ar+br)/2)

allstars = np.ones(len(ids),bool)
f,ratio,frac = calibrate(allstars)
u = f[:,0]
minimum = frac[:,1:].min(axis=1)
s = frac[:,0].sum()
print(f"Common stars {len(ids)}, reference A/B {ratio[0]:.6f}, residual light {frac[:,0]}, sum of losses {2-s:.6%}")
print("Comparison A/B p5/50/95",np.percentile(ratio[1:],[5,50,95]))
print("Lowest comparison median fraction in each visit", minimum, "IDs",ids.to_numpy()[frac[:,1:].argmin(axis=1)])
print(f"After those corrections to target medians {2-sum(frac[:,0]/minimum):.6%}")
peaks = np.array([max(u[4:8]),max(u[8:12])])
envelope = (peaks/minimum).sum()/min(u[refs])
print(f"Least dim target samples, lowest target reference {2-sum(peaks)/min(u[refs]):.6%}")
print(f"Also applying both worst comparison median shifts {2-envelope:.6%}")
print(f"Common magnitude corrections to equality (nominal, stressed) {-2.5*np.log10(s):.6f}, {-2.5*np.log10(envelope):.6f}")
print(f"Exclude image 2101, pooled median baseline {2-(np.median(u[4:8])+np.median(u[[8,10,11]]))/np.median(u[refs]):.6%}")
# Stronger, different test. Grant each target exposure an independent worst
# field-star excursion in the adverse direction, even on reference frames.
r = f[:,1:]/np.median(f[refs,1:],axis=0)
faint_max = u/np.min(r,axis=1)
ref_min = u/np.max(r,axis=1)
print(f"Extreme per-exposure envelope {2-(max(faint_max[4:8])+max(faint_max[8:12]))/min(ref_min[refs]):.6%}")
for name,subset in [("even",ids%2==0),("odd",ids%2==1)]:
    _,_,p = calibrate(subset)
    print(f"{name} comparison IDs {sum(subset)}, sum {2-p[:,0].sum():.6%}")
# Keep medians under the same framewise adverse construction. Separately,
# use each control as the sole comparison in all 16 exposures and refit.
def summary(x):
    ar,ad,bd,br = [np.median(z,axis=0) for z in np.split(x,4)]
    return 2-(ad+bd)/((ar+br)/2)

adverse = faint_max.copy()
adverse[refs] = ref_min[refs]
print(f"Per-exposure envelope retaining medians {summary(adverse):.6%}")
single = u[:,None]/r
single_extreme = 2-(single[4:8].max(axis=0)+single[8:12].max(axis=0))/single[refs].min(axis=0)
print(f"Worst of 29 sole-comparison median results {summary(single).min():.6%}")
print(f"Worst of 29 sole-comparison extrema {single_extreme.min():.6%}, IDs crossing equality {list(map(int,ids[single_extreme<=1]))}")
for j in [0,ids[single_extreme.argmin()]]:
    off = np.hypot(dx[j],dy[j])
    print(f"Star {j}, absolute fitted position offset median/max {off.median():.4f}/{off.max():.4f} px")
