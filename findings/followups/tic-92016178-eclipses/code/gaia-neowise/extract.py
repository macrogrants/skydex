"""Optional rebuild from public ESA and IRSA requests. Writes a new directory."""
import csv
import io
import math
from pathlib import Path
from statistics import median
import sys
from urllib.request import urlopen
from zipfile import ZipFile


def gaia(data):
    with ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            if name.lower().endswith('.csv'):
                with archive.open(name) as member:
                    yield from csv.DictReader(io.TextIOWrapper(member, encoding='utf-8-sig'))


def ipac(data):
    cols = None
    for line in data.decode().splitlines():
        if line.startswith('|') and cols is None:
            cols = [s.strip() for s in line.split('|')[1:-1]]
        if line.startswith(' ') and line.strip():
            assert len(line.split()) == len(cols)
            yield dict(zip(cols, line.split()))


def array(s, convert=int):
    return [convert(x) if x.strip() else math.nan for x in s.strip('()').split(',')]


def photometry(r):
    flags = array(r['phot_ccd_proc_flags'])[1:10]
    return (r['source_id'], r['transit_id'], r['g_obs_time'], r['g_flux'],
            sum(bool(x & 128) for x in flags), sum(bool(x & 64) for x in flags))


def image(r):
    # AF1 has a different window. Work with AF2 through AF9 only.
    flags = array(r['ccd_acq_flags'])
    gates = array(r['gates'])
    sky = array(r['background'], float)
    samples = array(r['af19_samples'], float)[108:]
    assert len(samples) in (7 * 216, 8 * 216)
    lines = {0: 4494, 10: 1024, 11: 2048, 12: 2900}
    center, full, raw = [], [], []
    for j in range(2, 2 + len(samples) // 216):
        gate = gates[j] & 15
        pixels = samples[(j-2)*216:(j-1)*216]
        if flags[j] & 128 or gate not in lines or not math.isfinite(sky[j]):
            continue
        if not all(map(math.isfinite, pixels)):
            continue
        seconds = lines[gate] * 0.0009828
        raw.append(sum(pixels[36:-36])/seconds)
        center.append(raw[-1] - 144 * sky[j])
        full.append(sum(pixels)/seconds - 216 * sky[j])
    if len(center) >= 5:
        return (r['source_id'], r['transit_id'], sum(bool(f & 4) for f in flags[1:]),
                len(center), *(round(median(a), 8) for a in (center, full, raw)))


def strict(r):
    return (r['qual_frame'] == '10' and r['cc_flags'] == '0000' and float(r['saa_sep']) > 0
            and r['moon_masked'] == '00' and r['nb'] == '1' and r['na'] == '0'
            and float(r['w1sat']) == float(r['w2sat']) == 0 and float(r['qi_fact']) == 1)


def write(dest, filename, fields, rows):
    with (dest/filename).open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(fields.split())
        out.writerows(sorted(rows))


def build(data, dest):
    counts, sums, infrared = [], [], []
    apertures = ['w1mag', 'w2mag', 'w1mag_1', 'w2mag_1']
    aperture_data = {}
    for r in ipac(data['ap']):
        if strict(r):
            aperture_data[(r['scan_id'], r['frame_num'])] = [
                r[k] if r[k.replace('mag', 'flg')] == '0' else '' for k in apertures]
    for key, payload in data.items():
        if key in ('dr4time', 'gaia_controls'):
            counts.extend(photometry(r) for r in gaia(payload)
                          if int(r['g_n_obs']) > 0 and r['g_obs_time'])
        elif key == 'pixels' or key.startswith('field_chunk'):
            for r in gaia(payload):
                if int(r['g_class']) in (0, 1):
                    row = image(r)
                    if row:
                        sums.append(row)
        elif key == 'wise' or key.startswith(('control', 'local')):
            for r in ipac(payload):
                if key == 'wise' or strict(r):
                    extra = [''] * 4
                    if key == 'wise' and strict(r):
                        extra = aperture_data.pop((r['scan_id'], r['frame_num']))
                    infrared.append((key, r['mjd'], r['scan_id'], r['frame_num'],
                                     r['w1mpro'], r['w2mpro'], r['qual_frame'], int(strict(r)), *extra))
    assert counts and sums and infrared and not aperture_data
    write(dest, 'gaia.csv', 'source_id transit_id g_obs_time g_flux bit7_count bit6_count', counts)
    write(dest, 'images.csv', 'source_id transit_id multigate_ccds strips center full raw', sums)
    write(dest, 'infrared.csv', 'source mjd scan_id frame_num w1mpro w2mpro qual_frame strict ' + ' '.join(apertures), infrared)


if __name__ == '__main__':
    dest = Path(sys.argv[1])
    dest.mkdir()
    inputs = {}
    with Path(__file__).with_name('inputs.csv').open() as f:
        for row in csv.DictReader(f):
            if row['role'] == 'measurement':
                print('Reading', row['key'])
                with urlopen(row['url'], timeout=120) as response:
                    inputs[row['key']] = response.read()
    build(inputs, dest)
