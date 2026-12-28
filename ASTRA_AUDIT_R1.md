B · E1 · [PHYS]

# Independent R1 P2 referee report for Makemake and MK2

**Decision on 2026-12-28 UTC. Return revision 1 for correction.** The two visits support a positive NRS1 source at the HST prediction and a spectrum distinguishable from a scaled primary. The limit on additional moons fails a direct recovery test. In the outermost bin alone I found **seven of the specified 60 NRS1 trials** that the bundle counted as successes but that could not pass its own search. Even granting success on every remaining trial gives at most **53/60**, below the required **57/60**. This changes the grade despite perfect byte replay.

| Item | Scope |
|---|---|
| System | (136472) Makemake + S/2015 (136472) 1 (MK2) |
| Candidate | `W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001` |
| Package | `bundle_p2_makemake_mk2`, machine revision 1, acquisition revision 1 |
| External SHA-256 of `SHA256SUMS.txt` | `b3aa932c1aaa68b2332729937180aa29744f736d7fd512c32592a244981a29b6` |
| Frozen result | A · E2 · [PHYS], nine gates true, `published_or_pushed=false` |
| Referee result | B · E1 · [PHYS] for the submitted conjunction. G8 fails. G5, G9 and the claimed verification coverage need corrections. |

I performed this audit in Codex under the requested ASTRA protocol. An exact GPT-6.3 Astra (max) runtime designation is unverified. I read `DISCOVERY_CLASSIFICATION_SCALE.md`, `PLAYBOOK_PRE_RELEASE_FORENSICS.md` and the entire package, including the machine-readable records and both programs. I applied Scale v1.0 sections 1 and 2, the playbook's matched-control, provenance, Gate V0 and pre-release tests, and the explicit R1 resource constraints. The NRS1 result has potential A-level scientific value as a quantified individual phenomenon. For this submission, the defensible scope is a quantitative candidate with a failed essential control. Scale E1 and the secondary-gate branch of `classify_scale_v1` at lines 1467-1483 agree on the disposition. The known moon, its identity in these data, the spectrum and any physical explanation are distinct questions. I would retain the measurement for revision.

## 1. Decisive test of the additional-moon limits

**The two algorithms differ.** In `reproduce_all.py:1131-1368` the real search fits the primary and derivatives, clips residuals, computes local template fits, rescales errors by annular scatter, and separates exposures 1+3 from 2+4. It requires both halves positive and caps the full flux at 1.35 times the weaker half. It tests a grid of linked positions, requires a flux ratio within a factor of 2.5 and uses the smaller visit S/N. I recovered the unmodified NRS1 maximum 2.168. NRS2 gives 1.907. Neither meets the threshold of 4 in each visit. The June raw peaks of 4.58 at (-1150, +250) mas on NRS1 and 6.05 at (-350, +900) mas on NRS2 lack qualifying linked confirmation. This supports a limited statement of no qualifying pair in the tested grid.

Lines 1296-1334 add `0.90 * f_inj` to the two **raw full-map values at the known locations**. They reuse the noise maps, bypass the half-exposure cut, and never search for the planted source. No primary fit, clipping, grid mismatch, or association loss is measured for these trials. I reproduced this arithmetic. Its success counts are 59, 59, 60 at 130 nJy on NRS1 and 60, 60, 60 at 950, 680, 680 nJy on NRS2. These are conditional sensitivity calculations. The 264 MK2 calibration injections concern a different estimator, separation and selection.

**Geometry check.** I independently formed the 30 radii, 72 phases and 123 signed cosines with the frozen distance, 126.4985 days and mass 2.994e21 kg. Kepler's law from the HST period and semimajor axis gives 2.99388e21 kg. The angular scale is 37,945.06 km per arcsec. The 265,680 parameter tuples per detector collapse to 31,422 distinct pairs of 50 mas grid cells. Of those tuples, 256,238 have both rounded locations inside the 0.45-1.30 arcsec map, giving 30,520 distinct geometrically usable pairs before data cuts. These counts measure sampling, without assigning independent trials.

- The model fixes the line of nodes east-west. Its radius is the angular orbital radius. In 26,791 tuples at least one continuous projected separation falls below 0.50 arcsec. The inner edge can project to 0.35 arcsec. The label “projected radial annulus” in Fig. 3C is misleading.
- The search uses absolute cosines 0.70 to 1.00. The simulated population uses 0.85 to 1.00 and removes 0.02 arcsec from both edges of each bin. Only 5, 2 and 9 of the 60 truth pairs per bin occur exactly in the usable grid after rounding. Minimizing the larger of the two sky distances from the continuous truth to each linked cell pair gives median mismatches 67.4, 77.4 and 75.6 mas. For 48 of 180 trials the minimum exceeds 100 mas. A cell mismatch alone need not cause a miss.

### Reproducible negative witnesses

I kept the frozen calibration, throughput, alignment and noise arrays. I regenerated the three groups of 60 draws in order with `numpy.random.default_rng(20261229)` and the exact uniform draws at lines 1306-1312. Trial IDs below are **one-based across all 180**. Before fitting the outer map, I copied each of the eight aligned NRS1 science vectors and added a flat 130 nJy point source at the continuous position for its visit. I used the same calibration and spline convention as the package's own native injections at lines 999-1006. In pseudocode,

```python
v = inv(rot_dv2v3_to_EN) @ [east_arcsec, north_arcsec]
for j in range(55):
    w = b == j
    s_trial[w] += 0.130 * cal1 * spl1[j].ev(dv2[w] - v[0], dv3[w] - v[1])
```

I then reran the original NRS1 map builder and full linked scan, exposing its maps and maximum in an isolated copy. I omitted the unrelated NRS2 computation in this diagnostic. The nominal map and published shortcut counts were recovered first. I chose the four largest mismatches among shortcut successes, five further large mismatches in the outer bin and the closest successful control. No noise draw, extra attenuation or offset optimization was added. These are deterministic stress cases, unsuitable for estimating an unbiased population rate.

