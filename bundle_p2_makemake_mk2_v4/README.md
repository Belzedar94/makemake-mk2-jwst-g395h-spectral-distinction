# (136472) Makemake and S/2015 (136472) 1 (MK2): Two-Epoch JWST NIRSpec IFU G395H Native-Detector Continuum Recovery and Methane-Band Spectral Distinction

**Scale v1.0 Classification:** `A · E2 · [PHYS]` (`CERTIFIED_TWO_EPOCH_MAKEMAKE_MK2_G395H_SPECTRAL_DISTINCTION`, `bundle_id = bundle_p2_makemake_mk2_v4`, `candidate_id = W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001`, `machine_revision = 4`, `data_acquisition_revision = 2`, `published_or_pushed = false`)

**Data Lineage:** All `8/8` frozen files inside `data/` (`30.92 MiB`) are inherited **100% byte-identically** from `bundle_p2_makemake_mk2_v2/data/` and `bundle_p2_makemake_mk2_v3/data/` (`data_acquisition_revision = 2`), and the `4` heavy binary/grid science files (`pid9453_makemake_native_binned.npz.xz`, `p330e_stellar_psf_native_binned.npz.xz`, `pid9453_confirming_s3d_cutouts.npz.xz`, `calspec_p330e_008_grid.csv`) remain byte-identical across `v1 == v2 == v3 == v4`.

**Observational Credits & Prior Art (Secondary Analysis of Public Archive Data):**
- **JWST Cycle 4 DD Program 9453** (*Follow-up NIRSpec IFU G395H observations of Makemake*; **PI: Dr. Silvia Protopapa**, SwRI; **Co-PI / Contact: Dr. Ian Wong**, STScI; **Co-Is: Emmanuel Lellouch**, Observatoire de Paris-Meudon, and **Dr. Aurelie Guilbert-Lepoutre**, LGLTPE / Universite Claude Bernard Lyon 1): `2026-02-03/04` (`obs 002`, `003`), `2026-02-06` (`obs 001`), and `2026-06-10` (`obs 013`) G395H/F290LP IFU observations (`CAL_VER = 3.0.0`, `CRDS_CTX = jwst_1584.pmap`).
- **JWST Flux-Standard Calibration Programs `4498`, `6606`, and `7615`:** `24` `P330E` G395H/F290LP IFU detector products calibrated against **STScI CALSPEC `p330e_stiswfcnic_008.fits`**.
- **Ephemeris & Independent HST Orbit:** Live **NASA JPL Horizons** solution `JPL#130` (`COMMAND=136472;`, `CENTER=500@-170`, light-time-corrected ICRF vectors queried with `TIME_TYPE=UT` matching FITS `EXPMID` UTC; verbatim API response frozen in `data/horizons_136472_jwst_ut_raw.json`), combined with the **SkyDex HST orbital covariance** (`https://skydex.org/makemake-mk2-orbit`, Wentao Li, `2026-12-25`, pinned commit `e5c06c46a000ce06cc8d4f515f8254454884fcd7`, built on **HST Program 18006**, Proudfoot, `DOI: 10.17909/j49g-w384`).
- **Foundational Literature & SkyDex Context (Distinct Works Credited Separately):** Parker et al. (2016, ApJL 825, L9, `DOI: 10.3847/2041-8205/825/1/L9`, HST discovery of MK2); Brown & Butler (2018, AJ 156, 164, `DOI: 10.3847/1538-3881/aad9f2`, comparative ALMA thermal study of Vanth and Dysnomia cited for context only, does not measure MK2); Emery et al. (2024, Icarus, `DOI: 10.1016/j.icarus.2024.116017`, comparative JWST spectroscopy of Sedna, Gonggong, and Quaoar); Bamberger (2025, rev. 2026, `arXiv:2509.05880v3`, preliminary HST orbit for MK2); Protopapa et al. (2025, ApJL, `DOI: 10.3847/2041-8213/adfe63`, `arXiv:2509.06772`, 2023 JWST detection of hydrocarbon ices and methane gas on Makemake primary); **Haden Wasserbaech** (`2026-12-23`, SkyDex `https://skydex.org/makemake-moon-mass.md`, Gaia DR4 reflex astrometry mass estimate); **Gary Aryg** (`2026-12-26`, Zenodo `10.5281/zenodo.25647333`, separate Gaia DR4 reflex astrometry preprint/code/data including JWST visit position predictions without a measured MK2 spectrum); and **Wentao Li** (`2026-12-25`, SkyDex `makemake-mk2-orbit.md`, `makemake-methane-recurrence.md`, and `makemake-sky-test.md`, documenting the June `3.313 um` shared-sky artifact and inconclusive drizzled Webb cubes).

