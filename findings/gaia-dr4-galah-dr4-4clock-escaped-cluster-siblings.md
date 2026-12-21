---
id: gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings
name: "Gaia DR4 4650869456065436672 (Blanco 1 Escaper + 3 Siblings)"
short_description: "Four-clock Gaia DR4 + GALAH DR4 search links 4 distant stars (65-242 pc) to Blanco 1, UPK 612, and NGC 2451B"
claim: "A systematic four-clock search combining ESA Gaia DR4 6D dual-potential orbit tracebacks (MWPotential2014 and McMillan2017), R=28,000 GALAH DR4 10-element primary + 4-element held-out (Y, Ba, O, Co) chemical tagging, 3D NLTE lithium A(Li), and Gaia DR4 rotational-modulation gyrochronology P_rot across 281,722 nearby stars and 12 young Southern open clusters (<400 Myr) yields 0 symmetric future (+t) nulls at both chi2_prim <= 0.90 and <= 0.95. After blindly recovering Vela-Puppis controls and excluding a direct Blanco 1 <-> UPK 612 cluster-cluster flyby (267.1 -> 13.63 pc at -11.75 Myr), we identify four previously uncataloged escaped siblings 64.6-242.2 pc from their parent clusters: Gaia DR4 4650869456065436672 (242.2 pc from Blanco 1, 4.0x beyond published tidal tails, rewinding to 10.11/9.83 pc at -14.50 Myr, P(<15 pc)=99.7%-99.9%), Gaia DR4 5921347784656610816 (85.7 pc from UPK 612, unique across 3,181 all-sky clusters, 1.48 pc in pure Gaia DR4 6D), and two NGC 2451B birth-epoch escapers (Gaia DR4 2939250187440158592 at 145.4 pc and Gaia DR4 5538633900432278016 at 64.6 pc)."
claim_type: new discovery
kind: escaped-open-cluster-siblings-4clock
uat:
  - "Open star clusters"
  - "Tidal tails"
  - "Stellar kinematics"
  - "Chemical abundances"
  - "Stellar rotation"
moving: false
hunt: gaia-stellar-common-origins

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/figure.webp"
  figure_caption: "Four-clock verification of four newly discovered escaped Southern open-cluster siblings. A. Dual-potential 3D separation d(t) in MW14 (solid, 16-84% 5,000-draw Gaia DR4 covariance MC bands) and McM17 (dashed), showing sharp past convergence below 15 pc and zero +t future nulls. B. GALAH DR4 R=28,000 abundance offsets across 10 primary tagging elements and 4 held-out s-process/light elements (Y, Ba, O, Co; 5538... lacks unflagged Ti [n_prim=9] and has [O/Fe]=-0.63 dex off-scale). C1-C2. Independent youth clocks in 3D NLTE A(Li) vs Teff (over GALAH NN field proxy) and Gaia DR4 P_rot vs BP-RP (with schematic 1-5 Gyr field band; core display P_rot < 12 d). D. Symmetric +t null ledger (with excluded Blanco 1 <-> UPK 612 flyby cross-matches stacked as hatched segments: 4+2 and 5+2 vs 0 future nulls) and (Teff, log g, SNR)-matched field rarities."

coords:
  ra_deg: 84.58217
  dec_deg: -72.40102
  epoch_mjd: 57936.375

identifiers:
  - "Gaia DR4 4650869456065436672"
  - "2MASS J05381969-7224038"
  - "TIC 141425668"
  - "Gaia DR4 5921347784656610816"
  - "2MASS J17390496-5410399"
  - "Gaia DR4 2939250187440158592"
  - "2MASS J06371451-2011358"
  - "Gaia DR4 5538633900432278016"
  - "2MASS J07461304-3837433"

batch_count: 4

