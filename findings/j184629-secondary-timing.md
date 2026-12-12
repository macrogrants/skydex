---
id: j184629-secondary-timing
name: ZTF J184629.53+444936.7
short_description: "The smaller eclipse arrives about 29 hours earlier than a Gaia light-curve model predicts."
claim: "A candidate revision to the secondary timing of this known eclipsing binary places it 0.500 of an orbit after the primary, compared with 0.771 in the Gaia DR4 geometric fit."
claim_type: refinement
kind: "Eclipsing binary timing"
moving: false
discoverer: "Eric Zhong (@zhongeric)"
discovered_date: "2026-12-12"
viewer: data-plot
coords:
  ra_deg: 281.623078
  dec_deg: 44.826858
identifiers: ["TIC 123361481", "KIC 8668665", "Gaia DR4 2117437018871027328", "ZTF18aaskgku", "VSX 1779229"]
images:
  survey: ps1
  fov_arcsec: 72
summary_rows:
  - {label: "Period", value: "4.38525 d", dim: "Known from Gaia DR4"}
  - {label: "Secondary phase", value: "0.4998", dim: "0.4990 to 0.5007"}
  - {label: "Usable TESS sectors", value: "8", dim: "45 secondary windows"}
viewer_data:
  plot:
    mode: scatter
    x_label: "Orbital phase since primary"
    y_label: "TESS light lost (%)"
    y_ref: 0
    series:
      - {"label": "TESS median across sectors", "color": "#157a70", "points": [[-0.09, -0.0226330301782873], [-0.086, -0.1303704127090604], [-0.082, -0.2955050954112637], [-0.078, -0.0262699708380886], [-0.074, -0.0614871848208076], [-0.07, 0.0446373898837393], [-0.066, -0.0828994398973936], [-0.062, 0.1428424036756914], [-0.058, 0.0301995330027782], [-0.054, -0.1255397565841476], [-0.05, -0.0008424069441348], [-0.046, 0.0834645372652598], [-0.042, -0.1336682808537603], [-0.038, -0.0560857922772328], [-0.034, 0.056453468280404], [-0.03, -0.0494922628745175], [-0.026, 0.0201557991421741], [-0.022, 0.3002282046959181], [-0.018, 0.7215821793712496], [-0.014, 1.4874168492747253], [-0.01, 2.1313337596503668], [-0.006, 2.342959349318136], [-0.002, 2.343275685853205], [0.002, 2.5151352454841183], [0.006, 2.4029404434670805], [0.01, 2.2992604527834057], [0.014, 1.4109555168573569], [0.018, 0.7428897194876771], [0.022, 0.3088703652878444], [0.026, -0.0308908158191095], [0.03, -0.0763680934142807], [0.034, -0.0044275373058316], [0.038, -0.269846969539611], [0.042, 0.0141859468963639], [0.046, -0.0559276422950894], [0.05, -0.1033269479730536], [0.054, -0.2417569407322461], [0.058, 0.088636345763593], [0.062, -0.1471152565200306], [0.066, 0.0113684329915542], [0.07, -0.2228780805916153], [0.074, -0.0272266399838849], [0.078, -0.0809718979056572], [0.082, -0.0136783111518823], [0.086, -0.1928441238170042], [0.09, 0.001374527521275], [0.094, -0.058401806656827], [0.098, -0.0181237622210395], [0.102, 0.0544233186788395], [0.106, -0.1517863614027836], [0.11, -0.102089245494244], [0.114, -0.0197598187981068], [0.118, -0.0895938240540961], [0.122, -0.0993416023805537], [0.126, 0.0134577834217247], [0.13, 0.010825696097369], [0.134, -0.0483506409611117], [0.138, -0.2559242956368723], [0.142, -0.0480914260504117], [0.146, -0.1376156030181596], [0.15, -0.116595561449373], [0.154, -0.0426861632834923], [0.158, 0.1632009735898665], [0.162, -0.0414768001293947], [0.166, -0.1396799964914818], [0.17, -0.0218471128425712], [0.174, -0.0064595344342555], [0.178, -0.0025510862296379], [0.182, 0.0643024935182146], [0.186, 0.0016496242743246], [0.19, 0.0364175035446057], [0.194, 0.0141799604842784], [0.198, 0.0640466310093623], [0.202, -0.0577881513668165], [0.206, 0.0203476606696506], [0.21, -0.0998348760444467], [0.214, -0.2936627351653509], [0.218, -0.0666360362873569], [0.222, -0.2322546591299823], [0.226, -0.1397857254973322], [0.23, -0.0483928724478777], [0.234, 0.0410166764389818], [0.238, -0.0255946968955478], [0.242, 0.0321448756878173], [0.246, -0.1799018844485855], [0.25, 0.0619802589467671], [0.254, -0.164479252490951], [0.258, 0.0445902087261529], [0.262, -0.1427229829960685], [0.266, -0.2027592724304083], [0.27, -0.0949077967138223], [0.274, -0.0564410262132719], [0.278, -0.206819472290537], [0.282, -0.089304319696315], [0.286, 0.044741216956734], [0.29, -0.0106763558879174], [0.294, 0.0507302943350773], [0.298, -0.4056019041487835], [0.302, -0.0783056604082954], [0.306, 0.0189610912169263], [0.31, -0.0132287183728041], [0.314, -0.2349672128566626], [0.318, 0.0132291199175321], [0.322, -0.0222550833454682], [0.326, 0.0084976656010926], [0.33, -0.0860570071267968], [0.334, 0.2147512856998046], [0.338, 0.3511334871355714], [0.342, 0.0381093996029757], [0.346, 0.0412630959611193], [0.35, -0.1724827158409769], [0.354, -0.0271179079691652], [0.358, 0.2641844983888058], [0.362, 0.0284202507247754], [0.366, 0.0313768886777449], [0.37, 0.0761424672848676], [0.374, -0.2674200144740402], [0.378, 0.1471036963836908], [0.382, -0.1904099317504348], [0.386, 0.1463745969169511], [0.39, -0.2268546616045141], [0.394, 0.0393397660050115], [0.398, -0.1696727382274332], [0.402, -0.1332404117235341], [0.406, -0.1433135529430168], [0.41, -0.0068821195923884], [0.414, 0.073744970039935], [0.418, -0.0772986753064031], [0.422, -0.0959893357838914], [0.426, 0.11172859463352], [0.43, -0.0950203304691449], [0.434, -0.2380015862227857], [0.438, -0.1223590528264428], [0.442, -0.1225845001196268], [0.446, 0.0435937331335845], [0.45, 0.0288041545793732], [0.454, 0.0838250064381401], [0.458, 0.0890194741051897], [0.462, 0.1301893574763901], [0.466, -0.0517524585120998], [0.47, 0.048437340104479], [0.474, -0.1177920782245434], [0.478, 0.1335026493260005], [0.482, 0.3489702633103275], [0.486, 0.4154151543349471], [0.49, 0.4675864517384914], [0.494, 0.6500901384871527], [0.498, 0.4254078355424268], [0.502, 0.6057571328195482], [0.506, 0.6782908189302522], [0.51, 0.5869448363212293], [0.514, 0.4517090966011217], [0.518, 0.2963450856915933], [0.522, -0.0339001913566977], [0.526, 0.1236917188624342], [0.53, 0.0183484045968906], [0.534, -0.1620229244817639], [0.538, 0.145281795287494], [0.542, -0.0825192179206402], [0.546, -0.0195531443932417], [0.55, -0.1424941318022621], [0.554, 0.1630630913137198], [0.558, -0.0614464056627739], [0.562, -0.0220154655858922], [0.566, -0.1113690057822996], [0.57, -0.1341620837669643], [0.574, -0.1855399043444727], [0.578, -0.0735296772129245], [0.582, -0.1058650792850085], [0.586, -0.0164112493456131], [0.59, 0.2120346130755401], [0.594, -0.1697665994602526], [0.598, 0.0846151977604875], [0.602, -0.0806783332081229], [0.606, -0.0138744405889845], [0.61, 0.0061622374631531], [0.614, 0.0240152087992051], [0.618, -0.0458201155557391], [0.622, 0.044620584897953], [0.626, -0.0250137420829299], [0.63, -0.0090215306520535], [0.634, -0.0699838420588322], [0.638, 0.0982164195050205], [0.642, -0.0613367329137082], [0.646, 0.0993240109426141], [0.65, -0.0631279490958564], [0.654, 0.1282900275935916], [0.658, 0.0688415413993004], [0.662, 0.0249007810274815], [0.666, 0.033317843686198], [0.67, 0.0228321329163949], [0.674, -0.0120357753213284], [0.678, 0.0124963016404966], [0.682, 0.0284107330165261], [0.686, -0.2952221130703203], [0.69, 0.0251265007017248], [0.694, 0.1230286791224], [0.698, -0.1472553544098032], [0.702, -0.0717623894414654], [0.706, -0.1458387175039432], [0.71, -0.1896320463663559], [0.714, 0.0026943886169278], [0.718, -0.1227441894543907], [0.722, -0.311909218060763], [0.726, -0.0974026191264076], [0.73, -0.1040470390694076], [0.734, -0.2163849272667051], [0.738, -0.1930804335363217], [0.742, -0.2919229465095763], [0.746, -0.12291695316059], [0.75, 0.1043722817562375], [0.754, -0.290019489915827], [0.758, -0.0161974247181284], [0.762, -0.1674755494027457], [0.766, -0.3710275672182406], [0.77, -0.0689979944857283], [0.774, -0.150664477217377], [0.778, -0.2906958992963004], [0.782, -0.1766521357649708], [0.786, -0.1670196639898757], [0.79, -0.3328526439159429], [0.794, -0.2858521907004724], [0.798, -0.4066768379142771], [0.802, -0.2160591290540775], [0.806, -0.0582281969877696], [0.81, -0.1406200695418413], [0.814, -0.1706425133533695], [0.818, -0.0852764995578736], [0.822, -0.2675603911617641], [0.826, -0.4325908627494101], [0.83, -0.3624318525374814], [0.834, -0.1903432122771164], [0.838, -0.4802256648809122], [0.842, -0.0945680093460132], [0.846, -0.087234528461555], [0.85, 0.061089685829474], [0.854, -0.3955733272082262], [0.858, -0.3223060360565188], [0.862, 0.0483573752666832], [0.866, -0.2944354882413069], [0.87, -0.1719067241516714], [0.874, -0.2086410236150526], [0.878, -0.1011011129275207], [0.882, -0.2031485336285277], [0.886, -0.1412931669612427], [0.89, -0.0706628815423937], [0.894, -0.2228709253289107], [0.898, -0.1598863555432483], [0.902, -0.0399218739483953], [0.906, -0.0668674103154187], [0.91, -0.2441831884072876]]}