## Scope & Scientific Restraint (Revision 4)

This bundle is scoped strictly to the **two-epoch JWST NIRSpec IFU G395H (`2.90-4.00 um`) spatially resolved continuum recovery and matched-weight methane-band spectral distinction of MK2 from Makemake** (`8/8` dynamic gates). Specifically:
- **No MK2 methane-gas emission detection** is claimed.
- **NRS2 (`4.22-5.20 um`) remains inconclusive** (`164.49 +/- 162.30 nJy`, 11-control SD only; Makemake two-visit arithmetic mean `49.090 uJy`).
- **No outer-companion completeness fraction, flux threshold, or companion diameter upper limit** is claimed; the `0.50-1.25 arcsec` split-dither map check is retained strictly as an uncalibrated exploratory non-detection note.
- **No Gaussian tail probability** is claimed from `11` rotated control angles; empirical control scatter, LOPO calibration scatter, 3-fold PSF library SD, sky-reversal sensitivity, and exposure jackknife influence are reported separately.

## Summary of Verified Offline Findings

### Table A: Two-Epoch MK2 Visit & Combined Measurements

| Visit-Level Observable | Feb 2026 (`obs 003`) | Jun 2026 (`obs 013`) | Combined / Cross-Check |
|---|---:|---:|---|
| **NRS1 Broadband (`2.90-4.00 um`, env.)** | `112.43 +/- 17.65 nJy` | `174.42 +/- 30.90 nJy` | **`142.61 +/- 14.67 nJy`** (`8/8` pos.; `11-ctrl = +3.06 +/- 13.83`, max `+26.88 nJy`) |
| **Methane Band (`3.18-3.58 um`, env.)** | `135.22 +/- 17.53 nJy` | `175.96 +/- 32.46 nJy` | **`154.66 +/- 20.58 nJy`** (`8/8` pos.; `11-ctrl = -1.19 +/- 19.73`, max `+28.77 nJy`) |
| **Matched-Weight Contrast (`MK2 / Makemake`)** | `1.9201%` vs `0.4031%` out | `2.4218%` vs `0.7379%` out | **`2.1633%` vs `0.5679%` outside (`J = 3.809x`, ang. SD `0.477`, JK SD `0.610`)** |
| **Matched-Weight Excess over Scaled Primary** | `+106.84 +/- 17.21 nJy` | `+122.35 +/- 26.76 nJy` | **`+114.06 +/- 19.14 nJy`** (scaled pred. `40.60 nJy`; `11-ctrl = -3.06 +/- 18.31`, max `+26.25`) |
| **Excluding `3.24-3.40 um` (Gas Region)** | `142.41 +/- 26.88 nJy` | `188.68 +/- 37.80 nJy` | **Excess `+120.03 +/- 20.67 nJy`** (`11-ctrl SD 20.48`; **NO MK2 methane gas claimed**) |
| **Shared-Sky Reversal (`sci + bck`)** | `4/4` `A/B = 1.000000` | `4/4` `A/B = 1.000000` | **BB `148.69 nJy`**, **Excess `+124.70 +/- 14.60 nJy`** (`11-ctrl SD`; survives reversal) |
| **55-Bin 2D Peak vs HST Orbit (`10 mas` grid)** | `(-10, +20) mas` sky | `(+10, -40) mas` sky | **Combined `(0, +10) mas`**; detector offsets Feb `(+17.2, +14.3)` / Jun `(+25.4, +32.5) mas` |
| **Corroborative S3D Moffat Extraction** | `CH4: 147.63 nJy` | `CH4: 179.04 nJy` (`52-396`) | `CH4 comb = 163.33 nJy`; `BB comb = 215.40 nJy` (unweighted sign corroboration only) |
| **NRS2 (`4.22-5.20 um`, `11`-ctrl SD only)** | `56.65 +/- 227.42 nJy` | `335.94 +/- 78.33 nJy` | **`164.49 +/- 162.30 nJy` (`6/8` pos., INCONCLUSIVE; Makemake arith. mean `49.090 uJy`)** |

