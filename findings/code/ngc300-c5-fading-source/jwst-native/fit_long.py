# Serial entry point, safe under macOS multiprocessing spawn.
from pathlib import Path
from fit_native_long import run
if __name__ == '__main__':
    for path in sorted((Path(__file__).parent / 'cutouts').glob('*nrcalong_cal.npz')):
        run(path)
