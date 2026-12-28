A · E1 · [PHYS]

# Independent R3 P2 referee report for Makemake and MK2

**2026-12-28 UTC. Return machine revision 3 for one limited correction.** The narrow NRS1 measurement merits `A · E2 · [PHYS]`. I independently recover **142.61 +/- 14.67 nJy** in the 2.90 to 4.00 um continuum and **+114.06 +/- 19.14 nJy** above a scaled Makemake spectrum inside 3.18 to 3.58 um. The sealed classifier returns eight true gates. The same physical result survives a check with full-precision calibration.

**The package still fails the explicit R2 requirement to compare thresholds before rounding.** G5 accepted a calibration mean of 0.9199999500 against a lower limit of 0.92 because the computation had already rounded the individual ratios. This is a controlled boundary case. The measured mean is 0.9982900317. The distinction between the software defect and the actual measurement determines my grade.

| R2 section 8 item | R3 disposition | Decisive evidence |
|---|---|---|
| 1. Science record and S3D binding | **Open only for rounding** | All five named field changes and both S3D changes fail correctly. Row checks are present. G5 can promote a below-threshold value. G7 uses rounded cube measurements. G3 can veto a passing raw comparison. |
| 2. Estimators, units, prose and Figure 3C | **Closed** | NRS2 meaning is explicit, WLS and J have separate units, outer and injection interpretations are clear, and all three figures pass inspection. |
| 3. Table and report parity | **Closed** | 522 checked cells in 53 rows. All four formerly accepted edits fail with a matching disposable manifest, exit code 2 and zero stdout. |

**Identity and scope.** I reviewed [(136472) Makemake + S/2015 (136472) 1 (MK2)](bundle_p2_makemake_mk2_v3/README.md), candidate `W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001`, machine revision 3, data acquisition revision 2. I read [Scale v1.0](../../../DISCOVERY_CLASSIFICATION_SCALE.md), the [pre-release forensics playbook](../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md), the [R2 referee report](ASTRA_R2_MAKEMAKE_MK2_AUDIT.md) and the full candidate, including both programs, four Markdown files, all CSV and JSON records, the manifest and embedded metadata. I applied the R2 section 8 contract to the supplied pin. I performed this independent ASTRA review in Codex. The specific runtime designation "GPT-6.3 Astra (max)" is unverified.

## 1. The outstanding precision requirement

### 1.1 A false pass in the calibration gate

