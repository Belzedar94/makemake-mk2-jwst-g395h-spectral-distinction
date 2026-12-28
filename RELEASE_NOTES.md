# Two-Epoch JWST NIRSpec IFU G395H Recovery and Matched-Weight Methane-Band Spectral Distinction of (136472) Makemake's Moon MK2 (v1.0.0)

**Author:** David Jimenez Alba (`@noemascope`, ORCID: `0009-0007-2264-3540`)  
**Calibrated Classification (`DISCOVERY_CLASSIFICATION_SCALE.md` v1.0; independently audited across 4 rounds & certified by `GPT-6.3 Astra max` R4, `VERDICT: ASTRA_CERTIFIED_P2_EUREKA`):**
- **Certified Grade:** **`A · E2 · [PHYS]`** (`CERTIFIED_TWO_EPOCH_MAKEMAKE_MK2_G395H_SPECTRAL_DISTINCTION`, `8/8` dynamic offline gates passed; NRS2 inconclusive; no MK2 methane-gas detection, Gaussian tail probability, or outer-companion completeness/size limit claimed)

## Observational Credits & Prior Art (Secondary Analysis of Public Archive Data)
- **JWST Cycle 4 DD Program 9453** (*Follow-up NIRSpec IFU G395H observations of Makemake*; **PI: Dr. Silvia Protopapa**, SwRI; **Co-PI: Dr. Ian Wong**, STScI; **Co-Is: Emmanuel Lellouch**, Observatoire de Paris-Meudon, and **Dr. Aurelie Guilbert-Lepoutre**, LGLTPE / Universite Claude Bernard Lyon 1): `2026-02-03/04` (`obs 002`, `003`), `2026-02-06` (`obs 001`), and `2026-06-10` (`obs 013`) G395H/F290LP IFU observations (`CAL_VER = 3.0.0`, `CRDS_CTX = jwst_1584.pmap`).
- **JWST Flux-Standard Calibration Programs `4498`, `6606`, `7615`:** `24` `P330E` G395H/F290LP IFU products calibrated against STScI CALSPEC `p330e_stiswfcnic_008.fits`.
- **Ephemeris & Independent HST Orbit:** Live NASA JPL Horizons `JPL#130` (`CENTER=500@-170`, `TIME_TYPE=UT`) + SkyDex HST orbital covariance (`https://skydex.org/makemake-mk2-orbit`, **Wentao Li**, commit `e5c06c4`, built on **HST Program 18006**, Proudfoot, `DOI: 10.17909/j49g-w384`).
- **Foundational Literature & SkyDex Context:** Parker et al. (2016, *ApJL* 825, L9, MK2 discovery), Protopapa et al. (2025, *ApJL*, `arXiv:2509.06772`, 2023 JWST primary hydrocarbon/methane detection), Bamberger (2025/2026, `arXiv:2509.05880v3`), Brown & Butler (2018, comparative Vanth/Dysnomia ALMA context only), Emery et al. (2024), **Haden Wasserbaech** (SkyDex `makemake-moon-mass`), **Gary Aryg** (`10.5281/zenodo.25647333`, Gaia DR4 reflex astrometry without MK2 spectrum), and **Wentao Li** (`makemake-mk2-orbit`, `makemake-methane-recurrence`, `makemake-sky-test`, documenting the June `3.313 um` shared-sky artifact and inconclusive drizzled cubes).

## Key Certified Results (100% Offline-Reproducible from 43.6M Native Detector Samples)
1. **Repeatable Two-Epoch Broadband Continuum Recovery (`2.90-4.00 um`, `8/8` Positive Confirming Exposures):**
   - Native detector-plane empirical `P330E` spline PSF deblending (`43,631,887` pre-clip native IFU samples compressed into `1,506,234` spatial-spectral groups, zero spatial drizzling) recovers MK2 across two independent JWST visits separated by **`126.4985 days`** and rotated by **`204.727 deg`** (`obs 003` Feb 2026, `sep = 339-351 mas`; `obs 013` Jun 2026, `sep = 300-313 mas`):
   - Feb `003`: **`112.43 +/- 17.65 nJy`** (`4/4` positive: `122.98, 116.87, 93.44, 119.07`); Jun `013`: **`174.42 +/- 30.90 nJy`** (`4/4` positive: `111.50, 93.17, 293.21, 213.41`); Combined **`142.61 +/- 14.67 nJy`** sensitivity envelope vs `11`-control rotated ring **`+3.06 +/- 13.83 nJy`** (max control `+26.88 nJy`).
   - Full `55`-bin 2D astrometric peak aligns at **`(0, +10) mas`** combined (`(-10, +20)` Feb, `(+10, -40)` Jun; detector offsets `(+17.2, +14.3)` and `(+25.4, +32.5) mas` disclosed honestly as a possible shared systematic); `3-sigma` orbit ellipse samples span `138.89 to 142.61 nJy`.
