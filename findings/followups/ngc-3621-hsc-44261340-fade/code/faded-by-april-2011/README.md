# Reproduce the April 2011 near-infrared test

Run these commands from the root of a Skydex checkout.

## Repeat the measurement offline

```sh
uv run --with numpy --with scipy python findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/measure.py
```

This reads the four image tables in this directory and writes [results.csv](results.csv). Add `--with matplotlib` and `--figure out.png` to redraw the figure.

Each table is a 241 × 241 pixel image on a 0.2″ grid centred on the target, with rows running south to north and columns west to east. Brightness units are arbitrary. `ks2004.csv` and `ks2013.csv` share one scale.

| Table | Data |
|---|---|
| `ks2004.csv` | VLT/ISAAC Kₛ, 13 January 2004, 3 exposures that cover the target |
| `ks2013.csv` | VLT/ISAAC Kₛ, 2 January 2013, 15 exposures |
| `ks2011.csv` | CTIO 4 m/NEWFIRM, 14–16 April 2011 UT, 23 Kₛ exposures of 60 s and 47 exposures of 200 s at 2.168 μm |
| `j2011.csv` | CTIO 4 m/NEWFIRM, 14 and 16 April 2011 UT, 19 J exposures of 10 s |

## Rebuild the tables from the archives

```sh
uv run --with astropy --with numpy --with scipy --with photutils python findings/followups/ngc-3621-hsc-44261340-fade/code/faded-by-april-2011/build.py --work april2011-work --fetch
```

[inputs.csv](inputs.csv) lists the 163 archive files with URLs and MD5 checksums. Allow about 2 GB. The Kₛ and 2.168 μm files are the observatory pipeline's sky-subtracted images. The J files are raw and are calibrated with dome flats and darks. [frames.csv](frames.csv) lists the NEWFIRM frames that aligned. The reference star positions come from Hubble ([stars_hubble.csv](stars_hubble.csv)) and the VISTA Hemisphere Survey ([stars_vhs.csv](stars_vhs.csv)).

## Method

The model for each April 2011 image is a VLT image convolved with a flexible kernel, plus a sloping background. The kernel absorbs the differences in seeing and filter. The fit covers a 20″ radius and leaves out the 1.4″ around the target. The light that disappeared is the 2004 VLT image minus the 2013 VLT image at the target, passed through the same kernel.

Two choices were varied. The VLT image used in the fit is either the 2013 one, which lacks the star, or the 2004 one, which contains it. The flux is either a sum within 0.5″ or a fit to the expected profile. The noise is the scatter of the same measurement at about 6,000 overlapping positions 2.5–14″ away.

| Data | VLT image | Method | Fraction of the lost light present | Distance from full brightness |
|---|---|---|---:|---:|
| Kₛ and 2.168 μm | 2013 | aperture | 0.12 ± 0.22 | 4.0σ |
| Kₛ and 2.168 μm | 2013 | profile | 0.35 ± 0.23 | 2.8σ |
| Kₛ and 2.168 μm | 2004 | aperture | 0.21 ± 0.34 | 2.3σ |
| Kₛ and 2.168 μm | 2004 | profile | 0.34 ± 0.31 | 2.1σ |
| J | 2013 | aperture | −0.50 ± 0.53 | 2.8σ |
| J | 2013 | profile | −1.20 ± 0.64 | 3.4σ |
| J | 2004 | aperture | −0.48 ± 0.71 | 2.1σ |
| J | 2004 | profile | −1.48 ± 0.90 | 2.8σ |
| Combined, J flux 12.6 μJy | 2013 | aperture | 0.03 ± 0.20 | 4.8σ |
| Combined, J flux 12.6 μJy | 2013 | profile | 0.18 ± 0.22 | 3.8σ |
| Combined, J flux 12.6 μJy | 2004 | aperture | 0.08 ± 0.31 | 3.0σ |
| Combined, J flux 12.6 μJy | 2004 | profile | 0.15 ± 0.29 | 2.9σ |
| Combined, J flux 3.6 μJy | 2013 | aperture | 0.08 ± 0.22 | 4.3σ |
| Combined, J flux 3.6 μJy | 2013 | profile | 0.29 ± 0.23 | 3.1σ |
| Combined, J flux 3.6 μJy | 2004 | aperture | 0.11 ± 0.33 | 2.7σ |
| Combined, J flux 3.6 μJy | 2004 | profile | 0.24 ± 0.31 | 2.5σ |

The J fit uses a Kₛ image as its model and assumes that the star was equally bright in J and Kₛ. Earlier follow-ups disagree on the star's J flux in January 2004. One gives 12.6 μJy in J and 12.5 μJy in Kₛ, which matches the assumption. The other gives 3.59 μJy in J and 9.0 μJy in Kₛ, which makes the star 0.40 times as bright in J. The J rows use equal brightness and the combined rows show both cases. The Kₛ and 2.168 μm rows do not depend on this.

Steady comparison stars return 0.79 ± 0.12 of their expected light in J and 1.09 ± 0.05 in Kₛ. Correcting J for this lowers the combined significances by about 0.2σ.
