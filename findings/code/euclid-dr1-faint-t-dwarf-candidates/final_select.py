"""Tier 1 of the VIS channel (deviation 3 in the log), then the visual, DES i and NISP-spectrum steps that give the 59.
Inputs: stageB2/vischannel.csv (stage_b2.py), visual_vetting.csv (verdict per object: A, B or reject, from vetgrid.py
sheets), spectral_indices.csv (spectra.py). Usage: python final_select.py <workdir>"""
import sys, numpy as np, pandas as pd
w = sys.argv[1] if len(sys.argv) > 1 else '.'
v = pd.read_csv(f'{w}/stageB2/vischannel.csv')
eJ = 1.0857 * v.fluxerr_j_templfit / v.flux_j_templfit; eH = 1.0857 * v.fluxerr_h_templfit / v.flux_h_templfit
v['eJH'] = np.hypot(eJ, eH)
t1 = v[(v.J >= 21.5) & (v.J <= 23.5) & ((v.IJ >= 4.5) | (v.snI < 3)) & (v.JH <= -0.3) & (v.JH + 2 * v.eJH <= 0)
       & (v.YJ >= 0) & (v.YJ <= 0.9)]
print('tier 1:', len(t1))                                    # 109
vet = pd.read_csv(f'{w}/visual_vetting.csv')                 # object_id, vet, sn_DES_I
t1 = t1.merge(vet[['object_id', 'vet', 'sn_DES_I']], on='object_id')
keep = t1[(t1.vet != 'reject') & ~(t1.sn_DES_I > 3)]        # DES i forced-aperture S/N > 3 is not allowed for a T dwarf
print('after visual and DES i:', len(keep))                  # 60
spec = pd.read_csv(f'{w}/spectral_indices.csv')              # object_id, verdict (T-like / inconclusive / not T-like)
bad = set(spec.object_id[spec.verdict == 'not T-like'])
keep = keep[~keep.object_id.isin(bad)]
print('final:', len(keep))                                   # 59
keep.sort_values('J').to_csv(f'{w}/final.csv', index=False)