### Table B: Calibration, Injections, Influence Diagnostics & Exploratory Outer-Field Note

| Diagnostic | Result | Scope & Notes |
|---|---|---|
| **Strict-LOPO P330E Calibration** | `NRS1: 0.99829 +/- 0.01085`; `NRS2: 1.00633 +/- 0.00901` | Held-out PID excluded BEFORE Pass-0 preliminary grid and Pass-1 centroid alignment. |
| **`156` Held-Out Stellar Nulls (NRS1)** | Max pos. `0.06219%` BB / `0.06290%` CH4 | `12` held-out exposures x `13` angles at `0.325"` (`34x` below MK2 `2.1633%`). |
| **`264` Native Row-Level Injections** | `eta_NRS1 = 0.98111` (`150 nJy`); `eta_NRS2 = 0.97961` (`300 nJy`) | `88` primary-shaped injections: `+1.04 +/- 2.52 nJy` pre-throughput diff. response (own-weight `+0.895` raw / `+0.913 nJy` throughput-corr.). |
| **Spectral & Exposure Robustness** | WLS `+129.38`; 5 alt. masks `+99.83..+143.96 nJy` | Odd/Even BB `148.73/136.85`; drop Jun 3+4 BB `108.94` / exc. `+101.14`; JK SD `23.10`/`15.90 nJy`. |
| **Exploratory Outer Note (`0.50-1.25"`)** | Max `min(SN)`: `2.128` (NRS1) / `1.947` (NRS2) | `30,520` cell pairs/det (`|cos i| in [0.70, 1.00]` fixed node); field-wide Jun peaks `4.60`/`5.97`; **no completeness or size limit claimed**. |

## Offline Reproduction and Verification

```powershell
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
python -B -W error::RuntimeWarning reproduce_all.py
python -B -W error::RuntimeWarning verify_offline.py --all --verify-pin <SHA256SUMS_SHA256>
```

## Honest Bounded Validation Contract vs Cryptographic Pin Custody