reproduce:
  command: "python3 findings/code/j184629-secondary-timing/audit.py"
  files:
    - path: findings/code/j184629-secondary-timing/audit.py
      label: "Recompute the phase comparison and sector bootstrap with Python, NumPy and pandas"
    - path: findings/code/j184629-secondary-timing/gaia.csv
      label: "Gaia DR4 geometric solutions including two controls"
    - path: findings/code/j184629-secondary-timing/centers.csv
      label: "TESS fitted centers and shape parameters"
    - path: findings/code/j184629-secondary-timing/bands.csv
      label: "ZTF and NEOWISE relative fluxes with BJD, visit and quality selection"
    - path: findings/code/j184629-secondary-timing/inputs.csv
      label: "Public data URLs and retrieval hashes"
    - path: findings/code/j184629-secondary-timing/absolute.csv
      label: "Check for near-zero TESS flux in the two excluded sectors"
    - path: findings/code/j184629-secondary-timing/sector14.csv
      label: "TESS sector 14, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector26.csv
      label: "TESS sector 26, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector40.csv
      label: "TESS sector 40, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector41.csv
      label: "TESS sector 41, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector53.csv
      label: "TESS sector 53, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector54.csv
      label: "TESS sector 54, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector74.csv
      label: "TESS sector 74, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector75.csv
      label: "TESS sector 75, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector80.csv
      label: "TESS sector 80, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/sector81.csv
      label: "TESS sector 81, BTJD and median-normalized aperture flux"
    - path: findings/code/j184629-secondary-timing/visits.csv
      label: "Gaia G visits from epoch photometry, median time in BJD TDB and magnitude"
  data_inputs: "ESA Gaia DR4 vari_eclipsing_binary, MAST TESSCut, ZTF DR24 g and r and NEOWISE-R W1. The inputs table gives the public links."
