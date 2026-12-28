A · E2 · [PHYS]

# ASTRA_R4 | Final P2 referee report for Makemake and MK2

**2026-12-28 UTC. I close the single retest item in [R3 sections 1 and 7](ASTRA_R3_MAKEMAKE_MK2_AUDIT.md).** Machine revision 4 rejects the below-limit G5 mean even when it prints as 0.92000, accepts the passing G3 comparison even when the displayed pair would fail, and preserves the signs of individual exposures and cube means. The measured system passes **8/8**. Both fresh 15-file seeds reproduced all 25 sealed files.

The result supported here is **two-epoch recovery of MK2 at the HST-predicted position and a continuum contrast different from a scaled Makemake spectrum** in JWST NIRSpec IFU G395H/F290LP. I recover **142.61 ± 14.67 nJy** across 2.90 to 4.00 µm. In Makemake's 3.18 to 3.58 µm methane absorption band the measured **154.66 nJy** exceeds the matched prediction of **40.60 nJy** by **114.06 ± 19.14 nJy**. The uncertainties here are empirical sensitivity envelopes. They carry no Gaussian tail interpretation.

| Review identity | Value |
|---|---|
| System | (136472) Makemake + S/2015 (136472) 1 (MK2) |
| Candidate | `W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001` |
| Package | [bundle_p2_makemake_mk2_v4](bundle_p2_makemake_mk2_v4/README.md), `machine_revision = 4`, `data_acquisition_revision = 2` |
| State | `published_or_pushed = false` in the [root verdict](bundle_p2_makemake_mk2_v4/VERDICT.json), [output verdict](bundle_p2_makemake_mk2_v4/outputs/VERDICT.json) and [science record](bundle_p2_makemake_mk2_v4/outputs/verified_metrics.json) |
| Referee | Independent Codex review under the requested `ASTRA_R4` contract |

I read [Scale v1.0](../../../DISCOVERY_CLASSIFICATION_SCALE.md), the [pre-release forensics playbook](../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md), R3 and the full v4 submission. This included all four Markdown documents, both Python programs, five CSVs, seven JSON files, the manifest, the three embedded metadata records and the figures. I applied the scientific and reproducibility retest to the specified pin. I could not verify the specific runtime designation “GPT-6.3 Astra (max)”. This verdict records my internal P2 assessment. It supplies no attestation of the separate named cross-family review required by Scale section 4 and the playbook for a formal Swarm declaration or priority lock. It grants no publication clearance.

## 1. Precision and presentation

### 1.1 Measured data path