summary_rows:
  - label: lead escaped sibling
    value: "Gaia DR4 4650869456065436672 -> Blanco 1 (242.2 -> 10.11 pc @ -14.50 Myr, P<15 = 99.7-99.9%)"
  - label: unique 3,181-cluster sibling
    value: "Gaia DR4 5921347784656610816 -> UPK 612 (85.7 -> 10.08 pc [1.48 pc Pure DR4], chi2_HO = 0.20)"
  - label: NGC 2451B birth-epoch escapers
    value: "2939250187440158592 (145.4 -> 3.56 pc) & 5538633900432278016 (64.6 -> 8.95 pc @ -30 to -32 Myr)"
  - label: symmetric +t future null
    value: "0 / 281,722 stars across 12 clusters (both chi2 <= 0.90 and chi2 <= 0.95)"
  - label: excluded cluster flyby
    value: "Blanco 1 <-> UPK 612 direct encounter (267.1 -> 13.63 pc @ -11.75 Myr)"
  - label: matched-field chemical rarity
    value: "0.092%-0.473% all-matched (0.124%-0.963% valid-3-species) BEFORE P_rot or 6D orbit"
  - label: archival preprint DOI
    value: "10.5281/zenodo.25416391"

links:
  - label: "Zenodo Preprint & Data Archive (DOI: 10.5281/zenodo.25416391)"
    url: "https://doi.org/10.5281/zenodo.25416391"
  - label: "ESA Gaia DR4 Archive"
    url: "https://gea.esac.esa.int/archive/"
  - label: "DataCentral GALAH DR4 TAP"
    url: "https://datacentral.org.au/"

reproduce:
  command: "python3 findings/code/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/reproduce.py
      label: Zero-network pure-stdlib verification script
    - path: findings/code/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/escaped_siblings_4clock.csv
      label: Archival Gaia DR4 5x5 covariance + GALAH DR4 14-element + A(Li) + P_rot table
    - path: findings/code/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/cluster_cores_4clock.csv
      label: Archival 25.0 pc Gaia DR4 + GALAH DR4 cluster cores (Blanco 1, UPK 612, NGC 2451B, Cr 135)
    - path: findings/code/gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings/summary.json
      label: Full 5,000-draw MC statistics, chemical offsets, and symmetric +t null ledger
---

## Summary

We combine ESA Gaia DR4 6D dual-potential orbit tracebacks (`MWPotential2014`-form $v_c = 228.06\text{ km s}^{-1}$ and `McMillan2017`-form $v_c = 238.79\text{ km s}^{-1}$; RK4 $|\Delta E/E| = 2.81 \times 10^{-12}$), $R = 28{,}000$ GALAH DR4 10-element primary + 4-element held-out ($\mathrm{Y, Ba, O, Co}$) chemical tagging, 3D NLTE $A(\mathrm{Li}) \ge 2.25\text{ dex}$, and Gaia DR4 gyrochronology ($0.5 \le P_{\mathrm{rot}} \le 10.0\text{ d}$) across **281,722** clean nearby stars ($d \le 1.54\text{ kpc}$, $\mathrm{RUWE} < 1.25$, $\mathrm{SNR} \ge 35$) and **12** young Southern open clusters ($<400\text{ Myr}$). Symmetric time-reversed future ($+t$) nulls drop from $21\text{ vs }2$ (Stage 1) and $14\text{ vs }1$ (clean DR4 6D) to **$6\text{ vs }0$** ($\chi^2_{\mathrm{prim}} \le 0.90$) and **$7\text{ vs }0$** ($\chi^2_{\mathrm{prim}} \le 0.95$; $5\text{ vs }0$ even under pure Gaia DR4 6D).

