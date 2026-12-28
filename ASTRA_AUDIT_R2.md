A · E1 · [PHYS]

# Independent R2 P2 referee report for Makemake and MK2

**Decision on 2026-12-28 UTC. Return the package for a limited correction.** I recover MK2 in both visits. The combined 2.90 to 4.00 um continuum is **142.61 +/- 14.67 nJy** and the excess inside Makemake's deep 3.18 to 3.58 um band is **+114.06 +/- 19.14 nJy** under matched weighting. Both cold replays return all 25 files byte-identically. The R1 outer-moon limit has been withdrawn. R1 Condition 3 remains open.

**Why I withhold the full certificate.** The classifier still assigns 8/8 to a record with a negative uncertainty on the central band measurement. The advertised complete numerical comparison omits 22 Table 1 fluxes. The report labels the NRS2 arithmetic mean as inverse-variance weighted and Table 3 gives its control SD the same heading as a multi-component error. These are testable discrepancies in the specific R1 contracts. I found no such negative uncertainty in the sealed data and no failure of its external pin. Section 8 distinguishes the evidence for the narrow physical result from the outstanding package requirements.

| Audit identity | Value |
|---|---|
| System | (136472) Makemake + S/2015 (136472) 1 (MK2) |
| Candidate | `W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001` |
| Submission | [bundle_p2_makemake_mk2_v2](bundle_p2_makemake_mk2_v2/README.md), machine revision 2, data acquisition revision 2 |
| Scope | Two-epoch JWST NIRSpec IFU G395H recovery at the HST prediction and a relative spectral difference from a scaled primary |
| Machine outcome | `A · E2 · [PHYS]`, eight of eight true, unpublished |
| Referee outcome | Condition 3 remains open for the package. The measured NRS1 difference survives the scientific tests. |

I performed the requested ASTRA audit in Codex. The specific runtime designation "GPT-6.3 Astra (max)" is unverified. I read [Scale v1.0](../../../DISCOVERY_CLASSIFICATION_SCALE.md), the [pre-release playbook](../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md), [R1 sections 1 to 8](ASTRA_R1_MAKEMAKE_MK2_AUDIT.md) and the entire candidate including the source, prose, tables and machine records. I applied the scale's separate impact and evidence axes and the relevant P2, IFU, provenance, priority, figure and cold replay requirements. The software checks follow the R1 witnesses and the specified R2 contracts. External access was read-only. I did not publish, push or send a message.

## 1. Outer companion scope and the former G8

**Closed by withdrawal.** R1 section 1 found at least seven unrecoverable cases in the claimed 60 outer-bin trials. Even the optimistic upper bound of 53/60 failed the required 57/60. Revision 2 removes that inference. I checked the computation, `classify_scale_v1`, both verdicts, the metrics, all tables, the rendered Figure 3 and the prose. The shortcut adding 90 percent of a planted flux, the 9.4-9.8 nJy thresholds and the 136 km limit are gone as results. The old numbers still occur in the revision history, a plot-code comment or a verifier ban. They have no role in the decision. There are eight gates. G8 now concerns receipts and restraint. It never uses the outer scores to promote a result. Both `quantitative_completeness_claimed` and `diameter_upper_limit_claimed` are strict false booleans.

I independently relinked the two visit maps exported from a scratch computation. For each of 30 radii, 72 phases and 123 signed cosines I propagated the phase by the signed circular Kepler frequency at 2.994e21 kg for 126.4985 days using 37,945.06 km per arcsec. I rounded to 50 mas cells, applied the common coverage mask, required positive split-consistent fluxes and a ratio within 2.5, and took the lower of the two visit scores. The maps use the 1.35 cap on the weaker positive dither half. There are 265,680 tuples, 31,422 distinct pairs, 256,238 geometrically usable tuples and 30,520 distinct usable cell pairs per detector. None of these counts is a number of independent trials.

| Detector | 0.50 to 0.75 | 0.75 to 1.00 | 1.00 to 1.25 arcsec | Unconfirmed June maximum and (E,N) mas |
|---|---:|---:|---:|---|
| NRS1 | 1.695 | 2.128 | 1.549 | 4.60 at (-1150,+250) |
| NRS2 | 0.836 | 1.947 | 1.486 | 5.97 at (-350,+900) |

The result supports only the stated exploratory absence of a convincing linked candidate. The description "face-on" in `REPORT.md` section 6 is imprecise. The code varies absolute cos(i) from 0.70 to 1 at fixed node. The bins describe nominal circular radii. Projected separation can be as small as 0.35 arcsec before the map cut. The field `projected_radius_km_range` is therefore a nominal scale. I derive no exclusion or sensitivity curve from these scores.

## 2. Custody and cold replay

**Passed.** I matched the externally supplied digest of each `SHA256SUMS.txt` and recomputed every listed payload digest, with exact path closure. The initial and final inventories agree in names, file lengths, modification times and SHA-256. No cache directories or bytecode files occurred in any of the three protected trees. I used fresh copies under `D:/tmp_astra_makemake_mk2_r2/` for the audit, with temporary data and caches on D. No original bundle was run in place, altered or resealed.

| Tree | Files including manifest | Bytes | Manifest SHA-256 |
|---|---:|---:|---|
| `bundle_p2_makemake_mk2_v2` | 25 | 34,212,730 | `c97e96b2c777c899e427ce2be626bbc38710abe916e3b721fec637830f498024` |
| `bundle_p2_makemake_mk2` | 23 | 34,123,109 | `b3aa932c1aaa68b2332729937180aa29744f736d7fd512c32592a244981a29b6` |
| `bundle_p2_orcus_vanth_v3` | 25 | 28,710,857 | `248150adb2671f6857f8fe1f45b5841c4e59db8f42a50d6a8dad11266e4fc539` |

The 32.63 MiB candidate has 24 payloads. I decoded every one of the 19 UTF-8 files, including the manifest, four Markdown files, both scripts, five CSVs and seven JSONs. Independent checks covered three XZ streams, ZIP member names, CRCs, 332 NPY members with pickle disabled, literal array strings and all three scalar `meta_json` objects. All ten JSON documents passed strict RFC 8259 parsing plus duplicate-key, finiteness and Unicode checks. The two verdicts agree byte for byte with both revisions set to integer 2, eight boolean gates set to true and `published_or_pushed = false`. PNG chunk lengths, CRCs and endings were checked. I decoded text chunks including support for tEXt, zTXt and iTXt. The files contained six tEXt chunks, Software and Title per PNG. **Zero U+2013 or U+2014** occurred in any required surface or decoded JSON key/value.

