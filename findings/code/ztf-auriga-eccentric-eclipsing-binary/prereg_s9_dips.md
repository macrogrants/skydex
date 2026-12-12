# Pre-registration: stage 9, long-dip search (written before the search ran)

Goal: find stars in the stage-7 field (15,006 ZTF DR23 r light curves, catflags = 0, >= 300 epochs,
median r 14.0-17.5; 88,033 g objects) that sit at a steady level and occasionally drop deeply:
long-period eclipsing binaries (period > 10 d, which Lomb-Scargle and 27-day TESS sectors miss) and
single long dimming events.

## Rules

1. Per star: baseline m0 = median r; scatter s = 1.4826 * MAD(r); z = (r - m0) / sqrt(s^2 + err^2).
2. Bad exposures: group epochs by MJD rounded to 1e-4 d. An exposure is masked for every star if more
   than 2% of the stars observed in it have z > 4 (with at least 20 stars observed).
3. Dip point: z > 5 and r - m0 > 0.08 mag, on an unmasked exposure.
4. Event: a run of >= 2 dip points with no non-dip point between them (time order).
5. g confirmation: nearest g object within 1.5"; a dip point is confirmed if a g epoch lies within
   0.25 d of it with z_g > 3 (z_g from the g light curve's own median and MAD).
6. Candidate: >= 4 dip points, >= 1 event, >= 2 g-confirmed dip points, dip fraction <= 15%,
   baseline scatter s <= 0.05 mag (a steady star outside the dips).
7. Classes: "recurrent" if the dip points span more than 10 d in time over >= 2 separate events,
   otherwise "single".
8. Recurrent candidates get a box search for periods 10-1000 d (durations 0.1-10 d).
9. Vetting before anything is called a discovery:
   - neighbours within 20" must not dip at the same epochs (blend);
   - eye check of the light curve in r and g;
   - VSX, Gaia DR3 variability, and the chunked every-catalogue VizieR cone (stage 7o).
10. Nothing found here is submitted anywhere without the user's go-ahead.