2. **Matched-Weight Spectral Distinction Inside Makemake's Methane Band (`3.18-3.58 um`):**
   - Applying identical inverse-variance weights across exposures and bins to BOTH MK2 and Makemake eliminates constant-contrast weighting bias (`< 2e-14 nJy` null residual on a synthetic primary copy).
   - MK2's relative contrast jumps from **`0.5679%`** outside `3.18-3.58 um` (`0.3213%` at `2.90-3.18 um`, `0.8645%` at `3.58-4.00 um`) to **`2.1633%`** inside `3.18-3.58 um` (**`J = 3.809x`** jump; first-order angular SD `0.477`, delete-one jackknife SD `0.610`, LOO range `3.521-4.335`).
   - Measured in-band flux **`154.66 +/- 20.58 nJy`** exceeds the scaled-Makemake prediction (**`40.60 nJy`**) by **`+114.06 +/- 19.14 nJy`** (`11`-control ring `-3.06 +/- 18.31 nJy`, max `+26.25 nJy`; Feb `+106.84 +/- 17.21 nJy`; Jun `+122.35 +/- 26.76 nJy`), corroborated by diagonal WLS (`+129.38 nJy`), 5 alternative masks (`+99.83 to +143.96 nJy`), and dropping June exposures `3+4` (`+101.14 nJy`).
3. **Invariance to `3.24-3.40 um` Exclusion, Shared-Sky Reversal, Strict-LOPO Calibration & Native Injections:**
   - Excluding `3.24-3.40 um` (the `3.313 um` region) retains **`+120.03 +/- 20.67 nJy`**; native shared-sky reversal (`sci_cal + bck_cal`, verified `A/B = 1.000000` on `8/8` rate products) yields broadband **`148.69 nJy`** and excess **`+124.70 +/- 14.60 nJy`** (`11`-ctrl SD). **No MK2 methane-gas detection is claimed.**
   - Strictly fold-separated LOPO `P330E` calibration yields **`0.99829 +/- 0.01085`** (NRS1) & **`1.00633 +/- 0.00901`** (NRS2); `156` held-out stellar nulls at `0.325"` max at `0.06219%` BB / `0.06290%` CH4 (`34x` below MK2); `264` native row-level injections measure throughputs `0.98111` (NRS1) / `0.97961` (NRS2) and primary-shaped differential bias `+1.04 +/- 2.52 nJy`.
   - Independent S3D Moffat sign corroboration gives positive visit means (`CH4: 147.63` Feb, `179.04` Jun, `163.33` comb; `BB: 215.40 nJy`).
4. **Honest Physical Bounds & Restraint:**
   - **NRS2 (`4.22-5.20 um`) remains inconclusive** (`164.49 +/- 162.30 nJy`, `11`-ctrl SD only; Makemake two-visit arithmetic mean `49.090 uJy`).
   - **No Gaussian tail probabilities** (`1/12` min one-sided rank from `11` controls; empirical sensitivity envelopes only), **no outer-companion completeness or diameter limit** (`0.50-1.25"` uncalibrated exploratory note only: max `min(SN) = 2.13` NRS1 / `1.95` NRS2), and unique surface composition, grain size, mixing, albedo, rotational variability, and publication priority remain provisional.

**Complete Offline Archive (Zenodo Permanent DOI):** [10.5281/zenodo.25726824](https://doi.org/10.5281/zenodo.25726824)  
**Sealed `bundle_p2_makemake_mk2_v4/SHA256SUMS.txt` SHA-256 (`24` payloads, `25` files, `34,263,530` bytes):** `7916e98a61651fd1f366e1599a29d5557f3d56435b4e8c8c68105cb3ad80076c`

## Verbatim Referee Trail (`GPT-6.3 Astra max`, 4 Rounds)
- `ASTRA_AUDIT_R1.md` .. `ASTRA_AUDIT_R4.md`: Independently verified `42/80` upstream MAST/CALSPEC/Horizons/SkyDex files (`6.64 GB` raw coverage in R1-R2), `84` inventory receipts (`14.35 GB`), `10,000+` QR detector fits (`<= 1.4e-11 nJy`), `264` injections, `156` stellar nulls, `522/522` CSV table cells across `53` rows, full float64 precision thresholds (`G5` `0.91999995`, `G3` `32.586`, `G7` pre-round), `33` direct + `6` real compute-path + `18` CLI probes, `3/3` native PNG figures (`0` clipping/overlap), and `2/2` drained suspended-start outer Win32 Job Object cold replays from 15-file seeds (`313.88 / 315.03 MiB <= 400.0 MiB`, `0 B` stderr, `25/25` byte-identical `Sealed == Cold 1 == Cold 2`) -> **`VERDICT: ASTRA_CERTIFIED_P2_EUREKA`**.

## Quick Offline Reproduction
```bash
cd bundle_p2_makemake_mk2_v4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning verify_offline.py --all --verify-pin 7916e98a61651fd1f366e1599a29d5557f3d56435b4e8c8c68105cb3ad80076c
```