credit:
  observed_by: "ESA Gaia and DPAC, NASA TESS and MAST, Zwicky Transient Facility and IPAC, NASA NEOWISE and IRSA"
  measured_by: "Survey teams produced the archival data. Eric Zhong used Sophon, Droplet and OpenAI Codex for the reanalysis."
  found_by: "Gaia DR4 lists this binary and period. The proposed contribution is the timing comparison with independent photometry."
data:
  survey: "Gaia, TESS, ZTF and NEOWISE"
  release: "Gaia DR4, TESS public full-frame images, ZTF DR24 and NEOWISE-R single exposures"
  usage_rules: "Public archives. Derived measurements and catalog rows with survey attribution."
known_check:
  date: "2026-12-12"
  sources: ["Gaia DR4 vari_eclipsing_binary", "AAVSO VSX", "SIMBAD", "ALeRCE", "Villanova TESS and Kepler EB catalogs", "Skydex", "Chen et al. 2020"]
  result: "Known eclipsing system. The record in VSX has a 4.2796879-day RS period. Gaia DR4 gives 4.38525294 d. ALeRCE includes two primary dimmings. No claim of first discovery or exhaustive priority."
reported_to: "not yet"
---

## Evidence

[Gaia DR4](https://gea.esac.esa.int/archive/) lists the system in vari_eclipsing_binary. Subtracting its derived primary phase 0.8418265 from secondary phase 0.61328363 modulo one gives 0.77145713. Its primary period agrees with the TESS period. The [VSX entry](https://www.aavso.org/vsx/index.php?view=detail.top&oid=1779229) lists a separate signal. Two of 11 [ALeRCE detections](https://api.alerce.online/ztf/v1/objects/ZTF18aaskgku/detections) are negative and fall in primary windows.

In all eight usable TESS sectors the half-cycle window loses more light than the catalog window. Widening the center window from ±0.075 to ±0.18 days preserves the ordering. The reversed catalog phase 0.22854 also fails to reproduce the half-cycle signal. ZTF r and NEOWISE W1 support the same timing, including four infrared visits before 2020 with three positive losses at half cycle. The secondary was identified before this catalog comparison. This targeted audit is exploratory.

## Measured

We bin TESS at 0.004 cycles, then take median losses within each sector and across sectors. The first and last points split the bin at the plot boundary. The plotted vertical quantity is 100 times one minus normalized aperture flux. The equal-sector mean TESS loss is 0.585% at half cycle (45/45 windows positive) versus 0.012% at phase 0.771 (25/44). The difference is 0.573 percentage points with a 95% paired sector resampling interval of 0.497 to 0.646. The comparable W1 visit means are 9.33% and −1.99%. Aperture dilution and color affect these depths.

We recovered 82 Gaia G visits from individual CCD measurements. Neither predicted secondary center was sampled within ±0.06 days. The nearest observations were 112 minutes from half phase and 124 minutes from phase 0.77146. The two G visits within the primary window were 0.192 and 0.196 mag below baseline. The timing difference is relative to a fitted component. Gaia did not directly time the secondary at the later phase.

## Inferred

The adopted primary is BJD TDB 2459520.4579790155 + 4.385251893625139 times integer cycle. TESS center fits give a mean separation of 0.499814 cycles across sectors. The weaker component in the Gaia fit is centered about 28.6 hours later than half phase. A broad, weak fitted component can absorb unrelated variability. The cause of the mismatch is uncertain.

## Confidence

High confidence by judgment in a recurring half-cycle loss. The 95% interval 0.4990 to 0.5007 resamples eight sectors. Eclipse shape, unresolved blends and period changes contribute additional uncertainty. Gaia lists a secondary depth of 0.02255878 ± 0.010213044 mag. A separate shallow feature could remain. No orbital eccentricity or stellar temperature is inferred.

## Left out

Only finite quality-zero TESS cadences enter the analysis. Sectors 75 and 80 had near-zero median sky-subtracted flux and were excluded before this comparison. Their absolute losses are supplied. Windows require half their expected coverage in the center and each sideband. The companion data use the original infrared quality mask and require at least four off-window measurements per infrared visit or optical year. We used medians of the Gaia AF1–AF9 measurements marked as used for each transit in the variability flags. Each transit counts once.

## Open questions

Resolved multicolor eclipse mapping could test for a blended pair. A stronger independently measured secondary at the catalog phase, or localization of the half-cycle event to a different star, would change this interpretation.

## Reproduce

Run the attached audit.py with Python 3, NumPy and pandas. It starts from reduced measurements. The TESSCut extraction used a 1.5-pixel aperture after subtracting each cadence’s median outside 2.5 pixels, then divided by the sector median. The baseline interpolates between windows 0.15 to 0.30 days on either side. For g, r and W1 use ±0.06 days and a reference outside ±0.21 days of all four trial phases. The attached table includes the original Gaia frequencies, phases, errors, source IDs and controls.

## Corrections

Initial version.