[The reduction](bundle_p2_makemake_mk2_v3/reproduce_all.py#L1164) rounds each leave-one-program-out (LOPO) exposure ratio to six decimal places at line 1164. Lines 1174 to 1177 compute the mean and sample SD from that list. Lines 1934 to 1935 use those means for science calibration. Lines 2592 to 2624 pass the means as `raw_unrounded` to `classify_scale_v1`. G5 at lines 1722 to 1738 compares the supplied means and the five-decimal summaries to the inclusive interval [0.92, 1.08]. The earlier loss of precision persists in both comparisons. This contradicts the precision claim in [RED_TEAM_AUDIT.md line 16](bundle_p2_makemake_mk2_v3/RED_TEAM_AUDIT.md#L16).

I recorded ratios immediately before the existing round call, forwarding its original result. The ordinary computation still matched all seven generated JSON and CSV files byte for byte. I then exercised the lower boundary in a disposable copy using the actual twelve NRS1 held-out fits.

1. Reproduce the nominal row set with `run_lopo_and_stellar_nulls`. Its unrounded mean is `0.9982900316781587`.
2. Set `g = 0.91999995 / 0.9982900316781587 = 0.9215758154505956`. For this control alone, supply `cs_bin / g` at the NRS1 held-out comparison step. Keep the fitted stellar libraries and the input files unchanged. This rescales every fitted ratio by the same factor. It tests a numerical boundary without asserting a new CALSPEC measurement.
3. Allow the producer to build the rows, calibration SD, stellar controls and downstream quantities. I ran both an isolated G5 comparison and a full `run_compute_stage` with this single intervention. For the countercheck, pass the same resulting record to the classifier, substituting only the mean of the original pre-round ratios for `raw_unrounded["cal1"]`.

| Quantity | Measured NRS1 | Measured NRS2 | NRS1 boundary control |
|---|---:|---:|---:|
| Mean before rounding rows | 0.998290031678 | 1.006332872011 | 0.919999950000 |
| Mean sent as raw by v3 | 0.998290166667 | 1.006332833333 | 0.920000083333 |
| Printed mean | 0.99829 | 1.00633 | 0.92000 |
| G5 with v3 mean / with true mean | pass / pass | pass / pass | **pass / fail** |

The six-place boundary ratios in exposure order were `0.906506, 0.936221, 0.911786, 0.933293, 0.910374, 0.926551, 0.922411, 0.914373, 0.915565, 0.932606, 0.917650, 0.912665`. The full control computation returned **8/8, A · E2 · [PHYS]**. Substituting the true mean gives **7/8, B · E1 · [PHYS]**, with G5 alone false. The external pin continued to identify the original files. The control concerns the decision rule for new numerical results.

### 1.2 Other rounding paths and measured impact

- **G3 can reject a passing value.** In a classifier-only boundary check I kept the measured excess `114.05693097719052` and used a test envelope of `32.586` nJy with its proper display `32.59`. The raw comparison passes because `3.5 * 32.586 = 114.051`. Line 1673 also requires the printed 114.06 to reach `3.5 * 32.59 = 114.065`. That comparison fails. Removing only the display rounding restored 8/8. Conversely, a raw jump of 2.4999 displayed as 2.500 correctly failed. The raw path is active.
- **G7 aggregates already rounded inputs.** Line 1335 stores each cube flux to two decimals. Lines 1347 to 1364 aggregate those values. Lines 1791 to 1803 check the signs of the resulting row means and their printed summaries. The raw dictionary contains the odd and even splits, with no raw cube means. Section 2 gives the independently fitted values.
- **The two roles of a printed record need separation.** G1 reconstructs positive counts from two-place fluxes at classification, although the producer counted unrounded exposures at lines 2119 to 2121. Several gates require both raw and printed inequalities. A raw stellar maximum of 0.499996 percent correctly displays as 0.50000 but failed the strict G5 comparison on that display. Checking the validity and fidelity of a reported value is useful. Reapplying a physical threshold to that representation can change the decision.

**Impact on the supplied data.** In another scratch computation I kept the original comparison spectrum and suppressed only the early rounding of the 24 calibration ratios and 16 cube fluxes in memory. Broadband changed from 142.61369543 to 142.61371500 nJy and excess from 114.05693098 to 114.05694663 nJy. All eight nominal gates passed. All four CSV tables and the verdict were byte-identical to the sealed versions. Only the 24 individual calibration ratios and 16 cube fluxes changed in the metrics JSON. This sensitivity run is separate from the two unmodified cold replays.

## 2. Science record and S3D binding, R2 item 1

### Record checks that now work

**G1.** At [lines 1581 to 1626](bundle_p2_makemake_mk2_v3/reproduce_all.py#L1581) both `2.90_4.00_um` and `3.18_3.58_um` require strictly positive finite values of `feb_003_err_nJy`, `jun_013_err_nJy`, `combined_err_nJy`, `feb_ctrl11_sd_nJy`, `jun_ctrl11_sd_nJy` and `combined_ctrl11_sd_nJy`. For each interval, the two integer counts must be eight, the flux list must contain eight finite entries, and all eight must be positive on recount. I confirmed the counts on the pre-round rows as well. The smallest measured values were 93.17 nJy broadband and 90.30 nJy in the band, to two decimals. Broadband estimates exceed the 80 nJy visit and 100 nJy combined floors. The corresponding ratios to control SD are 6.895, 5.795 and 10.310 against thresholds of 3.5, 3.5 and 6.0.

I repeated the [five T4 cases](bundle_p2_makemake_mk2_v3/verify_offline.py#L1173) independently on fresh in-memory copies of the verified record. Each changed exactly one field, left seven gates true and returned a classified failure without an exception.

| Field | Sealed | Test | Sole failed gate | Returned classification |
|---|---:|---:|---|---|
| Band `combined_err_nJy` | 20.58 | -1 | G1 | `VALIDATION_FAILED` |
| Broadband `feb_003_err_nJy` | 17.65 | 0 | G1 | `VALIDATION_FAILED` |
| Band `jun_ctrl11_sd_nJy` | 32.11 | -1 | G1 | `VALIDATION_FAILED` |
| Broadband `n_exposures` | 8 | 0 | G1 | `VALIDATION_FAILED` |
| `native_injections.nrs1_planted_nJy` | 150 | 100000000 | G6 | `B · E1 · [PHYS]` |

Across the twelve error and SD fields, all 48 direct probes using zero, -1, positive infinity and NaN failed G1. Eight targeted count and flux-list checks also failed G1. Nonfinite probes were in memory only.

**G5.** Programs 4498, 6606 and 7615 contribute four P330E exposures each per detector. The held-out program is excluded before preliminary grid construction and alignment of the training library. The classifier checks twelve positive finite ratios per detector, agreement of each reported mean with its row mean to 0.0001, positive SDs, the strict fold flag and an integer `156 = 12 * 13`. I independently interpolated all 104 detector-bin midpoints in decimal arithmetic from the 751-point CALSPEC 008 grid and refit the held-out samples with the direct solver described in section 3. All 24 ratios agreed with the captured pre-round values within 7e-14. I checked 156 NRS1 positions at 0.325 arcsec in each null series. Maximum positive broadband and band responses were 0.0621872 and 0.0629019 percent, below 0.50 percent. Shortening either list, altering a constituent ratio or changing the total to 155 failed G5. Section 1 concerns the order of arithmetic.

**G6.** [Lines 1742 to 1778](bundle_p2_makemake_mk2_v3/reproduce_all.py#L1742) bind planted fluxes to 150.0 and 300.0 nJy within 0.000001 nJy. The compute path checks throughput against the unrounded recovered mean divided by the planted flux to 0.0001, with a second 0.001 consistency tolerance for displayed fields. It requires throughputs in [0.80, 1.10] and absolute primary-shaped bias at most 20 nJy. In record-only use, the fields called `*_recovered_mean_exact_nJy` carry six decimal places. The 88 recoveries per detector averaged 147.166551923 and 293.883907681 nJy, giving 0.981110346 and 0.979613026. Changing either throughput or recorded high-precision mean, or substituting 150 for the NRS2 plant, failed G6.

### S3D inputs and G7

[Preflight lines 710 to 762](bundle_p2_makemake_mk2_v3/reproduce_all.py#L710) require exactly eight distinct `c_{obs_id}_{exp_num}_nrs1` keys covering visits 003 and 013 and integer exposures 1 to 4. The detector is fixed by the NRS1 schema and key suffix. I matched the eight filenames separately. All four finite entries of the 2 by 2 `pc_matrix` are checked to 0.000001 against `[[-1, 0], [0, 1]]`. All eight actual matrices match exactly. Every center is the integer pair `[14, 14]`. The SCI, ERR and DQ shapes are (55, 29, 29), with the physical 2.90 to 4.00 um grid, twenty band bins and 355,438 of 370,040 voxels flagged good.

I changed one metadata field in each of four separate copies, updating only that archive's local size and hash receipt so the semantic preflight ran. All four raised the concrete type `ValueError`. The [built-in T4 suite](bundle_p2_makemake_mk2_v3/verify_offline.py#L1347) includes the first two failure modes.

| Change to `c_003_1_nrs1` | Observed rejection |
|---|---|
| Set `obs_id` to `013` while keeping the key | Key differs from required `c_013_1_nrs1` |
| Reverse east to the right by setting PC[0,0] to +1 | East-left, north-up check |
| Set PC[1,0] to 0.2 | Same orientation check |
| Move the center to [14, 13] | Expected [14, 14] |

**G7 checks the three means it uses.** It partitions eight finite broadband and band pairs into four per visit, requires positive February and June band means and positive combined broadband, and verifies agreement to 0.02 nJy. Perturbing any of the three means or one contributing row failed G7. The two visit broadband means and the combined band mean are descriptive. I checked all six independently.

| Moffat mean in nJy | February 003 | June 013 | Combined |
|---|---:|---:|---:|
| Broadband, full precision fit shown to six places | 170.782705 | 260.024094 | 215.403400 |
| Band, same fit | 147.625461 | 179.041631 | 163.333546 |

I rebuilt masked median images with at least five valid planes, fit the elliptical Moffat with a 2.2-pixel companion exclusion in a nine-pixel aperture, and solved the two amplitudes and background plane by pivoted QR. The nominal fits reproduce all 16 cube fluxes. With starting angles of 0, -1 and +1 radians I reproduced the reported 003/4 sensitivity. The band solution changes from 144.36 to 154.95 nJy at +1, with a lower fit cost. June spans 52.41 to 396.14 nJy in the band. These cubes share the photons and positional prior with the native extraction. Their positive means corroborate the sign only.

## 3. Independent scientific checks

### Geometry, sample selection and extraction

The frozen record credits the JWST program 9453 team led by Silvia Protopapa, with Ian Wong, Emmanuel Lellouch and Aurelie Guilbert-Lepoutre. Parker et al. discovered MK2. The positional prior comes from Wentao Li's SkyDex orbit, commit `e5c06c46a000ce06cc8d4f515f8254454884fcd7`, based on HST program 18006 (Proudfoot, DOI 10.17909/j49g-w384). The [candidate's credits](bundle_p2_makemake_mk2_v3/README.md) distinguish previous primary spectroscopy, orbit work, mass estimates and shared-sky tests from the present secondary analysis.

I matched all 15 dates and 90 state components to the frozen JPL#130 Horizons response, observer `500@-170`, ICRF/FRAME/LT with UT times. The maximum difference from the exposure midpoint was 0.00427 s or less. I reconstructed tangent bases from right ascension and declination, applied light time and projected the circular orbit with period 18.04318092 d and semimajor axis 23,084.01 km. The five-parameter covariance is positive definite. With 20,000 correlated draws and seed 20261228, all 15 positions, separations, position angles and coordinate SDs agree within 0.0005 of the respective printed unit.

The four 003 and four 013 exposures are separated in visit mean time by 126.498503 d, with a directed PA_APER change of 204.727 degrees. HST predicts 351 to 339 mas and 313 to 300 mas respectively. Retaining 002 as unsuccessful and 001 at 166 to 176 mas for diagnosis is justified. In particular, 002/3 yields 674.84 nJy at the companion location while the primary falls to 7.055 uJy. This is a retrospective selection. The seven diagnostic estimates stay out of the confirming average.

I solved the weighted linear fits independently, using the reproduced aligned detector rows and spline PSFs. I repeated clipping and variance estimation at radii 0.80 and 0.85 arcsec for NRS1 and NRS2 respectively. I fitted each companion column jointly with the ten nuisance terms by direct singular value decomposition. The companion amplitudes at the predicted position and eleven rotations agree to within `3.1e-11` nJy over 5,280 NRS1 fits and `1.2e-10` nJy over 4,704 NRS2 fits. The maximum relative variance difference was below `6.7e-13`. This independently checks the projection algebra given the same alignment, calibration and PSFs. Raw selection and PSF model errors can be shared.

On the 55-bin maps over +/-50 mas at 10 mas spacing I found peaks at (-10, +20), (+10, -40) and (0, +10) mas for February, June and combined. First-exposure rotation matrices give detector offsets (+17.18, +14.31) and (+25.39, +32.49) mas, both in the same quadrant. The in-band and out-of-band peaks are (-10, +10) and (0, 0) mas. The combined offset is 10 mas against the G2 ceiling of 30 mas. Visit offsets of 22.36 and 41.23 mas both clear the 50 mas ceiling. Sampling the nominal position and eight points on the three-sigma orbit ellipse gives 138.89 to 142.61 nJy, above the 100 nJy floor. The grid tests positional consistency. Registration and detector sampling remain possible shared systematics.

### Matched weights, rival spectrum and uncertainty

I combined exposure and wavelength samples directly using normalized inverse companion variance at each angle. I applied identical weights to the observed primary, converted both spectra to nJy and divided the companion by measured throughput. Let F and P denote companion and primary estimates. I used 20 bins inside the band and 35 outside it.

```text
prediction = P_in * F_out / P_out
excess = F_in - prediction
J = (F_in / P_in) / (F_out / P_out)
```

| NRS1 quantity in nJy | February 003 | June 013 | Combined | Combined controls, mean +/- SD (maximum) |
|---|---:|---:|---:|---:|
| Broadband | 112.43 +/- 17.65 | 174.42 +/- 30.90 | 142.61 +/- 14.67 | +3.06 +/- 13.83 (+26.88) |
| Band | 135.22 +/- 17.53 | 175.96 +/- 32.46 | 154.66 +/- 20.58 | -1.19 +/- 19.73 (+28.77) |
| Excess | +106.84 +/- 17.21 | +122.35 +/- 26.76 | +114.06 +/- 19.14 | -3.06 +/- 18.31 (+26.25) |

I obtain `F_in = 154.657415`, `P_in = 7148.993934`, `F_out = 133.898359` and `P_out = 23577.023172` nJy. The prediction is **40.600484 nJy**, the excess **114.056931 nJy**, and the contrast rises from 0.567919 to 2.163345 percent. A synthetic constant 0.57 percent copy of the primary passed through the same weights returns a maximum absolute excess below `8e-14` nJy across all angles.

The excess envelope combines the sample SD across the eleven rotations, fractional calibration scatter times the signal, scatter across three held-out PSF libraries and half the sky-restoration shift. The four terms are 18.3141, 1.2399, 1.0164 and 5.3201 nJy in quadrature, giving 19.1384 nJy. Dependence is possible. The envelope has no calibrated tail coverage. Even under exchangeability the smallest one-sided angular rank probability is 1/12. The two visits supply the temporal repeats.

The main and gas-excluded excesses exceed the 80 nJy floors with excess-to-envelope ratios 5.960 and 5.806, respectively. G3 and G4 require 3.5 and 3.0. Those ratios are decision diagnostics, with no Gaussian significance attached.

I recover `J = 3.8092505`. The fixed-primary first-order angular sensitivity is the sample SD of `J * (F_in,k / F_in - F_out,k / F_out)` over the eleven control directions, 0.477336. The delete-one SD is `sqrt((7/8) * sum((J_i - mean(J_i))^2)) = 0.609537`, with J ranging from 3.521 to 4.335. These are descriptive scatter measures.

### Sensitivity to masks, sky and exposures

- Excluding 3.24 to 3.40 um leaves 12 of 20 inside bins and gives excess +120.03 +/- 20.67 nJy. Restoring `SCI + BCK` on the fixed retained groups gives broadband 148.69 and excess +124.70 +/- 14.60 nJy, where 14.60 is control SD alone. All eight archived comparisons of `[sci_cal / (sci_rate - bck_rate)] / [bck_cal / bck_rate]` have 16th, 50th and 84th percentiles equal to 1 at recorded precision. This check leaves the original selection intact.
- An outside-band diagonal weighted least-squares fit after combining exposures per bin gives scale 0.003536428 and excess 129.375515 nJy. The five alternate masks give 99.83, 109.93, 117.17, 125.03 and 143.96 nJy. The sign is stable. The precise contrast depends on the interval.
- Odd and even broadband estimates are 148.73 and 136.85 nJy, with excesses 99.36 and 128.08. June's first and last pairs give broadband 101.63 and 248.20, with excesses 89.16 and 159.53 nJy. Removing June exposures 3 and 4 retains 108.94 nJy broadband and 101.14 nJy excess. Delete-one SDs are 23.10 and 15.90 nJy respectively. Both odd and even broadband values clear the 90 nJy G7 floor. These shifts limit absolute photometry and any interpretation of variability.

## 4. Estimators, units, prose and images, R2 item 2

**Detector distinction.** [REPORT.md section 4](bundle_p2_makemake_mk2_v3/REPORT.md#L47) and [Table 3](bundle_p2_makemake_mk2_v3/tables/table3_mk2_intervals_and_nulls.csv) use the literal NRS2 labels `two_visit_arithmetic_mean` and `ctrl11_sd_only`. [README.md](bundle_p2_makemake_mk2_v3/README.md#L17) spells out the same meanings in words. The underscored identifiers appear in the report and CSV only among these three files. I count the requested estimator clarification as satisfied. Table A contains visit and combined measurements, including the NRS2 visit row. Table B separates calibration, injections, influence and exploratory diagnostics.

The primary means of 48.978879 and 49.201181 uJy give 49.090030 uJy. With four exposures per visit the implementation's pooled arithmetic mean is equivalent. Matched inverse-variance weighting would give 53.989089 uJy. The NRS2 companion is 164.49 +/- 162.30 nJy, with six of eight positive and a maximum control of 242.79 nJy. The uncertainty is just the eleven-control SD. This channel remains inconclusive. The five NRS1 rows consistently identify matched IVW and the quadrature sensitivity envelope. Table 2 uses angular SD for the combined spectral points.

**Injection response.** I independently repeated all 264 aligned-row injections with the direct fit. The maximum absolute difference from the reproduced responses was below `1.3e-11` nJy. Flat injections supplied the 176 trials in section 2. For the other 88 I used the mean primary spectrum normalized to 150 nJy, added it before renewed clipping and primary fitting, and measured the differences in the recovered inside and outside fluxes. The reported statistic is `delta F_in - delta F_out * P_in / P_out` before throughput division, with the primary template ratio weighted by the injected fit. I obtain **+1.04 +/- 2.52 nJy** (sample SD). Differencing two excesses each computed with its own weights gives +0.895 +/- 2.457 nJy raw and +0.913 +/- 2.505 nJy after throughput correction. The injections reuse the extraction PSF and bypass raw-pixel selection and initial centering. Eleven angles on eight exposures are correlated trials.

**[Table 4](bundle_p2_makemake_mk2_v3/tables/table4_robustness_and_exploratory_outer.csv) and [outer note](bundle_p2_makemake_mk2_v3/REPORT.md#L68).** The `diagonal_wls_outside_scale` row holds 129.38 and 114.06 in nJy. The `matched_contrast_jump_J` row holds dimensionless 3.809 and 0.477, with jackknife SD 0.610 in its note. The two visit detector offsets in section 3 and the differential injection definition are explicit in the report.

The search uses nominal circular radii of 0.50 to 1.25 arcsec (18,973 to 47,431 km), fixed node and `abs(cos i)` from 0.70 to 1.00. The minimum projected separation before the 0.45 arcsec map cut is 0.35 arcsec. The legacy JSON key `projected_radius_km_range` gives the nominal scale. There are 30 radii, 72 phases and 123 signed cosines, hence 265,680 tracks and 30,520 distinct usable cell pairs per detector. The three linked minimum-S/N maxima are 1.695, 2.128, 1.549 for NRS1 and 0.836, 1.947, 1.486 for NRS2. The repeated secondary values are explicitly **field-wide** June-only maxima, 4.60 at (-1150, +250) mas and 5.97 at (-350, +900) mas. Neither has a confirmed two-epoch association. The exploratory map supplies no calibrated completeness, flux or size limit.

**Native figure inspection.** I inspected all three regenerated images at 1:1, including the edges, legends, markers, errors and annotations. I also repeated the rendering from the captured plot context, matched each PNG byte for byte, and measured visible text extents on the 300 dpi canvas. I found zero clipped labels and zero positive-area text-box intersections. Intentional superposition of sky markers, control distributions and histogram bars leaves the labels legible.

| Regenerated image | Native pixels | Visible text boxes | Minimum canvas clearance |
|---|---:|---:|---:|
| [Figure 1](bundle_p2_makemake_mk2_v3/figures/fig1_makemake_mk2_two_epoch_detection_and_orbit.png) | 4020 x 2940 | 101 | 30.77 px |
| [Figure 2](bundle_p2_makemake_mk2_v3/figures/fig2_mk2_vs_makemake_g395h_spectrum_and_contrast.png) | 4320 x 1740 | 59 | 87.00 px |
| [Figure 3](bundle_p2_makemake_mk2_v3/figures/fig3_psf_calibration_injections_and_robustness.png) | 4320 x 1740 | 61 | 87.00 px |

Figure 1 marks its 19 by 19 central crop and intensity stretch. Figure 2 identifies the +/-0.012 um visual offsets. Figure 3C receives the raw delete-one endpoints 105.4495465554 and 123.7846561014 nJy through `loo_excess_range_raw` at line 2722. Direct one-place formatting yields **`105.4..123.8`**, as seen in the regenerated PNG. The two-place summary value 105.45 is never used for this label.

## 5. Complete table checks and prediction, R2 item 3

[verified_metrics.json](bundle_p2_makemake_mk2_v3/outputs/verified_metrics.json) exports `all_15_exposures_table1` via [line 2493](bundle_p2_makemake_mk2_v3/reproduce_all.py#L2493). I read the [T1/T2 comparison code](bundle_p2_makemake_mk2_v3/verify_offline.py#L643) and traced row dictionary lookups during a separate successful call to `run_t1_t2_hygiene_and_parity` on a complete copy. Every populated data cell was read and had a corresponding equality or formatted-value check.

| Table | Rows checked | Cells | What I verified |
|---|---:|---:|---|
| 1 | 15/15 | 180 | Twelve columns, all 15 primary and 15 companion values, eight confirming and seven diagnostic. I recomputed the two flux columns from the exposure spectra. |
| 2 | 11/11 | 132 | Twelve columns. I also rebuilt all eleven five-bin spectral groups and their controls. |
| 3 | 6/6 | 84 | Fourteen columns, including `error_definition` and `primary_estimator`. I independently matched every numeric cell. |
| 4 | 21/21 | 126 | Complete six-field tuples, including `units` and `notes`, for three spectral, five mask, six influence, one S3D and six outer rows. |

[Line 766](bundle_p2_makemake_mk2_v3/verify_offline.py#L766) requires the prediction phrase with `scaled_makemake_pred_ch4_nJy` at two decimal places. My independently computed 40.600484 rounds to the required 40.60 nJy. The prose checks cover specified tokens and multiplicities. Interpretation also requires reading the prose.

I reproduced the [four T5 edits](bundle_p2_makemake_mk2_v3/verify_offline.py#L1467) separately, preserving all other bytes. Each first failed custody under the supplied pin. I then changed only the corresponding manifest entry in the disposable copy and passed that copy's new digest to `--check-static-only --verify-pin`. This isolates semantic rejection from custody. All four tests stopped cleanly, with a specific diagnostic on stderr, no traceback and no further tree changes.

| Single edit | Semantic rejection under matching test digest | rc | stdout |
|---|---|---:|---:|
| Table 1, 003/1 primary 18.808 to 88.808 | `table1[3].makemake_nrs1_bb_uJy` | 2 | 0 B |
| Table 1, 002/3 diagnostic MK2 674.84 to -674.84 | `table1[2].mk2_nrs1_bb_nJy` | 2 | 0 B |
| Table 4 WLS unit nJy to uJy | `table4[1]` tuple mismatch | 2 | 0 B |
| REPORT.md prediction 40.60 to 90.60 nJy | Missing required 40.60 nJy prediction phrase | 2 | 0 B |

The same procedure rejected a substituted Table 3 NRS2 error definition, a substituted primary estimator and an altered Table 4 jackknife note.

## 6. Custody, offline reproduction and provenance

### Byte custody

I compared each manifest hash to the supplied external SHA-256, then matched the full path set, sizes and payload hashes. No file or directory was unaccounted for. I repeated the inventories after the tests, including file and directory identities and modification times. All four originals matched their initial inventories, with zero `__pycache__` directories and zero `.pyc` files. There were no reparse points or multiply linked files.

| Original tree | Files including manifest | Bytes | SHA-256 of SHA256SUMS.txt |
|---|---:|---:|---|
| `bundle_p2_makemake_mk2_v3` | 25 | 34,246,746 | `10e9f587682a2a9543b79aaee8e1452b096db6e61c15868daf0f5ccf78a446d8` |
| `bundle_p2_makemake_mk2_v2` | 25 | 34,212,730 | `c97e96b2c777c899e427ce2be626bbc38710abe916e3b721fec637830f498024` |
| `bundle_p2_makemake_mk2` | 23 | 34,123,109 | `b3aa932c1aaa68b2332729937180aa29744f736d7fd512c32592a244981a29b6` |
| `bundle_p2_orcus_vanth_v3` | 25 | 28,710,857 | `248150adb2671f6857f8fe1f45b5841c4e59db8f42a50d6a8dad11266e4fc539` |

The 24 v3 payloads and manifest total 32.66 MiB. Direct binary comparison gave **8/8 identical** `data/` files in v2 and v3, 32,418,750 bytes. The acquisition record retains its v2 identity as expected. I verified the seven sibling receipts and the continuity of all three compressed science archives and the CALSPEC grid through v1.

### Format checks

I decoded 19 UTF-8 files (459,090 bytes), comprising two programs, four Markdown documents, five CSV files, seven JSON files and the manifest. All seven standalone and all three embedded `meta_json` documents passed strict RFC 8259 parsing. My parser also checked for duplicate names, nonfinite conversions and unpaired surrogates. It found none. I checked the XZ stream ends, distinct ZIP members, CRCs and complete consumption of 332 NPY records with pickle disabled. I checked PNG chunk CRCs, parsed text with the appropriate encodings and decompression rules and decoded each image. I found six `tEXt` chunks, `Software` and `Title` in each PNG. **Zero U+2013 or U+2014** occurred in raw UTF-8 text, decoded JSON keys or values, archive strings or decoded PNG text.

### Two sequential outer jobs

All working copies, scratch outputs, caches and negative controls were under `D:/tmp_astra_makemake_mk2_r3/`. Windows build 19045, Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8 and Pillow 12.0.0 were used. Each independent cold seed contained just eight data files, four documents, two Python files and the manifest. Only the `data` subdirectory existed. The ten generated files were absent. Each run had a separate temporary directory, plotting cache, single-thread math environment and loopback discard proxies. In each seed I ran the verifier with the following settings.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
python -B -W error::RuntimeWarning verify_offline.py --all --verify-pin 10e9f587682a2a9543b79aaee8e1452b096db6e61c15868daf0f5ccf78a446d8
```

I created each verifier suspended, assigned it to a new outer Win32 Job Object and confirmed a single active member before resuming the primary thread. The previous suspend count was one each time. I captured both streams in binary files outside the seed. After the verifier exited I waited for `ActiveProcesses == 0` before reading `PeakJobMemoryUsed` from extended limit information. Job 2 started only after job 1 drained and its 25-file comparison passed.

| Job | UTC start to drain | Elapsed s | Total / active at drain | Peak bytes | Peak MiB | rc | stdout / stderr bytes | Direct matches |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 16:58:54.923 to 17:15:11.461 | 976.533 | 37 / 0 | 326,942,720 | 311.796875 | 0 | 309 / 0 | 25/25 |
| 2 | 17:15:11.813 to 17:30:08.233 | 896.421 | 37 / 0 | 327,217,152 | 312.058594 | 0 | 309 / 0 | 25/25 |

Both returned `VERIFY_ALL_OK` under 400.0 MiB. Their internal T3 replay peaks were [278.38, 282.98] and [281.68, 280.58] MiB respectively. Those inner measurements are separate from the outer job peaks. I compared the complete inventories, hashes and actual bytes against the original and between the regenerated copies. **Sealed == Cold 1 == Cold 2 for 25/25 files**, including the three PNGs and the manifest.

Each invocation reported 22 classifier cases, 3 positive inputs, 31 negative inputs, 4 real pipeline perturbations and 18 T5 probes. The T4 pipeline assertions require `VALIDATION_FAILED` for each perturbation, with G1 false after a 180 degree rotation, G3 false under wavelength scrambling while G1 remains true, G3 false at zero imposed contrast and G4 false for a fabricated gas claim. These tests passed. The direct T4 classifier calls consume the recorded metrics without the producer's `raw_unrounded` argument, which explains why an additional test of pre-round aggregation was necessary.

### Provenance and priority boundary

I reconciled the 84 distinct upstream filenames, URLs and recorded sizes (14,353,008,562 bytes) with the supplied inventory. It lists 80 MAST products, one CALSPEC source, two SkyDex files and the Horizons response. The MAST entries comprise 30 science and eight background calibrated products, ten rates, 24 P330E products and eight S3D cubes. The science archive accounts for 43,631,887 pre-clip samples in 1,506,234 groups, including 12,175,485 pre-clip NRS1 samples in 424,692 confirming groups.

I relied on [R2's raw verification record](ASTRA_R2_MAKEMAKE_MK2_AUDIT.md) after the byte comparison. Cumulative direct MAST coverage there was 42/80 and 6,636,018,240 bytes. The other 38 have inventory evidence. I made no new upstream downloads. This review starts from the same frozen acquisition.

The [Gate V0 record](bundle_p2_makemake_mk2_v3/GATE_V0_REPORT.md) is dated 2026-12-28T14:29:09Z. I verified 22 distinct query IDs, URLs and response digests with recorded HTTP 200 status. The report describes 11 open SkyDex PRs at that cutoff. G8 enforces receipt and restraint flags. Priority remains provisional. Unavailable or incomplete routes including ADS and SIMBAD supply no evidence of absence. I made no fresh external priority inquiry.

## 7. Scale decision and limited retest

**A · [PHYS].** The result is a quantified spectral difference in one known system, comparable in scope to the scale's individual physical measurements #1472 and #94. The contrast locates a useful window for follow-up when Makemake is faint. It changes no shared reference or population inference. A flatter MK2 continuum can raise the contrast inside the primary's deep absorption. The data support weaker relative absorption. They leave MK2 gas, unique composition, grain size, mixing, albedo, rotation and the presence of other moons unresolved.

**E2 for the narrow NRS1 measurement.** Both visits support recovery at the HST prediction and reject a simple scaled copy of the primary under the stated masks and controls. A comparable reduction that accounts for both signals with structured leakage or recovers both spectra as a single scaled primary would overturn this inference. A well-separated epoch at a different detector orientation would test the shared-systematic alternative. External replication or verifiable acceptance of this precise claim would support E3.

**E1 for the complete R3 submission.** Scale v1.0 assigns a conjunction the evidence of its weakest essential component. The requested certificate includes correct threshold evaluation. The reproducible false pass in section 1 leaves that component open, even though the measured system clears the thresholds comfortably. I find no basis to reject the physical result.

### Retest for R2 item 1

1. Keep full precision through each LOPO ratio, calibration mean and SD, per-cube flux, visit and combined mean, per-exposure sign count and scientific threshold. Produce rounded fields only for presentation. Check the printed record separately for positive uncertainties, correct counts, units and agreement with the numerical result at the declared precision.
2. Add the G5 lower-bound case and the G3 rounded-envelope case from section 1 to the compute-path tests. Confirm that G7 signs use pre-round fluxes. Retain the successful R2 mutation, S3D, table, report and figure checks.
3. Test the correction in a separate machine revision with a new independent pin and the same two drained cold replays. The present evidence calls for no new acquisition or expanded outer-companion claim.

All four original trees remained untouched. I removed the temporary audit directory. No publication, push or external communication occurred.

VERDICT: ASTRA_NEEDS_FIX