### 2.1 Independent outer job measurements

Windows build 19045, Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8 and Pillow 12.0.0. Each new seed contained eight data files, four documents, two programs and the pinned manifest. Its only subdirectory was `data`. The ten generated files were absent. I used separate temporary and plotting caches, loopback discard proxies, single-thread math libraries and checked the two programs for network imports. The external evidence requests were separate from these jobs.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
python -B -W error::RuntimeWarning verify_offline.py --all --verify-pin c97e96b2c777c899e427ce2be626bbc38710abe916e3b721fec637830f498024
```

My outer harness created each verifier suspended, assigned it to a new Win32 Job Object, confirmed one active process and resumed with prior suspend count 1. I captured both output streams to binary files outside each seed. After main process exit I required the job accounting query to report zero active processes and then read `PeakJobMemoryUsed` from extended limit information. The second launch followed the first drain and inventory comparison.

| Run on 2026-12-28 UTC | Start to finish | Elapsed s | Peak bytes | MiB | Total / active / terminated | rc | stderr | Exact files |
|---|---|---:|---:|---:|---|---:|---:|---|
| Cold 1 | 15:40:51.854 to 15:50:59.274 | 607.406 | 329,871,360 | 314.590 | 33 / 0 / 0 | 0 | 0 B | 25/25 |
| Cold 2 | 15:51:00.139 to 16:02:11.399 | 671.250 | 327,974,912 | 312.781 | 33 / 0 / 0 | 0 | 0 B | 25/25 |

Both emitted `VERIFY_ALL_OK`. Each ran its own two T3 replays, with internal peaks of 282.20 and 281.34 MiB, then 283.08 and 282.70 MiB. Both independently measured outer peaks were below 400.0 MiB. I compared the complete post-run files directly as well as by digest. **Sealed == Cold 1 == Cold 2 for 25/25**, including the three images and unchanged manifest.

## 3. Provenance, compression and time standard

**R1 section 3 closes for the stated archive boundary.** I reconciled 84 distinct upstream names and URLs totaling 14,353,008,562 bytes and all seven frozen sibling hashes in the acquisition inventory. There are 30 target calibrations, eight backgrounds, ten rate products, 24 standards, eight cubes, one CALSPEC spectrum, one Horizons response and two HST fit tables. The MAST and CALSPEC lengths, URLs and digests transfer unchanged from R1. The four science payloads also compare equal by direct byte comparison between revisions.

| Frozen input in `data/` | Common SHA-256 |
|---|---|
| `pid9453_makemake_native_binned.npz.xz` | `166f76bd19719cdb160822b7fc5a33d948f484314a340080d1d9869e140743e4` |
| `p330e_stellar_psf_native_binned.npz.xz` | `2ac43333d9cf9054e1734a5faa2dfa1d52aa3a0f5ac016bd6964cd2a5cb538fd` |
| `pid9453_confirming_s3d_cutouts.npz.xz` | `92d646bceeaea3d59a96a5d496f855f8cae8d487e239302c2b3776c97a633e56` |
| `calspec_p330e_008_grid.csv` | `30e0e027f12dd296f254553eb1601e6a371f02ad2946fd9575eb367dbb95bdfb` |

I checked `background_obs_id` against the MAST filenames and `associated_science_obs_id` against the science grouping. Backgrounds 004, 005, 006 and 016 belong to science 001, 002, 003 and 013 respectively on both detectors. The two NRS1 background rates are 006 and 016. Treating the associated science ID as the sky observation ID would select the wrong file.

### 3.1 What was rebuilt

[R1 section 3](ASTRA_R1_MAKEMAKE_MK2_AUDIT.md) supplies the raw checks of 39/80 MAST products, 6,026,803,200 bytes. I relied on that evidence for those files after establishing byte continuity. I obtained three **additional** files from [MAST](https://mast.stsci.edu/), 203,071,680 bytes each. Each size and digest matched. This raises cumulative MAST byte coverage to **42/80 and 6,636,018,240 bytes**. The remaining 38 have inventory checks only.

| New check | SHA-256 |
|---|---|
| `jw09453001001_03101_00002_nrs2_cal.fits` | `9b2310a69e4ee5ae4646ac52795dc0f013469428bf663df66dc375f8c8b8895e` |
| `jw09453004001_02101_00001_nrs2_cal.fits` | `19ddb565cdba27f02b712caea74dde9e16fcc3a5b3b614531a81456d7e58a53a` |
| `jw04498018001_14101_00002_nrs1_cal.fits` | `2fabeac4bc73968f293e6d34937174050f215a0d12c034ba9a257dc5de08259d` |

I independently implemented the recipe in `REPORT.md` section 2 using Astropy 8.0.3 and stdatamodels 6.1.1. The new science and standard headers agree with CAL_VER 3.0.0 and `jwst_1584.pmap`. Starting from the archive pipeline products, I required positive REGIONS, bit 0 clear, finite SCI and wavelength, finite positive ERR and left-closed 0.02 um bins. Other DQ bits can survive. I sorted by detector row and bin, applied the 3.5 times 1.4826 MAD cut to groups of at least five when at least three survived, and used mean SCI, quadrature ERR divided by retained count and the same retained pixels for mean paired background with invalid sky set to zero.

* The NRS2 science sample went from 1,386,876 pixels to 1,362,842 contributors. All **47,327** ordered groups agreed exactly in bin, float32 SCI, ERR, background and both quantized coordinates. This sample had no invalid retained background pixels.
* P330E went from 1,522,901 pixels to 1,510,996 contributors before spatial trimming. The per-axis 3.27 arcsec cut removed 596 of 53,089 groups. All **52,493** retained rows agreed exactly. This directly tests the trim left uncertain in R1.
* I evaluated ASDF GWCS at pre-clip mean x and detector y using the frozen center offsets. All 30 slices were represented. Sampled wavelength discrepancies were below 2.385e-7 um. Coordinate differences were below 0.05 mas before rounding to the 0.1 mas int16 grid. The centering anchors are supplied metadata. An independent recreation from uncalibrated ramps or an acquisition program is outside this replay.
* Science totals are 22,829,721 + 20,802,166 = 43,631,887 pre-clip samples and 796,292 + 709,942 = 1,506,234 groups. The confirming NRS1 subset has 12,175,485 selected samples in 424,692 groups. The 12,002,627 post-clip count comes from R1's FITS reconstruction. R1 also rebuilt all eight S3D files using at least three valid channels per output voxel. I count 355,438 valid voxels in 370,040 here.
* I retrieved [P330E 008](https://ssb.stsci.edu/trds/calspec/p330e_stiswfcnic_008.fits), verified its digest and reconstructed all 751 consecutive CSV samples. With wavelength in Angstrom, `F_nu(uJy) = F_lambda * wavelength^2 * 1e29 / 2.99792458e18`. Maximum differences were below 5e-9 um and 5e-7 uJy.

### 3.2 Orbit and clocks

Both [parameters.csv](https://raw.githubusercontent.com/macrogrants/skydex/e5c06c46a000ce06cc8d4f515f8254454884fcd7/findings/code/makemake-mk2-orbit/parameters.csv) and [vectors48.csv](https://raw.githubusercontent.com/macrogrants/skydex/e5c06c46a000ce06cc8d4f515f8254454884fcd7/findings/code/makemake-mk2-orbit/vectors48.csv) returned HTTP 200 at commit `e5c06c46a000ce06cc8d4f515f8254454884fcd7`. They matched 896 and 1,303 bytes and respectively `fbc326e820b7fd694932e05da43a3b5a6c47a88dc2a8c0cb4a0d716301e4a528` and `d49ea533f87531afd31f47dcbaeac2d682d016b35d1496262731ae4220a14f09`. I matched the five names, parameter values and uncertainties, all 25 covariance elements and 16 HST vector rows. The covariance is symmetric positive definite.

I checked the 10,843-byte verbatim `horizons_136472_jwst_ut_raw.json` against its receipt, SHA-256 `3bd3e21a6153283388f48c7b8dd70739993683dce1792b8a465bc4d6f1e602af`. I repeated both vector requests using the [JPL Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html). The frozen request uses solution JPL#130, observer `500@-170`, ICRF, FRAME, LT, AU-D and explicit `TIME_TYPE=UT`. The 15 TLIST entries track EXPMID UTC to 0.00427 s. The new UT response has different key ordering and a new generation time. Its SHA-256 is `5bc30dd72c22db4cde7291f75d28d1878d6c022166066e972a4e1dbbcb6ce32f`. The parsed signature and result agree after removing the generation stamp. All 15 dates and 90 state components agree exactly. This verifies the content and the original frozen bytes against their recorded hash. A later API response cannot authenticate the original HTTP transaction.

I reconstructed the east and north basis from RA and declination, projected the circular orbit from HST vector index 3 with epoch MJD 58184.5 and light time, and drew 20,000 correlated parameter sets with seed 20261228. Period 18.04318092 d and semimajor axis 23,084.01 km reproduce all 15 Table 1 offsets, separations, position angles and coordinate SDs within 0.0005 of the respective printed unit. Holding the HST fit clock fixed, the UT versus TDB change is 1,951.755 to 1,974.288 km in absolute position and at most **0.000113908 mas** in MK2's relative projection. This verifies the 0.000114 mas statement.

## 4. Independent spectroscopy and scientific controls

### 4.1 Sample, estimator and rival

I used four NRS1 dithers in 003 and four in 013. Their mean observation times differ by 126.498503 d. The directed change of PA_APER is 204.727 degrees. HST predicts a separation of 351.417 to 339.227 mas in February and 312.627 to 299.822 mas in June. The [STScI visit history](https://www.stsci.edu/jwst-program-info/visits/?program=9453) supports treating 002 as unsuccessful and 013 as the repeat. The 002/3 primary drops to 7.055 uJy while the apparent companion rises to 674.84 nJy. The 001 separations of 166 to 176 mas make primary leakage a serious alternative. I agree with retaining those seven rows for diagnosis and excluding them from confirmation. This is a retrospective analysis. The receipts do not establish prospective choice of cuts.

I captured the aligned rows and empirical PSF splines in a separate scratch computation. Its seven non-image outputs matched exactly. For each of 8 x 55 NRS1 and 8 x 49 NRS2 fits I solved a weighted 11-column model directly by SVD for the companion at each of 12 angles. I refit the ten nuisance terms (primary, two gradients, width and quadratic background) with two wing clipping passes, then included the companion, the 1.5 percent primary variance allowance and the empirical residual inflation. The primary used for comparison is the same nuisance-fit amplitude the package uses. This independently checks the numerical projection while sharing its alignment, data and PSF. The largest companion differences before throughput correction were below 3.85e-11 nJy for nominal and restored NRS1 and 1.12e-10 nJy for NRS2. Fractional variance differences were below 6.65e-13.

For each angle and mask I flattened the exposure and wavelength indices and gave **both** spectra the weight `w = 1 / Var(companion)` at each sample. Let F be the weighted MK2 mean divided by throughput and P the weighted primary in nJy. Define `C = F/P`, `J = C_in / C_out` and `E = F_in - C_out P_in`. The nominal inside mask contains 20 bins, the outside complement 35. An exact constant-contrast clone at these weights leaves at most 7.11e-14 nJy residual. The R1 weighting bias is gone.

| Observable | February 003 | June 013 | Combined | 11 combined controls, mean / SD / max |
|---|---:|---:|---:|---:|
| Broadband nJy | 112.43 +/- 17.65 | 174.42 +/- 30.90 | 142.61 +/- 14.67 | +3.06 / 13.83 / +26.88 |
| 3.18 to 3.58 um nJy | 135.22 +/- 17.53 | 175.96 +/- 32.46 | 154.66 +/- 20.58 | -1.19 / 19.73 / +28.77 |
| Excess E, nJy | +106.84 +/- 17.21 | +122.35 +/- 26.76 | **+114.06 +/- 19.14** | -3.06 / 18.31 / +26.25 |
| Inside / outside percent | 1.9201 / 0.4031 | 2.4218 / 0.7379 | **2.1633 / 0.5679** | Angular ratios near zero are unstable |
| Jump J | 4.764 | 3.282 | **3.809** | See section 4.2 |
| NRS2 nJy, control SD only | 56.65 +/- 227.42 | 335.94 +/- 78.33 | 164.49 +/- 162.30 | +35.89 / 162.30 / +242.79 |

Combined in/out fluxes are 154.657415 / 133.898359 nJy for MK2 and 7148.993934 / 23577.023172 nJy for Makemake. This gives J = 3.8092505, prediction 40.600484 nJy (one rounding to **40.60**) and E = 114.056931 nJy. The individual outside flanks have contrasts of 0.3213 and 0.8645 percent. A diagonal weighted least-squares fit to the outside bins gives scale 0.00353643 and E = +129.38 nJy.

As an additional rival I allowed the relative color to vary linearly, fitting `P(lambda) [a + b (lambda - 3.38)]` on the 35 outside bins with wavelength in um. I repeated the fit at each control angle. The combined prediction is 27.41 nJy and the excess is **+127.25 nJy**, versus control mean -3.02, SD 18.99 and maximum +29.29. The separate visits give +118.22 and +136.73. A simple relative slope also fails to account for the difference. This check is exploratory and uses diagonal fitting weights.

### 4.2 Uncertainty, spectral windows and influence

I kept each of the 11 rotated positions linked across wavelengths and exposures and computed the **excess itself** on each track. This retains wavelength covariance sampled by those angles. The +90, -90 and 180 degree broadband controls are -6.11, -12.69 and +12.65 nJy. Below are the inputs I recovered to the root-sum-square sensitivity envelopes, in nJy.

| Quantity | Angle SD | Calibration | Three-library SD | Half sky shift | Envelope |
|---|---:|---:|---:|---:|---:|
| Broadband | 13.832 | 1.550 | 3.486 | 3.038 | 14.667 |
| In band | 19.733 | 1.681 | 1.651 | 5.361 | 20.584 |
| E, February | 16.096 | 1.161 | 1.683 | 5.728 | 17.206 |
| E, June | 26.393 | 1.330 | 1.021 | 4.065 | 26.757 |
| E, combined | 18.314 | 1.240 | 1.016 | 5.320 | 19.138 |
| E excluding 3.24 to 3.40 um | 20.475 | 1.305 | 0.976 | 2.344 | 20.673 |

The scale term is the absolute estimate times the fractional leave-one-program-out (LOPO) scatter. The code now varies the library and sky terms with visit and mask. These terms can be correlated. The half-shift is an allowance without calibrated coverage. A one-sided rank test with exchangeable directions resolves at best 1/12. The actual controls need not be exchangeable. Eight dithers, 11 angles, three overlapping training sets and 156 stellar placements do not provide that many independent skies. There are **two temporal replications**. No Gaussian tail, survey false-alarm rate or precision variability claim follows.

The package gives a spread across masks but no direct uncertainty for J. My first-order fixed-primary diagnostic is the sample SD over directions of `J (F_in,control/F_in - F_out,control/F_out)`, which gives **0.477**. The exposure delete-one SD is **0.610**, range 3.521 to 4.335. These quantify different sensitivities and should stay separate. Full joint calibration draws and independently processed blank scenes would be needed for stronger probability statements.

| Alternative interval in um | E in nJy | Angular SD in nJy | J |
|---|---:|---:|---:|
| 3.12 to 3.62 | +99.83 | 14.98 | 3.117 |
| 3.16 to 3.60 | +109.93 | 16.90 | 3.572 |
| 3.20 to 3.56 | +117.17 | 18.55 | 4.035 |
| 3.24 to 3.54 | +125.03 | 17.39 | 4.422 |
| 3.32 to 3.52 | +143.96 | 17.15 | 5.230 |

All eight broadband fluxes are positive, 122.98, 116.87, 93.44, 119.07 nJy in February and 111.50, 93.17, 293.21, 213.41 nJy in June. All eight band fluxes and individual excesses are positive too. Individual E ranges from +61.54 to +170.31 nJy.

| Refit or subset | Broadband nJy | E in nJy |
|---|---:|---:|
| Odd / even within visits | 148.73 / 136.85 | +99.36 / +128.08 |
| June 1 and 2 / June 3 and 4 | 101.63 / 248.20 | +89.16 / +159.53 |
| Remove June 3 and 4 | 108.94 | +101.14 |
| Delete one of eight | 124.87 to 150.67 | +105.45 to +123.78 |
| Jackknife SD using full precision | 23.10 | 15.90 |
| Fit radii 0.60, 0.70, 0.80, 0.90, 1.00 arcsec | 134.20 to 151.01 | +112.00 to +119.86 |

For the jackknife I used the square root of 7/8 times the sum of squared deviations of the leave-one-out estimates from their mean. The package rounds the individual estimates first, with no change to the two quoted SDs at 0.01 nJy precision. I held alignment and throughput fixed during the radius refits. The last two June dithers materially affect brightness. The positive spectral difference survives their removal.

### 4.3 Shared sky and the second detector

The corrected equation is dimensionless.

```text
A/B = [sci_cal / (sci_rate - bck_rate)] / [bck_cal / bck_rate] = 1.000000
```

This equality holds at the reported precision of the p16, median and p84 summaries for eight unique confirming exposures, 98 to 130 pixels each, 921 in total. The offline check uses those receipts. R1's raw check covered 12,175,465 eligible pixels and found maximum absolute departure at most 6.51e-6. The dimensional B factor of about 102.50 cancels. An archived summary departure of zero describes the rounded quantiles.

Adding the calibrated sky to the retained rows and refitting both spectra gives **148.69 nJy** broadband and **+124.70 +/- 14.60 nJy** excess, where 14.60 is control SD only. This reverses subtraction on a fixed selection, keeping the original uncertainties and registration. A fresh pixel-level clip can change membership, as R1 demonstrated. Separately discarding 3.24 to 3.40 um retains 12 of 20 inside bins and keeps the original outside reference. I get 164.35 +/- 23.11 nJy in the retained band and **+120.03 +/- 20.67 nJy** excess. The signal does not depend on the 3.313 um feature.

NRS2 has six positive exposures of eight. The primary's arithmetic means of 48.978879 and 49.201181 uJy give **49.090030 uJy**. Matched companion inverse-variance weights would instead give **53.989089 uJy**. The arithmetic correction is real. Section 6 identifies the surviving label error. The companion estimate is comparable to the angular SD and below a positive control of 242.79 nJy. NRS2 remains inconclusive.

### 4.4 Stellar leakage, throughput and template mismatch

I traced `build_p330_psf_suite` in `reproduce_all.py`. Initial Gaussian centers are per exposure. Each fold excludes a whole PID before either preliminary gridding or refinement of the eight training centers for that detector. The four withheld exposures align against the training spline. The full 12-exposure science library is built separately. I refit the held-out stars and checked their per-exposure ratios and every stellar null.

| Detector | Mean ratio and sample SD | Flat plant | Recovery and sample SD | Throughput |
|---|---:|---:|---:|---:|
| NRS1 | 0.99829 +/- 0.01085 | 150 nJy | 147.17 +/- 2.45 nJy | 0.98111 |
| NRS2 | 1.00633 +/- 0.00901 | 300 nJy | 293.88 +/- 7.18 nJy | 0.97961 |

The 12 held-out NRS1 exposures sampled in 13 directions at 0.325 arcsec give 156 placements. Positive maxima are 0.06219 percent broadband and 0.06290 percent in-band. Bright stars test a particular form of PSF leakage under different illumination and noise conditions. They cannot exclude every Makemake-specific residual.

I repeated 88 injections per experiment, across 11 angles on the same eight exposures. The code adds sources to aligned detector row means, repeats wing clipping and refits the primary. It bypasses raw selection, binning and initial registration and uses the recovery PSF to plant the source. The reported primary-shaped **+1.04 +/- 2.52 nJy** is the sample mean and SD of `delta F_in - delta F_out P_in/P_out` using the injected weights for the template ratio. This is a differential response before throughput division. Recomputing each before/after excess with its own template weights gives +0.895 +/- 2.457 nJy, or +0.913 +/- 2.505 nJy after throughput correction. The phrase "exact matched-weight excess estimator" should specify that distinction.

For an additional R1 template-mismatch control, I built a separate two-pass planting spline from only one PID at a time and recovered with the other two programs. I fixed the science alignment and calibration, refit both baseline and injected rows, and kept all 88 angular placements per fold for each of the flat and primary-shaped NRS1 experiments.

| Planting PID | Flat recovery fraction, mean +/- SD | Primary-shaped differential E, nJy |
|---|---:|---:|
| 4498 | 0.9770 +/- 0.0227 | +1.53 +/- 2.62 |
| 6606 | 0.9714 +/- 0.0181 | +1.21 +/- 2.48 |
| 7615 | 0.9696 +/- 0.0168 | +0.98 +/- 2.46 |

The measured mismatches are small relative to +114.06 nJy. The shared science alignment and finite set of standards limit this test.

### 4.5 Astrometric and S3D checks

Using a weighted QR projection I checked the entire 11 by 11 grid from -50 to +50 mas in 10 mas steps with all 55 bins. The agreement in grid flux was within 1e-12 nJy. The peaks (east, north) in mas are **(-10,+20)** in February, **(+10,-40)** in June, **(0,+10)** combined, **(-10,+10)** inside the band and **(0,0)** outside. The combined maximum is 142.634 nJy versus 142.614 at the HST prediction. The center plus eight sampled orbital ellipse offsets span 138.894 to 142.614 nJy. These are selected offsets, with no fitted confidence region.

The visit norms are 22.36 and 41.23 mas. Mapping the sky offsets into detector axes at the first exposure of each visit gives approximately (+17.18,+14.31) and (+25.39,+32.49) mas. The report's "25-32 mas" describes only June. Both point into a similar detector quadrant despite the roll change. Registration and sampling remain plausible shared systematics. The formal HST errors alone cannot describe the JWST position fit. I accept only finite-grid consistency with the prior.

The S3D wavelength edges equal the physical grid. I used the 55 full and 20 in-band midpoints, binary DQ, at least five valid planes per image pixel, the actual east-left PC matrices, a nine-pixel radius, a 2.2-pixel companion exclusion during shape fitting and an unweighted two-amplitude plus plane fit. The flux factor is `PIXAR_SR * 1e15` times the Moffat sum. The sealed method gives broadband 170.78 / 260.02 / 215.40 nJy and in-band 147.63 / 179.04 / 163.33 nJy for February / June / combined.

A separate fit in centered coordinates with a pivoted QR solve reproduced 15 of 16 values to 0.005 nJy. I traced the exception to the 003/4 band fit. Its default angle hits -3.15 rad, soft-L1 cost 0.63433. Restarting the same fit at +0.01 rad yields a lower cost of 0.53901 and 154.95 instead of 144.36 nJy. The February and combined means then become 150.27 and 164.66 nJy. June alone spans 52.41 to 396.14 nJy in-band and 16.91 to 552.12 broadband. The sign survives. Use several starting angles for precision work. These cubes share the same photons and orbit as the native analysis.

## 5. Priority and attribution

**R1 credits corrected. Priority remains provisional.** I repeated the 22 recorded public requests on 2026-12-28. All eventually returned HTTP 200, including retries after rate limits. Ten bodies were byte-identical to their receipts, including the four relevant SkyDex documents, the Zenodo mass record, four individual Crossref records and the proposal PDF. Twelve live bodies differed. A query count verifies access. It cannot establish absence of earlier work.

I reviewed the returned arXiv, Crossref, OpenAlex, DataCite and Zenodo results. The two arXiv queries recorded in the [query log](bundle_p2_makemake_mk2_v2/data/gate_v0_live_receipts.json) returned nine JWST-related hits and six moon-related hits. Broad result pages include unrelated uses of MK2. I found no earlier measurement combining both 2026 visits, native G395H spatial deblending of MK2 and the matched spectral comparison in this band. Coverage is bounded by the retrieved material and R1's documented deeper search. I assign no negative weight to unavailable services, public search shells or the lack of authenticated ADS and exhaustive SIMBAD, full-text, ancillary, conference and unpublished coverage.

| Primary source | Relationship to the audited result |
|---|---|
| [STScI PID 9453](https://www.stsci.edu/jwst-program-info/program/?program=9453) and [proposal](https://www.stsci.edu/jwst-program-info/download/jwst/pdf/9453/) | Secondary analysis of the G395H/F290LP observations by Silvia Protopapa, Ian Wong, Emmanuel Lellouch and Aurélie Guilbert-Lepoutre. The calibration programs [4498](https://www.stsci.edu/jwst-program-info/program/?program=4498), [6606](https://www.stsci.edu/jwst-program-info/program/?program=6606) and [7615](https://www.stsci.edu/jwst-program-info/program/?program=7615) are credited alongside CALSPEC. |
| [Parker et al.](https://doi.org/10.3847/2041-8205/825/1/L9), [Bamberger](https://arxiv.org/abs/2509.05880v3) and [HST 18006](https://doi.org/10.17909/j49g-w384) | Discovery, preliminary orbit and Benjamin Proudfoot's HST data, respectively. The data DOI is `10.17909/j49g-w384`. |
| [Brown and Butler](https://iopscience.iop.org/article/10.3847/1538-3881/aad9f2) and [Emery et al.](https://doi.org/10.1016/j.icarus.2024.116017) | The ALMA targets are Vanth and Dysnomia. MK2 is absent from that measurement. The other comparative study concerns Sedna, Gonggong and Quaoar. |
| [Protopapa et al.](https://doi.org/10.3847/2041-8213/adfe63) | Earlier Makemake primary ice and gas spectroscopy in 2023 observations. It supplies no separate MK2 gas detection. |
| [Haden Wasserbaech](https://skydex.org/makemake-moon-mass.md) and [Gary Aryg](https://zenodo.org/records/25647333) | Two separate Gaia reflex analyses. The SkyDex discoverer field names Wasserbaech, 2026-12-23. The 2026-12-26 Zenodo creator is Aryg, Gary, DOI `10.5281/zenodo.25647333`. The JWST predictions in the latter are positional. README, Gate V0 report and frozen prior-art list now distinguish both. |
| Wentao Li's [orbit](https://skydex.org/makemake-mk2-orbit.md), [methane recurrence](https://skydex.org/makemake-methane-recurrence.md) and [sky test](https://skydex.org/makemake-methane-recurrence/followups/makemake-sky-test.md) | The orbit supplies the HST prior and flags seven inconclusive Webb cubes. Primary methane recurrence and flagged shared-sky pixels near the apparent June patch directly motivate the two G4 checks. |

The [SkyDex index](https://skydex.org/llms.txt) includes three Makemake entries. The frozen receipt at 14:29:08 UTC lists 11 open PRs. My repeated list returned nine. I checked the nine display PR file lists (771 paths in that snapshot). [4627](https://github.com/macrogrants/skydex/pull/4627/files) touches the methane entry and [4628](https://github.com/macrogrants/skydex/pull/4628/files) touches the orbit entry. The relevant edits change presentation. Reconstructing the snapshot from creation and closure times identifies [4773](https://github.com/macrogrants/skydex/pull/4773/files) and [4774](https://github.com/macrogrants/skydex/pull/4774/files) as the two other PRs. Their diffs concern 4FGL J2042.1+4209 and IRAS 17421-2659. The display PRs also closed later. The revision correctly limits its conclusion to **no competing MK2 spectroscopy result in reviewed open PRs**.

## 6. Figures and numerical tables

I inspected the entire native rasters at 1:1 in 24 unscaled tiles, 12 for Figure 1 and six each for Figures 2 and 3. I independently checked Matplotlib's drawn text extents, legend placement and data ranges at 300 dpi and regenerated the three PNGs byte-identically from the captured context. The 101, 59 and 61 visible text boxes respectively had zero pairwise intersections and minimum figure-edge clearances of about 31, 87 and 87 pixels. I found no cut-off labels, legends hiding data or clipped quantitative error bars. There are intentional superpositions of data marks. A literal guarantee of no overlapping pixels would be inaccurate.

| Figure | Native size | Cross-check and residual limits |
|---|---|---|
| 1 | 4020 x 2940 | The 19 by 19 crop of each 29 by 29 residual is explicit, east left. Native / Moffat band labels read 135.2 / 147.6 and 176.0 / 179.0 nJy. Equal-aspect orbit predictions and fitted offsets are distinguished. Four bars and 44 angular controls agree. Within-visit markers remain crowded. The shared display stretch of -0.03860 to +0.11029 MJy/sr saturates 34 low and two high cells in February and 40 low and four high in June. This affects visualization only. |
| 2 | 4320 x 1740 | All 11 spectral points, model and visit series match Table 2. Visit display shifts are -0.012 and +0.012 um. Some markers and whiskers coincide near 3.45 um. The bars are 0.32, 2.16 and 0.86 percent, with outside 0.57 and J displayed as 3.81. All seven excess labels agree with the stored metrics at display precision. Numeric text clears the zero line by about 29 pixels or more. The injection bar uses the 2.52 nJy SD, partly covered by its marker. |
| 3 | 4320 x 1740 | Both histograms total 156, with peak counts 28 and 26. The two boxplots include all 88 recoveries each. Another 88 are summarized as bias and SD. Panel C shows estimator, masks, deletion and dither influence, with the uncalibrated note only. A light dotted line passes behind two numerals without obscuring them. The 105.5 lower endpoint follows the stored 105.45, whereas rounding 105.44955 directly to one decimal gives 105.4. |

I checked **all 52 table rows**, including cells outside the automated comparison. The following distinctions matter for reuse.

* **Table 1, 15 rows.** Ephemerides, times and both flux columns reproduce. The primary broadband column is an arithmetic per-exposure mean. The matched contrast must be formed before this averaging.
* **Table 2, 11 rows.** All cells reproduce including central wavelengths, scaled primary, both visits, restored sky and control statistics. `mk2_comb_err_nJy` here is angular SD.
* **Table 3, six rows.** The former outer-trial data have been removed. Total and positive exposures are distinct and correct, eight positive out of eight for each NRS1 row and six positive out of eight for NRS2. The remaining exception is substantive for interpretation of the NRS2 row. `REPORT.md` line 49 labels 49.090 as "Makemake IVW" and the combined column as an envelope. In `reproduce_all.py` lines 2000 to 2016, NRS2 uses the arithmetic primary and **only** the 11-control SD for the error. The latter is also placed in `combined_env_err_nJy`. The red-team note correctly identifies the arithmetic mean. A reader following the report heading gets 53.989 instead. Label the estimator and error source per row.
* **Table 4, 20 rows.** All numbers reproduce, and group, label and notes resolve most meanings. The WLS row at writer line 2467 has `units=nJy` next to 129.38 and 3.809. The second value is the dimensionless matched J. It belongs to the nominal estimator. The note identifies the statistic. Prefer separate unit fields and a separate row for J. The six exploratory rows repeat each detector's field-wide June maximum across three radius bins. Only the first statistic is per radius bin. Label that scope explicitly. The README summary also places detector and pooled diagnostics under visit headings. Use dedicated headings for these rows.

Thus I confirm numerical agreement of the sealed tables and practical figure legibility. I cannot attest to wholly unambiguous machine units, uniform error definitions or single rounding of every plotted numeral.

## 7. Software verification against the R1 witnesses

I kept three questions separate. Do the exact bytes replay? Does the standalone input validator reject the R1 cases for the right reason? Does the classifier or static checker independently reject an inconsistent scientific record? The first two pass. The third is only partly covered.

### 7.1 Preflight and T4

Both outer jobs report 15 direct classifier cases, three positive inputs, 29 negative inputs, four pipeline perturbations and 14 T5 probes. I instrumented the T4 witness construction in another disposable tree, checked resulting content before preflight and repeated it with both UserWarning and RuntimeWarning promoted to errors. I synchronized only the relevant disposable sibling receipt when a semantic test required it. Three positives passed and 33 negatives raised the **concrete type** `ValueError`, including four supplemental R1 checks.

| R1 defect | Observed rejection |
|---|---|
| Integer `10**399` | Binary64 conversion overflow at orbit parameter 1 |
| Byte-string S3D `meta_json` containing `0xff` | Invalid UTF-8, wrapped at the metadata boundary |
| JSON `null` as S3D metadata | Expected dictionary |
| Zero-dimensional `s_003_1_nrs1_b` | Rank/dtype check before length |
| Repeated upstream URL | Duplicate URL across product entries |
| Sixteen null HST vector rows | Expected dictionary at row 0 |
| Duplicated Gate V0 receipts | Duplicate query ID, both 22 copies and the R1 case of 20 with consistent counters |
| S3D wavelength shift +0.4 um | Physical grid mismatch against tolerance 1e-6 um |
| Eight null cube records | Expected dictionary at cube 0 |

I also confirmed duplicate keys, NaN, 1e400, escaped archive text, duplicate JWST key, indefinite covariance, malformed member/rank/type, invalid DQ, sibling mismatch, missing credit, CSV field limit and nonzero underflow controls. The numeric parser accepted 256 characters, 1e308, 1e-308 and a signed exponent. It rejected 257 characters, Unicode digits, underscores, trailing space and 1e309.

The repaired `_mut_read_replace_write` reads first. The raw dash, escaped dash and bare CR witnesses contained 12,157, 12,160 and 17,388 bytes respectively. Each failed for the intended reason. The duplicate ZIP case is built directly without triggering a warning. T4 uses explicit checks and rejects unexpected child stderr. The instrumented run exited 0 with empty stderr and zero UserWarning. The separate pinned replays confirm the clean seed.

Preflight checks the unique rate-key set, physical edges and archive keys. The file set I inspected also has the correct orientation and associations. The S3D loop at `reproduce_all.py` lines 712 to 731 checks key set, allowed visit, positive exposure number, pixel area and positive scales. It does not bind each key to its exact visit and dither or validate the complete PC matrix. The extraction assumes east left. Check both relations explicitly if accepting new inputs. Original-pin verification already covers these bytes.

### 7.2 Dynamic gates

I ran the nominal classifier and 53 focused direct variations on copies of the generated metrics and Gate V0 record. The clean record earns all eight machine gates. I separately recomputed positive counts and norms and screened 111 numeric uncertainty fields selected by SD, sigma or error names in the actual metrics. All were finite and positive.

| Gate | Direct evidence |
|---|---|
| G1 | Recounts both eight-element flux lists. Negative exposures with stale counts, zero band positives, negative band signal, invalid broadband control SD and zero combined broadband error fail. Combined 100 nJy passes, 99.999 fails. |
| G2 | Recomputes three Euclidean norms and checks reported norms within 0.05 mas. Stale 300 mas east fails. Consistent 30 mas passes, 30.001 fails. |
| G3 | Jump 2.5 passes, 2.499 fails. June excess 0.001 passes, zero fails. Negative combined, NaN February and zero June excess uncertainties fail. |
| G4 | Empty rate list, count seven, integer 1 as gas restraint and negative restored error fail. Eight unit ratios, positive exclusion errors and strict true gas restraint pass. |
| G5 | Band maximum 0.4999 percent passes, 0.50 fails. Loss of strict folds or zero NRS2 calibration SD fails. |
| G6 | Throughputs 0.80 and 1.10 pass, 0.7999 and 1.1001 fail. Bias +20 passes, -20.01 fails. Zero NRS1 subtotal with stale total, zero primary-shaped count or zero bias SD fails. |
| G7 | Even 90 nJy passes, 89.99 fails. February cube band 0.001 passes, zero fails. Empty cube list fails. |
| G8 | Empty queries, a competing prior flag, loss of NRS2 restraint, publication or either outer claim fail. Preflight enforces uniqueness and at least 20 queries. This inventory has 22. The machine cannot determine literature novelty. |

**Residual contract failures.** Starting with `outputs/verified_metrics.json` and `data/gate_v0_live_receipts.json`, I changed only one field at a time and called `classify_scale_v1`. Every row below still returned 8/8 and A E2. BB and band refer to `mk2_nrs1_intervals` keys `2.90_4.00_um` and `3.18_3.58_um`.

| Path | Actual | Replacement still accepted |
|---|---:|---:|
| Band `combined_err_nJy` | 20.58 | -1 |
| BB `feb_003_err_nJy` | 17.65 | 0 |
| Band `jun_ctrl11_sd_nJy` | 32.11 | -1 |
| BB `n_exposures` | 8 | 0 |
| `native_injections.nrs1_planted_nJy` | 150 | 100000000 |

G1 checks selected denominators and derives actual positive counts. It leaves out the listed reported errors and total. G6 checks subtotals and the supplied throughput but never compares the recovered mean with the reported plant. The producer uses the correct 150 and 300 nJy constants. A stale record can therefore be internally impossible yet pass a direct call. G5 trusts the stellar count and G7 uses supplied means after checking eight finite rows. At line 2392 classification still follows rounding of several quantities. No nominal decision changed when I used unrounded values. The checks for positive uncertainties and valid denominators, and the R1 recommendation to classify before rounding, remain partly implemented.

### 7.3 Real pipeline perturbations

I independently ran `reproduce_all.py --stage compute --tamper-mode` in four additional fresh copies with both warning classes treated as errors. Each finished with rc 0 and zero stderr. All four resulting verdicts were `VALIDATION_FAILED`. The process return code reports completion of computation.

| Mode | Gates passed | Failed | Broadband nJy | J | E nJy |
|---|---:|---|---:|---:|---:|
| `rotate_mk2_180` | 3/8 | G1 G2 G3 G4 G7 | 13.75 | 5.603 | +14.90 |
| `scramble_nrs1_wavelengths` | 6/8 | G3 G4 | 142.61 | 2.610 | +68.61 |
| `zero_methane_contrast` | 5/8 | G1 G3 G4 | 94.73 | 1.000 | 0.00 |
| `inject_fake_gas_claim` | 7/8 | G4 | 142.61 | 3.809 | +114.06 |

The rotation also changes throughput. The wavelength case exchanges the 20 inside companion rows and variances with the first 20 outside while retaining the primary wavelength grid. **G1 survives and G3 fails directly** because 68.61 is below 80 nJy, even though 2.610 exceeds 2.5. The gas mutation changes a restraint flag. The older failure via an unrelated outer gate has disappeared.

### 7.4 Command line, T1/T2 and T5

I ran 18 independent command-line checks with before/after inventories. Correct manifest mode and help precedence returned 0 read-only. Missing or duplicate mode or pin, abbreviation, mixed modes, wrong or uppercase digest, leading space and trailing newline returned 2 with zero stdout. So did an extra directory, bytecode, a second hard link, partial output set, truncated archive and altered manifest. No probe caused a further tree change.

The built-in T5 suite has 14 probes, including a changed report jump, Table 2 flux, Table 3 leading-zero count, integer gate and encoded PNG and metadata dashes. It has no direct edit to Table 1 or 4. To distinguish coverage from custody I made nine further **single edits** in separate copies. Each first faced the real external pin. Then I exercised `run_t1_t2_hygiene_and_parity` directly with the test inventory and ran `--check-static-only` using a matching disposable inventory digest, as in T5. Both semantic routes agreed.

| Single edit | Supplied pin | Semantic check with test digest |
|---|---|---|
| First report 3.809x to 8.809x | Rejected | Rejected, jump sequence |
| Table 1 east -3.291 to -33.291 | Rejected | Rejected, east coordinate |
| Table 2 combined 68.56 to -666.6 | Rejected | Rejected, combined flux |
| Table 3 primary 49.090 to 59.090 | Rejected | Rejected, primary flux |
| Table 4 WLS 129.38 to -29.38 | Rejected | Rejected, WLS row |
| Table 1 primary 18.808 to 88.808 | Rejected | Accepted |
| Table 1 diagnostic MK2 674.84 to -674.84 | Rejected | Accepted |
| Table 4 WLS unit nJy to uJy | Rejected | Accepted |
| Report prediction 40.60 to 90.60 nJy | Rejected | Accepted |

All real-pin rejections returned 2 with zero stdout. The four semantic acceptances returned 0 with 116 bytes of stdout. I observed no pin bypass. These tests resolve the two R1 example failures for the jump and the spectrum table. They also falsify the broader statement of complete numerical parity in the verifier header. At `verify_offline.py` lines 646 to 655, all 15 Table 1 primary fluxes and seven diagnostic companion fluxes lack comparison. Tables 2 and 3 have cell checks. Table 4 compares group, label and both values, omitting units and notes. The report uses selected token checks and multiplicities. Even the differently labeled NRS2 quantity is checked as a number only. Full regeneration and the separate scientific recomputation provide evidence for the actual sealed values.

## 8. Disposition of the R1 conditions

| R1 section 8 condition | R2 finding | Disposition |
|---|---|---|
| 1. Scope and original G8, R1 section 1 | No recovery shortcut or quantitative outer limit remains operative. The exploratory relinking reproduces. | **Closed by withdrawal.** |
| 2. Provenance, clock, physics and statistics, R1 sections 3 and 4 | Raw continuity, new reconstructions, UT vectors, matched estimator, rate ratio, NRS2 arithmetic, fold separation, influence, empirical errors and astrometric sampling verified. The ratio sensitivity is supplied here. | **Scientific correction verified.** Carry the NRS2 labeling correction into Condition 3. |
| 3. Attribution, figures, tables, software and independent pin, R1 sections 2 and 5 to 7 | Credits, actual PR coverage, zero clipped labels, nine exact exception witnesses, populated T4 mutations, four real perturbations, hygiene and both outer jobs pass. Error and denominator validation, table semantics and complete numerical parity remain incomplete. | **Open for targeted correction.** |

### Scale and falsifiability

The falsifiable physical claim is that the two analyzed visits 003 and 013 contain positive continuum at the independent HST positions and a spectrum inconsistent with a single multiplicative copy of Makemake's spectrum under the declared masks. A flatter companion continuum alone can produce the large relative contrast where the primary is dark. This supports a shallower broad absorption relative to Makemake. It leaves MK2 gas, unique ice composition, albedo, grain size, mixing, rotational variability and any other moon unconstrained by this claim.

**Impact A** follows the quantified individual phenomena exemplified by Scale v1.0 anchors #1472 and #94. The result changes the choice of wavelengths and spatial separation for a follow-up spectrum. It establishes no shared reference or population change warranting S. **[PHYS]** describes the observed spectral difference. Discovery of the satellite and estimation of its orbit belong to the cited prior work.

The **narrow NRS1 measurement meets the scientific E2 tests** in this audit. Two visits, a scaled-spectrum rival, angle-matched controls, independent refits and byte replay support internal verification. For the requested **complete R2 submission** I assign E1 pending Condition 3, applying the scale's weakest-essential-component rule. The distinction matters because the request explicitly includes a working check on uncertainty signs and numerical agreement. The independent refits establish the correct numbers for this pin. Condition 3 also requires the software itself to reject inconsistent records. This is my assessment of the submission and differs from the automatic grade. No quantitative outer recovery or claim of external replication is needed to repair it.

### Limited repair and retest

1. **Validate the reported science record.** In G1 check the finite positive visit and combined errors and control SDs for broadband and band. Compare exposure totals and positive counts with the flux arrays. In G6 bind the two planted fluxes and verify throughput against unrounded recovered means. Make gate comparisons before rounding. Retest the five single-field cases in section 7.2 alongside the existing witnesses. Preserve the actual physical S3D grid and check orientation and key-to-exposure agreement.
2. **Make the estimators explicit.** Label the NRS2 primary as an arithmetic mean and its companion error as the control SD. Separate value units in Table 4 and label the field-wide June peaks. Clarify the nominal orbit radii, both detector offsets and the injection response definition. Carry a descriptive jump sensitivity alongside the point ratio.
3. **Match verifier coverage to its stated scope.** Compare all Table 1 fluxes, including the seven diagnostic estimates, with the corresponding computation. Export the confirming primary values for comparison if needed. Bind the Table 4 units and notes and the scaled prediction in the report. Add representative Table 1 and 4 edits to T5. Recheck a separate revision under a new external pin, retaining all three protected trees unchanged.

A new independent reduction that attributes the co-moving signal to structured leakage, or that reproduces both visits with a scaled primary under equivalent controls, would overturn the spectral inference. A future well-separated visit at a different detector orientation would discriminate a sky-tracking source from a detector-fixed residual. Independent recovery by another team or verifiable acceptance of this precise claim would support E3. Neither an internal rerun nor an HTTP receipt suffices.

VERDICT: ASTRA_NEEDS_FIX