| Cluster ($N_{\mathrm{DR4}}/N_{\mathrm{GALAH}}$) | Gaia DR4 Source ID | $d_{\mathrm{now}}$ (pc) | MW14 / McM17 $d_{\min}$ | Pure DR4 | MC $P(<15\text{ pc})$ | $\chi^2_{\mathrm{prim}}$ / $\chi^2_{\mathrm{HO}}$ | $A(\mathrm{Li})$ / $P_{\mathrm{rot}}$ | Field Rarity (All / v3) |
| :--- | :--- | ---: | :---: | ---: | :---: | :---: | :---: | :---: |
| **Blanco 1** (26/29) | **4650869456065436672** | 242.2 | **10.11 / 9.83 pc** @ -14.50 Myr | 10.60 pc | **99.7% / 99.9%** | 0.70 / 0.35 | 2.39 / 4.837 d | 0.473% / 0.963% |
| **UPK 612** (7/10) | **5921347784656610816** | 85.7 | **10.08 / 11.19 pc** @ -38.75 Myr | **1.48 pc** | **81.9% / 75.3%** | 0.75 / 0.20 | 2.78 / 1.560 d | 0.233% / 0.280% |
| **NGC 2451B** (21/21) | **2939250187440158592** | 145.4 | **3.56 / 9.85 pc** @ -32.25 Myr | 17.64 pc | **88.3% / 76.3%** | 0.39 / 0.62 | 2.61 / 3.115 d | 0.210% / 0.330% |
| **NGC 2451B** (21/21) | **5538633900432278016** | 64.6 | **8.95 / 11.13 pc** @ -30.25 Myr | 14.72 pc | **99.1% / 94.1%** | 0.91 ($n=9$) / 1.62 | 2.49 / 4.006 d | 0.092% / 0.124% |
| *Cr 135* (16/16) | *2941918667798915584* (Ctrl) | 114.4 | 9.57 / 7.31 pc @ -36.00 Myr | 7.43 pc | 68.4% / 73.5% | 0.66 / 0.38 | 2.83 / 3.805 d | 0.844% / 0.887% |

## Key Controls, Flyby Exclusion & Caveats

- **Zero prior art:** Absent from Kounkel+20, Cantat-Gaudin+20, Kerr+21, Gagné+18, Zhang+20, Pang+21/22, Meingast+21, Zari+18, Moranta+22, OpenAlex, and Zenodo, while blindly recovering known control `2941918667798915584` (Theia 95).
- **Cluster flyby & RV calibration:** Blanco 1 and UPK 612 passed within $13.63\text{ pc}$ at $-11.75\text{ Myr}$, excluding cross-matches `5815461520677562624` and `2320927007372603648`. Hunt & Reffert (2024) Gaia DR3 RVs show $-1.83$ to $-2.76\text{ km s}^{-1}$ offsets versus GALAH DR4 cores in Blanco 1, Trumpler 10, Cr 135, and NGC 2451B.
- **All-sky uniqueness & caveats:** `4650869456065436672` ($4.0\times$ beyond Blanco 1's $60\text{ pc}$ tails) and `5921347784656610816` (next closest of 3,181 clusters: `Mamajek_1` at $27.6\text{ pc}$) have unique potential-invariant origins (`HSC_443` blows up $14.5\times$ to $46.37\text{ pc}$ in McM17). `2939250187440158592` sits $38\text{ pc}$ from co-eval LP 2383 (Vela-Puppis complex) with a $-1.5\sigma$ `[Y/Fe]` dip; `5538633900432278016` lacks unflagged Ti ($n=9$), has oxygen-dominated ($80.4\%$) $\chi^2_{\mathrm{HO}}=1.62$ ($0.42$ without O), and noisy DR4 RVS ($\sigma=3.06\text{ km s}^{-1}$, $t_{\mathrm{DR4}}=-12.75\text{ Myr}$). Blank `activity_index_g` on `4650...` and `5538...` makes $P_{\mathrm{rot}}$ corroborative alongside 3D NLTE Li.

**Preprint & Archive:** Zenodo DOI [`10.5281/zenodo.25416391`](https://doi.org/10.5281/zenodo.25416391) (submitted to *New Astronomy*, Subscription track).