- **End-to-End Cryptographic Custody (`--verify-pin <SHA256SUMS_SHA256>`):** Complete byte-level integrity across all `24` manifested payloads + `SHA256SUMS.txt` (`25` files total, `< 35 MB`), including raw numeric arrays inside compressed `.npz.xz` archives, PNG pixels, and prose documentation, is enforced externally by pinning `SHA256SUMS.txt` against the external 64-hex SHA-256 digest (`verify_offline.py --all --verify-pin <HEX64>`).
- **Bounded Standalone Semantic Preflight (`reproduce_all.py:validate_frozen_inputs()`):** Without an external pin, standalone preflight enforces an explicitly enumerated bounded subset translating ALL parser, schema, archive, dtype, rank, orientation, key-binding, metadata, and custody failures (including `OverflowError`, `UnicodeDecodeError`, `AttributeError`, `TypeError`, `zipfile.BadZipFile`, `lzma.LZMAError`, `csv.Error`, and `json.JSONDecodeError`) into exact concrete `ValueError` only:
  1. Strict RFC 8259 JSON parsing (duplicate keys, `NaN`/`Infinity`, non-finite float or integer-to-binary64 overflow such as `10**399`, and raw/decoded `U+2013`/`U+2014` dashes forbidden) across all `4` standalone JSON files in `data/` and all `3` embedded `meta_json` documents inside `.npz.xz` archives;
  2. Exact SHA-256 and byte-size binding of all `7` frozen data siblings in `data/` against `acquisition_provenance.json["frozen_data_inventory"]`, `84` unique HTTPS upstream filenames AND unique upstream URLs, required program/calibration/HST credits (`9453`, `Protopapa`, `Wong`, `Lellouch`, `Guilbert-Lepoutre`, `4498`, `6606`, `7615`, `10.17909/j49g-w384`), verbatim UT Horizons raw digest binding, positive-definite symmetric `5x5` HST orbital covariance, `16` non-null finite HST basis vectors (`r > 10 AU`), `15` exact unique JWST UT exposure ephemerides, and `22` unique HTTP-200 Gate V0 receipts;
  3. Strict CSV line-ending (LF/CRLF only; bare CR forbidden), `csv.Error -> ValueError` wrapping, strict ASCII float grammar (`len <= 256`, `|exp| <= 308`, no silent binary64 underflow), positive flux, and strict monotonicity on `calspec_p330e_008_grid.csv`;
  4. Exact ZIP member multiplicity, exact member closure, single-record `np.lib.format.read_array(..., allow_pickle=False)` with full byte consumption, exact physical wavelength grid verification (`2.90..4.00 um` NRS1, `4.22..5.20 um` NRS2 within `1e-6 um`), strict rank-1 validation BEFORE length inspection, exact key-to-`(obs_id, exp_num)` binding across all science, P330E, and S3D records, exact east-left north-up `2x2` `pc_matrix` `[[-1, 0], [0, 1]]` and `[14, 14]` center validation on all `8` confirming S3D cutouts, and strict rank-3 `(55, 29, 29)` enforcement.
- **Complete Machine-Table & Report Parity (`verify_offline.py` T1/T2):** Verifies EVERY numeric and string cell across all `15` Table 1 rows (including all 15 primary fluxes and all 15 MK2 fluxes: 8 confirming + 7 diagnostic), all `11` Table 2 rows, all `6` Table 3 rows (including explicit `error_definition` and `primary_estimator`), all `21` Table 4 rows (including `units` and `notes`), and exact headline tokens + scaled prediction (`40.60 nJy`) in `REPORT.md`.

## Authenticated 25-File Bundle Inventory

- **Frozen Data (`data/`, 8 files, byte-identical to `v2` and `v3`):** `pid9453_makemake_native_binned.npz.xz`, `p330e_stellar_psf_native_binned.npz.xz`, `pid9453_confirming_s3d_cutouts.npz.xz`, `calspec_p330e_008_grid.csv`, `horizons_136472_jwst_ut_raw.json`, `horizons_and_mk2_orbit.json`, `gate_v0_live_receipts.json`, `acquisition_provenance.json`.
- **Scripts & Docs (`6` files):** `reproduce_all.py`, `verify_offline.py`, `README.md`, `REPORT.md`, `RED_TEAM_AUDIT.md`, `GATE_V0_REPORT.md`.
- **Regenerated Outputs (`10` files):** `VERDICT.json`, `outputs/VERDICT.json`, `outputs/verified_metrics.json`, `tables/table1_ephemerides_and_exposures.csv`, `tables/table2_mk2_11bin_spectrum.csv`, `tables/table3_mk2_intervals_and_nulls.csv`, `tables/table4_robustness_and_exploratory_outer.csv`, `figures/fig1_makemake_mk2_two_epoch_detection_and_orbit.png`, `figures/fig2_mk2_vs_makemake_g395h_spectrum_and_contrast.png`, `figures/fig3_psf_calibration_injections_and_robustness.png`.
- **Manifest (`1` file):** `SHA256SUMS.txt`.
