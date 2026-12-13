# Amendment 1, dated 2026-12-13 (before any slope value was inspected; measurement worker still running)

Sample arithmetic clarification only: the frozen sample has ONE exposure per
program/filter (13 exposures total), so a within-program/filter shuffle pool
for the exposure-coherence null contains a single exposure and cannot be
formed. The time/detector-shuffle null is therefore pooled within PROGRAM
(all filters of that program, 36-108 slope vectors), permuting slope vectors
among detector-exposure slots, 1000 permutations, seed 20261213. The
statistic (R_exp) and thresholds are unchanged. Per-detector coherence
R_det is reported pooled per program (not per program/filter, n=1) and
labelled descriptive. No slope has been looked at when this was written
(only manifest counts and worker OK/ERROR lines).