I recorded the inputs to [the production classifier call](bundle_p2_makemake_mk2_v4/reproduce_all.py#L2700) in an additional disposable computation, forwarding the arguments unchanged. Its two verdicts, metrics and four tables matched the seal byte for byte. I traced consumption of **43/43** keys in `raw_unrounded` on the captured nominal case, including two eight-element lists. I checked the values against upstream intermediates, including the detector spectra, control series, recovery arrays, nine ellipse samples and per-cube records. In 172 numerical comparisons, some array-valued, the largest absolute discrepancy was `1.14e-13` in the respective native units. All 323 checks of rounded outputs against calculated values passed. I also checked 15 displayed excess, prediction, error and SD values across the two visits, combined, exclusion and sky-reversal cases.

[The PSF construction](bundle_p2_makemake_mk2_v4/reproduce_all.py#L947) excludes each held-out P330E program from both grid passes and refines its centers against the training spline. Each detector has four exposures from each of programs 4498, 6606 and 7615. I interpolated all 104 bin centers from the 751-point CALSPEC 008 grid. [The LOPO calculation](bundle_p2_makemake_mk2_v4/reproduce_all.py#L1137) now keeps each exposure's mean of fitted primary divided by standard as a binary64 value. Both the mean and sample SD use all 12 unrounded ratios.

| Detector | Calibration mean | Sample SD | Mean if rows were rounded to six places |
|---|---:|---:|---:|
| NRS1 | 0.9982900316781587 | 0.010852656361833128 | 0.998290166667 |
| NRS2 | 1.0063328720106657 | 0.00900644335024248 | 1.006332833333 |

[Extraction](bundle_p2_makemake_mk2_v4/reproduce_all.py#L1214) divides the primary and companion by the calibration mean and the companion variance by its square. [Injections](bundle_p2_makemake_mk2_v4/reproduce_all.py#L2091) retain unrounded recovered means and throughputs. [Interval summaries](bundle_p2_makemake_mk2_v4/reproduce_all.py#L2171) count positive exposures before formatting. The [matched excess, jump and envelopes](bundle_p2_makemake_mk2_v4/reproduce_all.py#L2272) use the calculated arrays. [S3D](bundle_p2_makemake_mk2_v4/reproduce_all.py#L1336) retains 16 individual fluxes through all six means. The differences in the metrics relative to v3 are confined to identity and machine revision, 24 calibration ratios, 16 cube fluxes and two exact recovery means.

Full precision here begins with the frozen inputs. The archived detector flux means are float32, offsets are quantized at 0.1 mas, and G4 consumes the stored rate percentiles at their acquisition precision. Grid indices and angular sampling are part of the estimator. These limitations predate the float64 calculations.

### 1.2 Decisive R3 controls

I repeated the controls on fresh copies with the complete nominal raw dictionary, recomputing dependent fields where needed. I also observed the two new `run_compute_stage` modes separately from the outer jobs. Each failed case below lost only the named gate and scored 7/8. A pass denotes 8/8 and `A · E2 · [PHYS]`. Failures of G1 or G3 returned `VALIDATION_FAILED`. Failures of G5 or G7 returned `B · E1 · [PHYS]`.

| Control | Scientific input | Display | Observed decision |
|---|---|---|---|
| G5 `g5_lopo_lower_bound` | 0.919999950000 | 0.92000 | Fail G5 |
| G3 historical excess and test envelope, nJy | 114.05693097719052 and 32.586 | 114.06 and 32.59 | Pass |
| G3 `g3_rounded_envelope_pass` in v4, nJy | 114.05694663087627 and 32.586 | 114.06 and 32.59 | Pass |
| G3 below the same threshold, nJy | 114.050 and 32.586 | 114.05 and 32.59 | Fail G3 |
| G3 jump | 2.4999 | 2.500 | Fail G3 |
| G5 maximum positive stellar residual | 0.499996% / 0.500004% | Both 0.50000% | Pass / fail G5 |
| G7 February band mean, nJy | -0.004 / +0.004 | Both numerically 0.00 | Fail G7 / pass |
| G1 first exposure, nJy | -0.004 / +0.004 | Both numerically 0.00 | Fail G1 / pass |
| G3 inconsistent reported excess, nJy | 114.05694663087627 | 115.06 | Fail G3 on fidelity |

**G5.** I used `g = 0.91999995 / 0.9982900316781587 = 0.9215758154505956`. To multiply the fitted ratios by `g`, [the control](bundle_p2_makemake_mk2_v4/reproduce_all.py#L2031) divides the held-out denominator `cs_bin` by `g` with the training library fixed. Each computed ratio agreed with its scaled original within `2.23e-16`. The true mean was `0.9199999500000001`, sample SD `0.01000154563646`. Rounding the 12 rows first gives the R3 mean `0.920000083333`. Using that obsolete sequence would incorrectly clear 0.92. Both the actual compute path and an isolated substitution rejected the true mean. G1 remained true.

**G3.** The raw cutoff is `3.5 × 32.586 = 114.051` nJy. Thresholding the display would give `3.5 × 32.59 = 114.065` nJy, above 114.06. The [built-in direct test](bundle_p2_makemake_mk2_v4/verify_offline.py#L1222) uses the precise R3 excess. The [v4 compute control](bundle_p2_makemake_mk2_v4/reproduce_all.py#L2325) changes only the combined envelope at this step and keeps the v4 excess. To verify the exact historical pair through computation too, I supplied the v3 calibration rows in memory for one additional run, after checking every row against the corresponding six-place value. It recovered `142.61369542798633` nJy broadband and exactly `114.05693097719052` nJy excess. All eight gates passed with the test envelope. The ordinary v4 excess is higher by only `0.00001565` nJy. The 32.586 nJy envelope belongs solely to the control.

**G1, G5 and G7.** I tested both exposure lists and both stellar series separately. For the cube cases I set all four February band rows to the test value and updated the combined display. Reconstructing the G5 mean or G7 means from the full stored rows also gave the correct decisions without the raw dictionary. Separate below-limit controls at 99.9999 nJy for the ellipse minimum, 79.9999 nJy for the restored-sky excess, 0.7999996 for NRS1 throughput and 89.9999 nJy for the odd split failed G2, G4, G6 and G7 respectively despite displays at the limits.

### 1.3 What the classifier guarantees

[The classifier](bundle_p2_makemake_mk2_v4/reproduce_all.py#L1580) uses full-precision values for the continuous decisions in the certified compute path. I found no second scientific comparison to their rounded displays. It recomputes geometric norms from the exact grid coordinates, checks means against constituent rows and binds recovery means to throughputs. Counts and Boolean flags have separate type and value checks. [Presentation checks](bundle_p2_makemake_mk2_v4/reproduce_all.py#L1565) admit the rounded value within `1e-12` or a decimal-grid value within half a last place plus `1e-12`. This tests numerical agreement, including tie tolerance. CSV formatting, unit strings and headline text have separate verifier checks.

**Scope of that guarantee.** The optional [fallback](bundle_p2_makemake_mk2_v4/reproduce_all.py#L1604) uses the available record if a raw input is omitted. The nominal JSON alone gives 8/8. It cannot reconstruct every boundary. Omitting the raw dictionary changed the G3 envelope control from 8 to 7, the 2.4999 jump from 7 to 8, and the 0.499996% stellar control from 8 to 7. These calls are useful record checks. A fresh scientific decision requires the compute path. Likewise, some descriptive fields receive finiteness or positivity checks alone in the classifier, including the two band visit fluxes and several auxiliary SDs. I checked their nominal values separately against the computation. The sealed replay, classifier and static parity checks together cover the R3 contract.

## 2. Scientific assessment of the eight gates

### G1 and G2 | Sample, position and flux

The frozen record credits PID 9453, led by Silvia Protopapa with Ian Wong, Emmanuel Lellouch and Aurelie Guilbert-Lepoutre. The comparison is anchored to the known moon discovered by Parker et al. The prior uses Wentao Li's SkyDex fit to HST 18006 (Proudfoot), commit `e5c06c46a000ce06cc8d4f515f8254454884fcd7`. This review concerns the secondary's differential spectrum. The [credits and prior work](bundle_p2_makemake_mk2_v4/README.md) distinguish it from the discovery, mass and orbit estimates, primary spectroscopy and the shared-sky investigation.

I matched 15 dates and 90 state components to the frozen JPL#130 response for JWST, `500@-170`, ICRF/FRAME/LT, UT. The maximum difference from the UTC exposure midpoint was 0.00427 s. I independently formed tangent bases from sky angles, applied light time, projected the circular orbit and propagated the positive-definite five-parameter covariance using the same 20,000 draws and seed 20261228. All 15 positions, separations, position angles and coordinate SDs agree within 0.0005 of the respective printed unit.

The four 003 and four 013 exposures are separated in visit mean time by 126.498503 d with a directed PA_APER change of 204.727°. Predicted separations span 339 to 351 mas in February and 300 to 313 mas in June. The retrospective sample retains three unsuccessful 002 exposures and four close 001 exposures for diagnosis only. The 674.84 nJy estimate in 002/3 coincides with a depressed 7.055 µJy primary. It would be unsafe to select that large residual as confirmation.

I recovered broadband peaks at (-10, +20), (+10, -40) and (0, +10) mas east and north on the 55-bin maps at 10 mas spacing. The unrounded norms give 22.36, 41.23 and 10.00 mas to two places, within the visit and combined ceilings of 50 and 30 mas. The central value and eight three-sigma orbit ellipse samples span 138.894462 to 142.613715 nJy, clearing 100 nJy. The first-exposure transformations give detector offsets (+17.18, +14.31) and (+25.39, +32.49) mas. Both lie in the same quadrant. The roll change helps, while registration and detector-dependent leakage remain credible shared errors.

| NRS1 measurement in nJy | February 003 | June 013 | Combined | Combined rotations, mean ± SD (maximum) |
|---|---:|---:|---:|---:|
| Broadband | 112.43 ± 17.65 | 174.42 ± 30.90 | 142.61 ± 14.67 | +3.06 ± 13.83 (+26.88) |
| Band | 135.22 ± 17.53 | 175.96 ± 32.46 | 154.66 ± 20.58 | -1.19 ± 19.73 (+28.77) |
| Excess | +106.84 ± 17.21 | +122.35 ± 26.76 | +114.06 ± 19.14 | -3.06 ± 18.31 (+26.25) |

Both exposure lists have eight positive entries, with minima 93.17 and 90.30 nJy. Broadband clears the visit and combined floors of 80 and 100 nJy. The respective ratios to rotational SD are 6.895, 5.795 and 10.310 against 3.5, 3.5 and 6.0. The band combined flux is positive. **G1 and G2 pass.**

### G3 and G4 | Scaled-primary rival, leakage and sky

I combined all exposure-bin pairs directly by inverse companion variance at each target or rotated position, applying identical weights to the primary in nJy and correcting companion flux for throughput. With 20 bins inside the band and 35 outside, define `F` for MK2 and `P` for Makemake. In nJy, `F_in = 154.657437`, `P_in = 7148.994901`, `F_out = 133.898378` and `P_out = 23577.026360`.

- The constant-contrast prediction `P_in × F_out / P_out` is 40.600490 nJy. The excess is 114.056947 nJy. A 0.5% spectral copy under the same weights gave absolute excess below `2e-14` nJy at all 12 angles.
- The contrast rises from 0.567919% outside to 2.163345% inside. Their ratio `J = 3.809250504` clears 2.5. Its first-order angular SD is 0.477336. The delete-one SD is 0.609537, with range 3.521 to 4.335.
- The excess envelope combines the 11-angle sample SD, calibration scatter times the signal, sample SD across three held-out libraries and half the sky-restoration shift. Quadrature of 18.314065, 1.239941, 1.016361 and 5.320056 nJy gives 19.138402 nJy. Both visit excesses are positive.
- Excluding 3.24 to 3.40 µm leaves 12 in-band bins with the original 35-bin reference. Excess remains +120.031403 ± 20.673193 nJy. Both excesses clear 80 nJy, with ratios to envelope of 5.960 and 5.806 against 3.5 and 3.0. A diagonal weighted least-squares fit for the outside scale gives +129.38 nJy excess. Five alternative masks give +99.83 to +143.96 nJy.
- Adding the paired background back gives 148.69 nJy broadband and +124.70 ± 14.60 nJy excess, with rotation SD alone for the latter. The median and both archived percentiles of the dimensionless rate ratio in all eight checks are 1.000000 within the 0.001 tolerance. The gas disclaimer is true.

**G3 and G4 pass.** The controls test a fixed orbit and matched spectral estimator. Dependence across wavelength, IFU samples, PSF folds and control directions prevents interpreting the quadrature sum as a confidence interval with known coverage. Even with exchangeability the smallest one-sided rank probability from eleven rotations is 1/12. The two visits supply the temporal repeats. I infer neither a search-wide false-alarm rate nor variability from the difference between visits.

### G5 and G6 | Independent checks of the detector fits

I reused the regenerated alignments and empirical splines, then repeated the two clipping passes, primary-dependent weighting and wing scatter calculation. I solved directly by QR on the whitened ten-column design and projected each companion template off its column space. This independently tests the linear algebra at radii 0.80 and 0.85 arcsec. The PSF model, initial centering and compressed rows are shared.

Across 1,248 held-out stellar bin fits, the largest difference in an exposure ratio was `6.59e-14` or less. Both means in section 1 are within [0.92, 1.08] with positive SDs. At 0.325 arcsec, the 156 positions (12 exposures × 13 directions) give positive maxima **0.062187235%** broadband and **0.062901869%** in-band, well below the strict 0.50% limit. In my first QR diagnostic I omitted the µJy to nJy conversion in the stellar denominator. I corrected that factor of 1,000 in the scratch calculation and reran both detectors. The bundle already applies the conversion in [its matched weights](bundle_p2_makemake_mk2_v4/reproduce_all.py#L1120). After conversion both full series agree within `1.25e-13` percentage points. Stellar residuals test the library under the standard's conditions. Chromatic leakage around Makemake can differ.

Across 5,280 NRS1 and 4,704 NRS2 science amplitudes at the prediction and eleven rotations, differences from the captured spectra were below `1.4e-11` nJy. Primary differences were below `3.2e-12` µJy and relative variance differences below `6.5e-13`.

| Injection | Trials | Recovered mean in nJy | Sample SD in nJy | Throughput |
|---|---:|---:|---:|---:|
| NRS1 flat, 150 nJy | 88 | 147.16655162459435 | 2.445208 | 0.981110344164 |
| NRS2 flat, 300 nJy | 88 | 293.88390774682955 | 7.175202 | 0.979613025823 |
| NRS1 primary-shaped excess bias | 88 | +1.037541 | 2.520875 | Before throughput correction |

I repeated all 264 injections with the QR solver. The largest difference in recovery or differential bias was below `1.1e-11` nJy. Recomputing excess with each fit's own weights gave +0.895276 nJy before throughput correction. Both throughputs clear [0.80, 1.10] and the absolute primary-shaped bias is below 20 nJy. These injections enter aligned rows before renewed clipping and refitting. They reuse the extraction PSF and bypass native pixel selection and initial alignment. The 88 placements per series share eight exposures. **G5 and G6 pass.**

### G7 | Exposure influence and cube signs

Odd and even broadband values of 148.734391 and 136.850709 nJy clear 90 nJy. Removing June exposures 3 and 4 leaves 108.94 nJy broadband and +101.14 nJy excess. The broadband and excess delete-one SDs are 23.10 and 15.90 nJy. Exposure influence is material.

| S3D Moffat mean in nJy, shown to six places | February 003 | June 013 | Combined |
|---|---:|---:|---:|
| Broadband | 170.782705 | 260.024094 | 215.403400 |
| Band | 147.625461 | 179.041631 | 163.333546 |

I reproduced all 16 nominal fluxes exactly and recomputed these means from the full rows. For example, averaging the February broadband rows after rounding would give 170.785 instead of 170.78270548. Each visit contains four cubes. All three required signs, both visit band means and combined broadband, are positive.

I separately rebuilt the median images with at least five valid planes, the nine-pixel aperture and a 2.2-pixel companion exclusion. With the fit centered on relative pixel coordinates and the linear amplitudes solved by QR, 15 of 16 fluxes agreed within 0.00035 nJy. The 003/4 band fit moved from 144.35517 to 154.95160 nJy. I confirmed this with the same residual function by translating the center parameters and bounds. The nominal angle reached its -3.15 rad bound. The alternative solution lowered the soft-L1 cost from 0.63433 to 0.53901. The February band mean moved to 150.27 nJy. June alone spans 52.41 to 396.14 nJy. **G7 passes as a sign check.** The cubes share the same photons and positional prior. They cannot establish an independent flux calibration.

### G8 | Provenance and restraint

I reconciled the 84 distinct upstream filenames, HTTPS URLs and recorded hashes (14,353,008,562 bytes). The inventory lists 30 science and eight background calibrated products, ten rates, 24 P330E products, eight cubes, one CALSPEC source, two SkyDex files and the raw Horizons response. I matched the 54 detector records and eight cubes to the inventory. The 30 science records total 43,631,887 pre-clip samples in 1,506,234 groups, including 12,175,485 in 424,692 groups for confirming NRS1. This is a frozen-input audit. [R3](ASTRA_R3_MAKEMAKE_MK2_AUDIT.md) records cumulative direct MAST coverage of 42/80 through R2. I made no new upstream downloads.

The [Gate V0 report](bundle_p2_makemake_mk2_v4/GATE_V0_REPORT.md) at 2026-12-28T14:29:09Z is backed by [22 distinct query IDs](bundle_p2_makemake_mk2_v4/data/gate_v0_live_receipts.json), URLs and response digests, all with recorded HTTP 200. It reports 11 open SkyDex PRs at the cutoff. The prior-match field is false. ADS and SIMBAD limitations leave priority provisional. I made no new priority search.

NRS2 gives 164.49 ± 162.30 nJy using the 11-control SD alone, six positive exposures and a two-visit arithmetic primary mean of 49.090 µJy. It remains inconclusive. The record disclaims MK2 methane gas, Gaussian tails, outer-field completeness and diameter limits. G4 and G8 enforce the gas, NRS2, outer-field and unpublished-state flags. I checked the separate Gaussian-tail disclaimer directly. **G8 passes for the frozen receipts and stated scope.**

## 3. Retained R2 and R3 controls

I traced [T4a](bundle_p2_makemake_mk2_v4/verify_offline.py#L1144) and counted **33 distinct direct cases** (22 retained and 11 precision or fidelity cases). Including the clean baseline and three additional record-only calls gave 37 classifier invocations. Each outer run exercised three positive preflights, 31 concrete `ValueError` negatives, [six real compute stages](bundle_p2_makemake_mk2_v4/verify_offline.py#L1445) and 18 T5 CLI probes. The historical comparison in section 1 is additional.

| Compute mode | Required and observed behavior |
|---|---|
| `rotate_mk2_180` | G1 false, `VALIDATION_FAILED` |
| `scramble_nrs1_wavelengths` | G1 true, G3 false, `VALIDATION_FAILED` |
| `zero_methane_contrast` | G3 false, `VALIDATION_FAILED` |
| `inject_fake_gas_claim` | G4 false, `VALIDATION_FAILED` |
| `g5_lopo_lower_bound` | G1 true, G5 false, 7/8, `B · E1 · [PHYS]` |
| `g3_rounded_envelope_pass` | G3 and G5 true, 8/8, `A · E2 · [PHYS]` |

**R2 section 7.2, 5/5.** I repeated each single change with and without the full raw dictionary. Setting band `combined_err_nJy` to -1, broadband `feb_003_err_nJy` to 0, band `jun_ctrl11_sd_nJy` to -1 or broadband `n_exposures` to 0 failed only G1 and returned `VALIDATION_FAILED`. Changing `nrs1_planted_nJy` to 100000000 failed only G6 and returned `B · E1 · [PHYS]`. All five left seven gates true. The planted-flux checks use a tolerance of `1e-6` nJy and the ratio checks use `1e-12`.

The twelve G1 error and SD fields each rejected 0, -1, infinity and NaN in memory (48/48). Eight retained count or list changes also failed. Float counts of 8.0 and an integer 1 substituted for the NRS2 Boolean failed. I confirmed rejection of shortened LOPO lists, altered ratios, a null count of 155, changed exact recoveries or throughputs, a wrong NRS2 plant, changes to each of the six cube summaries and a stale contributing row.

**S3D preflight.** I matched the eight unique keys to visits 003 and 013, exposures 1 to 4, NRS1 filenames and midpoints. All cutouts have shape (55, 29, 29), center [14, 14] and east-left, north-up `diag(-1, +1)`. There are 355,438 valid voxels of 370,040. In four independent copies I changed one metadata field in `c_003_1_nrs1` and updated only the local archive size and digest receipt. [Preflight](bundle_p2_makemake_mk2_v4/reproduce_all.py#L710) raised concrete `ValueError` for each of an inconsistent `obs_id = 013`, PC[0,0] = +1, PC[1,0] = 0.2 and a center of [14, 13]. T4 includes the first two. All four PC entries have tolerance `1e-6`.

**Tables and report.** I traced row and column accesses in the [static parity comparisons](bundle_p2_makemake_mk2_v4/verify_offline.py#L648) and reconciled the distinct fields with the CSV schemas. Coverage was 15 × 12, 11 × 12, 6 × 14 and 21 × 6, for **522/522 cells in 53 rows**. This count measures field coverage in the comparisons. The four targeted mutations are detailed below. I also recalculated both fluxes on every Table 1 row and the 11-bin Table 2 spectrum. Tables 3 and 4 retain the NRS2 estimator and uncertainty labels, the WLS excess in nJy and a dimensionless jump.

I repeated the [four T5 changes](bundle_p2_makemake_mk2_v4/verify_offline.py#L1563) in separate disposable trees. Each failed custody with the original pin. After updating the single payload digest and supplying the matching scratch manifest pin, manifest-only verification passed and static verification rejected **4/4** with exit code 2, empty stdout and the expected diagnostic.

| Isolated change | Diagnostic, zero-based data row |
|---|---|
| Table 1 primary 18.808 to 88.808 µJy | `table1[3].makemake_nrs1_bb_uJy` |
| Table 1 diagnostic 674.84 to -674.84 nJy | `table1[2].mk2_nrs1_bb_nJy` |
| Table 4 WLS unit `nJy` to `uJy` | `table4[1]` tuple mismatch |
| REPORT prediction 40.60 to 90.60 nJy | Missing verified prediction of 40.60 nJy |

**Figures.** I inspected all three images. [Figure 1](bundle_p2_makemake_mk2_v4/figures/fig1_makemake_mk2_two_epoch_detection_and_orbit.png) shows the east-left residuals at a common stretch with the orbital prior and matched rotations. [Figure 2](bundle_p2_makemake_mk2_v4/figures/fig2_mk2_vs_makemake_g395h_spectrum_and_contrast.png) distinguishes spectral control SDs from the envelope and labels the exclusion. [Figure 3C](bundle_p2_makemake_mk2_v4/figures/fig3_psf_calibration_injections_and_robustness.png) gives 105.4 to 123.8 nJy, correctly formatted from 105.449561 and 123.784673 without double rounding. The inherited PNG software and title fields and the producer's CLI description still refer to revision 3. These are legacy labels. The v4 manifest and verdict identify the reviewed revision.

## 4. Custody and cold reproduction

### External pins and file hygiene

I independently hashed each manifest, rejected duplicate paths, verified every listed payload and compared the exact file and directory sets. I read the original trees for custody and made separate byte copies for testing. All replay, fit and test copies, disposable manifests, mutations and intermediate files were confined to `D:/tmp_astra_makemake_mk2_r4/`.

| Protected directory | Files including manifest | Bytes | SHA-256 of `SHA256SUMS.txt`, before and after |
|---|---:|---:|---|
| `bundle_p2_makemake_mk2_v4` | 25 | 34,263,530 | `7916e98a61651fd1f366e1599a29d5557f3d56435b4e8c8c68105cb3ad80076c` |
| `bundle_p2_makemake_mk2_v3` | 25 | 34,246,746 | `10e9f587682a2a9543b79aaee8e1452b096db6e61c15868daf0f5ccf78a446d8` |
| `bundle_p2_makemake_mk2_v2` | 25 | 34,212,730 | `c97e96b2c777c899e427ce2be626bbc38710abe916e3b721fec637830f498024` |
| `bundle_p2_makemake_mk2` | 23 | 34,123,109 | `b3aa932c1aaa68b2332729937180aa29744f736d7fd512c32592a244981a29b6` |
| `bundle_p2_orcus_vanth_v3` | 25 | 28,710,857 | `248150adb2671f6857f8fe1f45b5841c4e59db8f42a50d6a8dad11266e4fc539` |

All five pins and all 118 payload digests matched. I compared the 123 original files byte for byte with their initial copies. All 123 file and 24 directory records, including roots, retained their paths, file identities, sizes, creation and modification times, attributes and link counts. I found no extra paths, reparse points, multiply linked files, `__pycache__` directories or `.pyc` files in any protected tree.

The [v4 manifest](bundle_p2_makemake_mk2_v4/SHA256SUMS.txt) covers 24 payloads, with 25 files totalling 32.68 MiB including the manifest. Direct byte comparisons gave **8/8** data files equal to both v2 and v3 (32,418,750 bytes), **4/4** tables equal to v3 (6,002 bytes) and **3/3** figures equal to v3 (1,470,788 bytes). The four heavy data files also agree with v1. The acquisition inventory's seven sibling sizes and hashes all match.

I decoded 19 UTF-8 files (475,874 bytes), checked all 332 NPY members with pickle disabled and verified the XZ streams, archive member reads, PNG CRCs and image decoding. All seven standalone JSON documents and three embedded `meta_json` documents passed strict RFC 8259 parsing with additional duplicate-key, Unicode and finite binary64 checks. No U+2013 or U+2014 occurred in the source text, embedded strings, 5,986 decoded JSON keys and string values, or PNG text. The PNG scan covered `tEXt`, `zTXt` and `iTXt`. Six `tEXt` chunks were present.

### Two sequential outer Win32 Job Objects

I used Windows 10 build 19045 x64, CPython 3.12.0, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8 and Pillow 12.0.0. Each seed contained just the eight data files, four Markdown files, two programs and externally pinned manifest. I verified all 15 against the initial copy. No generated files were present. The jobs had separate temporary and Matplotlib directories, `PYTHONHASHSEED=0` and one BLAS, OpenMP, MKL and NumExpr thread. The invocation from each seed was

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
python -B -W error::RuntimeWarning verify_offline.py --all --verify-pin 7916e98a61651fd1f366e1599a29d5557f3d56435b4e8c8c68105cb3ad80076c
```

I created each verifier suspended, assigned it to a new empty outer job, confirmed membership and one active process, then resumed the primary thread with previous suspend count 1. I waited for the verifier and drained descendants to `ActiveProcesses == 0`. I read `PeakJobMemoryUsed` from extended job limits and process counts from basic accounting, and measured the output streams as bytes. The cap was 419,430,400 bytes (400.0 MiB). The second job began after the first drained and passed the byte comparison.

| Outer replay | UTC start to drain on 2026-12-28 | Wall s | Total / active at drain | Peak bytes | Peak MiB | Exit | stdout / stderr bytes | Sealed match |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Cold 1 | 18:16:50.831 to 18:29:53.494 | 782.659 | 39 / 0 | 329,129,984 | 313.882812 | 0 | 309 / 0 | 25/25 |
| Cold 2 | 18:29:53.822 to 18:43:33.270 | 819.445 | 39 / 0 | 330,330,112 | 315.027344 | 0 | 309 / 0 | 25/25 |

Both returned `VERIFY_ALL_OK` and `T4_OK cf_direct=33 pos=3 neg=31 pipe_tamper=6 t5_cli_probes=18`. The [inner T3 replays](bundle_p2_makemake_mk2_v4/verify_offline.py#L1054) reported `[281.93, 283.65]` and `[281.14, 284.88]` MiB respectively. The table gives the independently measured outer peaks. After drain I directly compared all bytes and relative paths, including the ten regenerated outputs and the original manifest. **Sealed == Cold 1 == Cold 2 for 25/25 files.**

## 5. Scale decision

**A · [PHYS].** The quantified spectral difference in one known system is comparable in impact to the scale's individual measurements #94 and #1472. For follow-up, the deep absorption in Makemake offers a window of enhanced moon-to-primary contrast even though the primary remains much brighter. A flatter MK2 continuum can produce the contrast enhancement through weaker relative absorption. The evidence leaves the physical carrier, composition, albedo, grain properties and rotation open. No shared reference or population result changes here.

**E2.** Both visits support the fixed-position recovery and disfavor the scaled-primary rival under matched weights. The positional checks, sky reversal, gas exclusion, independent numerical fits, adversarial controls and cold reproductions support internal verification of the narrow claim. The earlier threshold defect is closed for the pinned computation. No R3 section 7 blocker remains.

An equally controlled reduction explaining both visits with structured primary leakage, or recovering a common scaled spectrum within the uncertainties, would overturn the distinction. A well-separated epoch placing the companion at a different detector orientation would test that alternative. E3 requires external replication or verifiable acceptance of this precise measurement. Priority remains open.

All five source trees remained untouched. I removed the full temporary review directory and retained only this report. Nothing was resealed in the source trees, published, pushed or sent externally.

VERDICT: ASTRA_CERTIFIED_P2_EUREKA