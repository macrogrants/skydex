# Independent check of the TIC 233210692 eclipse location

From this directory, with Python 3.12 or newer and uv, run

```sh
uv run --no-project --isolated --with-requirements requirements.txt python -I verify.py
```

This downloads public 15 × 15 pixel TESScut images from MAST for sectors 84, 85 and 86.
The two J2000 positions come from TIC v8.2. The period and epoch are predictions supplied
by the finding. This test does not estimate them or rerun the discovery survey.

The script keeps quality-zero frames, subtracts the median border flux, and compares
the median image within two hours of each predicted phase with images five to nine
hours away. Loss is measured in a 1.5 pixel radius around TIC 233210692. Check that
phase 0 and 0.5 losses exceed both quadratures and that the pixel losing the most
light is closer to TIC 233210692 than TIC 233210695 in both eclipses.

With the original public inputs, primary losses were 12.4–12.8% and secondary losses
5.7–6.0%. Absolute quadrature losses were below 0.3%. Peak pixel centers were within
11 arcseconds of TIC 233210692 and over 58 arcseconds from TIC 233210695.
A pixel is about 21 arcseconds wide. These are coarse localization checks. They use
different photometry from the figure and cannot separate unresolved companions.
Inspect any discrepancies before drawing conclusions. Archive availability and
calibration may change. The script does not check the catalog orbit or the ZTF data.
