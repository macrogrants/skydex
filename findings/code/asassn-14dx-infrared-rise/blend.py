from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent

def rms(residual):
    return np.sqrt(np.mean(np.sum(residual**2, axis=1)))


def model(track_path, gaia_motion, blend):
    track = np.loadtxt(track_path, delimiter=",", skiprows=1)
    mjd, east, north, w1, _ = track.T
    years = (mjd - 57388.5) / 365.25
    observed = np.column_stack((east, north))
    seasonal = np.cos(2 * np.pi * (mjd - 56679) / 365.25)
    nuisance = np.column_stack((np.ones(len(track)), seasonal))
    test = (mjd > 56800) & (mjd < 57650)
    moving = years[:, None] * gaia_motion

    def residual(prediction):
        offsets = np.linalg.lstsq(
            nuisance[~test], (observed - prediction)[~test], rcond=None
        )[0]
        return observed - prediction - nuisance @ offsets

    moving_residual = residual(moving)[test]
    stationary_residual = residual(np.zeros_like(moving))[test]
    print(f"{track_path.name}: training={sum(~test)}, comparison={sum(test)}")
    print(f"RMS moving / entirely stationary = {rms(moving_residual):.4f} / "
          f"{rms(stationary_residual):.4f} arcsec")
    if not blend:
        return

    # Each held-out prediction uses the same motion and nuisance terms fitted
    # outside the bright interval. Estimate the flare location from the other
    # bright visits using the separately selected baseline magnitudes.
    for baseline in (13.9, 14.1, 14.3):
        variable_fraction = 1 - 10 ** (0.4 * (w1[test, None] - baseline))
        bright_motion = moving[test]
        target = moving_residual + variable_fraction * bright_motion
        errors = []
        for index in range(len(target)):
            train = np.arange(len(target)) != index
            location = np.linalg.lstsq(
                variable_fraction[train], target[train], rcond=None
            )[0][0]
            errors.append(target[index] - variable_fraction[index] * location)
        print(f"W1 baseline {baseline:.1f}, blend held-out RMS "
              f"{rms(np.array(errors)):.4f} arcsec, fold residuals "
              f"{np.round(np.linalg.norm(errors, axis=1), 4)} arcsec")

    print("Moving comparison residuals",
          np.round(np.linalg.norm(moving_residual, axis=1), 4), "arcsec")


model(ROOT / "track.csv", np.array([0.085757, -0.035757]), True)