| Trial | Radius in arcsec | Shortcut min S/N | Split S/N at truth, Feb / Jun | Best min S/N anywhere in search |
|---:|---:|---:|---:|---:|
| 58 | 0.677356 | 7.60 | 7.77 / 8.51 | 7.772 |
| 98 | 0.895453 | 4.70 | 8.49 / 5.17 | 4.085 |
| 103 | 0.848140 | 4.74 | 7.43 / 4.80 | **3.045** |
| 123 | 1.058365 | 5.58 | 7.94 / 6.20 | **3.534** |
| 135 | 1.085600 | 6.74 | 8.91 / 6.85 | **2.125** |
| 144 | 1.081599 | 8.94 | 10.06 / 9.31 | **2.519** |
| 145 | 1.158568 | 8.28 | 8.60 / 7.98 | **3.459** |
| 155 | 1.208370 | 7.27 | 7.30 / 6.28 | **3.135** |
| 163 | 1.160299 | 7.79 | 9.21 / 7.09 | **2.143** |
| 179 | 1.160828 | 7.12 | 7.89 / 7.47 | **3.385** |

For example, trial 123 has phase 1.072555216 rad and signed cosine -0.912913946. Its two positions in arcsec are (+0.505773, +0.848730) and (+0.792369, +0.640529). Even accepting any above-threshold track anywhere would miss this source. In trial 98 the global maximum pairs June (-812, +393) mas with a planted June position near (-354, -802) mas. A crossing alone does not establish recovery. Trial 58 crosses at the correct cells but a different orbital radius. The seven outer-bin failures alone establish the upper bound of 53 stated above for this injection model. All seven have projected separation above 0.50 arcsec in both visits. I make no inference of a specific revised completeness fraction for either detector.

**Other limit errors.** The annular `median_1sigma_nJy` is the February median divided by sqrt(2). The separate profile combines identical sky cells. Neither follows the moving two-visit selection. The quoted 9.4-9.8 nJy cannot serve as its completeness threshold. Under the code comment's equal-reflectance assumption, `D = 1430 sqrt(0.130 / F_primary_uJy)` gives 115.3 km for 20 uJy, or 118.6 km for the measured 18.8903 uJy arithmetic mean. A diameter of 136 km requires 14.37 uJy. Supply the actual bandpass-weighted denominator and a primary-shaped injection if a size limit is retained. The advertised diameter has no demonstrated calibration.

**Required repair.** Withdraw the recovery and size claims or inject before the search fit and replay exactly the same masks, clipping, dither tests, trajectory bank, thresholds and matching rule on both detectors. Resolve the phase grid in orbital frequency, allow the declared node distribution, and measure lost coverage near edges. Predefine positional tolerance in both visits, quantify accidental matches, report per-trial results and uncertainty over a flux curve. A smaller stated family is acceptable if the search and tests actually cover it. Grade the outer search separately if the narrower MK2 measurement is the intended claim.

## 2. Custody and cold replay

**Pass for the pinned bytes.** I independently hashed the supplied tree and manifest, reconstructed the exact relative-path inventory and checked file types, single links, absence of reparse points, and the six sibling data digests in `acquisition_provenance.json`. The 22 payloads plus the manifest total 34,123,109 bytes (32.54 MiB). There are zero extra or missing files, `__pycache__` directories or `.pyc` files.

I inspected all four Markdown documents, both Python scripts, four CSVs, six standalone JSONs and the manifest as strict UTF-8. I checked the three XZ streams through EOF, unique ZIP members and CRCs, loaded the NPY records without pickle and checked full consumption, including all three scalar `meta_json` documents. All nine JSON documents passed strict parsing with duplicate-key rejection, non-finite constants and float overflow rejected, and recursive validation of keys and values. I decoded all PNGs and checked chunk CRCs, lengths, text including compressed/international forms, and IEND. The originals have six tEXt chunks, Software and Title per image. I found zero U+2013 or U+2014 in any requested raw or decoded surface. Both verdict files agree. Clean serialization and correct scientific claims are separate findings.

I created two new 14-file seeds from verified bytes, with only `data/` as a subdirectory, excluding the two verdicts, metrics, three tables and three PNGs. Each used a separate temporary directory and Matplotlib cache, invalid network proxies and one BLAS thread. I invoked the workspace interpreter on Windows 10 build 19045 with Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8 and Pillow 12.0.0. The exact invocation in each seed used `OPENBLAS_NUM_THREADS=1`.

```text
python -B -W error::RuntimeWarning verify_offline.py --all --verify-pin b3aa932c1aaa68b2332729937180aa29744f736d7fd512c32592a244981a29b6
```

An independent Win32 parent created each verifier suspended, assigned it to a new outer Job Object, checked one active process, resumed the primary thread and captured the byte streams. It waited for exit and drained descendants before reading accounting and extended-limit information. The second launch followed complete drainage and comparison of the first.

| Outer job | UTC start | Seconds | Processes total / active at drain | PeakJobMemoryUsed bytes | MiB | rc | stderr bytes | Exact paths and hashes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Cold 1 | 13:46:16 | 459.141 | 50 / 0 | 319463424 | 304.6641 | 0 | 0 | 23/23 |
| Cold 2 | 13:53:59 | 486.625 | 50 / 0 | 319737856 | 304.9258 | 0 | 0 | 23/23 |

Both were below 400.0 MiB. Both emitted `VERIFY_ALL_OK`. Their inner peak pairs were (275.25, 274.61) and (274.58, 275.25) MiB. I compared the complete inventories independently, including the manifest. **Sealed == Cold 1 == Cold 2**. The stderr measurement concerns the outer command, which internally captures child streams. All execution, downloads and test changes used disposable copies below `D:/tmp_astra_makemake_mk2_r1/`. I made no changes to the supplied bundle or its siblings. The built-in T5 suite creates temporary test manifests only in copies. I did not reseal the source, publish, push or contact anyone.

