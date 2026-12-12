# Amendment 1 (2026-12-12, before any sky measurement): arithmetic correction only.
RULES.md estimated "14 earliest exposures x 18 + 14 latest x 6 = 336".
The frozen algorithm itself (1018 contributes TWO earliest-date exposures,
first and last, and two latest-date exposures) gives 15 earliest exposures
x 18 + 15 latest x 6 = 360 detector-exposures, 30 exposures. The manifest
script implements the algorithm as written; only the expected-count sentence
was wrong. No selection, masking, or estimator change.
