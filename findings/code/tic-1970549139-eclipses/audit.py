"""Offline audit of the red-source contrast and primary / secondary timing. NumPy and pandas."""
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
period = 6.26116895033486
epoch = 2459770.682182 - 2457000
width = 2.03691881749237 / 24


def dip(table, shift=0.0):
    delta = (table.t - epoch - shift * period + period / 2) % period - period / 2
    return table.loc[delta.abs() < width / 2].groupby('night').res.median()


def ground():
    phot = pd.read_csv(root / 'red.csv')
    phot['res'] = phot.mag - phot.groupby('star').mag.transform('median')
    west = phot.query('star == "west"')
    target = phot.query('star == "target"')
    pair = west.merge(target[['expid', 'res']], on='expid', suffixes=('', '_T'), validate='1:1')
    pair['res'] -= pair.res_T
    for name, data in [('west', west), ('target', target), ('paired', pair)]:
        y = dip(data)
        boot = np.random.default_rng(11076).choice(y.values, (20000, len(y)))
        mag = np.r_[y.median(), np.percentile(np.median(boot, axis=1), [2.5, 97.5])]
        print(name, len(data), len(y), 'mag and 95% range', mag)
        if name == 'west':
            loss = 1 - 10 ** (-0.4 * mag)
            print('light lost', loss, 'blended ppm', 1e6 * loss / (1 + 10**(.4 * (16.554 - 12.540))))
            assert len(y) == 11 and round(loss[0], 3) == .195
    eligible = [dip(pair, i / 1000) for i in range(1, 1000)
                if min(i, 1000 - i) * period / 1000 > 2 * width]
    controls = [v.median() for v in eligible if len(v) >= len(y) / 2]
    assert (len(pair), len(y), len(controls)) == (745, 9, 840)
    assert max(controls) < y.median()
    print('Eligible control shifts', len(controls), 'largest contrast', max(controls))


def center(events):
    # The frozen cycle abscissa uses all coverage-qualified windows. A second
    # cut for a usable slope applies only to the samples entering the shape fit.
    data = []
    for _, event in events.groupby('cycle'):
        t, y = event.minute.to_numpy(), event.ppt.to_numpy()
        side = 1.3 * width * 1440
        if min(sum(t < -side), sum(t > side)) < 12:
            continue
        flank = np.abs(t) > side
        line = np.polyfit(t[flank], y[flank], 1)
        data.append(np.c_[t[~flank], np.polyval(line, t[~flank]) - y[~flank]])
    x, loss = np.vstack(data).T
    mid = np.arange(-70, 70.1, .5)
    shape = np.clip((1 - abs(x - mid[:, None]) / (width * 720)) / .65, 0, 1)
    score = (shape @ loss) / np.sqrt(np.sum(shape**2, axis=1))
    return events.cycle.unique().mean(), mid[score.argmax()]


def timing():
    pairs = []
    for file in sorted(root.glob('sector*.csv')):
        events = pd.read_csv(file)
        pairs.append([*center(events[events.phase == 0]), *center(events[events.phase == .5])])
    n = len(pairs)
    index = np.vstack([np.arange(n), np.random.default_rng(1128).integers(0, n, (10000, n))])
    index = index[np.ptp(np.array(pairs)[:, 0][index], axis=1) > 10]
    cycle, t, other, u = np.array(pairs).T[:, index]
    dx = cycle - cycle.mean(axis=1)[:, None]
    slope = np.sum(dx * t, axis=1) / np.sum(dx**2, axis=1)
    zero = t.mean(axis=1) - slope * cycle.mean(axis=1)
    residual = u - zero[:, None] - (other + .5) * slope[:, None]
    print('Secondary minus half cycle, minutes per sector', residual[0])
    assert n == 7 and np.all(residual[0] < 0)
    for label, v in [('period', period + slope / 1440), ('BTJD', epoch + zero / 1440),
                     ('minutes', residual.mean(axis=1))]:
        print(label, v[0], '95% interval', np.percentile(v[1:], [2.5, 97.5]))
    assert round(v[0], 1) == -26.9


if __name__ == '__main__':
    ground()
    timing()