## 3. Provenance and reconstruction from FITS

The 84 upstream entries list 14,353,006,574 bytes. I checked the inventory, unique filenames, URLs and digests, the MAST product links and associations among 30 science calibrations, eight backgrounds, ten rate products, 24 P330E calibrations, eight S3D files, one reference spectrum, one Horizons response and two HST tables. In the background receipts `obs_id` identifies the associated science visit. Use the actual FITS filename for the background observation.

| Source | Independent retrieval and comparison |
|---|---|
| [PID 9453](https://www.stsci.edu/jwst-program-info/program/?program=9453) | All eight confirming NRS1 science files, 003/1 and 013/1 NRS2, 002/1 and 001/1 NRS1. Backgrounds 004, 005, 006 and 016 NRS1 and 006 and 016 NRS2. All ten rates and eight confirming NRS1 S3D files. |
| [PID 4498](https://www.stsci.edu/jwst-program-info/program/?program=4498), [6606](https://www.stsci.edu/jwst-program-info/program/?program=6606), [7615](https://www.stsci.edu/jwst-program-info/program/?program=7615) | Exposure 1 from each, NRS1, NRS1 and NRS2 respectively. In total 39 of 80 MAST files, 6,026,803,200 bytes. All 39 sizes and SHA-256 digests match. The other 41 were inventory-checked only. |
| [CALSPEC P330E 008](https://ssb.stsci.edu/trds/calspec/p330e_stiswfcnic_008.fits) | Exact file match. Converted F_lambda per Angstrom using wavelength squared divided by 2.99792458e18 and multiplied by 1e29 for uJy. All 751 samples match, maximum discrepancies 5.0e-9 um and 5.0e-7 uJy at CSV precision. |
| [SkyDex HST source at the reviewed commit](https://github.com/macrogrants/skydex/tree/e5c06c46a000ce06cc8d4f515f8254454884fcd7/findings/code/makemake-mk2-orbit) | Both frozen `/makemake-mk2-orbit/assets/` URLs returned HTTP 404. `parameters.csv` and `vectors48.csv` from Git matched exactly (896 and 1303 bytes). All five names, values, sigmas, 25 covariance elements and 16 visit rows agree with the JSON. Record the working pinned paths. |
| [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) | Repeated the stored query for 136472 from JWST, 500@-170, ICRF/FRAME/LT. Live JPL#130 returned the same 15 epochs and all 90 position and velocity components exactly at stored precision. The live 8,855-byte response has a different hash. The original response body is absent, so the byte difference cannot be localized. |

**Selected SHA-256 evidence.** The count is 42 exact upstream byte matches plus one numerical match. The digests below are from retrieved bytes, with the frozen Horizons digest shown separately.

```text
b05a966ff409b377cdc10d25eea760d64ba4f399831d864cdcad3ed278ab9f93  jw09453003001_03101_00001_nrs1_cal.fits
9177f9610e892cb7f25c5a21f1712a87f297d7a8f9655d3a7a41efcde4b5c44e  jw09453013001_03101_00004_nrs1_cal.fits
98269fb074f8980866a27d57d1d4edd5323dc5509e0c0d14b60e71d635df4c2a  jw09453013001_03101_00004_nrs1_rate.fits
1b467f02363ee80d38700fe413ec69e9cfd437de3bbbe436e5a266785fcfdade  jw04498018001_14101_00001_nrs1_cal.fits
f93ddb18f83bc4a38309ce6145f55d80d93e91eeb88244ec14d15bd5c70f3906  jw06606033001_0310e_00001_nrs1_cal.fits
ddc013cb7bd6d6406c8dacf7bcf3ddf22b96804c15c599ec6e4a9ba0030cad25  jw07615029001_0310e_00001_nrs2_cal.fits
c82885453453e77e1dfb7ebb83e21721d51b55bfdc6b9295727cb41089ef6216  jw09453003001_03101_00001_nrs1_s3d.fits
032a767791793297e57692680983e174b4a2402744f65d57ed1e61b74ba0723d  p330e_stiswfcnic_008.fits
fbc326e820b7fd694932e05da43a3b5a6c47a88dc2a8c0cb4a0d716301e4a528  parameters.csv
d49ea533f87531afd31f47dcbaeac2d682d016b35d1496262731ae4220a14f09  vectors48.csv
855cffa8223fd68e8920a94b07f7d3c6431131049bbc4e000e942b2844ecf954  Horizons live
e316e82bc465f7bd634cefece2875d357dfc751f12c12398ddb854f45d55efe7  Horizons frozen receipt
```

### Native detector and sky checks

I reconstructed the row products independently from public MAST calibrated FITS and checked the rates separately. For the independent FITS work I used Astropy 8.0.3 and stdatamodels 6.1.1. The audit starts at the archive products and does not recreate ramp fitting or the STScI pipeline from uncalibrated reads. The sample headers confirm NRS_IFU, G395H/F290LP, CAL_VER 3.0.0, CRDS_CTX jwst_1584.pmap, exposure times and pointing fields. The following recipe recovered the frozen values.

1. Select positive REGIONS, DQ bit 0 clear, finite SCI and finite positive ERR. Use left-closed 0.02 um bins with the archived edges. Other DQ bits can remain set.
2. Group by detector row and wavelength bin, sorted by row then bin. For five or more samples retain values within 3.5 times 1.4826 times the median absolute deviation about the SCI median. Keep all smaller groups. Compute the mean SCI, sqrt(sum of ERR squared) divided by retained count, and the mean background using that same science selection. Cast to float32.
3. All 625,531 groups across 12 science products match in bin, SCI, ERR and background. The eight confirming NRS1 products alone contain 424,692 groups, 12,175,485 selected samples before this clip and 12,002,627 contributors after it. The archive's 22,829,721 + 20,802,166 = 43,631,887 samples and 796,292 + 709,942 = 1,506,234 groups sum correctly across 30 entries. The larger sample count is **pre-clip**. Publish this compression recipe, masks, counts and acquisition code. They cannot be recovered from the means alone.
4. For three P330E files I matched the ordered (bin, SCI, ERR) subsequences of 53,015, 53,031 and 47,286 groups exactly. I identified retained groups by tuple membership. The extra 74, 63 and 40 candidate groups were peripheral, beyond 3.27 arcsec and outside the 1.5 arcsec PSF radius. The precise upstream trimming rule remains unverified.
5. Using the FITS ASDF GWCS transforms on 003/1 NRS1, 013/3 NRS1, 013/1 NRS2 and the three standards across 30 slices, the maximum wavelength discrepancy was 2.385e-7 um or smaller. Pre-clip mean V2/V3 coordinates agreed within 0.101 mas per component against the 0.1 mas grid. The sampled science sky linearization error was below 0.0051 mas. For all eight S3D files, rebuilding 55 bins on the documented 29 by 29 cutouts with at least three valid channels per voxel reproduced SCI, quadrature ERR and binary DQ, including the zero fill. There are 355,438 valid voxels out of 370,040.

**Sky correction.** The equation in `REPORT.md:25` and `RED_TEAM_AUDIT.md:10` needs correction. Let `A = sci_cal / (sci_rate - bck_rate)` and `B = bck_cal / bck_rate`. The conversion factors are dimensional and the median B is about 102.50. It is **A/B** that rounds to 1.000000 at the 16th, 50th and 84th percentiles in every exposure. On 12,175,465 selected finite NRS1 pixels with absolute rate difference, background rate and calibrated background above 1e-8, max absolute deviation of A/B from unity was 6.51e-6 or less. All eight pass. The offline code at lines 1894-1896 counts precomputed summaries (98 to 130 pixels per exposure) within 0.001.

Adding the calibrated background back is valid on the retained pixels. Repeating clipping on the restored stream changed 245,377 membership decisions in 171,766 groups. The frozen test keeps the original row selection, uncertainties and registration. It yields 152.27 nJy broadband and +128.75 +/- 14.60 nJy excess using the nominal primary spectrum. Recomputing the primary gives +129.00. Rebinning after add-back and reselecting gives 151.68 and +126.71, or 152.89 and +127.83 after refitting centroids. I reused the original pixel ERR values in the rebinning. Removing the initial row clip on the ordinary sky-subtracted data gives 143.86 and +116.04. This is good evidence of robustness to the particular sky subtraction. It does not reconstruct the variance of a separately calibrated uncorrected observation.

### Ephemeris and clock convention

I projected the circular orbit independently from the HST table using visit index 3, MJD 58184.5, light time, period 18.04318092 d and semimajor axis 23,084.01 km. All 15 east/north predictions agree with Table 1 to 0.0005 mas. The first confirming midpoints are separated by 126.4985 d. PA_APER changes from 62.195 to 266.922 degrees, a directed difference of 204.727 degrees. February's separation shrinks from 351.42 to 339.23 mas and June's from 312.63 to 299.82 mas.

There is a small time-convention defect. FITS reports UTC. The stored `jd_tdb` agrees with the unconverted UTC MJD plus 2400000.5 to 0.0043 seconds. Horizons explicitly returns JDTDB for this vector request. Repeating it with `TIME_TYPE=UT` changes the absolute position vectors by 1,952 to 1,974 km, yet the maximum effect on the relative MK2 projection is just 0.000114 mas holding the HST fit's time convention fixed. Specify UT consistently, freeze the raw response and retain the numerical comparison. This discrepancy cannot explain the source.

## 4. MK2 signal, discrimination and error budget

**Selection.** Four dithers each from 003 (February 3/4) and 013 (June 10) provide the two useful visits. The [STScI visit history](https://www.stsci.edu/jwst-program-info/visits/?program=9453) supports distinguishing the failed sequence and repeat. The three 002 exposures include a severely depressed primary and a 688.85 nJy apparent secondary. The four 001 exposures at 166-176 mas are difficult to deblend. Keeping these seven in Table 1 as diagnostics is defensible. Document the history of the separation, visit and wavelength cuts before assigning a false-positive probability. The receipt timestamps do not prove prospective selection.

**Independent fit.** I captured the aligned rows, PSFs and calibration in a scratch run which reproduced both JSON products. For every one of the 8 x 55 NRS1 fits I solved the weighted design matrix directly by least squares, first with ten nuisance terms and the two wing clipping passes, then including an eleventh column for the companion at the HST prediction. I used the same 1.5% primary error term and variance inflation. This checks the projected-template calculation at lines 847-898 without repeating its normal equations. Maximum absolute companion difference before throughput correction was below 1.4e-11 nJy and maximum fractional variance difference below 3.7e-13. This test shares the alignment and empirical PSF. I also recombined inverse-variance weighted spectra and the 11 complete angular control tracks independently.

| Quantity | February | June | Combined | Combined controls, mean +/- sample SD |
|---|---:|---:|---:|---:|
| 2.90-4.00 um, nJy | 113.36 +/- 18.11 | 186.54 +/- 33.49 | 149.23 +/- 15.53 | +4.95 +/- 15.34 |
| 3.18-3.58 um, nJy | 136.19 +/- 16.54 | 184.78 +/- 32.91 | 159.51 +/- 20.42 | -0.73 +/- 19.82 |
| Excess over scaled primary, nJy | +108.80 +/- 16.88 | +131.93 +/- 27.08 | +119.38 +/- 19.00 | -3.32 +/- 18.40 |
| Inside / outside contrast | 1.865% / 0.375% | 2.577% / 0.737% | 2.204% / 0.555% | ratio of combined contrasts 3.974 |
| 4.22-5.20 um, nJy | 82.07 +/- 234.24 | 378.54 +/- 79.17 | 196.97 +/- 166.63 | +52.56 +/- 166.63 |

All eight individual NRS1 broadband, band and excess estimates are positive. Broadband in exposure order is 124.37, 116.94, 94.92 and 119.61 nJy in February and 127.44, 96.33, 307.48 and 228.63 nJy in June. The +90, -90 and 180 degree combined controls give -5.82, -12.76 and +12.12 nJy respectively. Removing 3.24-3.40 um leaves 12 of 20 in-band bins. The retained in-band signal is 168.35 +/- 23.32 nJy and the excess is +124.33 +/- 20.74 nJy. This separates the result from a narrow June 3.313 um feature. It cannot establish the presence or absence of MK2 gas. NRS2 remains inconclusive, including the large difference between visits. In `reproduce_all.py:1742` the NRS2 `makemake_uJy` summary takes February alone (49.523 uJy). The two-visit arithmetic mean is 49.546 uJy.

### Spectral rival and robustness

The reported 3.974 ratio and excess are reproducible under the implemented convention. Outside the band MK2 averages 141.724 nJy. The primary averages 7.236 and 25.550 uJy inside and outside. The implied scaled prediction is 40.1356 nJy, or 40.14 rounded once. The 40.13 in `REPORT.md:62` follows from subtracting rounded results. A window in which the primary is faint magnifies a continuum's contrast. MK2 need not have an emission feature to give this result.

There is a weighting mismatch at lines 1026-1034 and 1746-1771. The companion uses inverse variances across exposures and bins while the primary uses arithmetic means. An exact constant-contrast clone normalized to the measured outside flux produces a spurious +3.01 nJy at the observed weights. Applying identical weights to both spectra gives **2.1970% versus 0.5943%, ratio 3.697, excess +116.37 nJy** with 18.34 nJy control SD. Separate visit excesses remain +107.40 and +126.61. A diagonal weighted least-squares scale fit on the outside bins gives +132.67 nJy. Five alternative masks from 3.12-3.62 to 3.32-3.52 um produced +102.39 to +148.95 nJy with matched weights. These are exploratory checks. Retain the positive spectral distinction with a stated estimator and uncertainty on the ratio. Avoid treating the precise factor as invariant.

| Perturbation | Broadband nJy | Excess nJy |
|---|---:|---:|
| Odd / even exposures | 156.80 / 142.18 | 102.18 / 135.68 |
| First two / last two June dithers alone | 110.73 / 262.76 | 91.89 / 177.26 |
| Remove June 3 and 4 | 112.50 | 103.32 |
| Leave any one of eight out | 130.50 to 157.98 | 108.36 to 129.69 |
| Fit radii 0.60, 0.70, 0.90, 1.00 arcsec | 138.62 to 157.44 | 113.47 to 123.91 |

The last two June exposures matter substantially to the amplitude. A descriptive delete-one jackknife gives 25.00 nJy broadband and 17.55 nJy excess. The data support persistence better than precise photometry or a claim of variability.

**Uncertainty interpretation.** The analysis carries the same sky angle through the spectral combination and forms an excess per control. This preserves relevant wavelength covariance. The maxima on the 11 controls are 32.90 nJy broadband, 29.72 nJy in-band and 26.34 nJy in excess. The three leave-one-program-out PSF libraries contribute SDs of 0.91, 0.82 and 0.57 nJy respectively. For the excess the code combines 18.40, 0.57 and half the sky shift (4.68) in quadrature. The interval errors include the stellar calibration scatter. The excess errors omit an explicit flux-scale term and reuse the full-band and combined library and sky terms across visits or masks. The sky-restored error is just its control SD. A half-difference is a sensitivity allowance without demonstrated coverage.

The quoted 6.3 and 6.0 are signal divided by the adopted scatter. Even assuming exchangeable directions, a rank test with 11 controls resolves only 1/12 at best. PSF structure, common backgrounds, shared calibration, spectral correlations and repeated use of eight frames limit that assumption. Eight positive signs are descriptive. Neither signs nor 156 stellar placements justify a Gaussian tail at that level. Report empirical scatters, bias and sensitivity separately. Test the identical complete reduction on realistic independent nulls including background structure, centering, template mismatch, visit selection and any spectral or position search. Propagate common calibration draws jointly. Treat the two visits as the independent temporal replication units.

### PSF, injections, astrometry and cubes

- **G5.** The archived LOPO ratios are 1.00044 +/- 0.01113 on NRS1 and 1.01099 +/- 0.01061 on NRS2. The 12 NRS1 exposures times 13 directions at 0.325 arcsec give 156 placements. Positive maxima are 0.0622% and 0.0578%. The preliminary centroid PSF at lines 782-810 includes all programs, so held-out exposures influence the alignment of the training library. I rebuilt each fold excluding its held-out PID from `pts_all` before fitting any refined centroids, retained the other two programs in the final library and evaluated only the excluded exposures. Results were 1.00108 +/- 0.01133 and 1.01112 +/- 0.01058, with positive maxima 0.06294% and 0.05427%. The control survives. Use this separation throughout. A bright standard at fixed radius tests stellar leakage under different illumination and noise conditions from Makemake.
- **G6.** The 264 results consist of 88 per experiment, with 11 angles on the same eight exposures. At 150 and 300 nJy the flat sources recover 146.92 +/- 2.87 and 294.47 +/- 6.85 nJy, or 0.97946 and 0.98157 throughput. Eighty-eight primary-shaped insertions give a differential +6.12 +/- 3.60 nJy SD bias. Subtracting the mean as a sensitivity check still leaves +113.26 nJy. These injections refit the primary and repeat wing clipping after addition to aligned row means. They share the extraction PSF and bypass the initial pixel selection, compression and centering. Describe their exact scope, test held-out templates and avoid counting independent skies.
- **G2.** The HST prior is independent of the JWST fluxes. The search at lines 1781-1838 maximizes flux on a 10 mas grid over +/-50 mas using 28 of 55 bins. Peaks are (-10, +30), (+10, -40) and jointly (0, 0) mas. I extended to +/-80 mas with all 55 bins. The corresponding peaks were (0, +20), (+10, -40) and (0, 0). The combined in-band and outside peaks were (-10, +10) and (0, -10). The nominal visit offsets map to roughly (+27, +17) and (+25, +32) mas in detector coordinates. The formal orbit-only SDs are 3.66-3.79 mas east and 4.87-5.36 mas north. A comparison of the larger visit residuals to those SDs alone would omit the uncertainty of the JWST fit. Check registration and sampling as a common systematic. The 20,000 correlated HST draws are useful, but the center and eight per-exposure ellipse points yielding 146.64-151.64 nJy sample only selected trajectories. This is grid agreement, with finite resolution and opposing visit residuals. Provide an astrometric likelihood surface and joint orbital draws before assigning a precision or confidence region to a fitted position.
- **G7.** The S3D check uses medians over valid bins, masks a 2.2-pixel circle at the predicted position for elliptical Moffat shape fitting, then solves for two amplitudes and a plane. The MJy/sr to nJy conversion includes pixel solid angle and 1e15. Mean band values are 147.63 and 179.04 nJy (joint 163.33), broadband 170.78 and 260.02 (joint 215.40). June alone spans 52.41-396.14 in-band and 16.91-552.12 broadband. The algorithm is different, the photons and positional prior are shared, and the final fit is unweighted. Its positive sign corroborates the signal. Its scatter and broadband offset preclude precise independent flux confirmation.

## 5. Live Gate V0 and attribution

**Provisional novelty within the searched material. Attribution needs correction.** On 2026-12-28 I repeated all 22 recorded requests, including retries after rate limits. All eventually returned HTTP 200. Ten response hashes matched and 12 changed, including search results and the live PR list. An HTTP count cannot certify a negative literature result. I found no earlier public measurement combining both 2026 visits, native G395H deblending of MK2 and the specific methane-band contrast test. No priority lock follows from this search.

I searched Makemake, 136472, 2005 FY9, S/2015 (136472) 1, MK2, jw09453, JWST, G395H, NIRSpec, methane, moon and satellite across the relevant indexes and repository. I broadened the [arXiv search](https://arxiv.org/search/?query=Makemake&searchtype=all) beyond the two keywords, extracted full PDF text for eight focused preprints and three additional 2026 hits and checked the source archives for Parker, Bamberger and Protopapa for ancillary tables. I checked [Crossref](https://api.crossref.org/works?query.title=Makemake&filter=from-pub-date:2025-01-01&rows=100), [OpenAlex](https://api.openalex.org/works?filter=title.search:Makemake&per-page=100), [DataCite](https://api.datacite.org/dois?query=titles.title:Makemake), [Zenodo](https://zenodo.org/search?q=Makemake) including 13 attachments from four title hits, and the separate record 25647333, its PDF and 362-entry archive. The latter includes position predictions for JWST visits. Those are relevant prior work, without a measured MK2 spectrum.

At [SkyDex commit e5c06c4](https://github.com/macrogrants/skydex/tree/e5c06c46a000ce06cc8d4f515f8254454884fcd7/findings) I searched the entire findings tree, 47,345 entries including 13,389 CSVs. There were 44 matching paths including 11 without Makemake in the filename. I also examined all nine open PR file lists, 771 entries. [PR 4627](https://github.com/macrogrants/skydex/pull/4627/files) touches the methane entry and [PR 4628](https://github.com/macrogrants/skydex/pull/4628/files) touches the orbit entry. These are display changes. Replace “0 Makemake PRs” with the narrower finding of no competing result in the reviewed changes.

| Credit and primary evidence | Assessment |
|---|---|
| [STScI proposal 9453](https://www.stsci.edu/jwst-program-info/download/jwst/pdf/9453/) | The observing team is properly identified. PI Silvia Protopapa, Co-PI and contact Ian Wong, Co-Is Emmanuel Lellouch and Aurélie Guilbert-Lepoutre. Credit the calibration programs as well. This is a secondary analysis of their observations. |
| [Parker et al. 2016](https://doi.org/10.3847/2041-8205/825/1/L9) and [Bamberger 2025, revised 2026](https://arxiv.org/abs/2509.05880v3) | Discovery and preliminary HST orbit respectively. Both are acknowledged. Preserve the [HST data credit](https://doi.org/10.17909/j49g-w384) and distinguish the later fitted prior. |
| [Brown and Butler 2018](https://iopscience.iop.org/article/10.3847/1538-3881/aad9f2) | The six-page ALMA paper treats Vanth and Dysnomia. `GATE_V0_REPORT.md:22` incorrectly includes MK2 among its measured targets. Cite it for comparison. Identify or drop the unexplained “2023” in `README.md:9`. |
| [Emery et al. 2024](https://doi.org/10.1016/j.icarus.2024.116017) and [Protopapa et al. 2025](https://doi.org/10.3847/2041-8213/adfe63) | Comparative Sedna, Gonggong and Quaoar spectroscopy and Makemake primary ices and methane gas respectively. The previously reported primary emission must remain separate from any moon interpretation. |
| [Zenodo 25647333](https://zenodo.org/records/25647333) and [SkyDex moon mass](https://skydex.org/makemake-moon-mass.md) | **Two distinct works.** The Zenodo creator and PDF author is **Gary Aryg**, record dated 2026-12-26. The SkyDex entry credits **Haden Wasserbaech**, 2026-12-23. `README.md:9`, `GATE_V0_REPORT.md:24` and the frozen prior-art list combine them under Wasserbaech. Correct all three. Both address Gaia reflex astrometry. |
| Wentao Li's [MK2 orbit](https://skydex.org/makemake-mk2-orbit.md), [methane recurrence](https://skydex.org/makemake-methane-recurrence.md) and [shared-sky follow-up](https://skydex.org/makemake-methane-recurrence/followups/makemake-sky-test.md) | These supply the HST fit, prior inconclusive Webb cube work, repeated primary signal, and the June shared-background explanation near 3.313 um. The bundle acknowledges these dependencies. The orbit result itself notes saturation and model sensitivity. |

I checked the [VizieR long-term photometry catalog](https://doi.org/10.26093/cds/vizier.36250046), public [Hence](https://hence.pub/), [Sciscape](https://sciscape.io/) and [First Light](https://first-light.news/) surfaces, and available indexes. Some catalog and search routes returned 404, timeouts or invalid-query responses. I obtained no reliable SIMBAD result or authenticated ADS full-text search. Public web shells and unavailable routes carry no negative evidentiary weight. The scope excludes exhaustive full-text and ancillary coverage of every recent paper, unpublished work, private analyses, and unindexed meeting abstracts. No claim to the discovery of the moon, its orbit, primary methane, an MK2 gas line, unique composition, or universal companion exclusion is justified. The package appropriately withholds gas, definitive composition, NRS2 and universal-exclusion claims.

## 6. Figures and numerical parity

I inspected every pixel region at 1:1 in 24 unscaled tiles (12, 6, 6), regenerated the PNGs from the captured context, and compared the images byte for byte. I checked rendered artists and visible text boxes at 300 dpi against the context, JSON and tables. All three PNGs reproduced. I found no clipped text or overlapping visible text boxes. The smallest measured figure-edge text margins were about 26, 84 and 84 pixels respectively. The visual limitations below affect interpretation.

| Figure | Native size | Inspection |
|---|---:|---|
| 1 | 3960 x 2880 | The residual images, east-left orientation, predicted circles, two orbit curves, four bars and 44 control values agree with the plot inputs. White 136.2 and 184.8 nJy labels are the native estimator overlaid on S3D residuals. Specify this to avoid confusion with the Moffat means. The display is a deliberate 19 by 19 central crop of 29 by 29. The shared stretch is asymmetric, -0.03860 to +0.11029 MJy/sr. It saturates 34 low and 2 high cells in February and 40 low and 4 high in June. The markers in C merge within visits and the axes have unequal physical scales. Identify predictions and show measured offsets separately. |
| 2 | 4260 x 1680 | All 11 rows match the combined points, scaled primary, control errors and visit series. Document the -0.012 and +0.012 um horizontal offsets. Some markers and caps nearly coincide around 3.45 um. The contrast bars are 0.291, 2.204 and 0.857 percent. The zero line runs through the vicinity of the two small labels in C. The primary-shaped error is 3.60/sqrt(88) = 0.384 nJy, hidden by the marker, while Fig. 3 and the text use SD 3.60. Show SD or a justified clustered uncertainty and label the different error definitions. |
| 3 | 4200 x 1680 | Both histograms include all 156 placements, tallest bins 28 and 27. The two boxplots contain 88 points each within the axis range. The other 88 are a text summary. All six S/N bars and count labels match the recorded summaries. The upper note says greater than 4 while recovery uses at least 4. Correct the radius label, unsupported 136 km and the recovery claims. Label which counts refer to simulations and which bars to observed maxima. |

I cross-checked all 15 Table 1 rows, 11 Table 2 rows and 12 Table 3 rows. Table 3 requires the writer's private column mapping. In its six outer rows the nominal February, June, combined, error, control mean and control SD columns actually contain planted flux, February SD divided by sqrt(2), recovered count, trial count, maximum search statistic and median simulated S/N respectively. Split them into a table with accurate names and units. In the NRS2 interval row the last 8 is a count of exposures. NRS1 uses a count of positives. Numerical reproduction does not fix those label errors.

## 7. Software verification and adversarial tests

### Frozen-input validator

I used 21 independent file mutations in disposable trees. For the standalone semantic tests I updated only the affected sibling inventory entry in the copy to reach validation beyond the digest check. I left the supplied pin and original files untouched. This distinction matters because a pinned verifier can correctly reject bytes that a standalone semantic check would accept.

**Passed controls.** Concrete ValueError on duplicate JSON keys, NaN, 1e400, literal and escaped forbidden dashes, an embedded escaped dash, real bare CR in a populated CSV, nonzero underflow to zero, a 131,073-character cell, indefinite covariance, a duplicate JWST key and invalid binary DQ. Separate numeric token tests accepted 256 characters and rejected 257, Unicode digits, underscores, trailing space and 1e309. Finite 1e308, 1e-308 and an ASCII signed exponent parse as expected for CSV.

**Broken exception contract.** The docstring at `reproduce_all.py:341-345` promises an exact concrete ValueError. These inputs failed differently.

| Witness | Observed exception | Location or missing check |
|---|---|---|
| Set `orbit_param_values[1]` to the integer 10**399 | OverflowError | conversion in `_req_finite_num`, line 194 onward |
| Byte-string scalar S3D `meta_json` containing hexadecimal FF | UnicodeDecodeError | line 337, a ValueError subclass but a different concrete type |
| S3D `meta_json` equal to JSON null | AttributeError | mapping access before type validation at lines 534-535 |
| Replace `s_003_1_nrs1_b` by its first scalar | TypeError | length requested before rank validation around lines 483-493 |

**Accepted semantic negatives.** I could repeat another upstream URL under a different filename, substitute 16 null HST rows, supply 20 copies of one successful Gate V0 receipt with matching counts, shift the S3D wavelength grid by +0.4 um, or give S3D metadata eight null cube records. Each passed standalone preflight. A shifted grid is particularly consequential because the cube routine selects slices 14:34 by index. Validate physical grid equality, exposure identities, shapes before lengths, required metadata and ranges, orientation, expected source and observation mappings, unique receipts and rate-check keys. Normalize errors with diagnostic paths. Assertions about URL retrievability or novelty require an actual external check.

### Grade logic

I made 45 direct calls with changed metrics or Gate V0 inputs. The following boundary behavior reproduced the predicates at lines 1385-1449. All entries use the nominal remainder of the record.

| Gate | Accepted boundary or nominal case | Rejected witness and effect |
|---|---|---|
| G1 | 8 positives, combined 100 nJy | 7 positives or 99.999, validation failed |
| G2 | Combined offset 30 mas | 30.001, B E1 |
| G3 | Jump 2.5 and positive June excess 0.001 | 2.499 or zero June excess, validation failed |
| G4 | 8 rate checks and true gas restraint | 7 checks, false, or integer 1 as the restraint, validation failed |
| G5 | Band null 0.4999% | 0.50%, B E1 |
| G6 | Throughput 0.80 and 1.10, bias +20 nJy | 0.7999, 1.1001 or bias -20.01, B E1 |
| G7 | Even split 90 nJy, positive February cube band 0.001 | 89.99 or zero cube band, B E1 |
| G8 | Maximum 3.9999 and 57 recoveries | 4.0 or 56, B E1 |
| G9 | Nominal record | A prior result, loss of NRS2 restraint or publication flag true, B E1 |

In a separate direct replay I changed only `outer_companion_search.nrs1.recovery_by_annulus["1.00_1.25"].n_recovered` to the conservative upper bound 53. The actual classifier returned **B · E1 · [PHYS]** with only G8 failed.

Several contradictory records still produced A E2 when changed one field at a time. Examples include eight negative exposure fluxes with the count unchanged, negative reported SD or excess error, negative combined band signal or zero positive band exposures, empty rate checks, a 300 mas east peak with unchanged scalar norm, zero searched tracks, zero trials, a test flux of 1e8 nJy, zero NRS1 flat injections with the total unchanged, and an empty query list with counters unchanged. Derive counts and norms from validated rows. Require positive finite errors, verify tested fluxes and denominators, and compare unrounded quantities before presentation rounding. G9 currently accepts a declared prior-art boolean and matching totals of at least 20. It cannot assess novelty or attribution.

### Pipeline and CLI

I ran all four `reproduce_all.py --stage compute --tamper-mode` cases independently in fresh copies. Every process returned 0 and wrote a result with an empty stderr. Compute exit status means computation completed. Read the verdict to determine acceptance.

| Mode | Result | Interpretation |
|---|---|---|
| `rotate_mk2_180` | Validation failed, 3/9 | Combined 13.24 nJy, excess +13.83. Distinct from the fixed-throughput 180 degree ring control of +12.12 because injections also change. |
| `zero_methane_contrast` | Validation failed, 6/9 | Jump 1.002, excess +0.09. G1, G3, G4 fail. |
| `inject_fake_gas_claim` | Validation failed, 8/9 | G4 alone fails. This toggles a flag, without testing claims in Markdown. |
| `scramble_nrs1_wavelengths` | B E1, 8/9 | **Only G8 fails.** Broadband 176.67, jump 3.219, excess +115.48. The test rolls the PSF index by 20 bins, leaving wavelength labels and masks in place. The changed throughput moves middle-bin shortcut recoveries to 56. This is poor evidence that the spectral gate catches a wavelength error. |

Replace the last test with a controlled spectral-label or template substitution and require the intended gate to fail. Derive the outer-search throughput separately from the MK2 calibration.

I also ran 23 subprocess CLI probes with before/after inventories. Correct manifest verification and help precedence returned 0 read-only. Missing mode or pin, duplicate mode or pin, abbreviation, mixed modes, wrong digest, uppercase, leading space and trailing newline were rejected. Under the original pin, `--all` rejected an extra directory, .pyc, a second hard link, a partial output set, altered report, changed spectrum table, compressed iTXt dash, damaged archive, changed manifest byte, integer in place of boolean and an escaped forbidden JSON character. Each negative returned 2, zero stdout and no further tree mutation. I found no pin bypass in these tests.

**Limits of the verifier's own evidence.**

1. Direct `run_t1_t2_hygiene_and_parity` with the current test inventory rejected the bad PNG text, escaped JSON and integer gate. It accepted changing the first 3.974 in `REPORT.md` to 8.974 or Table 2's 66.26 to -666.6. The original pin caught both. Expand semantic checks, especially the scientific tables and headline claims.
2. T4 reports six direct classifier mutations, three positives and 20 negatives. It does not run the four full pipeline modes advertised by the docstring. At `verify_offline.py:1092-1093,1135` the destination opens for writing before evaluating the nested read of the same path. I instrumented the copy immediately after each mutation. `raw_emdash_json`, `escaped_u2014_json` and `csv_bare_cr` each produced **zero bytes** and the suite still emitted `T4_OK`. Read first, assert a nonempty intended mutation, and verify the reason for rejection. I repeated those three specific transformations on populated copies with read-before-write. The validator correctly rejected all three for the intended reasons.
3. The T4 child emitted an expected duplicate ZIP member UserWarning while constructing that witness. Lines 1151-1155 capture child stderr and check return code and marker. This explains how the outer job can have empty stderr while an internal probe emits a warning. Isolate that expected warning locally and fail on unexpected child diagnostics. Replace test-critical bare assertions with explicit checks or enforce non-optimized execution.

## 8. Conditions for another review

1. Correct G8 first. Either show matched blind recoveries against the full search, including the failures above, or remove the unsupported quantitative completeness and size claims from the scope, gate, tables, figure and summaries.
2. Freeze the raw-to-row recipe, working orbit links and clock convention. Correct the rate equation, weighting, NRS2 summary and calibration fold separation. Report empirical uncertainty and influence diagnostics with the astrometric residuals and the distinction between visits and repeated placements.
3. Separate the two mass credits, correct Brown and Butler, and describe actual Gate V0 coverage. Make the figure labels and machine tables unambiguous. Repair the verifier witnesses and validator contracts. Retest a separately versioned candidate under an independently supplied pin.

The signal merits follow-up. The present package is reproducible and the principal NRS1 excess survives the tested alternatives. The failed recovery experiment rules out certification of this submission.

VERDICT: ASTRA_NEEDS_FIX
