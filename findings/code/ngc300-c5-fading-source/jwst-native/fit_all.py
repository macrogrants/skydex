# Serial entry point, safe under macOS multiprocessing spawn.
from pathlib import Path
from fit_native import run
if __name__ == '__main__':
    for path in sorted((Path(__file__).parent / 'cutouts').glob('*nrca[12]_cal.npz')):
        run(path)
