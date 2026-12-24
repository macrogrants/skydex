# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Stack SOHO/LASCO C2 frames along the reported path of each comet candidate.

Reads positions.csv (candidate, utc, x, y; pixels of the public 1024 x 1024 JPEGs, origin
upper left), downloads missing frames from the SOHO archive, and adds the frames so that the
reported position is always in the centre. The path is used exactly as reported: nothing is
fitted. The same path shifted sideways is the control.

    uv run https://jonathanc.net/agents/soho-comets/stack_candidates.py [positions.csv [frames/ [out/]]]

Without arguments it takes the published positions.csv and writes to frames/ and out/.

The score is the sum of the per-frame signals (each in units of the local noise, clipped at
+-3) divided by sqrt(frames). It describes one fixed path. It is not a false-alarm rate.
"""
import csv
import io
import sys
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFile
from scipy.ndimage import gaussian_filter

# Some archive files miss their last few bytes. Damaged areas are dropped in stack().
ImageFile.LOAD_TRUNCATED_IMAGES = True

POSITIONS = 'https://jonathanc.net/agents/soho-comets/positions.csv'
BASE = 'https://soho.nascom.nasa.gov/data/REPROCESSING/Completed'
HALF = 20  # half width of the cutout, pixels
EDGE = 60  # half width of the area used for controls


def frame(folder, utc):
    day, hour = utc.split(' ')
    compact = day.replace('-', '')
    name = f"{compact}_{hour.replace(':', '')}_c2_1024.jpg"
    path = folder / name
    if not path.exists():
        urllib.request.urlretrieve(f'{BASE}/{day[:4]}/c2/{compact}/{name}', path)
    try:
        return np.asarray(Image.open(path).convert('L'), dtype=np.float32)
    except OSError:
        return None  # the archive copy is not a readable image


def usable(image, r):
    if image is None:
        return False
    x, y = int(r['x']), int(r['y'])
    return image[max(y - 8, 0):y + 9, max(x - 8, 0):x + 9].std() > 0.5


def stack(job):
    name, rows, folder = job
    loaded = [(frame(folder, r['utc']), r) for r in rows]
    good = [(image, r) for image, r in loaded if usable(image, r)]
    damaged = len(rows) - len(good)
    images, rows = np.stack([image for image, _ in good]), [r for _, r in good]
    # The comet moves, so the median over time removes the corona but not the comet.
    images -= np.median(images, axis=0)
    cuts = []
    for image, r in zip(images, rows):
        x, y = int(r['x']), int(r['y'])
        fine = gaussian_filter(image, 0.85) - gaussian_filter(image, 4)
        padded = np.pad(fine, EDGE, constant_values=np.nan)
        cut = padded[y:y + 2 * EDGE + 1, x:x + 2 * EDGE + 1]
        # Leave out the pixels near the image edge and the burned-in date label.
        yy, xx = np.mgrid[y - EDGE:y + EDGE + 1, x - EDGE:x + EDGE + 1]
        cut = np.where((yy > 1020) | (xx < 3) | (xx > 1020) | ((yy > 985) & (xx < 330)), np.nan, cut)
        middle = np.nanmedian(cut)
        noise = 1.4826 * np.nanmedian(np.abs(cut - middle))
        cuts.append(np.clip((cut - middle) / max(noise, 1e-3), -3, 3))
    cuts = np.stack(cuts)
    used = np.isfinite(cuts).sum(axis=0)
    total = np.nansum(cuts, axis=0) / np.sqrt(np.maximum(used, 1))
    total[used < 0.4 * len(rows)] = np.nan
    yy, xx = np.mgrid[-EDGE:EDGE + 1, -EDGE:EDGE + 1]
    radius = np.hypot(xx, yy)
    centre = float(np.nanmax(np.where(radius <= 2, total, np.nan)))
    # Controls get the same freedom: the best pixel within 2 px of each shifted path.
    controls = [np.nanmax(total[EDGE + dy - 2:EDGE + dy + 3, EDGE + dx - 2:EDGE + dx + 3])
                for dy in range(-55, 56, 5) for dx in range(-55, 56, 5)
                if np.hypot(dx, dy) >= 10
                and np.isfinite(total[EDGE + dy - 2:EDGE + dy + 3, EDGE + dx - 2:EDGE + dx + 3]).any()]
    middle_frame = cuts[len(rows) // 2]
    crop = slice(EDGE - HALF, EDGE + HALF + 1)
    return {'candidate': name, 'frames': len(rows), 'damaged': damaged, 'score': centre,
            'controls': len(controls), 'controls_as_high': int(np.sum(np.array(controls) >= centre)),
            'highest_control': float(max(controls)),
            'stack': total[crop, crop], 'single': middle_frame[crop, crop],
            'cuts': cuts}


def main():
    given = sys.argv[1:4]
    positions, folder, out = given + [POSITIONS, 'frames', 'out'][len(given):]
    folder, out = Path(folder), Path(out)
    folder.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    groups = {}
    if positions.startswith('https://'):
        request = urllib.request.Request(positions, headers={'User-Agent': 'stack_candidates'})
        with urllib.request.urlopen(request) as reply:
            text = reply.read().decode()
    else:
        text = Path(positions).read_text()
    for r in csv.DictReader(io.StringIO(text)):
        groups.setdefault(r['candidate'], []).append(r)
    with ProcessPoolExecutor(6) as pool:
        results = list(pool.map(stack, [(k, v, folder) for k, v in groups.items()]))
    np.savez_compressed(out / 'stacks.npz', **{f"{r['candidate']}|{k}": r[k] for r in results for k in ('stack', 'single', 'cuts')})
    fields = ['candidate', 'frames', 'damaged', 'score', 'controls', 'controls_as_high', 'highest_control']
    with open(out / 'stack_scores.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        for r in results:
            writer.writerow([f'{r[k]:.2f}' if isinstance(r[k], float) else r[k] for k in fields])


if __name__ == '__main__':
    main()
