# Gate V0 Novelty & Prior-Art Clearance Report (`bundle_p2_makemake_mk2_v4`)

**Audit Date (UTC):** `2026-12-28T14:29:09Z` (frozen live sweep inherited byte-identically from `data_acquisition_revision = 2`)
**Target:** `(136472) Makemake + S/2015 (136472) 1 (MK2)`
**Candidate:** `W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001`
**Frozen Receipts:** `data/gate_v0_live_receipts.json` (`22/22` live HTTP `200` queries)

## 1. Live Gate V0 Summary

All `22` refreshed live HTTP queries completed with HTTP `200` across arXiv API, Crossref API, OpenAlex API, DataCite API, Zenodo API, SkyDex (`llms.txt` full index: `1,041,857 B`, `3,165` lines, `3` Makemake entries; all 4 Makemake finding/follow-up Markdown documents; live GitHub open PR list: `11` open PRs reviewed with **no competing MK2 spectroscopy result in reviewed open PRs**, noting display-only image/graph PRs `#4627` on `makemake-methane-recurrence` and `#4628` on `makemake-mk2-orbit`), STScI PID 9453 Proposal PDF (`46,853 B`), and NASA JPL SBDB (`136472`).

**Provisional Clearance Result:** `prior_two_epoch_jwst_g395h_mk2_spectral_distinction_found = false` within the searched public material. No reviewed published paper, preprint, Zenodo record, DataCite DOI, or SkyDex finding/PR reports a two-epoch (`Feb + Jun 2026`) JWST NIRSpec IFU G395H native-detector spatial-spectral recovery and `3.18-3.58 um` matched-weight methane-band continuum distinction of MK2 from Makemake. Note that HTTP `200` completion counts document query execution only and cannot prove global literature absence; publication priority remains provisional.

## 2. Prior Art Explicitly Verified and Credited (Corrected Attribution)

| Source / Record | Identifier / URL | Verified Relationship to This Bundle |
|---|---|---|
| **JWST Cycle 4 DD PID 9453** | `https://www.stsci.edu/jwst-program-info/download/jwst/pdf/9453/` | Observing program (PI Silvia Protopapa, Co-PI Ian Wong, Co-Is Emmanuel Lellouch, Aurelie Guilbert-Lepoutre) providing the public Feb & Jun 2026 G395H data analyzed in this secondary study. |
| **JWST Calibration PIDs `4498`, `6606`, `7615`** | MAST P330E G395H `_cal.fits` + CALSPEC `p330e_stiswfcnic_008.fits` | Public stellar flux-standard observations providing the empirical PSF and strict-LOPO flux calibration. |
| **Parker et al. (2016)** | `DOI: 10.3847/2041-8205/825/1/L9` | HST WFC3/UVIS discovery of MK2 (`S/2015 (136472) 1`). |
| **Brown & Butler (2018)** | `DOI: 10.3847/1538-3881/aad9f2` | Comparative ALMA thermal study of Vanth and Dysnomia (cited for context on large KBO satellites only; does NOT measure MK2). |
| **Emery et al. (2024)** | `DOI: 10.1016/j.icarus.2024.116017` | Comparative JWST spectroscopy of large TNOs (Sedna, Gonggong, Quaoar). |
| **Bamberger (2025, rev. 2026)** | `arXiv:2509.05880v3` | Preliminary HST orbital solution for MK2 through 2019. |
| **Protopapa et al. (2025)** | `DOI: 10.3847/2041-8213/adfe63` / `arXiv:2509.06772` | 2023 JWST detection of hydrocarbon ices and methane gas on Makemake primary (kept strictly separate from MK2 continuum interpretation; no spatially separated MK2 spectrum). |
| **HST Program 18006 (Proudfoot)** | `DOI: 10.17909/j49g-w384` | 2025-2026 HST dataset supporting the refined MK2 orbital solution. |
| **Haden Wasserbaech (2026-12-23)** | `https://skydex.org/makemake-moon-mass.md` | SkyDex Gaia DR4 reflex astrometry dynamical mass estimate for MK2 (distinct work from Zenodo `25647333`; no JWST spectroscopy). |
| **Gary Aryg (2026-12-26)** | `https://zenodo.org/records/25647333` (`DOI: 10.5281/zenodo.25647333`) | Distinct Gaia DR4 reflex astrometry preprint, code, and data (*Masses of Dysnomia and of Makemake's Satellite from Gaia DR4 Reflex Astrometry*, live creator verified as `Aryg, Gary`), including JWST visit position predictions without a measured MK2 spectrum. |
| **Wentao Li (2026-12-25)** | `https://skydex.org/makemake-mk2-orbit.md` (commit `e5c06c4`) | Independent 18.04318-day HST orbital covariance used as fixed prior here; explicitly notes seven drizzled Webb cubes left MK2 inconclusive. |
| **Wentao Li (2026-12-25)** | `https://skydex.org/makemake-methane-recurrence.md` + `makemake-sky-test.md` | Makemake primary methane recurrence and identification of the June `3.313 um` shared-sky artifact near MK2, motivating our exact `sci_cal + bck_cal` sky-reversal and `3.24-3.40 um` exclusion tests. |

## 3. Search Limitations and Provisional Priority Statement

- **Unavailable Routes & Public Web Shells:** NASA ADS requires an authenticated API token and was not queried directly; SIMBAD and third-party public web shells (Hence, Sciscape, First Light) returned unavailable or non-exhaustive results and carry **no negative evidentiary weight**.
- **Scope Exclusions:** Exhaustive full-text searches of all recent papers, unindexed conference abstracts, and private manuscripts in preparation (including analyses by the PID 9453 science team) lie outside public index scope. Publication priority remains strictly provisional; no priority lock and no claim to discovering MK2, its orbit, Makemake primary methane, MK2 methane gas, unique surface composition, or universal outer-companion exclusion are made.
- **Sanitization Note:** `response_sha256` and `response_bytes` in `data/gate_v0_live_receipts.json` hash exact unmodified HTTP responses; Unicode en-dashes/em-dashes in recorded title strings were normalized to ASCII hyphens so all bundle files contain zero `U+2013`/`U+2014` characters.
