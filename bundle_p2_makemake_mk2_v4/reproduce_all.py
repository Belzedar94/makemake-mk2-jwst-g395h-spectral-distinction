#!/usr/bin/env python3
"""
100% Offline Reproducible Science & Figure Pipeline for:
(136472) Makemake and S/2015 (136472) 1 (MK2) - Two-Epoch JWST NIRSpec IFU G395H
Native-Detector Continuum Recovery and Methane-Band Spectral Distinction
(bundle_p2_makemake_mk2_v4, machine_revision = 4, data_acquisition_revision = 2, candidate W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001).

Observational Credits & Prior Art:
  - JWST Cycle 4 DD Program 9453 (PI: Silvia Protopapa, SwRI; Co-PI: Ian Wong, STScI;
    Co-Is: Emmanuel Lellouch, Aurelie Guilbert-Lepoutre): Feb & Jun 2026 G395H/F290LP IFU data.
  - JWST Programs 4498, 6606, 7615: P330E G395H stellar PSF & flux standards.
  - STScI CALSPEC (p330e_stiswfcnic_008.fits), NASA JPL Horizons (JPL#130, 500@-170, ICRF/LT,
    TIME_TYPE=UT), HST Program 18006 (Proudfoot, DOI: 10.17909/j49g-w384), and SkyDex HST
    orbital covariance (Wentao Li, 2026-12-25, commit e5c06c46a000ce06cc8d4f515f8254454884fcd7).
  - Prior literature credited accurately: Parker et al. (2016), Brown & Butler (2018, comparative
    Vanth/Dysnomia ALMA study only), Emery et al. (2024), Bamberger (2025, rev. 2026), Protopapa
    et al. (2025), Haden Wasserbaech (2026-12-23, SkyDex makemake-moon-mass), Gary Aryg
    (2026-12-26, Zenodo 10.5281/zenodo.25647333), and Wentao Li (2026-12-25, SkyDex
    makemake-mk2-orbit, makemake-methane-recurrence, and makemake-sky-test.md).

Scientific Scope & Restraint (Revision 4):
  - Scoped strictly to two-epoch JWST NIRSpec IFU G395H (2.90-4.00 um) spatially resolved recovery
    and methane-band spectral distinction of MK2 from Makemake.
  - NO MK2 methane-gas emission detection is claimed.
  - NRS2 (4.22-5.20 um) remains inconclusive.
  - Outer-field (0.50-1.25 arcsec) inspection is retained strictly as an uncalibrated exploratory
    non-detection note: NO quantitative completeness fraction, NO flux threshold, and NO companion
    diameter upper limit are claimed.
  - Empirical uncertainty components (11-control scatter, LOPO calibration, 3-fold PSF library,
    sky-reversal sensitivity, and exposure jackknife) are reported separately without Gaussian
    tail-probability claims from 11 control angles.
  - Scale v1.0 classification is derived dynamically from measured offline metrics (zero
    hardcoded verdicts; published_or_pushed = false).

Zero network imports. Zero warnings.filterwarnings. Deterministic single-threaded execution.
Two-stage subprocess orchestration (compute -> plot) keeps PeakJobMemoryUsed <= 400 MiB.
"""

import argparse
import csv
import gc
import hashlib
import io
import json
import lzma
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True

BUNDLE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BUNDLE_DIR, "data")
OUTPUTS_DIR = os.path.join(BUNDLE_DIR, "outputs")
TABLES_DIR = os.path.join(BUNDLE_DIR, "tables")
FIGURES_DIR = os.path.join(BUNDLE_DIR, "figures")

BUNDLE_ID = "bundle_p2_makemake_mk2_v4"
DATA_ACQUISITION_BUNDLE_ID = "bundle_p2_makemake_mk2_v2"
CANDIDATE_ID = "W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001"
MACHINE_REVISION = 4
DATA_ACQUISITION_REVISION = 2

NUM_RE = re.compile(r"^[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
MAX_NUM_TOKEN_LEN = 256
MAX_ABS_EXP = 308

ORBIT_MC_SEED = 20261228
ORBIT_MC_DRAWS = 20000
AU_KM = 149597870.7
MAS_PER_RAD = 206264806.24709636
LIGHT_TIME_AU_DAY = 499.0047838 / 86400.0
SYSTEM_MASS_KG = 2.994e21  # SkyDex HST circular orbit system mass
G_SI = 6.67430e-11
M_PER_KM = 1000.0
SEC_PER_DAY = 86400.0

CTRL_ANGLES_DEG = (0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330)
N_NRS1_BINS = 55
N_NRS2_BINS = 49
VALID_TAMPER_MODES = (
    "none",
    "rotate_mk2_180",
    "scramble_nrs1_wavelengths",
    "zero_methane_contrast",
    "inject_fake_gas_claim",
    "g5_lopo_lower_bound",
    "g3_rounded_envelope_pass",
)
ALT_CH4_MASKS = (
    ("3.12_3.62_um", 3.12, 3.62),
    ("3.16_3.60_um", 3.16, 3.60),
    ("3.20_3.56_um", 3.20, 3.56),
    ("3.24_3.54_um", 3.24, 3.54),
    ("3.32_3.52_um", 3.32, 3.52),
)


# ---------------------------------------------------------------------------
# Strict JSON, CSV, Archive & Custody Validators (Concrete ValueError Only)
# ---------------------------------------------------------------------------

def _reject_dup_pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON key detected: {k!r}")
        out[k] = v
    return out


def _reject_nonfinite_const(tok):
    raise ValueError(f"Non-RFC-8259 JSON constant forbidden: {tok!r}")


def _parse_strict_json_float(tok):
    try:
        val = float(tok)
    except OverflowError as exc:
        raise ValueError(f"JSON float overflow forbidden: {tok!r}") from exc
    if not math.isfinite(val):
        raise ValueError(f"Non-finite JSON float overflow forbidden: {tok!r}")
    return val


def _reject_decoded_dashes(obj, label):
    if isinstance(obj, str):
        if "\u2013" in obj or "\u2014" in obj:
            raise ValueError(f"Forbidden decoded en-dash or em-dash found in JSON: {label}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _reject_decoded_dashes(k, label)
            _reject_decoded_dashes(v, label)
    elif isinstance(obj, list):
        for x in obj:
            _reject_decoded_dashes(x, label)


def parse_strict_json_str(text, label):
    if type(text) is not str:
        raise ValueError(f"{label}: expected str for JSON parsing, got {type(text).__name__}")
    if "\u2013" in text or "\u2014" in text:
        raise ValueError(f"Forbidden raw en-dash or em-dash found in JSON: {label}")
    try:
        obj = json.loads(
            text,
            object_pairs_hook=_reject_dup_pairs,
            parse_constant=_reject_nonfinite_const,
            parse_float=_parse_strict_json_float,
        )
    except Exception as exc:
        if type(exc) is ValueError:
            raise
        raise ValueError(f"Invalid RFC 8259 JSON in {label}: {type(exc).__name__}: {exc}") from exc
    _reject_decoded_dashes(obj, label)
    return obj


def load_strict_json(path):
    if not os.path.isfile(path):
        raise ValueError(f"Required JSON file missing: {path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except Exception as exc:
        raise ValueError(f"Failed reading UTF-8 JSON {path}: {type(exc).__name__}: {exc}") from exc
    return parse_strict_json_str(text, os.path.basename(path))


def _req_dict(val, name):
    if type(val) is not dict:
        raise ValueError(f"{name}: expected dict, got {type(val).__name__}")
    return val


def _req_list(val, name):
    if type(val) is not list:
        raise ValueError(f"{name}: expected list, got {type(val).__name__}")
    return val


def _req_str(val, name, allow_empty=False):
    if type(val) is not str:
        raise ValueError(f"{name}: expected str, got {type(val).__name__}")
    if val != val.strip():
        raise ValueError(f"{name}: leading/trailing whitespace forbidden: {val!r}")
    if (not allow_empty) and len(val) == 0:
        raise ValueError(f"{name}: empty string forbidden")
    return val


def _req_strict_bool(val, name, expected=None):
    if type(val) is not bool:
        raise ValueError(f"{name}: expected strict JSON bool, got {type(val).__name__} ({val!r})")
    if expected is not None and val is not expected:
        raise ValueError(f"{name}: expected {expected!r}, got {val!r}")
    return val


def _req_strict_int(val, name, expected=None, min_val=None):
    if type(val) is not int:
        raise ValueError(f"{name}: expected strict non-bool int, got {type(val).__name__} ({val!r})")
    if expected is not None and val != expected:
        raise ValueError(f"{name}: expected {expected}, got {val}")
    if min_val is not None and val < min_val:
        raise ValueError(f"{name}: expected >= {min_val}, got {val}")
    return val


def _req_finite_num(val, name, min_gt=None):
    if type(val) not in (int, float):
        raise ValueError(f"{name}: expected finite JSON number, got {type(val).__name__}")
    try:
        fv = float(val)
    except OverflowError as exc:
        raise ValueError(f"{name}: numeric overflow converting to binary64: {val!r}") from exc
    if not math.isfinite(fv):
        raise ValueError(f"{name}: non-finite number {val!r}")
    if min_gt is not None and not (fv > min_gt):
        raise ValueError(f"{name}: expected > {min_gt}, got {fv}")
    return fv


def _parse_strict_ascii_float(tok, field_name, row_id):
    if type(tok) is not str:
        raise ValueError(f"{field_name} (row {row_id}): expected str token")
    if tok != tok.strip():
        raise ValueError(f"{field_name} (row {row_id}): edge whitespace forbidden: {tok!r}")
    if len(tok) == 0 or len(tok) > MAX_NUM_TOKEN_LEN:
        raise ValueError(f"{field_name} (row {row_id}): invalid token length {len(tok)}")
    if not NUM_RE.fullmatch(tok):
        raise ValueError(f"{field_name} (row {row_id}): invalid ASCII numeric token {tok!r}")
    m_exp = re.search(r"[eE]([+-]?[0-9]+)$", tok)
    if m_exp is not None and abs(int(m_exp.group(1))) > MAX_ABS_EXP:
        raise ValueError(f"{field_name} (row {row_id}): exponent exceeds +/-{MAX_ABS_EXP}")
    try:
        val = float(tok)
    except OverflowError as exc:
        raise ValueError(f"{field_name} (row {row_id}): float overflow for {tok!r}") from exc
    if not math.isfinite(val):
        raise ValueError(f"{field_name} (row {row_id}): non-finite float for {tok!r}")
    mant = tok.split("e")[0].split("E")[0].lstrip("+-")
    if val == 0.0 and any(ch in "123456789" for ch in mant):
        raise ValueError(f"{field_name} (row {row_id}): non-zero token underflowed binary64: {tok!r}")
    return val


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def _read_strict_csv(path, expected_cols, float_cols):
    bname = os.path.basename(path)
    if not os.path.isfile(path):
        raise ValueError(f"Required CSV file missing: {bname}")
    try:
        with open(path, "rb") as f:
            raw_text = f.read().decode("utf-8")
    except Exception as exc:
        raise ValueError(f"Failed reading UTF-8 CSV {bname}: {type(exc).__name__}: {exc}") from exc
    if "\u2013" in raw_text or "\u2014" in raw_text:
        raise ValueError(f"Forbidden en-dash or em-dash found in {bname}")
    if re.search(r"\r(?!\n)", raw_text) is not None:
        raise ValueError(f"{bname}: bare CR line ending forbidden; use LF or CRLF")

    reader = csv.reader(io.StringIO(raw_text, newline=""))
    try:
        header = next(reader)
    except StopIteration as exc:
        raise ValueError(f"Empty CSV file: {bname}") from exc
    except csv.Error as exc:
        raise ValueError(f"{bname} header CSV parse error: {exc}") from exc
    if header != list(expected_cols):
        raise ValueError(f"{bname}: header mismatch: got {header}, expected {list(expected_cols)}")

    n_cols = len(expected_cols)
    flt_set = set(float_cols)
    rows = []
    ridx = 0
    try:
        for ridx, row in enumerate(reader, start=1):
            if len(row) != n_cols:
                raise ValueError(f"{bname} row {ridx}: expected {n_cols} cols, got {len(row)}")
            parsed = {}
            for col, tok in zip(expected_cols, row):
                if tok != tok.strip():
                    raise ValueError(f"{bname} row {ridx} col {col}: edge whitespace forbidden: {tok!r}")
                if col in flt_set:
                    parsed[col] = _parse_strict_ascii_float(tok, f"{bname}.{col}", ridx)
                else:
                    if tok == "":
                        raise ValueError(f"{bname} row {ridx} col {col}: blank string forbidden")
                    parsed[col] = tok
            rows.append(parsed)
    except csv.Error as exc:
        raise ValueError(f"{bname} row {ridx + 1} CSV parse error: {exc}") from exc
    return rows


def _load_validated_npz_xz(path, expected_names):
    """Decompress .npz.xz, verify ZIP member multiplicity & exact names, read single-record NPY arrays with full consumption, translating ALL failures to concrete ValueError."""
    import numpy as np
    from numpy.lib import format as np_format

    bname = os.path.basename(path)
    if not os.path.isfile(path):
        raise ValueError(f"Missing frozen archive: {bname}")
    arrays = {}
    try:
        with lzma.open(path, "rb") as fz:
            raw_zip = fz.read()
        with zipfile.ZipFile(io.BytesIO(raw_zip), "r") as zf:
            raw_names = zf.namelist()
            if len(raw_names) != len(set(raw_names)):
                raise ValueError(f"{bname}: duplicate ZIP member names detected")
            if set(raw_names) != expected_names:
                diff = sorted(set(raw_names) ^ expected_names)[:8]
                raise ValueError(f"{bname}: archive member mismatch: diff={diff}")
            for mname in sorted(raw_names):
                if not mname.endswith(".npy"):
                    raise ValueError(f"{bname}: non-.npy member forbidden: {mname!r}")
                payload = zf.read(mname)
                bio = io.BytesIO(payload)
                arr = np_format.read_array(bio, allow_pickle=False)
                if type(arr) is not np.ndarray:
                    raise ValueError(f"{bname}:{mname}: expected single np.ndarray, got {type(arr).__name__}")
                if bio.tell() != len(payload):
                    raise ValueError(f"{bname}:{mname}: trailing bytes after NPY record ({bio.tell()} != {len(payload)})")
                arrays[mname[:-4]] = arr
        del raw_zip
    except Exception as exc:
        if type(exc) is ValueError:
            raise
        raise ValueError(f"Corrupted or invalid archive {bname}: {type(exc).__name__}: {exc}") from exc
    return arrays


def _validate_wave_edges(arr, expected_edges, label):
    import numpy as np
    exp_len = len(expected_edges)
    if type(arr) is not np.ndarray or arr.ndim != 1 or arr.dtype != np.float64 or int(arr.shape[0]) != exp_len:
        raise ValueError(f"{label}: expected float64 ({exp_len},), got {getattr(arr, 'dtype', None)} {getattr(arr, 'shape', None)}")
    if not bool(np.all(np.isfinite(arr))):
        raise ValueError(f"{label}: non-finite wavelength edge")
    if not bool(np.all(arr[1:] > arr[:-1])):
        raise ValueError(f"{label}: wavelength edges not strictly monotonic increasing")
    max_diff = float(np.max(np.abs(arr - expected_edges)))
    if max_diff > 1e-6:
        raise ValueError(f"{label}: physical wavelength grid mismatch (max_diff={max_diff:.6g} um > 1e-6 um)")


def _validate_embedded_meta_json(arr, label):
    import numpy as np
    if type(arr) is not np.ndarray or arr.dtype.kind not in ("U", "S") or arr.ndim != 0:
        raise ValueError(f"{label}: expected scalar string NPY array, got dtype={getattr(arr, 'dtype', None)} ndim={getattr(arr, 'ndim', None)}")
    if arr.dtype.kind == "U":
        txt = str(arr.item())
    else:
        try:
            txt = bytes(arr.item()).decode("utf-8")
        except Exception as exc:
            raise ValueError(f"{label}: invalid UTF-8 bytes in embedded meta_json: {type(exc).__name__}: {exc}") from exc
    obj = parse_strict_json_str(txt, label)
    return _req_dict(obj, label)


def validate_frozen_inputs(data_dir, keep_archives=False):
    """
    Bounded standalone semantic preflight across all 8 frozen files in data/.
    Translates EVERY parser, schema, archive, dtype, rank, metadata, and custody error
    into exact concrete ValueError (never OverflowError, UnicodeDecodeError, AttributeError,
    or TypeError). Releases each archive after validation when keep_archives=False.
    """
    import numpy as np

    expected_w1 = np.round(np.linspace(2.90, 4.00, N_NRS1_BINS + 1), 6)
    expected_w2 = np.round(np.linspace(4.22, 5.20, N_NRS2_BINS + 1), 6)

    prov = _req_dict(load_strict_json(os.path.join(data_dir, "acquisition_provenance.json")), "acquisition_provenance")
    _req_strict_int(prov.get("schema_version"), "prov.schema_version", expected=2)
    if _req_str(prov.get("bundle_id"), "prov.bundle_id") != DATA_ACQUISITION_BUNDLE_ID:
        raise ValueError(f"prov.bundle_id mismatch: {prov['bundle_id']!r} != {DATA_ACQUISITION_BUNDLE_ID!r}")
    _req_strict_int(prov.get("data_acquisition_revision"), "prov.data_acquisition_revision", expected=DATA_ACQUISITION_REVISION)

    credits = _req_dict(prov.get("observational_credits"), "prov.observational_credits")
    pprog = _req_str(credits.get("primary_program"), "prov.primary_program")
    for tok in ("9453", "Protopapa", "Wong", "Lellouch", "Guilbert-Lepoutre"):
        if tok not in pprog:
            raise ValueError(f"prov.primary_program missing required credit token {tok!r}")
    cprogs = _req_list(credits.get("calibration_programs"), "prov.calibration_programs")
    cprog_joined = " ".join(_req_str(x, "prov.calibration_programs[i]") for x in cprogs)
    for tok in ("4498", "6606", "7615"):
        if tok not in cprog_joined:
            raise ValueError(f"prov.calibration_programs missing required PID {tok!r}")
    hst_cred = _req_str(credits.get("hst_orbit_dataset"), "prov.hst_orbit_dataset")
    if "10.17909/j49g-w384" not in hst_cred:
        raise ValueError("prov.hst_orbit_dataset missing required HST DOI 10.17909/j49g-w384")

    up_list = _req_list(prov.get("upstream_products"), "prov.upstream_products")
    _req_strict_int(prov.get("n_upstream_products"), "prov.n_upstream_products", expected=len(up_list))
    if len(up_list) != 84:
        raise ValueError(f"Expected 84 upstream product receipts, got {len(up_list)}")
    seen_up_fns = set()
    seen_up_urls = set()
    for i, item in enumerate(up_list):
        it = _req_dict(item, f"upstream_products[{i}]")
        fn = _req_str(it.get("filename"), f"upstream_products[{i}].filename")
        if fn in seen_up_fns:
            raise ValueError(f"Duplicate upstream product filename: {fn!r}")
        seen_up_fns.add(fn)
        url = _req_str(it.get("url"), f"upstream_products[{i}].url")
        if not url.startswith("https://"):
            raise ValueError(f"upstream_products[{i}].url must be HTTPS: {url!r}")
        if url in seen_up_urls:
            raise ValueError(f"Duplicate upstream product URL across distinct entries: {url!r}")
        seen_up_urls.add(url)
        _req_strict_int(it.get("bytes"), f"upstream_products[{i}].bytes", min_val=1)
        sh = _req_str(it.get("sha256"), f"upstream_products[{i}].sha256")
        if not HEX64_RE.fullmatch(sh):
            raise ValueError(f"upstream_products[{i}].sha256 invalid 64-hex: {sh!r}")

    expected_siblings = {
        "pid9453_makemake_native_binned.npz.xz",
        "p330e_stellar_psf_native_binned.npz.xz",
        "pid9453_confirming_s3d_cutouts.npz.xz",
        "calspec_p330e_008_grid.csv",
        "horizons_136472_jwst_ut_raw.json",
        "horizons_and_mk2_orbit.json",
        "gate_v0_live_receipts.json",
    }
    inv = _req_dict(prov.get("frozen_data_inventory"), "prov.frozen_data_inventory")
    if set(inv.keys()) != expected_siblings:
        raise ValueError(f"frozen_data_inventory sibling keys mismatch: {sorted(set(inv.keys()) ^ expected_siblings)}")
    for sf in sorted(expected_siblings):
        entry = _req_dict(inv[sf], f"frozen_data_inventory[{sf}]")
        exp_b = _req_strict_int(entry.get("bytes"), f"frozen_data_inventory[{sf}].bytes", min_val=1)
        exp_s = _req_str(entry.get("sha256"), f"frozen_data_inventory[{sf}].sha256")
        if not HEX64_RE.fullmatch(exp_s):
            raise ValueError(f"Invalid sibling sha256 for {sf}")
        sp = os.path.join(data_dir, sf)
        if not os.path.isfile(sp):
            raise ValueError(f"Missing frozen data sibling: {sf}")
        act_b = os.path.getsize(sp)
        act_s = sha256_file(sp)
        if act_b != exp_b or act_s != exp_s:
            raise ValueError(f"Frozen data sibling mismatch for {sf}: bytes={act_b}/{exp_b}, sha256={act_s}/{exp_s}")

    # Gate V0 receipts (reject duplicate ids, duplicate URLs, or duplicated receipt rows!)
    gv0 = _req_dict(load_strict_json(os.path.join(data_dir, "gate_v0_live_receipts.json")), "gate_v0_live_receipts")
    _req_strict_int(gv0.get("schema_version"), "gv0.schema_version", expected=2)
    _req_strict_bool(gv0.get("prior_two_epoch_jwst_g395h_mk2_spectral_distinction_found"), "gv0.prior_found", expected=False)
    qs = _req_list(gv0.get("queries"), "gv0.queries")
    _req_strict_int(gv0.get("n_live_queries"), "gv0.n_live_queries", expected=len(qs), min_val=20)
    _req_strict_int(gv0.get("n_http_200"), "gv0.n_http_200", expected=len(qs))
    seen_q_ids = set()
    seen_q_urls = set()
    seen_q_digs = set()
    for i, q in enumerate(qs):
        qd = _req_dict(q, f"gv0.queries[{i}]")
        qid = _req_str(qd.get("id"), f"gv0.queries[{i}].id")
        qsrc = _req_str(qd.get("source"), f"gv0.queries[{i}].source")
        qurl = _req_str(qd.get("url"), f"gv0.queries[{i}].url")
        if not qurl.startswith("https://"):
            raise ValueError(f"gv0.queries[{i}].url must be HTTPS: {qurl!r}")
        _req_str(qd.get("retrieval_utc"), f"gv0.queries[{i}].retrieval_utc")
        _req_strict_int(qd.get("http_status"), f"gv0.queries[{i}].http_status", expected=200)
        _req_strict_int(qd.get("response_bytes"), f"gv0.queries[{i}].response_bytes", min_val=1)
        qsh = _req_str(qd.get("response_sha256"), f"gv0.queries[{i}].response_sha256")
        if not HEX64_RE.fullmatch(qsh):
            raise ValueError(f"gv0.queries[{i}].response_sha256 invalid")
        if qid in seen_q_ids:
            raise ValueError(f"Duplicate Gate V0 query id: {qid!r}")
        if qurl in seen_q_urls:
            raise ValueError(f"Duplicate Gate V0 query URL: {qurl!r}")
        if (qsrc, qsh) in seen_q_digs:
            raise ValueError(f"Duplicate Gate V0 (source, response_sha256) receipt: {(qsrc, qsh)!r}")
        seen_q_ids.add(qid); seen_q_urls.add(qurl); seen_q_digs.add((qsrc, qsh))

    # Verbatim Horizons UT raw response file + structured orbit JSON
    h_raw_path = os.path.join(data_dir, "horizons_136472_jwst_ut_raw.json")
    h_raw_obj = _req_dict(load_strict_json(h_raw_path), "horizons_136472_jwst_ut_raw")
    h_raw_res = h_raw_obj.get("result")
    if type(h_raw_res) is not str or len(h_raw_res) == 0:
        raise ValueError("horizons_raw.result: expected non-empty raw Horizons result string")
    for req_tok in ("$$SOE", "$$EOE", "JPL#130"):
        if req_tok not in h_raw_res:
            raise ValueError(f"horizons_136472_jwst_ut_raw.json missing required token {req_tok!r}")

    orb = _req_dict(load_strict_json(os.path.join(data_dir, "horizons_and_mk2_orbit.json")), "horizons_and_mk2_orbit")
    _req_strict_int(orb.get("schema_version"), "orb.schema_version", expected=2)
    if _req_str(orb.get("horizons_time_type"), "orb.horizons_time_type") != "UT":
        raise ValueError(f"orb.horizons_time_type must be 'UT', got {orb.get('horizons_time_type')!r}")
    if _req_str(orb.get("horizons_raw_file"), "orb.horizons_raw_file") != "horizons_136472_jwst_ut_raw.json":
        raise ValueError("orb.horizons_raw_file mismatch")
    if _req_str(orb.get("horizons_raw_sha256"), "orb.horizons_raw_sha256") != sha256_file(h_raw_path):
        raise ValueError("orb.horizons_raw_sha256 does not match data/horizons_136472_jwst_ut_raw.json")
    _req_finite_num(orb.get("orbit_reference_mjd"), "orb.orbit_reference_mjd")
    bidx = _req_strict_int(orb.get("orbit_basis_visit_index"), "orb.orbit_basis_visit_index", min_val=0)

    pvals = _req_list(orb.get("orbit_param_values"), "orb.orbit_param_values")
    psigs = _req_list(orb.get("orbit_param_sigma"), "orb.orbit_param_sigma")
    cov = _req_list(orb.get("orbit_covariance_5x5"), "orb.orbit_covariance_5x5")
    if len(pvals) != 5 or len(psigs) != 5 or len(cov) != 5 or any(len(_req_list(r, "orb.cov_row")) != 5 for r in cov):
        raise ValueError("orb: expected 5 parameters, 5 sigmas, and 5x5 covariance matrix")
    for idx_p, x in enumerate(pvals):
        _req_finite_num(x, f"orb.orbit_param_values[{idx_p}]")
    for idx_s, x in enumerate(psigs):
        _req_finite_num(x, f"orb.orbit_param_sigma[{idx_s}]", min_gt=0.0)
    cov_arr = np.array([[_req_finite_num(x, "orb.cov") for x in row] for row in cov], dtype=np.float64)
    if float(np.max(np.abs(cov_arr - cov_arr.T))) > 1e-12:
        raise ValueError("orb: covariance matrix not symmetric")
    eigvals = np.linalg.eigvalsh(cov_arr)
    if float(np.min(eigvals)) <= 0.0:
        raise ValueError("orb: covariance matrix not positive definite")

    v48 = _req_list(orb.get("vectors48_hst"), "orb.vectors48_hst")
    if len(v48) != 16:
        raise ValueError(f"orb.vectors48_hst: expected 16 HST visits, got {len(v48)}")
    if bidx >= len(v48):
        raise ValueError(f"orb.orbit_basis_visit_index out of range: {bidx}")
    for i, hr in enumerate(v48):
        hd = _req_dict(hr, f"orb.vectors48_hst[{i}]")
        hx = _req_finite_num(hd.get("x"), f"orb.vectors48_hst[{i}].x")
        hy = _req_finite_num(hd.get("y"), f"orb.vectors48_hst[{i}].y")
        hz = _req_finite_num(hd.get("z"), f"orb.vectors48_hst[{i}].z")
        if math.sqrt(hx * hx + hy * hy + hz * hz) <= 10.0:
            raise ValueError(f"orb.vectors48_hst[{i}]: non-physical heliocentric/observer distance <= 10 AU")

    jw_vecs = _req_list(orb.get("jwst_exposure_vectors"), "orb.jwst_exposure_vectors")
    expected_ep_keys = (
        {("002", i) for i in (1, 2, 3)}
        | {("003", i) for i in (1, 2, 3, 4)}
        | {("001", i) for i in (1, 2, 3, 4)}
        | {("013", i) for i in (1, 2, 3, 4)}
    )
    if len(jw_vecs) != 15:
        raise ValueError(f"orb.jwst_exposure_vectors: expected 15 exposures, got {len(jw_vecs)}")
    seen_ep = set()
    for i, r in enumerate(jw_vecs):
        rd = _req_dict(r, f"orb.jwst_exposure_vectors[{i}]")
        epk = (_req_str(rd.get("obs_id"), "ep.obs_id"), _req_strict_int(rd.get("exp_num"), "ep.exp_num", min_val=1))
        if epk in seen_ep:
            raise ValueError(f"Duplicate JWST ephemeris key: {epk}")
        seen_ep.add(epk)
        _req_str(rd.get("visit_status"), f"ep[{i}].visit_status")
        for fk in ("expmid_mjd_utc", "jd_ut", "x_au", "y_au", "z_au", "vx_aud", "vy_aud", "vz_aud"):
            _req_finite_num(rd.get(fk), f"ep[{i}].{fk}")
        if math.sqrt(rd["x_au"] ** 2 + rd["y_au"] ** 2 + rd["z_au"] ** 2) <= 10.0:
            raise ValueError(f"ep[{i}]: non-physical JWST-Makemake distance <= 10 AU")
    if seen_ep != expected_ep_keys:
        raise ValueError(f"orb.jwst_exposure_vectors key set mismatch: {sorted(seen_ep ^ expected_ep_keys)}")

    # CALSPEC P330E 008 grid CSV
    cs_rows = _read_strict_csv(
        os.path.join(data_dir, "calspec_p330e_008_grid.csv"),
        ("wavelength_um", "f_nu_uJy"),
        ("wavelength_um", "f_nu_uJy"),
    )
    if len(cs_rows) < 50:
        raise ValueError(f"calspec_p330e_008_grid.csv too short: {len(cs_rows)}")
    cs_w = np.array([r["wavelength_um"] for r in cs_rows], dtype=np.float64)
    cs_f = np.array([r["f_nu_uJy"] for r in cs_rows], dtype=np.float64)
    if not bool(np.all(cs_w[1:] > cs_w[:-1])) or float(cs_w[0]) > 2.85 or float(cs_w[-1]) < 5.25:
        raise ValueError("CALSPEC grid wavelength monotonicity or coverage failure")
    if not bool(np.all(cs_f > 0.0)):
        raise ValueError("CALSPEC f_nu_uJy must be strictly positive")

    # Science native binned archive (30 exposures)
    sci_keys = (
        [f"s_002_{i}_{d}" for i in (1, 2, 3) for d in ("nrs1", "nrs2")]
        + [f"s_003_{i}_{d}" for i in (1, 2, 3, 4) for d in ("nrs1", "nrs2")]
        + [f"s_001_{i}_{d}" for i in (1, 2, 3, 4) for d in ("nrs1", "nrs2")]
        + [f"s_013_{i}_{d}" for i in (1, 2, 3, 4) for d in ("nrs1", "nrs2")]
    )
    exp_sci_members = {"w_edges_nrs1.npy", "w_edges_nrs2.npy", "meta_json.npy"}
    for k in sci_keys:
        for suf in ("b", "dv2", "dv3", "sci", "err", "bck"):
            exp_sci_members.add(f"{k}_{suf}.npy")
    sci_d = _load_validated_npz_xz(os.path.join(data_dir, "pid9453_makemake_native_binned.npz.xz"), exp_sci_members)
    _validate_wave_edges(sci_d["w_edges_nrs1"], expected_w1, "sci.w_edges_nrs1")
    _validate_wave_edges(sci_d["w_edges_nrs2"], expected_w2, "sci.w_edges_nrs2")
    sci_meta = _validate_embedded_meta_json(sci_d["meta_json"], "pid9453_makemake_native_binned:meta_json")
    sci_exps = _req_list(sci_meta.get("exposures"), "sci_meta.exposures")
    if len(sci_exps) != 30:
        raise ValueError("sci_meta.exposures must contain 30 entries")
    seen_sci_k = set()
    for idx_e, emeta in enumerate(sci_exps):
        ed = _req_dict(emeta, f"sci_meta.exposures[{idx_e}]")
        ek = _req_str(ed.get("key"), f"sci_meta.exposures[{idx_e}].key")
        if ek in seen_sci_k:
            raise ValueError(f"Duplicate sci_meta key: {ek!r}")
        seen_sci_k.add(ek)
        obs_e = _req_str(ed.get("obs_id"), f"sci_meta[{ek}].obs_id")
        exp_e = _req_strict_int(ed.get("exp_num"), f"sci_meta[{ek}].exp_num", min_val=1)
        det_s = _req_str(ed.get("detector"), f"sci_meta[{ek}].detector")
        if det_s not in ("nrs1", "nrs2"):
            raise ValueError(f"sci_meta[{ek}].detector invalid: {det_s!r}")
        if ek != f"s_{obs_e}_{exp_e}_{det_s}":
            raise ValueError(f"sci_meta key/exposure binding mismatch: {ek!r} vs s_{obs_e}_{exp_e}_{det_s}")
        _req_str(ed.get("visit_status"), f"sci_meta[{ek}].visit_status")
        _req_finite_num(ed.get("pa_aper"), f"sci_meta[{ek}].pa_aper")
        rE = _req_list(ed.get("rot_dv2v3_to_dE"), f"sci_meta[{ek}].rot_dv2v3_to_dE")
        rN = _req_list(ed.get("rot_dv2v3_to_dN"), f"sci_meta[{ek}].rot_dv2v3_to_dN")
        if len(rE) != 2 or len(rN) != 2:
            raise ValueError(f"sci_meta[{ek}]: rotation rows must have length 2")
        rmat = np.array([[_req_finite_num(rE[0], "rE0"), _req_finite_num(rE[1], "rE1")],
                         [_req_finite_num(rN[0], "rN0"), _req_finite_num(rN[1], "rN1")]], dtype=np.float64)
        if abs(float(np.linalg.det(rmat))) < 0.5:
            raise ValueError(f"sci_meta[{ek}]: degenerate sky rotation matrix")
    if seen_sci_k != set(sci_keys):
        raise ValueError(f"sci_meta.exposures key mismatch: {sorted(seen_sci_k ^ set(sci_keys))}")

    rate_chks = _req_list(sci_meta.get("sky_rate_calibration_checks"), "sci_meta.sky_rate_calibration_checks")
    if len(rate_chks) != 8:
        raise ValueError(f"sci_meta.sky_rate_calibration_checks expected 8 entries, got {len(rate_chks)}")
    seen_rc = set()
    for idx_rc, rc in enumerate(rate_chks):
        rcd = _req_dict(rc, f"sci_meta.rate_checks[{idx_rc}]")
        rck = (_req_str(rcd.get("obs_id"), "rc.obs_id"), _req_strict_int(rcd.get("exp_num"), "rc.exp_num", min_val=1))
        if rck in seen_rc:
            raise ValueError(f"Duplicate rate_check key: {rck}")
        seen_rc.add(rck)
        for fk in ("ratio_median", "ratio_p16", "ratio_p84"):
            _req_finite_num(rcd.get(fk), f"rc[{rck}].{fk}", min_gt=0.0)
    if seen_rc != ({("003", i) for i in (1, 2, 3, 4)} | {("013", i) for i in (1, 2, 3, 4)}):
        raise ValueError(f"sci_meta.sky_rate_calibration_checks key set mismatch: {sorted(seen_rc)}")

    for k in sci_keys:
        n_b = N_NRS1_BINS if k.endswith("nrs1") else N_NRS2_BINS
        ba = sci_d[f"{k}_b"]
        if type(ba) is not np.ndarray or ba.ndim != 1 or ba.dtype != np.uint8:
            raise ValueError(f"sci {k}_b: invalid rank/dtype ({getattr(ba, 'ndim', None)}, {getattr(ba, 'dtype', None)})")
        n_len = int(ba.shape[0])
        if n_len < 10000:
            raise ValueError(f"sci {k}_b: too short ({n_len})")
        for nm, dt in (("dv2", np.int16), ("dv3", np.int16), ("sci", np.float32), ("err", np.float32), ("bck", np.float32)):
            arr = sci_d[f"{k}_{nm}"]
            if type(arr) is not np.ndarray or arr.ndim != 1 or arr.dtype != dt or int(arr.shape[0]) != n_len:
                raise ValueError(f"sci {k}_{nm}: invalid rank/dtype/length ({getattr(arr, 'ndim', None)}, {getattr(arr, 'dtype', None)}, {getattr(arr, 'shape', None)})")
        if int(np.max(ba)) >= n_b:
            raise ValueError(f"sci {k}_b: bin index out of range (>= {n_b})")
        sa = sci_d[f"{k}_sci"]; ea = sci_d[f"{k}_err"]; bka = sci_d[f"{k}_bck"]
        if not (bool(np.all(np.isfinite(sa))) and bool(np.all(np.isfinite(ea))) and bool(np.all(ea > 0.0)) and bool(np.all(np.isfinite(bka)))):
            raise ValueError(f"sci {k}: non-finite sci/err/bck or non-positive err")
    if not keep_archives:
        sci_d.clear(); gc.collect()

    # P330E native binned archive (24 exposures)
    p330_keys = [f"p_{pid}_{i}_{d}" for pid in ("04498", "06606", "07615") for i in (1, 2, 3, 4) for d in ("nrs1", "nrs2")]
    exp_p330_members = {"w_edges_nrs1.npy", "w_edges_nrs2.npy", "meta_json.npy"}
    for k in p330_keys:
        for suf in ("b", "dv2", "dv3", "sci", "err"):
            exp_p330_members.add(f"{k}_{suf}.npy")
    p330_d = _load_validated_npz_xz(os.path.join(data_dir, "p330e_stellar_psf_native_binned.npz.xz"), exp_p330_members)
    _validate_wave_edges(p330_d["w_edges_nrs1"], expected_w1, "p330.w_edges_nrs1")
    _validate_wave_edges(p330_d["w_edges_nrs2"], expected_w2, "p330.w_edges_nrs2")
    p330_meta = _validate_embedded_meta_json(p330_d["meta_json"], "p330e_stellar_psf_native_binned:meta_json")
    p330_exps = _req_list(p330_meta.get("exposures"), "p330_meta.exposures")
    if len(p330_exps) != 24:
        raise ValueError("p330_meta.exposures must contain 24 entries")
    seen_p_k = set()
    for idx_p, pmeta in enumerate(p330_exps):
        pd_m = _req_dict(pmeta, f"p330_meta.exposures[{idx_p}]")
        pk = _req_str(pd_m.get("key"), f"p330_meta.exposures[{idx_p}].key")
        if pk in seen_p_k:
            raise ValueError(f"Duplicate p330_meta key: {pk!r}")
        seen_p_k.add(pk)
        pid_p = _req_str(pd_m.get("pid"), f"p330_meta[{pk}].pid")
        if pid_p not in ("04498", "06606", "07615"):
            raise ValueError(f"p330_meta[{pk}].pid invalid")
        exp_p = _req_strict_int(pd_m.get("exp_num"), f"p330_meta[{pk}].exp_num", min_val=1)
        det_p = _req_str(pd_m.get("detector"), f"p330_meta[{pk}].detector")
        if det_p not in ("nrs1", "nrs2"):
            raise ValueError(f"p330_meta[{pk}].detector invalid")
        if pk != f"p_{pid_p}_{exp_p}_{det_p}":
            raise ValueError(f"p330_meta key/exposure binding mismatch: {pk!r} vs p_{pid_p}_{exp_p}_{det_p}")
    if seen_p_k != set(p330_keys):
        raise ValueError(f"p330_meta.exposures key mismatch: {sorted(seen_p_k ^ set(p330_keys))}")

    for k in p330_keys:
        n_b = N_NRS1_BINS if k.endswith("nrs1") else N_NRS2_BINS
        ba = p330_d[f"{k}_b"]
        if type(ba) is not np.ndarray or ba.ndim != 1 or ba.dtype != np.uint8:
            raise ValueError(f"p330 {k}_b: invalid rank/dtype")
        n_len = int(ba.shape[0])
        if n_len < 10000:
            raise ValueError(f"p330 {k}_b: too short ({n_len})")
        for nm, dt in (("dv2", np.int16), ("dv3", np.int16), ("sci", np.float32), ("err", np.float32)):
            arr = p330_d[f"{k}_{nm}"]
            if type(arr) is not np.ndarray or arr.ndim != 1 or arr.dtype != dt or int(arr.shape[0]) != n_len:
                raise ValueError(f"p330 {k}_{nm}: invalid rank/dtype/length")
        if int(np.max(ba)) >= n_b:
            raise ValueError(f"p330 {k}_b: bin index out of range")
        if not (bool(np.all(np.isfinite(p330_d[f"{k}_sci"]))) and bool(np.all(np.isfinite(p330_d[f"{k}_err"]))) and bool(np.all(p330_d[f"{k}_err"] > 0.0))):
            raise ValueError(f"p330 {k}: non-finite sci/err or non-positive err")
    if not keep_archives:
        p330_d.clear(); gc.collect()

    # S3D cutouts archive (8 confirming NRS1 cubes, rank-3 (55, 29, 29))
    s3d_keys = [f"c_{obs}_{i}_nrs1" for obs in ("003", "013") for i in (1, 2, 3, 4)]
    exp_s3d_members = {"w_edges_nrs1.npy", "meta_json.npy"}
    for k in s3d_keys:
        for suf in ("sci", "err", "dq"):
            exp_s3d_members.add(f"{k}_{suf}.npy")
    s3d_d = _load_validated_npz_xz(os.path.join(data_dir, "pid9453_confirming_s3d_cutouts.npz.xz"), exp_s3d_members)
    _validate_wave_edges(s3d_d["w_edges_nrs1"], expected_w1, "s3d.w_edges_nrs1")
    s3d_meta = _validate_embedded_meta_json(s3d_d["meta_json"], "pid9453_confirming_s3d_cutouts:meta_json")
    s3d_cubes = _req_list(s3d_meta.get("cubes"), "s3d_meta.cubes")
    if len(s3d_cubes) != 8:
        raise ValueError("s3d_meta.cubes must contain 8 entries")
    seen_c_k = set()
    for idx_c, cmeta in enumerate(s3d_cubes):
        cd = _req_dict(cmeta, f"s3d_meta.cubes[{idx_c}]")
        ck = _req_str(cd.get("key"), f"s3d_meta.cubes[{idx_c}].key")
        if ck in seen_c_k:
            raise ValueError(f"Duplicate s3d_meta cube key: {ck!r}")
        seen_c_k.add(ck)
        obs_c = _req_str(cd.get("obs_id"), f"s3d_meta[{ck}].obs_id")
        if obs_c not in ("003", "013"):
            raise ValueError(f"s3d_meta[{ck}].obs_id invalid: {obs_c!r}")
        exp_c = _req_strict_int(cd.get("exp_num"), f"s3d_meta[{ck}].exp_num", min_val=1)
        if exp_c not in (1, 2, 3, 4):
            raise ValueError(f"s3d_meta[{ck}].exp_num out of confirming range 1..4: {exp_c}")
        if ck != f"c_{obs_c}_{exp_c}_nrs1":
            raise ValueError(f"s3d_meta key/exposure binding mismatch: {ck!r} vs c_{obs_c}_{exp_c}_nrs1")
        _req_finite_num(cd.get("pixar_sr"), f"s3d_meta[{ck}].pixar_sr", min_gt=0.0)
        _req_finite_num(cd.get("cdelt1_arcsec"), f"s3d_meta[{ck}].cdelt1_arcsec", min_gt=0.0)
        _req_finite_num(cd.get("cdelt2_arcsec"), f"s3d_meta[{ck}].cdelt2_arcsec", min_gt=0.0)
        pc = _req_list(cd.get("pc_matrix"), f"s3d_meta[{ck}].pc_matrix")
        if len(pc) != 2 or len(_req_list(pc[0], f"s3d_meta[{ck}].pc_matrix[0]")) != 2 or len(_req_list(pc[1], f"s3d_meta[{ck}].pc_matrix[1]")) != 2:
            raise ValueError(f"s3d_meta[{ck}].pc_matrix: expected 2x2 matrix")
        pc00 = _req_finite_num(pc[0][0], f"s3d_meta[{ck}].pc_matrix[0][0]")
        pc01 = _req_finite_num(pc[0][1], f"s3d_meta[{ck}].pc_matrix[0][1]")
        pc10 = _req_finite_num(pc[1][0], f"s3d_meta[{ck}].pc_matrix[1][0]")
        pc11 = _req_finite_num(pc[1][1], f"s3d_meta[{ck}].pc_matrix[1][1]")
        if not (abs(pc00 + 1.0) <= 1e-6 and abs(pc01) <= 1e-6 and abs(pc10) <= 1e-6 and abs(pc11 - 1.0) <= 1e-6):
            raise ValueError(f"s3d_meta[{ck}].pc_matrix must confirm east-left north-up [[-1,0],[0,1]], got {pc!r}")
        ccen = _req_list(cd.get("cutout_center_yx"), f"s3d_meta[{ck}].cutout_center_yx")
        if len(ccen) != 2 or _req_strict_int(ccen[0], "ccen[0]") != 14 or _req_strict_int(ccen[1], "ccen[1]") != 14:
            raise ValueError(f"s3d_meta[{ck}].cutout_center_yx expected [14, 14], got {ccen!r}")
    if seen_c_k != set(s3d_keys):
        raise ValueError(f"s3d_meta.cubes key mismatch: {sorted(seen_c_k ^ set(s3d_keys))}")

    for k in s3d_keys:
        for nm, dt in (("sci", np.float32), ("err", np.float32), ("dq", np.uint8)):
            arr = s3d_d[f"{k}_{nm}"]
            if type(arr) is not np.ndarray or arr.ndim != 3 or arr.dtype != dt or arr.shape != (N_NRS1_BINS, 29, 29):
                raise ValueError(f"s3d {k}_{nm}: expected rank-3 {dt} (55,29,29), got {getattr(arr, 'ndim', None)} {getattr(arr, 'dtype', None)} {getattr(arr, 'shape', None)}")
        if not bool(np.all(np.isfinite(s3d_d[f"{k}_sci"]))) or not bool(np.all(np.isfinite(s3d_d[f"{k}_err"]))):
            raise ValueError(f"s3d {k}: non-finite sci/err")
        dq_vals = np.unique(s3d_d[f"{k}_dq"])
        if not set(int(v) for v in dq_vals.tolist()).issubset({0, 1}):
            raise ValueError(f"s3d {k}_dq: values outside {{0, 1}}: {dq_vals.tolist()}")
    if not keep_archives:
        s3d_d.clear(); gc.collect()

    return {
        "prov": prov,
        "gv0": gv0,
        "orb": orb,
        "cs_w": cs_w,
        "cs_f": cs_f,
        "sci_meta": sci_meta,
        "p330_meta": p330_meta,
        "s3d_meta": s3d_meta,
        "sci_d": sci_d if keep_archives else None,
        "p330_d": p330_d if keep_archives else None,
        "s3d_d": s3d_d if keep_archives else None,
    }


# ---------------------------------------------------------------------------
# Science Pipeline Modules
# ---------------------------------------------------------------------------

def propagate_mk2_orbit(orb):
    import numpy as np

    def proj(v):
        r = np.linalg.norm(v, axis=1)
        z = v / r[:, None]
        x = np.cross(np.array([0.0, 0.0, 1.0]), z)
        x = x / np.linalg.norm(x, axis=1)[:, None]
        y = np.cross(z, x)
        return np.stack([x, y, z], axis=1), r

    v48 = np.array([[r["x"], r["y"], r["z"]] for r in orb["vectors48_hst"]], dtype=np.float64)
    base = proj(v48)[0][int(orb["orbit_basis_visit_index"])].copy()
    jw_rows = orb["jwst_exposure_vectors"]
    jw_vecs = np.array([[r["x_au"], r["y_au"], r["z_au"]] for r in jw_rows], dtype=np.float64)
    jw_mjds = np.array([r["expmid_mjd_utc"] for r in jw_rows], dtype=np.float64)
    Mjw, djw = proj(jw_vecs)
    Gjw = Mjw[:, :2] @ base.T
    t_lt = jw_mjds - djw * LIGHT_TIME_AU_DAY
    t_ref = float(orb["orbit_reference_mjd"])

    def eval_single(params):
        per, a_km, theta, cosi, lam = params
        l_ang = lam + 2.0 * math.pi * (t_lt - t_ref) / per
        P_v = np.array([math.cos(theta), math.sin(theta), 0.0])
        Q_v = np.array([-math.sin(theta) * cosi, math.cos(theta) * cosi, math.sqrt(max(0.0, 1.0 - cosi * cosi))])
        pos = a_km * (np.cos(l_ang)[:, None] * P_v + np.sin(l_ang)[:, None] * Q_v)
        return np.einsum("ijk,ik->ij", Gjw, pos) * MAS_PER_RAD / (djw[:, None] * AU_KM)

    mean_p = np.array(orb["orbit_param_values"], dtype=np.float64)
    cov_p = np.array(orb["orbit_covariance_5x5"], dtype=np.float64)
    en_nom = eval_single(mean_p)

    rng = np.random.default_rng(ORBIT_MC_SEED)
    draws = rng.multivariate_normal(mean_p, cov_p, size=ORBIT_MC_DRAWS)
    per_d = draws[:, 0]
    a_d = draws[:, 1]
    th_d = draws[:, 2]
    ci_d = np.clip(draws[:, 3], -0.999999, 0.999999)
    si_d = np.sqrt(1.0 - ci_d * ci_d)
    lam_d = draws[:, 4]
    P_d = np.stack([np.cos(th_d), np.sin(th_d), np.zeros_like(th_d)], axis=1)
    Q_d = np.stack([-np.sin(th_d) * ci_d, np.cos(th_d) * ci_d, si_d], axis=1)

    ephemeris_rows = []
    orb_map = {}
    ellipse_map = {}
    for idx, r in enumerate(jw_rows):
        l_d = lam_d + 2.0 * math.pi * (t_lt[idx] - t_ref) / per_d
        pos_d = a_d[:, None] * (np.cos(l_d)[:, None] * P_d + np.sin(l_d)[:, None] * Q_d)
        en_d = (pos_d @ Gjw[idx].T) * (MAS_PER_RAD / (djw[idx] * AU_KM))
        cov_2d = np.cov(en_d.T)
        sig_e = math.sqrt(float(cov_2d[0, 0]))
        sig_n = math.sqrt(float(cov_2d[1, 1]))
        rho_en = float(cov_2d[0, 1] / max(sig_e * sig_n, 1e-12))
        em, nm = float(en_nom[idx, 0]), float(en_nom[idx, 1])
        sep = math.hypot(em, nm)
        pa = math.degrees(math.atan2(em, nm)) % 360.0
        evals, evecs = np.linalg.eigh(cov_2d)
        evals = np.maximum(evals, 1e-12)
        L_3sig = evecs @ np.diag(3.0 * np.sqrt(evals))
        pts_3sig = [(em, nm)]
        for k_ang in range(8):
            ang = 2.0 * math.pi * k_ang / 8.0
            off = L_3sig @ np.array([math.cos(ang), math.sin(ang)])
            pts_3sig.append((em + float(off[0]), nm + float(off[1])))
        key = (r["obs_id"], int(r["exp_num"]))
        orb_map[key] = (em, nm, sep, pa, sig_e, sig_n, rho_en, float(djw[idx]))
        ellipse_map[key] = pts_3sig
        ephemeris_rows.append({
            "obs_id": r["obs_id"],
            "exp_num": int(r["exp_num"]),
            "visit_status": r["visit_status"],
            "expmid_mjd_utc": round(float(r["expmid_mjd_utc"]), 7),
            "dist_jwst_au": round(float(djw[idx]), 6),
            "east_mas": round(em, 3),
            "north_mas": round(nm, 3),
            "sep_mas": round(sep, 3),
            "pa_deg": round(pa, 3),
            "sigma_east_mas": round(sig_e, 3),
            "sigma_north_mas": round(sig_n, 3),
            "rho_en": round(rho_en, 4),
        })

    track_curves = {}
    for obs_lbl, ep_idx in (("003", 3), ("013", 11)):
        phases = np.linspace(0.0, 2.0 * math.pi, 181)
        per, a_km, theta, cosi, _ = mean_p
        P_v = np.array([math.cos(theta), math.sin(theta), 0.0])
        Q_v = np.array([-math.sin(theta) * cosi, math.cos(theta) * cosi, math.sqrt(max(0.0, 1.0 - cosi * cosi))])
        pos_t = a_km * (np.cos(phases)[:, None] * P_v + np.sin(phases)[:, None] * Q_v)
        en_t = (pos_t @ Gjw[ep_idx].T) * (MAS_PER_RAD / (djw[ep_idx] * AU_KM))
        track_curves[obs_lbl] = {"east_mas": en_t[:, 0].tolist(), "north_mas": en_t[:, 1].tolist()}

    mjd_003 = float(np.mean([r["expmid_mjd_utc"] for r in jw_rows if r["obs_id"] == "003"]))
    mjd_013 = float(np.mean([r["expmid_mjd_utc"] for r in jw_rows if r["obs_id"] == "013"]))
    return {
        "ephemeris_rows": ephemeris_rows,
        "orb_map": orb_map,
        "ellipse_map": ellipse_map,
        "track_curves": track_curves,
        "epoch_separation_days": round(mjd_013 - mjd_003, 4),
        "dist_mean_au": float(np.mean([orb_map[("003", 1)][7], orb_map[("013", 1)][7]])),
    }


def _fit_2d_gauss(x, y, f):
    import numpy as np
    from scipy.optimize import least_squares

    m = (x * x + y * y <= 0.35 * 0.35) & np.isfinite(f)
    xm, ym, fm = x[m], y[m], f[m]
    i0 = int(np.argmax(fm))
    x0, y0, a0 = float(xm[i0]), float(ym[i0]), float(fm[i0])

    def res(p):
        xc, yc, amp, sig, bg = p
        return amp * np.exp(-0.5 * ((xm - xc) ** 2 + (ym - yc) ** 2) / (sig * sig)) + bg - fm

    r = least_squares(
        res, [x0, y0, max(a0, 1e-3), 0.08, 0.0],
        bounds=([x0 - 0.15, y0 - 0.15, 0.0, 0.03, -1e6], [x0 + 0.15, y0 + 0.15, 1e9, 0.25, 1e6]),
        loss="soft_l1", max_nfev=60,
    )
    return float(r.x[0]), float(r.x[1])


def _fit_gn_center(spl, x, y, f, e, x0=0.0, y0=0.0, r_max=0.55):
    import numpy as np

    m = ((x - x0) ** 2 + (y - y0) ** 2) <= r_max * r_max
    xm, ym, fm, em = x[m], y[m], f[m], e[m]
    dx, dy = float(x0), float(y0)
    for _ in range(6):
        u, v = xm - dx, ym - dy
        P0 = spl.ev(u, v)
        Px = spl.ev(u, v, dx=1, dy=0)
        Py = spl.ev(u, v, dx=0, dy=1)
        w = 1.0 / np.maximum(em * em + (0.01 * np.maximum(fm, 0.0)) ** 2, 1e-12)
        X0 = np.column_stack([P0, np.ones_like(P0)])
        c0 = np.linalg.lstsq((X0.T * w) @ X0, (X0.T * w) @ fm, rcond=None)[0]
        A = max(float(c0[0]), 1e-6)
        J = np.column_stack([P0, -A * Px, -A * Py, np.ones_like(P0)])
        r = fm - (c0[0] * P0 + c0[1])
        mad = float(np.median(np.abs(r - np.median(r)))) * 1.4826
        keep = np.abs(r) <= 4.0 * max(mad, 1e-6)
        if int(keep.sum()) < 10:
            keep = np.ones_like(r, dtype=bool)
        wk = w[keep]; Jk = J[keep]; rk = r[keep]
        step = np.linalg.lstsq((Jk.T * wk) @ Jk, (Jk.T * wk) @ rk, rcond=None)[0]
        sdx = float(np.clip(step[1], -0.05, 0.05))
        sdy = float(np.clip(step[2], -0.05, 0.05))
        dx += sdx; dy += sdy
        if abs(sdx) < 1e-5 and abs(sdy) < 1e-5:
            break
    return dx, dy


def build_p330_psf_suite(p330_d, p330_meta, w_edges, cs_w, cs_f, det):
    """
    Build 2-pass Gauss-Newton aligned empirical 2D PSF splines from the 3 P330E programs
    (04498, 06606, 07615) WITH STRICT FOLD SEPARATION for leave-one-program-out (LOPO):
    each fold excludes its held-out PID BEFORE constructing Pass-0 preliminary splines and
    BEFORE refining any training centroids, and aligns each held-out exposure strictly using
    its held-out training spline only.
    """
    import numpy as np
    from scipy.interpolate import LinearNDInterpolator, RectBivariateSpline
    from scipy.ndimage import gaussian_filter

    n_b = len(w_edges) - 1
    w_m = 0.5 * (w_edges[:-1] + w_edges[1:])
    cs_bin = np.interp(w_m, cs_w, cs_f)
    exps = [m for m in p330_meta["exposures"] if m["detector"] == det]
    pids = ("04498", "06606", "07615")

    grid = np.linspace(-1.35, 1.35, 109)  # 0.025" grid
    GX, GY = np.meshgrid(grid, grid, indexing="ij")

    # Initial single-exposure 2D Gaussian centers (depends strictly on each exposure alone!)
    init_shifts = {}
    for m in exps:
        k = m["key"]; b = p330_d[f"{k}_b"]
        dv2 = p330_d[f"{k}_dv2"].astype(np.float64) * 1e-4
        dv3 = p330_d[f"{k}_dv3"].astype(np.float64) * 1e-4
        s = p330_d[f"{k}_sci"].astype(np.float64)
        c2, c3, cb = [], [], []
        for bi in np.linspace(2, n_b - 3, 10, dtype=int):
            mb = (b == bi)
            gx, gy = _fit_2d_gauss(dv2[mb], dv3[mb], s[mb])
            c2.append(gx); c3.append(gy); cb.append(bi)
        init_shifts[k] = (np.polyfit(cb, c2, 1), np.polyfit(cb, c3, 1))

    def _grid_from_subset(sub_exps, shifts_dict):
        pts_by_b = [[] for _ in range(n_b)]
        for m in sub_exps:
            k = m["key"]; b = p330_d[f"{k}_b"]
            p2, p3 = shifts_dict[k]
            dv2_c = p330_d[f"{k}_dv2"].astype(np.float64) * 1e-4 - np.polyval(p2, b)
            dv3_c = p330_d[f"{k}_dv3"].astype(np.float64) * 1e-4 - np.polyval(p3, b)
            s = p330_d[f"{k}_sci"].astype(np.float64)
            rr = np.hypot(dv2_c, dv3_c)
            for bi in range(n_b):
                mb = (b == bi) & (rr <= 1.50)
                sky_m = (b == bi) & (rr >= 1.15) & (rr <= 1.50)
                sky = float(np.median(s[sky_m])) if int(sky_m.sum()) >= 5 else 0.0
                pts_by_b[bi].append((dv2_c[mb], dv3_c[mb], (s[mb] - sky) / cs_bin[bi]))
        grids_2d = np.empty((n_b, 109, 109), dtype=np.float64)
        for bi in range(n_b):
            xs_l, ys_l, vs_l = [], [], []
            for bj in range(max(0, bi - 1), min(n_b, bi + 2)):
                for x0, y0, v0 in pts_by_b[bj]:
                    xs_l.append(x0); ys_l.append(y0); vs_l.append(v0)
            xs = np.concatenate(xs_l); ys = np.concatenate(ys_l); vs = np.concatenate(vs_l)
            ix = np.round((xs + 1.55) / 0.025).astype(np.int64)
            iy = np.round((ys + 1.55) / 0.025).astype(np.int64)
            _, inv = np.unique(ix * 200 + iy, return_inverse=True)
            cnt = np.bincount(inv).astype(np.float64)
            cx = np.bincount(inv, weights=xs) / cnt
            cy = np.bincount(inv, weights=ys) / cnt
            cv = np.bincount(inv, weights=vs) / cnt
            lin = LinearNDInterpolator(np.column_stack([cx, cy]), cv, fill_value=0.0)
            grids_2d[bi] = gaussian_filter(lin(GX, GY), sigma=0.35)
        return grids_2d

    def _refine_shifts(sub_exps, spl_ref, base_shifts):
        ref_shifts = {}
        for m in sub_exps:
            k = m["key"]; b = p330_d[f"{k}_b"]
            p2, p3 = base_shifts[k]
            dv2_0 = p330_d[f"{k}_dv2"].astype(np.float64) * 1e-4
            dv3_0 = p330_d[f"{k}_dv3"].astype(np.float64) * 1e-4
            s = p330_d[f"{k}_sci"].astype(np.float64)
            e = p330_d[f"{k}_err"].astype(np.float64)
            c2, c3, cb = [], [], []
            for bi in range(0, n_b, 3):
                mb = (b == bi)
                dx, dy = _fit_gn_center(spl_ref[bi], dv2_0[mb], dv3_0[mb], s[mb], e[mb], float(np.polyval(p2, bi)), float(np.polyval(p3, bi)))
                c2.append(dx); c3.append(dy); cb.append(bi)
            ref_shifts[k] = (np.polyfit(cb, c2, 1), np.polyfit(cb, c3, 1))
        return ref_shifts

    def _build_two_pass_spline(sub_exps):
        g0 = _grid_from_subset(sub_exps, init_shifts)
        spl0 = [RectBivariateSpline(grid, grid, g0[bi], kx=3, ky=3) for bi in range(n_b)]
        ref_sh = _refine_shifts(sub_exps, spl0, init_shifts)
        g_final = _grid_from_subset(sub_exps, ref_sh)
        return [RectBivariateSpline(grid, grid, g_final[bi], kx=3, ky=3) for bi in range(n_b)]

    # 1. Full 12-exposure spline used for science extraction
    spl_full = _build_two_pass_spline(exps)

    # 2. Strictly fold-separated LOPO splines & held-out alignments (held-out PID never enters Pass 0 or Pass 1!)
    spl_lopo = {}
    aligned_lopo_heldout = {}
    for hold in pids:
        train_exps = [m for m in exps if m["pid"] != hold]
        hold_exps = [m for m in exps if m["pid"] == hold]
        spl_ho = _build_two_pass_spline(train_exps)
        spl_lopo[hold] = spl_ho
        hold_shifts = _refine_shifts(hold_exps, spl_ho, init_shifts)
        for m in hold_exps:
            k = m["key"]; b = p330_d[f"{k}_b"]
            p2, p3 = hold_shifts[k]
            dv2_c = p330_d[f"{k}_dv2"].astype(np.float64) * 1e-4 - np.polyval(p2, b)
            dv3_c = p330_d[f"{k}_dv3"].astype(np.float64) * 1e-4 - np.polyval(p3, b)
            s = p330_d[f"{k}_sci"].astype(np.float64)
            e = p330_d[f"{k}_err"].astype(np.float64)
            aligned_lopo_heldout[k] = (m, b, dv2_c, dv3_c, s, e)

    return spl_full, spl_lopo, aligned_lopo_heldout, cs_bin


def fit_bin_projected(spl, dv2, dv3, sci, err, c_positions, r_fit=0.80, use_quad=True):
    """
    Joint nuisance-projected companion extraction at list of (dv2_c, dv3_c) positions.
    Basis: [P0, dP/dv2, dP/dv3, radial_width, 1, x, y, (x^2, xy, y^2)].
    """
    import numpy as np

    m = (dv2 * dv2 + dv3 * dv3) <= (r_fit * r_fit)
    x, y, f, er = dv2[m], dv3[m], sci[m], err[m]
    r2 = x * x + y * y
    P0 = spl.ev(x, y)
    Px = spl.ev(x, y, dx=1, dy=0)
    Py = spl.ev(x, y, dx=0, dy=1)
    Pw = x * Px + y * Py
    cols = [P0, Px, Py, Pw, np.ones_like(x), x, y]
    if use_quad:
        cols += [x * x, x * y, y * y]
    X = np.column_stack(cols)
    w0 = 1.0 / np.maximum(er * er, 1e-12)
    keep = np.ones(len(x), dtype=bool)
    for _ in range(2):
        wk = w0[keep]; Xk = X[keep]; fk = f[keep]
        coef = np.linalg.lstsq((Xk.T * wk) @ Xk, (Xk.T * wk) @ fk, rcond=None)[0]
        res = f - X @ coef
        wing = keep & (r2 > 0.16 * 0.16)
        mad = float(np.median(np.abs(res[wing] - np.median(res[wing])))) * 1.4826 if int(wing.sum()) > 5 else 1e-4
        keep = (r2 <= 0.14 * 0.14) | (np.abs(res) <= 4.0 * np.maximum(er, max(mad, 1e-6)))

    A_est = max(float(coef[0]), 0.0)
    wk = 1.0 / np.maximum(er[keep] ** 2 + (0.015 * A_est * np.maximum(P0[keep], 0.0)) ** 2, 1e-12)
    Xk = X[keep]; fk = f[keep]; xk = x[keep]; yk = y[keep]
    XtW = Xk.T * wk
    A_nuis = XtW @ Xk
    coef_p = np.linalg.lstsq(A_nuis, XtW @ fk, rcond=None)[0]
    res_p = fk - Xk @ coef_p
    r2k = xk * xk + yk * yk
    wing_k = (r2k >= 0.22 * 0.22) & (r2k <= (r_fit - 0.08) ** 2)
    emp_var = max(1.0, float(np.median((res_p[wing_k] ** 2) * wk[wing_k])) if int(wing_k.sum()) > 10 else 1.0)
    A_inv = np.linalg.pinv(A_nuis)

    out = []
    for (cx, cy) in c_positions:
        tc = spl.ev(xk - cx, yk - cy)
        t_perp = tc - Xk @ (A_inv @ (Xk.T @ (wk * tc)))
        denom = float(np.sum(wk * t_perp * t_perp))
        if denom <= 1e-12:
            out.append((0.0, 1e12))
        else:
            out.append((float(np.sum(wk * t_perp * res_p) / denom) * 1000.0, (emp_var / denom) * 1.0e6))
    return float(coef_p[0]), out


def ivw_band(cf, cv, mask):
    import numpy as np
    w = 1.0 / np.maximum(cv[mask], 1e-6)
    return np.sum(w * cf[mask], axis=0) / np.sum(w, axis=0)


def ivw_band_matched(cf, cv, prim_ivw_uJy, mask):
    """
    Matched inverse-variance weighting applied IDENTICALLY to companion flux (nJy)
    and Makemake primary flux (nJy) across both exposures (via prim_ivw_uJy) and wavelength bins.
    Guarantees exact 0.000000 nJy bias for any constant-contrast spectral clone.
    """
    import numpy as np
    w = 1.0 / np.maximum(cv[mask], 1e-6)
    w_sum = np.sum(w, axis=0)
    f_comp = np.sum(w * cf[mask], axis=0) / w_sum
    if prim_ivw_uJy.ndim == 2:
        f_prim_nJy = np.sum(w * (prim_ivw_uJy[mask] * 1000.0), axis=0) / w_sum
    else:
        f_prim_nJy = np.sum(w * (prim_ivw_uJy[mask, None] * 1000.0), axis=0) / w_sum
    return f_comp, f_prim_nJy


def run_lopo_and_stellar_nulls(spl_lopo, aligned_p330, cs_bin, w_mids, det):
    """Strictly fold-separated LOPO CALSPEC calibration + 156 held-out stellar null controls (NRS1)."""
    import numpy as np

    n_b = len(w_mids)
    r_fit = 0.80 if det == "nrs1" else 0.85
    lopo_per_exp = []
    null_pos = [(0.325 * math.cos(2.0 * math.pi * k / 13.0), 0.325 * math.sin(2.0 * math.pi * k / 13.0)) for k in range(13)]
    null_bb_pct = []
    null_ch4_pct = []
    m_ch4 = (w_mids >= 3.18) & (w_mids < 3.58) if det == "nrs1" else np.ones(n_b, dtype=bool)
    m_all = np.ones(n_b, dtype=bool)

    for k in sorted(aligned_p330.keys()):
        m, b, dv2, dv3, s, e = aligned_p330[k]
        spl_ho = spl_lopo[m["pid"]]
        rats = np.zeros(n_b)
        cf = np.zeros((n_b, 13)); cv = np.zeros((n_b, 13))
        c_list = null_pos if det == "nrs1" else []
        for bi in range(n_b):
            mb = (b == bi)
            fp, cout = fit_bin_projected(spl_ho[bi], dv2[mb], dv3[mb], s[mb], e[mb], c_list, r_fit=r_fit)
            rats[bi] = fp / cs_bin[bi]
            if det == "nrs1":
                for ai, (fnjy, vnjy) in enumerate(cout):
                    cf[bi, ai] = fnjy
                    cv[bi, ai] = vnjy
        lopo_per_exp.append({
            "pid": m["pid"], "exp_num": int(m["exp_num"]), "detector": det,
            "cal_ratio": float(np.mean(rats)),
        })
        if det == "nrs1":
            f_bb, p_bb = ivw_band_matched(cf, cv, cs_bin, m_all)
            f_ch4, p_ch4 = ivw_band_matched(cf, cv, cs_bin, m_ch4)
            for v in (f_bb / p_bb) * 100.0:
                null_bb_pct.append(float(v))
            for v in (f_ch4 / p_ch4) * 100.0:
                null_ch4_pct.append(float(v))

    ratios = [x["cal_ratio"] for x in lopo_per_exp]
    return {
        "cal_ratio_mean": float(np.mean(ratios)),
        "cal_ratio_sd": float(np.std(ratios, ddof=1)),
        "per_exposure": lopo_per_exp,
        "n_stellar_null_positions": len(null_bb_pct),
        "stellar_null_bb_pct": null_bb_pct,
        "stellar_null_ch4_pct": null_ch4_pct,
        "stellar_null_bb_max_pos_pct": float(np.max(null_bb_pct)) if null_bb_pct else 0.0,
        "stellar_null_ch4_max_pos_pct": float(np.max(null_ch4_pct)) if null_ch4_pct else 0.0,
    }


def align_science_exposures(sci_d, sci_meta, spl, det, n_b):
    import numpy as np
    aligned = []
    for m in sci_meta["exposures"]:
        if m["detector"] != det:
            continue
        k = m["key"]
        b = sci_d[f"{k}_b"]
        dv2_0 = sci_d[f"{k}_dv2"].astype(np.float64) * 1e-4
        dv3_0 = sci_d[f"{k}_dv3"].astype(np.float64) * 1e-4
        s = sci_d[f"{k}_sci"].astype(np.float64)
        bk = sci_d[f"{k}_bck"].astype(np.float64)
        e = sci_d[f"{k}_err"].astype(np.float64)
        c2, c3, cb = [], [], []
        for bi in range(0, n_b, 2):
            mb = (b == bi)
            gx, gy = _fit_2d_gauss(dv2_0[mb], dv3_0[mb], s[mb])
            dx, dy = _fit_gn_center(spl[bi], dv2_0[mb], dv3_0[mb], s[mb], e[mb], gx, gy)
            c2.append(dx); c3.append(dy); cb.append(bi)
        dv2 = dv2_0 - np.polyval(np.polyfit(cb, c2, 2), b)
        dv3 = dv3_0 - np.polyval(np.polyfit(cb, c3, 2), b)
        aligned.append((m, b, dv2, dv3, s, bk, e))
    return aligned


def extract_exposures(aligned_list, spl, orb_map, cal_ratio, n_b, r_fit=0.80,
                      use_unsub=False, angle_offset_deg=0.0,
                      inject_spec_by_exp=None, inject_ang_deg=None, angles_deg=CTRL_ANGLES_DEG):
    import numpy as np
    out = []
    for m, b, dv2, dv3, s0, bk, e in aligned_list:
        s = (s0 + bk).copy() if use_unsub else s0.copy()
        em, nm = orb_map[(m["obs_id"], int(m["exp_num"]))][:2]
        Rinv = np.linalg.inv(np.array([m["rot_dv2v3_to_dE"], m["rot_dv2v3_to_dN"]], dtype=np.float64))
        c_pos = []
        for ang in angles_deg:
            rad = math.radians(float(ang) + float(angle_offset_deg))
            vr = Rinv @ np.array([(math.cos(rad) * em - math.sin(rad) * nm) * 1e-3,
                                  (math.sin(rad) * em + math.cos(rad) * nm) * 1e-3])
            c_pos.append((float(vr[0]), float(vr[1])))
        if inject_spec_by_exp is not None and inject_ang_deg is not None:
            rad = math.radians(float(inject_ang_deg))
            vr = Rinv @ np.array([(math.cos(rad) * em - math.sin(rad) * nm) * 1e-3,
                                  (math.sin(rad) * em + math.cos(rad) * nm) * 1e-3])
            inj_sp = inject_spec_by_exp[m["key"]] if isinstance(inject_spec_by_exp, dict) else inject_spec_by_exp
            for bi in range(n_b):
                mb = (b == bi)
                s[mb] += (inj_sp[bi] * 1e-3 * cal_ratio) * spl[bi].ev(dv2[mb] - float(vr[0]), dv3[mb] - float(vr[1]))
        ps = np.zeros(n_b)
        cf = np.zeros((n_b, len(angles_deg)))
        cv = np.zeros((n_b, len(angles_deg)))
        for bi in range(n_b):
            mb = (b == bi)
            fp, cout = fit_bin_projected(spl[bi], dv2[mb], dv3[mb], s[mb], e[mb], c_pos, r_fit=r_fit)
            ps[bi] = fp / cal_ratio
            for ai, (fnjy, vnjy) in enumerate(cout):
                cf[bi, ai] = fnjy / cal_ratio
                cv[bi, ai] = vnjy / (cal_ratio * cal_ratio)
        out.append({
            "obs_id": m["obs_id"], "exp_num": int(m["exp_num"]), "key": m["key"],
            "visit_status": m["visit_status"], "pa_aper": m["pa_aper"],
            "prim_uJy": ps, "comp_nJy": cf, "comp_var": cv,
        })
    return out


def combine_exps(exp_list, sel=lambda r: True):
    """Combine exposures with identical inverse-variance weights on companion AND primary spectra."""
    import numpy as np
    sub = [r for r in exp_list if sel(r)]
    iv = sum(1.0 / np.maximum(r["comp_var"], 1e-6) for r in sub)
    fc = sum(r["comp_nJy"] / np.maximum(r["comp_var"], 1e-6) for r in sub) / iv
    vc = 1.0 / iv
    pc_ivw = sum(r["prim_uJy"][:, None] / np.maximum(r["comp_var"], 1e-6) for r in sub) / iv
    pc_mean = np.mean([r["prim_uJy"] for r in sub], axis=0)
    return fc, vc, pc_ivw, pc_mean


def run_s3d_moffat_crosscheck(s3d_d, s3d_meta, orb_map):
    """Independent elliptical Moffat individual-cube extraction on all 8 confirming NRS1 S3D cubes using physical wavelength masks."""
    import numpy as np
    from scipy.optimize import least_squares
    from scipy.ndimage import shift as nd_shift

    w_edges_s3d = s3d_d["w_edges_nrs1"]
    w_mids_s3d = 0.5 * (w_edges_s3d[:-1] + w_edges_s3d[1:])
    m_bb_s3d = np.ones(len(w_mids_s3d), dtype=bool)
    m_ch4_s3d = (w_mids_s3d >= 3.18) & (w_mids_s3d < 3.58)
    if int(m_ch4_s3d.sum()) != 20:
        raise ValueError(f"S3D physical CH4 mask count mismatch: {int(m_ch4_s3d.sum())} != 20")

    yy, xx = np.mgrid[:29, :29].astype(np.float64)

    def mof(x, y, x0, y0, a, b_ax, th, beta):
        dx, dy = x - x0, y - y0
        ct, st = math.cos(th), math.sin(th)
        xr = ct * dx + st * dy
        yr = -st * dx + ct * dy
        return (1.0 + (xr / a) ** 2 + (yr / b_ax) ** 2) ** (-beta)

    per_cube = []
    stamps_003, stamps_013 = [], []
    for cm in s3d_meta["cubes"]:
        k = cm["key"]
        s3 = s3d_d[f"{k}_sci"].astype(np.float64)
        dq = s3d_d[f"{k}_dq"]
        pixar = float(cm["pixar_sr"])
        cd1 = float(cm["cdelt1_arcsec"])
        cd2 = float(cm["cdelt2_arcsec"])
        em, nm = orb_map[(cm["obs_id"], int(cm["exp_num"]))][:2]
        dx_mk2 = -(em * 1e-3) / cd1
        dy_mk2 = +(nm * 1e-3) / cd2

        row_res = {"obs_id": cm["obs_id"], "exp_num": int(cm["exp_num"])}
        for bl, bmask in (("bb", m_bb_s3d), ("ch4", m_ch4_s3d)):
            sub = s3[bmask]
            valid = (dq[bmask] == 0)
            img = np.zeros((29, 29), dtype=np.float64)
            ok = np.zeros((29, 29), dtype=bool)
            for iy in range(29):
                for ix in range(29):
                    v = sub[valid[:, iy, ix], iy, ix]
                    if len(v) >= 5:
                        img[iy, ix] = float(np.median(v))
                        ok[iy, ix] = True
            m = ok & (np.hypot(yy - 14.0, xx - 14.0) <= 9.0)
            ym, xm, fm = yy[m], xx[m], img[m]
            not_mk2 = np.hypot(xm - (14.0 + dx_mk2), ym - (14.0 + dy_mk2)) > 2.2
            p0 = [14.0, 14.0, max(float(np.max(fm)), 1.0), 1.3, 1.3, 0.0, 2.5, 0.0, 0.0, 0.0]

            def res_p(p):
                x0, y0, amp, a, b_ax, th, beta, bg0, bgx, bgy = p
                mod = amp * mof(xm[not_mk2], ym[not_mk2], x0, y0, a, b_ax, th, beta) + bg0 + bgx * (xm[not_mk2] - 14.0) + bgy * (ym[not_mk2] - 14.0)
                return mod - fm[not_mk2]

            r1 = least_squares(
                res_p, p0,
                bounds=([12.5, 12.5, 0.0, 0.5, 0.5, -3.15, 1.3, -1e3, -1e2, -1e2],
                        [15.5, 15.5, 1e6, 3.5, 3.5, 3.15, 7.0, 1e3, 1e2, 1e2]),
                loss="soft_l1", max_nfev=150,
            )
            x0, y0, amp, a, b_ax, th, beta, bg0, bgx, bgy = r1.x
            P0 = mof(xm, ym, x0, y0, a, b_ax, th, beta)
            Tc = mof(xm, ym, x0 + dx_mk2, y0 + dy_mk2, a, b_ax, th, beta)
            mof_sum = float(np.sum(mof(xx, yy, x0, y0, a, b_ax, th, beta)))
            X = np.column_stack([P0, Tc, np.ones_like(xm), xm - 14.0, ym - 14.0])
            coef = np.linalg.lstsq(X, fm, rcond=None)[0]
            f_mk2_nJy = float(coef[1] * mof_sum * pixar * 1e15)
            row_res[f"{bl}_mk2_nJy"] = f_mk2_nJy

            if bl == "ch4":
                bg_2d = coef[2] + coef[3] * (xx - 14.0) + coef[4] * (yy - 14.0)
                res_2d = np.where(ok, img - coef[0] * mof(xx, yy, x0, y0, a, b_ax, th, beta) - bg_2d, 0.0)
                res_aligned = nd_shift(res_2d, shift=(14.0 - y0, 14.0 - x0), order=1, mode="constant", cval=0.0)
                if cm["obs_id"] == "003":
                    stamps_003.append(res_aligned)
                else:
                    stamps_013.append(res_aligned)
        per_cube.append(row_res)

    feb_bb = float(np.mean([r["bb_mk2_nJy"] for r in per_cube if r["obs_id"] == "003"]))
    jun_bb = float(np.mean([r["bb_mk2_nJy"] for r in per_cube if r["obs_id"] == "013"]))
    comb_bb = 0.5 * (feb_bb + jun_bb)
    feb_ch4 = float(np.mean([r["ch4_mk2_nJy"] for r in per_cube if r["obs_id"] == "003"]))
    jun_ch4 = float(np.mean([r["ch4_mk2_nJy"] for r in per_cube if r["obs_id"] == "013"]))
    comb_ch4 = 0.5 * (feb_ch4 + jun_ch4)
    jun_ch4_list = [r["ch4_mk2_nJy"] for r in per_cube if r["obs_id"] == "013"]
    jun_bb_list = [r["bb_mk2_nJy"] for r in per_cube if r["obs_id"] == "013"]
    return {
        "per_cube": per_cube,
        "feb_bb_mean_nJy": round(feb_bb, 2),
        "jun_bb_mean_nJy": round(jun_bb, 2),
        "combined_bb_mean_nJy": round(comb_bb, 2),
        "feb_ch4_mean_nJy": round(feb_ch4, 2),
        "jun_ch4_mean_nJy": round(jun_ch4, 2),
        "combined_ch4_mean_nJy": round(comb_ch4, 2),
        "jun_ch4_range_nJy": [round(min(jun_ch4_list), 2), round(max(jun_ch4_list), 2)],
        "jun_bb_range_nJy": [round(min(jun_bb_list), 2), round(max(jun_bb_list), 2)],
        "stamp_feb_003_ch4": np.median(stamps_003, axis=0).tolist(),
        "stamp_jun_013_ch4": np.median(stamps_013, axis=0).tolist(),
        "_raw": {
            "feb_bb": feb_bb, "jun_bb": jun_bb, "comb_bb": comb_bb,
            "feb_ch4": feb_ch4, "jun_ch4": jun_ch4, "comb_ch4": comb_ch4,
        },
    }


def run_exploratory_outer_field_note(aligned_nrs1, spl1, cal1, aligned_nrs2, spl2, cal2, dist_au, dt_days):
    """
    Uncalibrated exploratory two-epoch outer-field inspection (0.50-1.25 arcsec).
    Reports ONLY observed split-dither two-epoch min(SN_Feb, SN_Jun) and single-epoch June peaks.
    Makes ZERO quantitative completeness, flux-threshold, or diameter upper-limit claims
    (not a certification gate).
    """
    import numpy as np

    grid_sky = np.round(np.arange(-1.30, 1.301, 0.05), 3)
    ng = len(grid_sky)
    GE, GN = np.meshgrid(grid_sky, grid_sky, indexing="ij")
    R_sky = np.hypot(GE, GN)
    in_ring = (R_sky >= 0.45) & (R_sky <= 1.30)
    idx_ring = np.argwhere(in_ring)
    en_ring = np.column_stack([GE[in_ring], GN[in_ring]])

    def build_epoch_maps(aligned_list, spl, cal_ratio, n_b):
        maps = {}
        for obs_id in ("003", "013"):
            sub = [x for x in aligned_list if x[0]["obs_id"] == obs_id]
            n_pts = len(en_ring)
            iv_odd = np.zeros(n_pts, dtype=np.float64); wf_odd = np.zeros(n_pts, dtype=np.float64)
            iv_evn = np.zeros(n_pts, dtype=np.float64); wf_evn = np.zeros(n_pts, dtype=np.float64)
            scale_f = 1000.0 / cal_ratio
            for m, b, dv2, dv3, s, _, e in sub:
                is_odd = (int(m["exp_num"]) in (1, 3))
                Rinv = np.linalg.inv(np.array([m["rot_dv2v3_to_dE"], m["rot_dv2v3_to_dN"]], dtype=np.float64))
                v_pts = (Rinv @ en_ring.T).T
                vx = v_pts[:, 0]; vy = v_pts[:, 1]
                for bi in range(n_b):
                    mb = (b == bi) & (dv2 * dv2 + dv3 * dv3 <= 1.48 * 1.48)
                    x, y, f, er = dv2[mb], dv3[mb], s[mb], e[mb]
                    P0 = spl[bi].ev(x, y)
                    Px = spl[bi].ev(x, y, dx=1, dy=0)
                    Py = spl[bi].ev(x, y, dx=0, dy=1)
                    X = np.column_stack([P0, Px, Py, np.ones_like(x), x, y])
                    w0 = 1.0 / np.maximum(er * er, 1e-12)
                    coef = np.linalg.lstsq((X.T * w0) @ X, (X.T * w0) @ f, rcond=None)[0]
                    res = f - X @ coef
                    r2 = x * x + y * y
                    outer = r2 >= 0.40 * 0.40
                    mad = float(np.median(np.abs(res[outer] - np.median(res[outer])))) * 1.4826 if int(outer.sum()) > 10 else 1e-3
                    keep = (r2 <= 0.16 * 0.16) | (np.abs(res) <= 4.0 * np.maximum(er, max(mad, 1e-6)))
                    xk, yk, erk = x[keep], y[keep], er[keep]
                    res_k = res[keep]
                    wk = 1.0 / np.maximum(erk * erk, 1e-12)
                    out_k = (xk * xk + yk * yk) >= 0.40 * 0.40
                    emp_v = max(1.0, float(np.median((res_k[out_k] ** 2) * wk[out_k])) if int(out_k.sum()) > 10 else 1.0)
                    dx_mat = xk[None, :] - vx[:, None]
                    dy_mat = yk[None, :] - vy[:, None]
                    p_idx, k_idx = np.where((dx_mat * dx_mat + dy_mat * dy_mat) <= 0.28 * 0.28)
                    if len(p_idx) == 0:
                        continue
                    tc_all = spl[bi].ev(dx_mat[p_idx, k_idx], dy_mat[p_idx, k_idx])
                    wl_all = wk[k_idx]; rl_all = res_k[k_idx]
                    cnt_p = np.bincount(p_idx, minlength=n_pts)
                    sw = np.bincount(p_idx, weights=wl_all, minlength=n_pts)
                    st = np.bincount(p_idx, weights=wl_all * tc_all, minlength=n_pts)
                    stt = np.bincount(p_idx, weights=wl_all * tc_all * tc_all, minlength=n_pts)
                    sf = np.bincount(p_idx, weights=wl_all * rl_all, minlength=n_pts)
                    stf = np.bincount(p_idx, weights=wl_all * tc_all * rl_all, minlength=n_pts)
                    det_2 = sw * stt - st * st
                    ok_p = (cnt_p >= 6) & (det_2 > 1e-12 * np.maximum(sw, 1e-30))
                    flx = np.where(ok_p, ((sw * stf - st * sf) / np.where(ok_p, det_2, 1.0)) * scale_f, 0.0)
                    var = np.where(ok_p, (emp_v * sw / np.where(ok_p, det_2, 1.0)) * (scale_f * scale_f), 1e18)
                    iv = np.where(ok_p, 1.0 / np.maximum(var, 1e-6), 0.0)
                    if is_odd:
                        wf_odd += iv * flx; iv_odd += iv
                    else:
                        wf_evn += iv * flx; iv_evn += iv
            iv_sum = iv_odd + iv_evn
            wf_sum = wf_odd + wf_evn
            f_map = np.zeros((ng, ng), dtype=np.float64)
            s_map = np.full((ng, ng), 1e6, dtype=np.float64)
            f_odd_m = np.zeros((ng, ng), dtype=np.float64)
            f_evn_m = np.zeros((ng, ng), dtype=np.float64)
            for pi, (ie, in_) in enumerate(idx_ring):
                if iv_sum[pi] > 1e-9 and iv_odd[pi] > 1e-9 and iv_evn[pi] > 1e-9:
                    f_map[ie, in_] = wf_sum[pi] / iv_sum[pi]
                    s_map[ie, in_] = 1.0 / math.sqrt(iv_sum[pi])
                    f_odd_m[ie, in_] = wf_odd[pi] / iv_odd[pi]
                    f_evn_m[ie, in_] = wf_evn[pi] / iv_evn[pi]
            sn_raw = np.where(s_map < 1e5, f_map / s_map, 0.0)
            for r0, r1 in ((0.45, 0.75), (0.75, 1.00), (1.00, 1.30)):
                rm = in_ring & (R_sky >= r0) & (R_sky < r1) & (s_map < 1e5)
                if int(rm.sum()) > 20:
                    emp_sd = max(1.0, float(np.median(np.abs(sn_raw[rm] - np.median(sn_raw[rm])))) * 1.4826)
                    s_map[rm] *= emp_sd
            f_cons = np.where((f_odd_m > 0.0) & (f_evn_m > 0.0), np.minimum(f_map, np.minimum(f_odd_m, f_evn_m) * 1.35), np.minimum(f_map, 0.0))
            maps[obs_id] = (f_map, s_map, f_cons)
        return maps

    maps_1 = build_epoch_maps(aligned_nrs1, spl1, cal1, N_NRS1_BINS)
    maps_2 = build_epoch_maps(aligned_nrs2, spl2, cal2, N_NRS2_BINS)

    radii_arc = np.linspace(0.50, 1.25, 30)
    phases0 = np.linspace(0.0, 2.0 * math.pi, 72, endpoint=False)
    r_m = radii_arc * (dist_au * AU_KM * M_PER_KM / 206264.806247)
    omega_rad_day = np.sqrt(G_SI * SYSTEM_MASS_KG / (r_m ** 3)) * SEC_PER_DAY
    signed_cosi = np.concatenate([np.linspace(-1.0, -0.70, 61), np.linspace(0.70, 1.0, 62)])

    def scan_observed_only(maps):
        f003, s003, fc003 = maps["003"]
        f013, s013, fc013 = maps["013"]
        max_comb_sn = -1e9
        max_comb_info = {}
        ann_max_sn = {"0.50_0.75": -1e9, "0.75_1.00": -1e9, "1.00_1.25": -1e9}
        unique_usable_pairs = set()
        for ri, r_a in enumerate(radii_arc):
            dphi_vec = omega_rad_day[ri] * dt_days * np.sign(signed_cosi)
            p1 = phases0[:, None] + np.zeros((1, len(signed_cosi)))
            p2 = p1 + dphi_vec[None, :]
            ci_abs = np.abs(signed_cosi)[None, :]
            e1 = r_a * np.cos(p1); n1 = r_a * np.sin(p1) * ci_abs
            e2 = r_a * np.cos(p2); n2 = r_a * np.sin(p2) * ci_abs
            ix1 = np.clip(np.round((e1 + 1.30) / 0.05).astype(np.int64), 0, ng - 1)
            iy1 = np.clip(np.round((n1 + 1.30) / 0.05).astype(np.int64), 0, ng - 1)
            ix2 = np.clip(np.round((e2 + 1.30) / 0.05).astype(np.int64), 0, ng - 1)
            iy2 = np.clip(np.round((n2 + 1.30) / 0.05).astype(np.int64), 0, ng - 1)
            F1 = fc003[ix1, iy1]; S1 = s003[ix1, iy1]
            F2 = fc013[ix2, iy2]; S2 = s013[ix2, iy2]
            geom_ok = (S1 < 1e5) & (S2 < 1e5)
            # Record distinct usable grid-cell pairs
            p_codes = ((ix1[geom_ok] * ng + iy1[geom_ok]) * (ng * ng) + (ix2[geom_ok] * ng + iy2[geom_ok]))
            unique_usable_pairs.update(np.unique(p_codes).tolist())
            ok = geom_ok & (F1 > 0.0) & (F2 > 0.0)
            sn1 = np.where(ok, F1 / S1, -99.0)
            sn2 = np.where(ok, F2 / S2, -99.0)
            sn_min = np.minimum(sn1, sn2)
            ratio_ok = ok & (F1 <= 2.5 * F2) & (F2 <= 2.5 * F1)
            sn_qual = np.where(ratio_ok, sn_min, -99.0)
            loc_max = float(np.max(sn_qual))
            ak = "0.50_0.75" if r_a < 0.75 else ("0.75_1.00" if r_a < 1.00 else "1.00_1.25")
            if loc_max > ann_max_sn[ak]:
                ann_max_sn[ak] = loc_max
            if loc_max > max_comb_sn:
                max_comb_sn = loc_max
                im = np.unravel_index(int(np.argmax(sn_qual)), sn_qual.shape)
                max_comb_info = {
                    "radius_arcsec": round(float(r_a), 3),
                    "feb_en_mas": [round(float(e1[im]) * 1000.0, 1), round(float(n1[im]) * 1000.0, 1)],
                    "jun_en_mas": [round(float(e2[im]) * 1000.0, 1), round(float(n2[im]) * 1000.0, 1)],
                    "min_epoch_sn": round(loc_max, 3),
                    "feb_sn": round(float(sn1[im]), 2),
                    "jun_sn": round(float(sn2[im]), 2),
                }

        in_search = (R_sky >= 0.50) & (R_sky <= 1.25)
        sn_jun = np.where(in_search & (s013 < 1e5), f013 / s013, -99.0)
        jm = np.unravel_index(int(np.argmax(sn_jun)), sn_jun.shape)
        jun_peak = {
            "sn": round(float(sn_jun[jm]), 2),
            "east_mas": round(float(grid_sky[jm[0]]) * 1000.0, 1),
            "north_mas": round(float(grid_sky[jm[1]]) * 1000.0, 1),
        }
        return {
            "n_nominal_tracks": int(len(radii_arc) * len(phases0) * len(signed_cosi)),
            "n_distinct_usable_cell_pairs": len(unique_usable_pairs),
            "max_two_epoch_sn": round(max_comb_sn, 3),
            "max_two_epoch_peak": max_comb_info,
            "annulus_max_sn": {k: round(v, 3) for k, v in ann_max_sn.items()},
            "unconfirmed_single_epoch_jun_peak": jun_peak,
        }

    r_inner_km = round(0.50 * dist_au * AU_KM / 206264.806247, 0)
    r_outer_km = round(1.25 * dist_au * AU_KM / 206264.806247, 0)
    return {
        "exploratory_uncalibrated_only": True,
        "quantitative_completeness_claimed": False,
        "diameter_upper_limit_claimed": False,
        "projected_radius_km_range": [r_inner_km, r_outer_km],
        "nrs1": scan_observed_only(maps_1),
        "nrs2": scan_observed_only(maps_2),
        "scope_note": (
            "Uncalibrated exploratory inspection of observed 0.50-1.25 arcsec split-dither maps only. "
            "No quantitative completeness fraction, flux threshold, or companion diameter upper limit is claimed."
        ),
    }


def _is_pos_finite(x):
    return type(x) in (int, float) and math.isfinite(float(x)) and float(x) > 0.0


def _is_finite(x):
    return type(x) in (int, float) and math.isfinite(float(x))


def _matches_rounded(display_val, raw_val, ndigits):
    """Verify presentation-rounded value agrees with full-precision raw value at declared decimal places."""
    if not (_is_finite(display_val) and _is_finite(raw_val)):
        return False
    dv = float(display_val)
    rv = float(raw_val)
    if abs(dv - round(rv, ndigits)) <= 1e-12:
        return True
    scale = 10.0 ** ndigits
    return (
        abs(dv * scale - round(dv * scale)) <= 1e-9
        and abs(dv - rv) <= 0.5 / scale + 1e-12
    )


def classify_scale_v1(metrics, gv0, raw_unrounded=None):
    """
    Hardened dynamic 8-gate Scale v1.0 classifier (zero hardcoded verdicts).
    Cleanly separates two distinct roles:
      1. Scientific thresholds (G1..G8) are evaluated STRICTLY on full IEEE-754 float64
         unrounded quantities (pre-round per-exposure signs, LOPO ratios/means/SDs,
         stellar null maxima, broadband/band/excess/envelope/jump, injection throughputs,
         and S3D Moffat per-cube/visit/combined means) and are NEVER re-thresholded on
         presentation-rounded display fields.
      2. Printed/displayed record fields are validated separately for strictly positive
         finite uncertainties/SDs, exact integer counts, schema/restraint integrity, and
         rounding fidelity against the full-precision values at the declared decimal places.
    """
    bb = metrics["mk2_nrs1_intervals"]["2.90_4.00_um"]
    ch4 = metrics["mk2_nrs1_intervals"]["3.18_3.58_um"]
    dist = metrics["physical_distinction"]
    sky = metrics["shared_sky_verification"]
    ast = metrics["astrometric_lock"]
    cal = metrics["psf_calibration_and_nulls"]
    inj = metrics["native_injections"]
    s3d = metrics["s3d_moffat_crosscheck"]
    restraint = metrics["scientific_restraint"]
    exp_out = metrics["exploratory_outer_field_note"]

    def _r(key, fallback):
        if raw_unrounded is not None and key in raw_unrounded:
            return float(raw_unrounded[key])
        return float(fallback)

    # G1: Validate printed uncertainties/SDs & counts separately; evaluate thresholds & sign counts on unrounded float64!
    bb_exps = bb.get("per_exposure_nJy")
    bb_exps_ok = isinstance(bb_exps, list) and len(bb_exps) == 8 and all(_is_finite(x) for x in bb_exps)
    ch4_exps = ch4.get("per_exposure_nJy")
    ch4_exps_ok = isinstance(ch4_exps, list) and len(ch4_exps) == 8 and all(_is_finite(x) for x in ch4_exps)

    err_fields_g1 = (
        "feb_003_err_nJy", "jun_013_err_nJy", "combined_err_nJy",
        "feb_ctrl11_sd_nJy", "jun_ctrl11_sd_nJy", "combined_ctrl11_sd_nJy",
    )
    g1_errs_ok = all(_is_pos_finite(bb.get(k)) for k in err_fields_g1) and all(_is_pos_finite(ch4.get(k)) for k in err_fields_g1)
    g1_fluxes_ok = (
        _is_finite(bb.get("feb_003_nJy")) and _is_finite(bb.get("jun_013_nJy")) and _is_finite(bb.get("combined_nJy"))
        and _is_finite(ch4.get("feb_003_nJy")) and _is_finite(ch4.get("jun_013_nJy")) and _is_finite(ch4.get("combined_nJy"))
    )
    if bb_exps_ok and ch4_exps_ok and g1_errs_ok and g1_fluxes_ok:
        bb_exps_raw = raw_unrounded["bb_per_exp_nJy"] if (raw_unrounded is not None and "bb_per_exp_nJy" in raw_unrounded) else bb_exps
        ch4_exps_raw = raw_unrounded["ch4_per_exp_nJy"] if (raw_unrounded is not None and "ch4_per_exp_nJy" in raw_unrounded) else ch4_exps
        raw_lists_ok = (
            isinstance(bb_exps_raw, list) and len(bb_exps_raw) == 8 and all(_is_finite(x) for x in bb_exps_raw)
            and isinstance(ch4_exps_raw, list) and len(ch4_exps_raw) == 8 and all(_is_finite(x) for x in ch4_exps_raw)
            and all(_matches_rounded(d, r, 2) for d, r in zip(bb_exps, bb_exps_raw))
            and all(_matches_rounded(d, r, 2) for d, r in zip(ch4_exps, ch4_exps_raw))
        )
        bb_pos_raw = sum(1 for x in bb_exps_raw if float(x) > 0.0) if raw_lists_ok else -1
        ch4_pos_raw = sum(1 for x in ch4_exps_raw if float(x) > 0.0) if raw_lists_ok else -1

        bb_feb_v = _r("bb_feb_nJy", bb["feb_003_nJy"])
        bb_jun_v = _r("bb_jun_nJy", bb["jun_013_nJy"])
        bb_cmb_v = _r("bb_cmb_nJy", bb["combined_nJy"])
        bb_feb_sd = _r("bb_feb_sd", bb["feb_ctrl11_sd_nJy"])
        bb_jun_sd = _r("bb_jun_sd", bb["jun_ctrl11_sd_nJy"])
        bb_cmb_sd = _r("bb_cmb_sd", bb["combined_ctrl11_sd_nJy"])
        bb_feb_err = _r("bb_feb_err", bb["feb_003_err_nJy"])
        bb_jun_err = _r("bb_jun_err", bb["jun_013_err_nJy"])
        bb_cmb_err = _r("bb_cmb_err", bb["combined_err_nJy"])
        ch4_cmb_v = _r("ch4_cmb_nJy", ch4["combined_nJy"])
        ch4_feb_sd = _r("ch4_feb_sd", ch4["feb_ctrl11_sd_nJy"])
        ch4_jun_sd = _r("ch4_jun_sd", ch4["jun_ctrl11_sd_nJy"])
        ch4_cmb_sd = _r("ch4_cmb_sd", ch4["combined_ctrl11_sd_nJy"])
        ch4_feb_err = _r("ch4_feb_err", ch4["feb_003_err_nJy"])
        ch4_jun_err = _r("ch4_jun_err", ch4["jun_013_err_nJy"])
        ch4_cmb_err = _r("ch4_cmb_err", ch4["combined_err_nJy"])

        g1_fidelity = (
            raw_lists_ok
            and _matches_rounded(bb["feb_003_nJy"], bb_feb_v, 2)
            and _matches_rounded(bb["jun_013_nJy"], bb_jun_v, 2)
            and _matches_rounded(bb["combined_nJy"], bb_cmb_v, 2)
            and _matches_rounded(bb["feb_ctrl11_sd_nJy"], bb_feb_sd, 2)
            and _matches_rounded(bb["jun_ctrl11_sd_nJy"], bb_jun_sd, 2)
            and _matches_rounded(bb["combined_ctrl11_sd_nJy"], bb_cmb_sd, 2)
            and _matches_rounded(bb["feb_003_err_nJy"], bb_feb_err, 2)
            and _matches_rounded(bb["jun_013_err_nJy"], bb_jun_err, 2)
            and _matches_rounded(bb["combined_err_nJy"], bb_cmb_err, 2)
            and _matches_rounded(ch4["combined_nJy"], ch4_cmb_v, 2)
            and _matches_rounded(ch4["feb_ctrl11_sd_nJy"], ch4_feb_sd, 2)
            and _matches_rounded(ch4["jun_ctrl11_sd_nJy"], ch4_jun_sd, 2)
            and _matches_rounded(ch4["combined_ctrl11_sd_nJy"], ch4_cmb_sd, 2)
            and _matches_rounded(ch4["feb_003_err_nJy"], ch4_feb_err, 2)
            and _matches_rounded(ch4["jun_013_err_nJy"], ch4_jun_err, 2)
            and _matches_rounded(ch4["combined_err_nJy"], ch4_cmb_err, 2)
        )
        g1 = bool(
            g1_fidelity
            and bb_pos_raw == 8
            and type(bb.get("n_exposures")) is int and bb["n_exposures"] == len(bb_exps) == 8
            and type(bb.get("n_confirming_positive")) is int and bb["n_confirming_positive"] == bb_pos_raw == 8
            and ch4_pos_raw == 8
            and type(ch4.get("n_exposures")) is int and ch4["n_exposures"] == len(ch4_exps) == 8
            and type(ch4.get("n_confirming_positive")) is int and ch4["n_confirming_positive"] == ch4_pos_raw == 8
            and all(_is_pos_finite(x) for x in (bb_feb_sd, bb_jun_sd, bb_cmb_sd, bb_feb_err, bb_jun_err, bb_cmb_err, ch4_feb_sd, ch4_jun_sd, ch4_cmb_sd, ch4_feb_err, ch4_jun_err, ch4_cmb_err))
            and ch4_cmb_v > 0.0
            and bb_feb_v >= 80.0 and bb_jun_v >= 80.0
            and bb_feb_v >= 3.5 * bb_feb_sd and bb_jun_v >= 3.5 * bb_jun_sd
            and bb_cmb_v >= 100.0 and bb_cmb_v >= 6.0 * bb_cmb_sd
        )
    else:
        g1 = False

    # G2: Derive astrometric offset norms directly from (dE, dN); evaluate thresholds on full-precision values
    ast_coords_ok = all(_is_finite(ast.get(k)) for k in (
        "feb_peak_dE_mas", "feb_peak_dN_mas", "feb_peak_offset_mas",
        "jun_peak_dE_mas", "jun_peak_dN_mas", "jun_peak_offset_mas",
        "combined_peak_dE_mas", "combined_peak_dN_mas", "combined_peak_offset_mas",
        "ellipse_3sig_min_nJy", "ellipse_3sig_max_nJy",
    ))
    if ast_coords_ok:
        feb_norm = math.hypot(float(ast["feb_peak_dE_mas"]), float(ast["feb_peak_dN_mas"]))
        jun_norm = math.hypot(float(ast["jun_peak_dE_mas"]), float(ast["jun_peak_dN_mas"]))
        cmb_norm = math.hypot(float(ast["combined_peak_dE_mas"]), float(ast["combined_peak_dN_mas"]))
        ell_min_v = _r("ell_min_nJy", ast["ellipse_3sig_min_nJy"])
        ell_max_v = _r("ell_max_nJy", ast["ellipse_3sig_max_nJy"])
        g2 = bool(
            _matches_rounded(ast["feb_peak_offset_mas"], feb_norm, 2)
            and _matches_rounded(ast["jun_peak_offset_mas"], jun_norm, 2)
            and _matches_rounded(ast["combined_peak_offset_mas"], cmb_norm, 2)
            and _matches_rounded(ast["ellipse_3sig_min_nJy"], ell_min_v, 2)
            and _matches_rounded(ast["ellipse_3sig_max_nJy"], ell_max_v, 2)
            and cmb_norm <= 30.0 and feb_norm <= 50.0 and jun_norm <= 50.0
            and ell_min_v >= 100.0 and ell_max_v >= ell_min_v
        )
    else:
        g2 = False

    # G3: Methane-band contrast jump & excess - thresholds evaluated STRICTLY on unrounded float64!
    g3_ok = (
        _is_pos_finite(dist.get("contrast_jump_factor"))
        and _is_pos_finite(dist.get("excess_combined_err_nJy"))
        and _is_pos_finite(dist.get("excess_ctrl11_sd_nJy"))
        and _is_pos_finite(dist.get("excess_feb_err_nJy"))
        and _is_pos_finite(dist.get("excess_feb_ctrl11_sd_nJy"))
        and _is_pos_finite(dist.get("excess_jun_err_nJy"))
        and _is_pos_finite(dist.get("excess_jun_ctrl11_sd_nJy"))
        and _is_finite(dist.get("excess_combined_nJy"))
        and _is_finite(dist.get("excess_feb_nJy"))
        and _is_finite(dist.get("excess_jun_nJy"))
    )
    if g3_ok:
        j_v = _r("contrast_jump", dist["contrast_jump_factor"])
        ex_c = _r("excess_cmb_nJy", dist["excess_combined_nJy"])
        ex_ce = _r("excess_cmb_env", dist["excess_combined_err_nJy"])
        ex_f = _r("excess_feb_nJy", dist["excess_feb_nJy"])
        ex_j = _r("excess_jun_nJy", dist["excess_jun_nJy"])
        g3 = bool(
            _matches_rounded(dist["contrast_jump_factor"], j_v, 3)
            and _matches_rounded(dist["excess_combined_nJy"], ex_c, 2)
            and _matches_rounded(dist["excess_combined_err_nJy"], ex_ce, 2)
            and _matches_rounded(dist["excess_feb_nJy"], ex_f, 2)
            and _matches_rounded(dist["excess_jun_nJy"], ex_j, 2)
            and j_v >= 2.5
            and ex_c >= 80.0
            and _is_pos_finite(ex_ce) and ex_c >= 3.5 * ex_ce
            and ex_f > 0.0 and ex_j > 0.0
        )
    else:
        g3 = False

    # G4: Gas-region exclusion, shared-sky reversal & explicit restraint (unrounded thresholds!)
    rchecks = sky.get("rate_checks")
    rchecks_ok = isinstance(rchecks, list) and len(rchecks) == 8 and all(
        isinstance(rc, dict)
        and _is_finite(rc.get("ratio_median")) and abs(float(rc["ratio_median"]) - 1.0) <= 1e-3
        and _is_finite(rc.get("ratio_p16")) and abs(float(rc["ratio_p16"]) - 1.0) <= 1e-3
        and _is_finite(rc.get("ratio_p84")) and abs(float(rc["ratio_p84"]) - 1.0) <= 1e-3
        for rc in rchecks
    )
    g4_nums_ok = (
        _is_pos_finite(dist.get("excess_excl_3p24_3p40_err_nJy"))
        and _is_pos_finite(dist.get("excess_excl_3p24_3p40_ctrl11_sd_nJy"))
        and _is_finite(dist.get("excess_excl_3p24_3p40_nJy"))
        and _is_finite(sky.get("sky_reversed_bb_nJy"))
        and _is_finite(sky.get("sky_reversed_excess_nJy"))
        and _is_pos_finite(sky.get("sky_reversed_excess_err_nJy"))
    )
    if rchecks_ok and g4_nums_ok:
        ex_g = _r("excess_exg_nJy", dist["excess_excl_3p24_3p40_nJy"])
        ex_ge = _r("excess_exg_env", dist["excess_excl_3p24_3p40_err_nJy"])
        sk_bb = _r("sky_rev_bb_nJy", sky["sky_reversed_bb_nJy"])
        sk_ex = _r("sky_rev_exc_nJy", sky["sky_reversed_excess_nJy"])
        g4 = bool(
            type(sky.get("n_rate_checks_unit_verified")) is int and sky["n_rate_checks_unit_verified"] == 8
            and _matches_rounded(dist["excess_excl_3p24_3p40_nJy"], ex_g, 2)
            and _matches_rounded(dist["excess_excl_3p24_3p40_err_nJy"], ex_ge, 2)
            and _matches_rounded(sky["sky_reversed_bb_nJy"], sk_bb, 2)
            and _matches_rounded(sky["sky_reversed_excess_nJy"], sk_ex, 2)
            and ex_g >= 80.0
            and _is_pos_finite(ex_ge) and ex_g >= 3.0 * ex_ge
            and sk_bb >= 100.0 and sk_ex >= 80.0
            and type(restraint.get("no_mk2_methane_gas_claimed")) is bool
            and restraint["no_mk2_methane_gas_claimed"] is True
        )
    else:
        g4 = False

    # G5: Full-precision LOPO calibration & 156 held-out stellar nulls verified on unrounded float64 rows!
    lp1 = cal.get("lopo_per_exposure_nrs1")
    lp2 = cal.get("lopo_per_exposure_nrs2")
    lp_ok = (
        isinstance(lp1, list) and len(lp1) == 12 and all(isinstance(r, dict) and _is_pos_finite(r.get("cal_ratio")) for r in lp1)
        and isinstance(lp2, list) and len(lp2) == 12 and all(isinstance(r, dict) and _is_pos_finite(r.get("cal_ratio")) for r in lp2)
    )
    if lp_ok and _is_pos_finite(cal.get("nrs1_lopo_cal_ratio")) and _is_pos_finite(cal.get("nrs2_lopo_cal_ratio")) and _is_pos_finite(cal.get("nrs1_lopo_cal_sd")) and _is_pos_finite(cal.get("nrs2_lopo_cal_sd")):
        m1_row = sum(float(r["cal_ratio"]) for r in lp1) / len(lp1)
        m2_row = sum(float(r["cal_ratio"]) for r in lp2) / len(lp2)
        sd1_row = math.sqrt(sum((float(r["cal_ratio"]) - m1_row) ** 2 for r in lp1) / (len(lp1) - 1))
        sd2_row = math.sqrt(sum((float(r["cal_ratio"]) - m2_row) ** 2 for r in lp2) / (len(lp2) - 1))
        c1_v = _r("cal1", m1_row)
        c2_v = _r("cal2", m2_row)
        s_bb_v = _r("stellar_null_bb_max_pos_pct", cal.get("stellar_null_bb_max_pos_pct", 99.0))
        s_ch_v = _r("stellar_null_ch4_max_pos_pct", cal.get("stellar_null_ch4_max_pos_pct", 99.0))
        g5 = bool(
            abs(m1_row - c1_v) <= 1e-12
            and abs(m2_row - c2_v) <= 1e-12
            and _matches_rounded(cal["nrs1_lopo_cal_ratio"], c1_v, 5)
            and _matches_rounded(cal["nrs2_lopo_cal_ratio"], c2_v, 5)
            and _matches_rounded(cal["nrs1_lopo_cal_sd"], sd1_row, 5)
            and _matches_rounded(cal["nrs2_lopo_cal_sd"], sd2_row, 5)
            and _is_finite(cal.get("stellar_null_bb_max_pos_pct"))
            and _is_finite(cal.get("stellar_null_ch4_max_pos_pct"))
            and _matches_rounded(cal["stellar_null_bb_max_pos_pct"], s_bb_v, 5)
            and _matches_rounded(cal["stellar_null_ch4_max_pos_pct"], s_ch_v, 5)
            and 0.92 <= c1_v <= 1.08
            and 0.92 <= c2_v <= 1.08
            and sd1_row > 0.0 and sd2_row > 0.0
            and type(cal.get("lopo_strict_fold_separated")) is bool and cal["lopo_strict_fold_separated"] is True
            and type(cal.get("n_stellar_null_positions")) is int and cal["n_stellar_null_positions"] == len(lp1) * 13 == 156
            and s_bb_v < 0.50 and s_ch_v < 0.50
        )
    else:
        g5 = False

    # G6: Bind exact planted fluxes (150.0 / 300.0 nJy) & evaluate full-precision throughput/bias thresholds!
    g6_nums_ok = (
        _is_pos_finite(inj.get("nrs1_planted_nJy"))
        and _is_pos_finite(inj.get("nrs2_planted_nJy"))
        and _is_pos_finite(inj.get("nrs1_recovered_mean_nJy"))
        and _is_pos_finite(inj.get("nrs2_recovered_mean_nJy"))
        and _is_pos_finite(inj.get("nrs1_recovered_mean_exact_nJy"))
        and _is_pos_finite(inj.get("nrs2_recovered_mean_exact_nJy"))
        and _is_pos_finite(inj.get("nrs1_recovered_sd_nJy"))
        and _is_pos_finite(inj.get("nrs2_recovered_sd_nJy"))
        and _is_pos_finite(inj.get("primary_shaped_excess_bias_sd_nJy"))
        and _is_finite(inj.get("nrs1_throughput"))
        and _is_finite(inj.get("nrs2_throughput"))
        and _is_finite(inj.get("primary_shaped_excess_bias_nJy"))
    )
    if g6_nums_ok:
        p1 = float(inj["nrs1_planted_nJy"])
        p2 = float(inj["nrs2_planted_nJy"])
        rec1_raw = _r("nrs1_rec_mean_raw", inj["nrs1_recovered_mean_exact_nJy"])
        rec2_raw = _r("nrs2_rec_mean_raw", inj["nrs2_recovered_mean_exact_nJy"])
        e1_v = _r("eta1", rec1_raw / p1)
        e2_v = _r("eta2", rec2_raw / p2)
        pb_v = _r("prim_bias_mean", inj["primary_shaped_excess_bias_nJy"])
        g6 = bool(
            abs(p1 - 150.0) <= 1e-6 and abs(p2 - 300.0) <= 1e-6
            and abs(float(inj["nrs1_recovered_mean_exact_nJy"]) - rec1_raw) <= 1e-12
            and abs(float(inj["nrs2_recovered_mean_exact_nJy"]) - rec2_raw) <= 1e-12
            and abs((rec1_raw / p1) - e1_v) <= 1e-12
            and abs((rec2_raw / p2) - e2_v) <= 1e-12
            and _matches_rounded(inj["nrs1_recovered_mean_nJy"], rec1_raw, 2)
            and _matches_rounded(inj["nrs2_recovered_mean_nJy"], rec2_raw, 2)
            and _matches_rounded(inj["nrs1_throughput"], e1_v, 5)
            and _matches_rounded(inj["nrs2_throughput"], e2_v, 5)
            and _matches_rounded(inj["primary_shaped_excess_bias_nJy"], pb_v, 2)
            and type(inj.get("n_nrs1_flat")) is int and inj["n_nrs1_flat"] == 88
            and type(inj.get("n_nrs2_flat")) is int and inj["n_nrs2_flat"] == 88
            and type(inj.get("n_flat_injections_total")) is int and inj["n_flat_injections_total"] == inj["n_nrs1_flat"] + inj["n_nrs2_flat"] == 176
            and type(inj.get("n_primary_shaped_injections")) is int and inj["n_primary_shaped_injections"] == 88
            and 0.80 <= e1_v <= 1.10 and 0.80 <= e2_v <= 1.10
            and abs(pb_v) <= 20.0
        )
    else:
        g6 = False

    # G7: Alternating splits & full-precision S3D Moffat cube means (pre-round sign checks, separate display fidelity!)
    pcubes = s3d.get("per_cube")
    pcubes_ok = isinstance(pcubes, list) and len(pcubes) == 8 and all(
        isinstance(c, dict) and c.get("obs_id") in ("003", "013")
        and _is_finite(c.get("bb_mk2_nJy")) and _is_finite(c.get("ch4_mk2_nJy")) for c in pcubes
    )
    s3d_disp_ok = all(_is_finite(s3d.get(k)) for k in (
        "feb_bb_mean_nJy", "jun_bb_mean_nJy", "combined_bb_mean_nJy",
        "feb_ch4_mean_nJy", "jun_ch4_mean_nJy", "combined_ch4_mean_nJy",
    ))
    if pcubes_ok and s3d_disp_ok:
        c003 = [c for c in pcubes if c["obs_id"] == "003"]
        c013 = [c for c in pcubes if c["obs_id"] == "013"]
        if len(c003) == 4 and len(c013) == 4 and _is_finite(metrics["alternating_splits"].get("split_odd_nJy")) and _is_finite(metrics["alternating_splits"].get("split_even_nJy")):
            feb_bb_row = sum(float(c["bb_mk2_nJy"]) for c in c003) / 4.0
            jun_bb_row = sum(float(c["bb_mk2_nJy"]) for c in c013) / 4.0
            comb_bb_row = 0.5 * (feb_bb_row + jun_bb_row)
            feb_ch4_row = sum(float(c["ch4_mk2_nJy"]) for c in c003) / 4.0
            jun_ch4_row = sum(float(c["ch4_mk2_nJy"]) for c in c013) / 4.0
            comb_ch4_row = 0.5 * (feb_ch4_row + jun_ch4_row)
            feb_ch4_v = _r("s3d_feb_ch4_raw", feb_ch4_row)
            jun_ch4_v = _r("s3d_jun_ch4_raw", jun_ch4_row)
            comb_bb_v = _r("s3d_comb_bb_raw", comb_bb_row)
            odd_v = _r("odd_bb_raw", metrics["alternating_splits"]["split_odd_nJy"])
            evn_v = _r("evn_bb_raw", metrics["alternating_splits"]["split_even_nJy"])
            g7 = bool(
                abs(feb_ch4_row - feb_ch4_v) <= 1e-12
                and abs(jun_ch4_row - jun_ch4_v) <= 1e-12
                and abs(comb_bb_row - comb_bb_v) <= 1e-12
                and _matches_rounded(s3d["feb_bb_mean_nJy"], feb_bb_row, 2)
                and _matches_rounded(s3d["jun_bb_mean_nJy"], jun_bb_row, 2)
                and _matches_rounded(s3d["combined_bb_mean_nJy"], comb_bb_v, 2)
                and _matches_rounded(s3d["feb_ch4_mean_nJy"], feb_ch4_v, 2)
                and _matches_rounded(s3d["jun_ch4_mean_nJy"], jun_ch4_v, 2)
                and _matches_rounded(s3d["combined_ch4_mean_nJy"], comb_ch4_row, 2)
                and _matches_rounded(metrics["alternating_splits"]["split_odd_nJy"], odd_v, 2)
                and _matches_rounded(metrics["alternating_splits"]["split_even_nJy"], evn_v, 2)
                and odd_v >= 90.0 and evn_v >= 90.0
                and feb_ch4_v > 0.0 and jun_ch4_v > 0.0 and comb_bb_v > 0.0
            )
        else:
            g7 = False
    else:
        g7 = False

    # G8: Gate V0 receipts & honest restraint flags
    qs = gv0.get("queries")
    qs_ok = isinstance(qs, list) and len(qs) >= 20 and all(isinstance(q, dict) and q.get("http_status") == 200 for q in qs)
    g8 = bool(
        qs_ok
        and type(gv0.get("n_live_queries")) is int and gv0["n_live_queries"] == len(qs)
        and type(gv0.get("n_http_200")) is int and gv0["n_http_200"] == len(qs)
        and type(gv0.get("prior_two_epoch_jwst_g395h_mk2_spectral_distinction_found")) is bool
        and gv0["prior_two_epoch_jwst_g395h_mk2_spectral_distinction_found"] is False
        and type(restraint.get("nrs2_inconclusive_acknowledged")) is bool and restraint["nrs2_inconclusive_acknowledged"] is True
        and type(restraint.get("no_outer_completeness_or_size_limit_claimed")) is bool and restraint["no_outer_completeness_or_size_limit_claimed"] is True
        and type(exp_out.get("quantitative_completeness_claimed")) is bool and exp_out["quantitative_completeness_claimed"] is False
        and type(exp_out.get("diameter_upper_limit_claimed")) is bool and exp_out["diameter_upper_limit_claimed"] is False
        and type(restraint.get("published_or_pushed")) is bool and restraint["published_or_pushed"] is False
    )

    gates = {
        "G1_two_epoch_nrs1_broadband_and_8of8_positive": g1,
        "G2_astrometric_lock_and_orbit_ellipse": g2,
        "G3_methane_band_contrast_jump_and_excess": g3,
        "G4_methane_gas_exclusion_and_sky_reversal": g4,
        "G5_psf_calspec_lopo_and_156_stellar_nulls": g5,
        "G6_native_injections_throughput_and_spectral_bias": g6,
        "G7_independent_s3d_moffat_and_split_consistency": g7,
        "G8_gate_v0_receipts_and_honest_restraint": g8,
    }
    n_pass = sum(1 for v in gates.values() if v is True)
    n_tot = len(gates)
    failed = [k for k, v in gates.items() if not v]

    if n_pass == n_tot:
        cls, c_l, e_l, dom = "A \u00b7 E2 \u00b7 [PHYS]", "A", "E2", "PHYS"
        status = "CERTIFIED_TWO_EPOCH_MAKEMAKE_MK2_G395H_SPECTRAL_DISTINCTION"
        scope = (
            "Two-epoch spatially resolved JWST NIRSpec IFU G395H (2.90-4.00 um) recovery of MK2 "
            "across Feb 2026 (obs 003) and Jun 2026 (obs 013; 126.50 d, 204.7 deg roll) with "
            "matched-weight continuum excess inside Makemake's 3.18-3.58 um methane band, invariant "
            "to 3.24-3.40 um exclusion and shared-sky reversal. No MK2 methane-gas detection, "
            "no NRS2 detection, and no outer-companion completeness or diameter upper limit are claimed; "
            "composition, albedo, and priority remain provisional."
        )
    elif g1 and g3 and g4:
        cls, c_l, e_l, dom = "B \u00b7 E1 \u00b7 [PHYS]", "B", "E1", "PHYS"
        status = "PARTIAL_CANDIDATE_SECONDARY_GATES_FAILED"
        scope = f"PARTIAL candidate only; failed secondary gates: {', '.join(failed)}."
    else:
        cls, c_l, e_l, dom = "VALIDATION_FAILED", "UNGRADED", "UNGRADED", "PHYS"
        status = "VALIDATION_FAILED"
        scope = f"VALIDATION FAILED: core astrophysical or restraint gates did not pass ({', '.join(failed)})."

    return {
        "scale_version": "1.0",
        "bundle_id": BUNDLE_ID,
        "candidate_id": CANDIDATE_ID,
        "target_system": "(136472) Makemake + S/2015 (136472) 1 (MK2)",
        "classification": cls,
        "class": c_l,
        "evidence": e_l,
        "domain": dom,
        "status": status,
        "machine_revision": MACHINE_REVISION,
        "data_acquisition_revision": DATA_ACQUISITION_REVISION,
        "published_or_pushed": False,
        "n_gates_passed": n_pass,
        "n_gates_total": n_tot,
        "gates": gates,
        "honest_claim_scope": scope,
    }


def _atomic_write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def _load_raw_npz_xz(path):
    """Fast post-validation archive loader (called strictly after validate_frozen_inputs)."""
    from numpy.lib import format as np_format
    with lzma.open(path, "rb") as fz:
        raw_zip = fz.read()
    arrays = {}
    with zipfile.ZipFile(io.BytesIO(raw_zip), "r") as zf:
        for mname in zf.namelist():
            arrays[mname[:-4]] = np_format.read_array(io.BytesIO(zf.read(mname)), allow_pickle=False)
    del raw_zip
    return arrays


def run_compute_stage(data_dir=DATA_DIR, outputs_dir=OUTPUTS_DIR, tables_dir=TABLES_DIR,
                      root_dir=BUNDLE_DIR, tamper_mode="none", save_plot_ctx=True):
    import numpy as np

    if tamper_mode not in VALID_TAMPER_MODES:
        raise ValueError(f"Unknown tamper_mode: {tamper_mode!r}")

    loaded = validate_frozen_inputs(data_dir, keep_archives=False)
    sci_meta = loaded["sci_meta"]
    p330_meta = loaded["p330_meta"]
    s3d_meta = loaded["s3d_meta"]
    orb = loaded["orb"]
    gv0 = loaded["gv0"]
    cs_w, cs_f = loaded["cs_w"], loaded["cs_f"]

    # 1. Orbit & 20,000-draw covariance (UT Horizons vectors)
    orb_res = propagate_mk2_orbit(orb)
    orb_map = orb_res["orb_map"]
    ellipse_map = orb_res["ellipse_map"]

    # 2. Load P330E archive -> build full PSF + strictly fold-separated LOPO suites & 156 stellar nulls -> release!
    p330_d = _load_raw_npz_xz(os.path.join(data_dir, "p330e_stellar_psf_native_binned.npz.xz"))
    w_edges_1 = p330_d["w_edges_nrs1"].copy()
    w_edges_2 = p330_d["w_edges_nrs2"].copy()
    w_mids_1 = 0.5 * (w_edges_1[:-1] + w_edges_1[1:])
    w_mids_2 = 0.5 * (w_edges_2[:-1] + w_edges_2[1:])

    spl1, spl1_lopo, al_p330_1, cs1 = build_p330_psf_suite(p330_d, p330_meta, w_edges_1, cs_w, cs_f, "nrs1")
    lopo1 = run_lopo_and_stellar_nulls(spl1_lopo, al_p330_1, cs1, w_mids_1, "nrs1")
    if tamper_mode == "g5_lopo_lower_bound":
        g_lopo = 0.91999995 / lopo1["cal_ratio_mean"]
        lopo1 = run_lopo_and_stellar_nulls(spl1_lopo, al_p330_1, cs1 / g_lopo, w_mids_1, "nrs1")
    del al_p330_1; gc.collect()
    spl2, spl2_lopo, al_p330_2, cs2 = build_p330_psf_suite(p330_d, p330_meta, w_edges_2, cs_w, cs_f, "nrs2")
    lopo2 = run_lopo_and_stellar_nulls(spl2_lopo, al_p330_2, cs2, w_mids_2, "nrs2")
    del al_p330_2, spl2_lopo, p330_d; gc.collect()
    cal1 = lopo1["cal_ratio_mean"]
    cal2 = lopo2["cal_ratio_mean"]

    # 3. Load Makemake science archive -> align NRS1 & NRS2 -> release raw science archive!
    sci_d = _load_raw_npz_xz(os.path.join(data_dir, "pid9453_makemake_native_binned.npz.xz"))
    al_sci_1 = align_science_exposures(sci_d, sci_meta, spl1, "nrs1", N_NRS1_BINS)
    al_sci_2 = align_science_exposures(sci_d, sci_meta, spl2, "nrs2", N_NRS2_BINS)
    del sci_d; gc.collect()
    al_conf_1 = [x for x in al_sci_1 if x[0]["obs_id"] in ("003", "013")]
    al_conf_2 = [x for x in al_sci_2 if x[0]["obs_id"] in ("003", "013")]
    al_diag_002_1 = [x for x in al_sci_1 if x[0]["obs_id"] == "002"]
    al_diag_001_1 = [x for x in al_sci_1 if x[0]["obs_id"] == "001"]
    del al_sci_1, al_sci_2; gc.collect()

    ang_off = 180.0 if tamper_mode == "rotate_mk2_180" else 0.0

    # 4. Nominal confirming extraction (NRS1 & NRS2) + Sky-reversed NRS1
    nom_1 = extract_exposures(al_conf_1, spl1, orb_map, cal1, N_NRS1_BINS, r_fit=0.80,
                              use_unsub=False, angle_offset_deg=ang_off)
    unsub_1 = extract_exposures(al_conf_1, spl1, orb_map, cal1, N_NRS1_BINS, r_fit=0.80,
                                use_unsub=True, angle_offset_deg=ang_off)
    nom_2 = extract_exposures(al_conf_2, spl2, orb_map, cal2, N_NRS2_BINS, r_fit=0.85,
                              use_unsub=False, angle_offset_deg=ang_off)

    diag_002_1 = extract_exposures(al_diag_002_1, spl1, orb_map, cal1, N_NRS1_BINS, r_fit=0.80)
    diag_001_1 = extract_exposures(al_diag_001_1, spl1, orb_map, cal1, N_NRS1_BINS, r_fit=0.80)
    del al_diag_002_1, al_diag_001_1; gc.collect()

    m_b1 = (w_mids_1 >= 2.90) & (w_mids_1 < 3.18)
    m_b2 = (w_mids_1 >= 3.18) & (w_mids_1 < 3.58)
    m_b3 = (w_mids_1 >= 3.58) & (w_mids_1 <= 4.00)
    m_all = np.ones(N_NRS1_BINS, dtype=bool)
    m_out = m_b1 | m_b3
    m_b2_ex = m_b2 & ~((w_mids_1 >= 3.24) & (w_mids_1 < 3.40))

    if tamper_mode == "scramble_nrs1_wavelengths":
        # True spectral-label permutation: swap the 20 in-band (3.18-3.58 um) companion rows with 20 outside-band rows
        # while keeping Makemake's true wavelength axis intact -> G1 broadband persists while G3 spectral distinction fails directly!
        idx_in = np.where(m_b2)[0]
        idx_out20 = np.where(m_out)[0][:len(idx_in)]
        perm_spec = np.arange(N_NRS1_BINS)
        perm_spec[idx_in] = idx_out20
        perm_spec[idx_out20] = idx_in
        for grp in (nom_1, unsub_1):
            for r in grp:
                r["comp_nJy"] = r["comp_nJy"][perm_spec].copy()
                r["comp_var"] = r["comp_var"][perm_spec].copy()

    # 3-fold strictly fold-separated LOPO stellar PSF library sensitivity (per interval & per visit/mask!)
    lopo_lib_exps = {
        hold_pid: extract_exposures(al_conf_1, spl1_lopo[hold_pid], orb_map, cal1, N_NRS1_BINS, r_fit=0.80, angles_deg=(0,))
        for hold_pid in ("04498", "06606", "07615")
    }

    # 5. Native calibrated-sample companion injections (176 flat + 88 primary-shaped using exact matched-weight excess!)
    inj_nrs1_recs = []
    inj_nrs2_recs = []
    inj_prim_exc_bias = []
    inj_prim_exc_own_raw = []
    fc_base_1, vc_base_1, pc_ivw_base_1, pc_mean_base_1 = combine_exps(nom_1)
    fc_base_2, vc_base_2, _, pc_mean_base_2 = combine_exps(nom_2)
    prim_shape_150 = pc_mean_base_1 * (150.0 / max(float(np.mean(pc_mean_base_1)), 1e-6))

    for ai, ang in enumerate(CTRL_ANGLES_DEG[1:], start=1):
        r_i1 = extract_exposures(al_conf_1, spl1, orb_map, cal1, N_NRS1_BINS, r_fit=0.80,
                                 inject_spec_by_exp=np.full(N_NRS1_BINS, 150.0), inject_ang_deg=ang, angles_deg=(ang,))
        for r_inj, r_base in zip(r_i1, nom_1):
            rec_bb = float(ivw_band(r_inj["comp_nJy"], r_inj["comp_var"], m_all)[0]) - float(ivw_band(r_base["comp_nJy"], r_base["comp_var"], m_all)[ai])
            inj_nrs1_recs.append(rec_bb)
        r_i2 = extract_exposures(al_conf_2, spl2, orb_map, cal2, N_NRS2_BINS, r_fit=0.85,
                                 inject_spec_by_exp=np.full(N_NRS2_BINS, 300.0), inject_ang_deg=ang, angles_deg=(ang,))
        m2_all = np.ones(N_NRS2_BINS, dtype=bool)
        for r_inj, r_base in zip(r_i2, nom_2):
            rec_bb2 = float(ivw_band(r_inj["comp_nJy"], r_inj["comp_var"], m2_all)[0]) - float(ivw_band(r_base["comp_nJy"], r_base["comp_var"], m2_all)[ai])
            inj_nrs2_recs.append(rec_bb2)
        r_ip = extract_exposures(al_conf_1, spl1, orb_map, cal1, N_NRS1_BINS, r_fit=0.80,
                                 inject_spec_by_exp=prim_shape_150, inject_ang_deg=ang, angles_deg=(ang,))
        for r_inj, r_base in zip(r_ip, nom_1):
            # Differential pre-throughput-division response using injected template weights (and separate own-weight check)
            f_in_inj, p_in_inj = ivw_band_matched(r_inj["comp_nJy"], r_inj["comp_var"], pc_mean_base_1, m_b2)
            f_in_bas, p_in_bas = ivw_band_matched(r_base["comp_nJy"][:, ai:ai+1], r_base["comp_var"][:, ai:ai+1], pc_mean_base_1, m_b2)
            f_ou_inj, p_ou_inj = ivw_band_matched(r_inj["comp_nJy"], r_inj["comp_var"], pc_mean_base_1, m_out)
            f_ou_bas, p_ou_bas = ivw_band_matched(r_base["comp_nJy"][:, ai:ai+1], r_base["comp_var"][:, ai:ai+1], pc_mean_base_1, m_out)
            d_b2 = float(f_in_inj[0] - f_in_bas[0])
            d_out = float(f_ou_inj[0] - f_ou_bas[0])
            exc_b = d_b2 - (d_out / float(p_ou_inj[0])) * float(p_in_inj[0])
            inj_prim_exc_bias.append(exc_b)
            e_inj_own = float(f_in_inj[0] - (f_ou_inj[0] / float(p_ou_inj[0])) * float(p_in_inj[0]))
            e_bas_own = float(f_in_bas[0] - (f_ou_bas[0] / float(p_ou_bas[0])) * float(p_in_bas[0]))
            inj_prim_exc_own_raw.append(e_inj_own - e_bas_own)

    nrs1_rec_mean_raw = float(np.mean(inj_nrs1_recs))
    nrs2_rec_mean_raw = float(np.mean(inj_nrs2_recs))
    eta1 = nrs1_rec_mean_raw / 150.0
    eta2 = nrs2_rec_mean_raw / 300.0
    prim_bias_mean = float(np.mean(inj_prim_exc_bias))
    prim_bias_sd = float(np.std(inj_prim_exc_bias, ddof=1))
    prim_bias_own_raw_mean = float(np.mean(inj_prim_exc_own_raw))
    prim_bias_own_raw_sd = float(np.std(inj_prim_exc_own_raw, ddof=1))

    # 6. Principal MK2 interval measurements & matched-weight spectral distinction
    fc_feb_1, vc_feb_1, pc_ivw_feb_1, pc_mean_feb_1 = combine_exps(nom_1, lambda r: r["obs_id"] == "003")
    fc_jun_1, vc_jun_1, pc_ivw_jun_1, pc_mean_jun_1 = combine_exps(nom_1, lambda r: r["obs_id"] == "013")
    fc_comb_1, vc_comb_1, pc_ivw_comb_1, pc_mean_comb_1 = fc_base_1, vc_base_1, pc_ivw_base_1, pc_mean_base_1
    fc_unsub_1, vc_unsub_1, pc_ivw_unsub_1, _ = combine_exps(unsub_1)

    if tamper_mode == "zero_methane_contrast":
        f_o0, p_o0 = ivw_band_matched(fc_comb_1, vc_comb_1, pc_ivw_comb_1, m_out)
        scale_t = float(f_o0[0] / p_o0[0])
        fc_comb_1 = fc_comb_1.copy()
        fc_feb_1 = fc_feb_1.copy()
        fc_jun_1 = fc_jun_1.copy()
        fc_comb_1[m_b2, 0] = scale_t * pc_ivw_comb_1[m_b2, 0] * 1000.0
        fc_feb_1[m_b2, 0] = scale_t * pc_ivw_feb_1[m_b2, 0] * 1000.0
        fc_jun_1[m_b2, 0] = scale_t * pc_ivw_jun_1[m_b2, 0] * 1000.0

    cal_frac_err_1 = lopo1["cal_ratio_sd"] / max(cal1, 1e-6)

    def _lopo_lib_sd_interval(mask, sel=lambda r: True):
        vals = []
        for hold_pid in ("04498", "06606", "07615"):
            fh, vh, _, _ = combine_exps(lopo_lib_exps[hold_pid], sel)
            vals.append(float(ivw_band(fh, vh, mask)[0]) / eta1)
        return float(np.std(vals, ddof=1))

    def _lopo_lib_sd_excess(ch4_mask, out_mask, sel=lambda r: True):
        vals = []
        for hold_pid in ("04498", "06606", "07615"):
            fh, vh, ph_ivw, _ = combine_exps(lopo_lib_exps[hold_pid], sel)
            f_in, p_in = ivw_band_matched(fh, vh, ph_ivw, ch4_mask)
            f_ou, p_ou = ivw_band_matched(fh, vh, ph_ivw, out_mask)
            vals.append(float((f_in[0] - (f_ou[0] / p_ou[0]) * p_in[0]) / eta1))
        return float(np.std(vals, ddof=1))

    def _summarize_interval(mask):
        feb_v, feb_p_nJy = ivw_band_matched(fc_feb_1, vc_feb_1, pc_ivw_feb_1, mask)
        jun_v, jun_p_nJy = ivw_band_matched(fc_jun_1, vc_jun_1, pc_ivw_jun_1, mask)
        cmb_v, cmb_p_nJy = ivw_band_matched(fc_comb_1, vc_comb_1, pc_ivw_comb_1, mask)
        uns_v, _ = ivw_band_matched(fc_unsub_1, vc_unsub_1, pc_ivw_unsub_1, mask)
        feb_v = feb_v / eta1; jun_v = jun_v / eta1; cmb_v = cmb_v / eta1; uns_v = uns_v / eta1
        uns_feb_v = ivw_band(*combine_exps(unsub_1, lambda r: r["obs_id"] == "003")[:2], mask) / eta1
        uns_jun_v = ivw_band(*combine_exps(unsub_1, lambda r: r["obs_id"] == "013")[:2], mask) / eta1

        lib_feb = _lopo_lib_sd_interval(mask, lambda r: r["obs_id"] == "003")
        lib_jun = _lopo_lib_sd_interval(mask, lambda r: r["obs_id"] == "013")
        lib_cmb = _lopo_lib_sd_interval(mask)

        sky_feb = 0.5 * abs(float(uns_feb_v[0] - feb_v[0]))
        sky_jun = 0.5 * abs(float(uns_jun_v[0] - jun_v[0]))
        sky_cmb = 0.5 * abs(float(uns_v[0] - cmb_v[0]))

        feb_sd = float(np.std(feb_v[1:], ddof=1))
        jun_sd = float(np.std(jun_v[1:], ddof=1))
        cmb_sd = float(np.std(cmb_v[1:], ddof=1))
        cal_cmb = cal_frac_err_1 * abs(float(cmb_v[0]))

        feb_err = math.hypot(feb_sd, math.hypot(cal_frac_err_1 * abs(float(feb_v[0])), math.hypot(lib_feb, sky_feb)))
        jun_err = math.hypot(jun_sd, math.hypot(cal_frac_err_1 * abs(float(jun_v[0])), math.hypot(lib_jun, sky_jun)))
        cmb_err = math.hypot(cmb_sd, math.hypot(cal_cmb, math.hypot(lib_cmb, sky_cmb)))
        per_exp = [float(ivw_band(r["comp_nJy"], r["comp_var"], mask)[0]) / eta1 for r in nom_1]

        return {
            "feb_003_nJy": round(float(feb_v[0]), 2),
            "feb_003_err_nJy": round(feb_err, 2),
            "feb_ctrl11_mean_nJy": round(float(np.mean(feb_v[1:])), 2),
            "feb_ctrl11_sd_nJy": round(feb_sd, 2),
            "jun_013_nJy": round(float(jun_v[0]), 2),
            "jun_013_err_nJy": round(jun_err, 2),
            "jun_ctrl11_mean_nJy": round(float(np.mean(jun_v[1:])), 2),
            "jun_ctrl11_sd_nJy": round(jun_sd, 2),
            "combined_nJy": round(float(cmb_v[0]), 2),
            "combined_err_nJy": round(cmb_err, 2),
            "combined_raw_nJy": round(float(cmb_v[0] * eta1), 2),
            "combined_p90_nJy": round(float(cmb_v[3]), 2),
            "combined_m90_nJy": round(float(cmb_v[9]), 2),
            "combined_180_nJy": round(float(cmb_v[6]), 2),
            "combined_ctrl11_mean_nJy": round(float(np.mean(cmb_v[1:])), 2),
            "combined_ctrl11_sd_nJy": round(cmb_sd, 2),
            "combined_ctrl11_max_pos_nJy": round(float(np.max(cmb_v[1:])), 2),
            "lopo_cal_scale_nJy": round(cal_cmb, 2),
            "lopo_psf_library_sd_nJy": round(lib_cmb, 2),
            "sky_reversal_half_shift_nJy": round(sky_cmb, 2),
            "sky_reversed_nJy": round(float(uns_v[0]), 2),
            "makemake_matched_ivw_uJy": round(float(cmb_p_nJy[0]) / 1000.0, 3),
            "makemake_unweighted_uJy": round(float(np.mean(pc_mean_comb_1[mask])), 3),
            "per_exposure_nJy": [round(x, 2) for x in per_exp],
            "n_exposures": len(per_exp),
            "n_confirming_positive": int(sum(1 for x in per_exp if x > 0.0)),
            "_raw": {
                "feb_nJy": float(feb_v[0]), "jun_nJy": float(jun_v[0]), "cmb_nJy": float(cmb_v[0]),
                "feb_sd": feb_sd, "jun_sd": jun_sd, "cmb_sd": cmb_sd,
                "feb_err": feb_err, "jun_err": jun_err, "cmb_err": cmb_err,
                "sky_rev_nJy": float(uns_v[0]),
                "per_exposure_nJy": [float(x) for x in per_exp],
            },
        }

    intervals_full = {
        "2.90_3.18_um": _summarize_interval(m_b1),
        "3.18_3.58_um": _summarize_interval(m_b2),
        "3.58_4.00_um": _summarize_interval(m_b3),
        "2.90_4.00_um": _summarize_interval(m_all),
        "outside_ch4_um": _summarize_interval(m_out),
        "3.18_3.58_excl_3.24_3.40_um": _summarize_interval(m_b2_ex),
    }
    intervals_raw = {k: v.pop("_raw") for k, v in intervals_full.items()}
    intervals = intervals_full

    # NRS2 combined interval (4.22-5.20 um) - FIXED two-visit arithmetic mean for Makemake!
    m2_all = np.ones(N_NRS2_BINS, dtype=bool)
    fc_feb_2, vc_feb_2, pc_ivw_feb_2, pc_mean_feb_2 = combine_exps(nom_2, lambda r: r["obs_id"] == "003")
    fc_jun_2, vc_jun_2, pc_ivw_jun_2, pc_mean_jun_2 = combine_exps(nom_2, lambda r: r["obs_id"] == "013")
    f2_feb = ivw_band(fc_feb_2, vc_feb_2, m2_all) / eta2
    f2_jun = ivw_band(fc_jun_2, vc_jun_2, m2_all) / eta2
    f2_cmb = ivw_band(fc_base_2, vc_base_2, m2_all) / eta2
    nrs2_per_exp = [float(ivw_band(r["comp_nJy"], r["comp_var"], m2_all)[0]) / eta2 for r in nom_2]
    nrs2_summary = {
        "feb_003_nJy": round(float(f2_feb[0]), 2),
        "feb_003_err_nJy": round(float(np.std(f2_feb[1:], ddof=1)), 2),
        "jun_013_nJy": round(float(f2_jun[0]), 2),
        "jun_013_err_nJy": round(float(np.std(f2_jun[1:], ddof=1)), 2),
        "combined_nJy": round(float(f2_cmb[0]), 2),
        "combined_err_nJy": round(float(np.std(f2_cmb[1:], ddof=1)), 2),
        "combined_p90_nJy": round(float(f2_cmb[3]), 2),
        "combined_m90_nJy": round(float(f2_cmb[9]), 2),
        "combined_180_nJy": round(float(f2_cmb[6]), 2),
        "combined_ctrl11_mean_nJy": round(float(np.mean(f2_cmb[1:])), 2),
        "combined_ctrl11_sd_nJy": round(float(np.std(f2_cmb[1:], ddof=1)), 2),
        "combined_ctrl11_max_pos_nJy": round(float(np.max(f2_cmb[1:])), 2),
        "makemake_uJy": round(float(np.mean(pc_mean_base_2)), 3),
        "n_exposures": len(nrs2_per_exp),
        "n_confirming_positive": int(sum(1 for x in nrs2_per_exp if x > 0.0)),
    }

    # Matched-weight spectral excess (exact same IVW on companion & primary across exposures and bins!)
    def _calc_matched_excess(fc, vc, pc_ivw, ch4_mask, out_mask):
        f_ch4, p_ch4 = ivw_band_matched(fc, vc, pc_ivw, ch4_mask)
        f_out, p_out = ivw_band_matched(fc, vc, pc_ivw, out_mask)
        f_ch4 = f_ch4 / eta1; f_out = f_out / eta1
        pred_ch4 = (f_out / p_out) * p_ch4
        exc_vec = f_ch4 - pred_ch4
        c_in_pct = float(f_ch4[0] / p_ch4[0]) * 100.0
        c_ou_pct = float(f_out[0] / p_out[0]) * 100.0
        j_val = c_in_pct / max(c_ou_pct, 1e-9)
        # First-order fixed-primary angular sensitivity SD for contrast jump J across 11 controls
        j_ang_terms = j_val * (f_ch4[1:] / max(abs(float(f_ch4[0])), 1e-9) - f_out[1:] / max(abs(float(f_out[0])), 1e-9))
        return {
            "excess_nJy": float(exc_vec[0]),
            "scaled_pred_nJy": float(pred_ch4[0]),
            "ctrl11_sd_nJy": float(np.std(exc_vec[1:], ddof=1)),
            "ctrl11_mean_nJy": float(np.mean(exc_vec[1:])),
            "ctrl11_max_pos_nJy": float(np.max(exc_vec[1:])),
            "contrast_in_pct": c_in_pct,
            "contrast_out_pct": c_ou_pct,
            "contrast_jump": j_val,
            "contrast_jump_angular_sd": float(np.std(j_ang_terms, ddof=1)),
        }

    ex_feb = _calc_matched_excess(fc_feb_1, vc_feb_1, pc_ivw_feb_1, m_b2, m_out)
    ex_jun = _calc_matched_excess(fc_jun_1, vc_jun_1, pc_ivw_jun_1, m_b2, m_out)
    ex_cmb = _calc_matched_excess(fc_comb_1, vc_comb_1, pc_ivw_comb_1, m_b2, m_out)
    ex_exg = _calc_matched_excess(fc_comb_1, vc_comb_1, pc_ivw_comb_1, m_b2_ex, m_out)
    ex_uns = _calc_matched_excess(fc_unsub_1, vc_unsub_1, pc_ivw_unsub_1, m_b2, m_out)
    ex_uns_feb = _calc_matched_excess(*combine_exps(unsub_1, lambda r: r["obs_id"] == "003")[:3], m_b2, m_out)
    ex_uns_jun = _calc_matched_excess(*combine_exps(unsub_1, lambda r: r["obs_id"] == "013")[:3], m_b2, m_out)
    ex_uns_exg = _calc_matched_excess(fc_unsub_1, vc_unsub_1, pc_ivw_unsub_1, m_b2_ex, m_out)

    lib_exc_feb = _lopo_lib_sd_excess(m_b2, m_out, lambda r: r["obs_id"] == "003")
    lib_exc_jun = _lopo_lib_sd_excess(m_b2, m_out, lambda r: r["obs_id"] == "013")
    lib_exc_cmb = _lopo_lib_sd_excess(m_b2, m_out)
    lib_exc_exg = _lopo_lib_sd_excess(m_b2_ex, m_out)

    sky_exc_feb = 0.5 * abs(ex_uns_feb["excess_nJy"] - ex_feb["excess_nJy"])
    sky_exc_jun = 0.5 * abs(ex_uns_jun["excess_nJy"] - ex_jun["excess_nJy"])
    sky_exc_cmb = 0.5 * abs(ex_uns["excess_nJy"] - ex_cmb["excess_nJy"])
    sky_exc_exg = 0.5 * abs(ex_uns_exg["excess_nJy"] - ex_exg["excess_nJy"])

    # Propagate flux-scale calibration scatter explicitly into excess envelope too!
    cal_exc_feb = cal_frac_err_1 * abs(ex_feb["excess_nJy"])
    cal_exc_jun = cal_frac_err_1 * abs(ex_jun["excess_nJy"])
    cal_exc_cmb = cal_frac_err_1 * abs(ex_cmb["excess_nJy"])
    cal_exc_exg = cal_frac_err_1 * abs(ex_exg["excess_nJy"])

    exc_feb_env = math.hypot(ex_feb["ctrl11_sd_nJy"], math.hypot(cal_exc_feb, math.hypot(lib_exc_feb, sky_exc_feb)))
    exc_jun_env = math.hypot(ex_jun["ctrl11_sd_nJy"], math.hypot(cal_exc_jun, math.hypot(lib_exc_jun, sky_exc_jun)))
    exc_cmb_env = math.hypot(ex_cmb["ctrl11_sd_nJy"], math.hypot(cal_exc_cmb, math.hypot(lib_exc_cmb, sky_exc_cmb)))
    exc_exg_env = math.hypot(ex_exg["ctrl11_sd_nJy"], math.hypot(cal_exc_exg, math.hypot(lib_exc_exg, sky_exc_exg)))
    if tamper_mode == "g3_rounded_envelope_pass":
        exc_cmb_env = 32.586

    # Matched-weight sub-band contrasts (computed unrounded directly from IVW ratios)
    f_b1_0, p_b1_0 = ivw_band_matched(fc_comb_1, vc_comb_1, pc_ivw_comb_1, m_b1)
    f_b3_0, p_b3_0 = ivw_band_matched(fc_comb_1, vc_comb_1, pc_ivw_comb_1, m_b3)
    c_b1 = float((f_b1_0[0] / eta1) / p_b1_0[0]) * 100.0
    c_b3 = float((f_b3_0[0] / eta1) / p_b3_0[0]) * 100.0

    # Robustness: diagonal WLS scale fit on outside bins, 5 alternative masks, splits, June influence & delete-one jackknife!
    w_o = 1.0 / np.maximum(vc_comb_1[m_out, 0], 1e-6)
    p_o_nJy = pc_ivw_comb_1[m_out, 0] * 1000.0
    f_o_nJy = fc_comb_1[m_out, 0] / eta1
    s_wls = float(np.sum(w_o * f_o_nJy * p_o_nJy) / np.sum(w_o * p_o_nJy * p_o_nJy))
    w_i = 1.0 / np.maximum(vc_comb_1[m_b2, 0], 1e-6)
    exc_wls = float(np.sum(w_i * (fc_comb_1[m_b2, 0] / eta1 - s_wls * pc_ivw_comb_1[m_b2, 0] * 1000.0)) / np.sum(w_i))

    alt_mask_rows = []
    for mlbl, wlo, whi in ALT_CH4_MASKS:
        mm_in = (w_mids_1 >= wlo) & (w_mids_1 < whi)
        mm_ou = ~mm_in
        am_res = _calc_matched_excess(fc_comb_1, vc_comb_1, pc_ivw_comb_1, mm_in, mm_ou)
        alt_mask_rows.append({
            "mask_label": mlbl,
            "excess_nJy": round(am_res["excess_nJy"], 2),
            "ctrl11_sd_nJy": round(am_res["ctrl11_sd_nJy"], 2),
            "contrast_jump_factor": round(am_res["contrast_jump"], 3),
        })

    # Alternating splits, June halves, drop June 3+4, and full-precision delete-one jackknife!
    def _eval_subset_raw(sel_fn):
        fs, vs, ps_ivw, _ = combine_exps(nom_1, sel_fn)
        bb_s = float(ivw_band(fs, vs, m_all)[0] / eta1)
        ex_d = _calc_matched_excess(fs, vs, ps_ivw, m_b2, m_out)
        return bb_s, float(ex_d["excess_nJy"]), float(ex_d["contrast_jump"])

    odd_bb_raw, odd_exc_raw, _ = _eval_subset_raw(lambda r: r["exp_num"] in (1, 3))
    evn_bb_raw, evn_exc_raw, _ = _eval_subset_raw(lambda r: r["exp_num"] in (2, 4))
    jun12_bb_raw, jun12_exc_raw, _ = _eval_subset_raw(lambda r: r["obs_id"] == "013" and r["exp_num"] in (1, 2))
    jun34_bb_raw, jun34_exc_raw, _ = _eval_subset_raw(lambda r: r["obs_id"] == "013" and r["exp_num"] in (3, 4))
    no_jun34_bb_raw, no_jun34_exc_raw, _ = _eval_subset_raw(lambda r: not (r["obs_id"] == "013" and r["exp_num"] in (3, 4)))

    odd_bb, odd_exc = round(odd_bb_raw, 2), round(odd_exc_raw, 2)
    evn_bb, evn_exc = round(evn_bb_raw, 2), round(evn_exc_raw, 2)
    jun12_bb, jun12_exc = round(jun12_bb_raw, 2), round(jun12_exc_raw, 2)
    jun34_bb, jun34_exc = round(jun34_bb_raw, 2), round(jun34_exc_raw, 2)
    no_jun34_bb, no_jun34_exc = round(no_jun34_bb_raw, 2), round(no_jun34_exc_raw, 2)

    loo_bbs_raw, loo_excs_raw, loo_js_raw = [], [], []
    for i_drop in range(len(nom_1)):
        sub_k = nom_1[i_drop]["key"]
        lb, le, lj = _eval_subset_raw(lambda r, dk=sub_k: r["key"] != dk)
        loo_bbs_raw.append(lb); loo_excs_raw.append(le); loo_js_raw.append(lj)
    n_jk = len(loo_bbs_raw)
    jk_bb_sd = math.sqrt(((n_jk - 1.0) / n_jk) * float(np.sum((np.array(loo_bbs_raw) - float(np.mean(loo_bbs_raw))) ** 2)))
    jk_exc_sd = math.sqrt(((n_jk - 1.0) / n_jk) * float(np.sum((np.array(loo_excs_raw) - float(np.mean(loo_excs_raw))) ** 2)))
    jk_j_sd = math.sqrt(((n_jk - 1.0) / n_jk) * float(np.sum((np.array(loo_js_raw) - float(np.mean(loo_js_raw))) ** 2)))

    alt_splits = {
        "split_odd_nJy": odd_bb,
        "split_even_nJy": evn_bb,
        "split_odd_excess_nJy": odd_exc,
        "split_even_excess_nJy": evn_exc,
        "jun_first_two_bb_nJy": jun12_bb,
        "jun_first_two_excess_nJy": jun12_exc,
        "jun_last_two_bb_nJy": jun34_bb,
        "jun_last_two_excess_nJy": jun34_exc,
        "drop_jun_3_4_bb_nJy": no_jun34_bb,
        "drop_jun_3_4_excess_nJy": no_jun34_exc,
        "loo_bb_range_nJy": [round(min(loo_bbs_raw), 2), round(max(loo_bbs_raw), 2)],
        "loo_excess_range_nJy": [round(min(loo_excs_raw), 2), round(max(loo_excs_raw), 2)],
        "jackknife_bb_sd_nJy": round(jk_bb_sd, 2),
        "jackknife_excess_sd_nJy": round(jk_exc_sd, 2),
    }

    # 7. Full 55-bin 2D Astrometric Lock Grid (-50..+50 mas step 10 mas) & 3-sigma Orbital Ellipse Test
    offs = np.arange(-50.0, 50.1, 10.0)
    g003 = np.zeros((len(offs), len(offs))); w003 = np.zeros_like(g003)
    g013 = np.zeros((len(offs), len(offs))); w013 = np.zeros_like(g013)
    g_in = np.zeros_like(g003); w_in = np.zeros_like(g003)
    g_ou = np.zeros_like(g003); w_ou = np.zeros_like(g003)
    ell_fluxes = np.zeros(9); ell_w = np.zeros(9)
    for m, b, dv2, dv3, s, _, e in al_conf_1:
        em, nm = orb_map[(m["obs_id"], int(m["exp_num"]))][:2]
        Rinv = np.linalg.inv(np.array([m["rot_dv2v3_to_dE"], m["rot_dv2v3_to_dN"]], dtype=np.float64))
        rad_off = math.radians(ang_off)
        em_t = math.cos(rad_off) * em - math.sin(rad_off) * nm
        nm_t = math.sin(rad_off) * em + math.cos(rad_off) * nm
        pos_grid = [tuple((Rinv @ np.array([(em_t + de) * 1e-3, (nm_t + dn) * 1e-3])).tolist()) for de in offs for dn in offs]
        pts_ell = ellipse_map[(m["obs_id"], int(m["exp_num"]))]
        pos_ell = [tuple((Rinv @ np.array([(math.cos(rad_off)*pe - math.sin(rad_off)*pn) * 1e-3,
                                           (math.sin(rad_off)*pe + math.cos(rad_off)*pn) * 1e-3])).tolist()) for pe, pn in pts_ell]
        all_pos = pos_grid + pos_ell
        cf_g = np.zeros((N_NRS1_BINS, len(all_pos))); cv_g = np.zeros((N_NRS1_BINS, len(all_pos)))
        for bi in range(N_NRS1_BINS):
            mb = (b == bi)
            _, cout = fit_bin_projected(spl1[bi], dv2[mb], dv3[mb], s[mb], e[mb], all_pos, r_fit=0.80)
            for ai, (fnjy, vnjy) in enumerate(cout):
                cf_g[bi, ai] = fnjy / (cal1 * eta1)
                cv_g[bi, ai] = vnjy / ((cal1 * eta1) ** 2)
        iv = 1.0 / np.maximum(cv_g, 1e-6)
        fb = np.sum(iv * cf_g, axis=0) / np.sum(iv, axis=0)
        wb = np.sum(iv, axis=0)
        n_g = len(pos_grid)
        if m["obs_id"] == "003":
            g003 += (wb[:n_g] * fb[:n_g]).reshape(len(offs), len(offs))
            w003 += wb[:n_g].reshape(len(offs), len(offs))
        else:
            g013 += (wb[:n_g] * fb[:n_g]).reshape(len(offs), len(offs))
            w013 += wb[:n_g].reshape(len(offs), len(offs))
        iv_i = iv[m_b2, :n_g]; fb_i = np.sum(iv_i * cf_g[m_b2, :n_g], axis=0) / np.sum(iv_i, axis=0); wb_i = np.sum(iv_i, axis=0)
        iv_o = iv[m_out, :n_g]; fb_o = np.sum(iv_o * cf_g[m_out, :n_g], axis=0) / np.sum(iv_o, axis=0); wb_o = np.sum(iv_o, axis=0)
        g_in += (wb_i * fb_i).reshape(len(offs), len(offs)); w_in += wb_i.reshape(len(offs), len(offs))
        g_ou += (wb_o * fb_o).reshape(len(offs), len(offs)); w_ou += wb_o.reshape(len(offs), len(offs))
        ell_fluxes += wb[n_g:] * fb[n_g:]
        ell_w += wb[n_g:]

    map_003 = g003 / w003
    map_013 = g013 / w013
    map_cmb = (g003 + g013) / (w003 + w013)
    map_in = g_in / w_in
    map_ou = g_ou / w_ou
    ell_vals = (ell_fluxes / ell_w).tolist()
    ie0, in0 = np.unravel_index(int(np.argmax(map_003)), map_003.shape)
    ie1, in1 = np.unravel_index(int(np.argmax(map_013)), map_013.shape)
    iec, inc = np.unravel_index(int(np.argmax(map_cmb)), map_cmb.shape)
    iei, ini = np.unravel_index(int(np.argmax(map_in)), map_in.shape)
    ieo, ino = np.unravel_index(int(np.argmax(map_ou)), map_ou.shape)
    # Map sky-frame visit offsets into detector (dv2, dv3) coordinates at each visit's first exposure
    m_003_1 = next(m for m, *_ in al_conf_1 if m["obs_id"] == "003" and int(m["exp_num"]) == 1)
    m_013_1 = next(m for m, *_ in al_conf_1 if m["obs_id"] == "013" and int(m["exp_num"]) == 1)
    Rinv_003 = np.linalg.inv(np.array([m_003_1["rot_dv2v3_to_dE"], m_003_1["rot_dv2v3_to_dN"]], dtype=np.float64))
    Rinv_013 = np.linalg.inv(np.array([m_013_1["rot_dv2v3_to_dE"], m_013_1["rot_dv2v3_to_dN"]], dtype=np.float64))
    det_feb_mas = (Rinv_003 @ np.array([float(offs[ie0]), float(offs[in0])])).tolist()
    det_jun_mas = (Rinv_013 @ np.array([float(offs[ie1]), float(offs[in1])])).tolist()

    astrom = {
        "n_bins_used": N_NRS1_BINS,
        "grid_step_mas": 10.0,
        "grid_half_width_mas": 50.0,
        "feb_peak_dE_mas": float(offs[ie0]), "feb_peak_dN_mas": float(offs[in0]),
        "feb_peak_offset_mas": round(math.hypot(float(offs[ie0]), float(offs[in0])), 2),
        "feb_peak_detector_dv2v3_mas": [round(float(det_feb_mas[0]), 2), round(float(det_feb_mas[1]), 2)],
        "jun_peak_dE_mas": float(offs[ie1]), "jun_peak_dN_mas": float(offs[in1]),
        "jun_peak_offset_mas": round(math.hypot(float(offs[ie1]), float(offs[in1])), 2),
        "jun_peak_detector_dv2v3_mas": [round(float(det_jun_mas[0]), 2), round(float(det_jun_mas[1]), 2)],
        "combined_peak_dE_mas": float(offs[iec]), "combined_peak_dN_mas": float(offs[inc]),
        "combined_peak_offset_mas": round(math.hypot(float(offs[iec]), float(offs[inc])), 2),
        "inband_ch4_peak_dE_mas": float(offs[iei]), "inband_ch4_peak_dN_mas": float(offs[ini]),
        "outside_band_peak_dE_mas": float(offs[ieo]), "outside_band_peak_dN_mas": float(offs[ino]),
        "ellipse_3sig_min_nJy": round(float(min(ell_vals)), 2),
        "ellipse_3sig_max_nJy": round(float(max(ell_vals)), 2),
    }

    # 8. 11-bin (0.10 um) matched-weight spectrum table for Fig 2 & CSV
    spec_11_rows = []
    scale_mk_global = ex_cmb["contrast_out_pct"] / 100.0
    for k11 in range(11):
        w0 = round(2.90 + 0.10 * k11, 2)
        w1 = round(w0 + 0.10, 2)
        bm = (w_mids_1 >= w0) & (w_mids_1 < w1 + 1e-6)
        f_f, _ = ivw_band_matched(fc_feb_1, vc_feb_1, pc_ivw_feb_1, bm)
        f_j, _ = ivw_band_matched(fc_jun_1, vc_jun_1, pc_ivw_jun_1, bm)
        f_c, p_c_nJy = ivw_band_matched(fc_comb_1, vc_comb_1, pc_ivw_comb_1, bm)
        f_u, _ = ivw_band_matched(fc_unsub_1, vc_unsub_1, pc_ivw_unsub_1, bm)
        f_f /= eta1; f_j /= eta1; f_c /= eta1; f_u /= eta1
        mk_u = float(p_c_nJy[0]) / 1000.0
        spec_11_rows.append({
            "w_lo_um": w0, "w_hi_um": w1, "w_mid_um": round(0.5 * (w0 + w1), 3),
            "makemake_uJy": round(mk_u, 3),
            "scaled_makemake_nJy": round(float(p_c_nJy[0]) * scale_mk_global, 2),
            "mk2_feb_nJy": round(float(f_f[0]), 2),
            "mk2_jun_nJy": round(float(f_j[0]), 2),
            "mk2_comb_nJy": round(float(f_c[0]), 2),
            "mk2_comb_err_nJy": round(float(np.std(f_c[1:], ddof=1)), 2),
            "mk2_sky_rev_nJy": round(float(f_u[0]), 2),
            "ctrl11_mean_nJy": round(float(np.mean(f_c[1:])), 2),
            "contrast_pct": round(float(f_c[0]) / float(p_c_nJy[0]) * 100.0, 3),
        })

    # 9. Independent Moffat S3D cube cross-check + 2D residual stamps (physical wavelength masks!)
    s3d_d = _load_raw_npz_xz(os.path.join(data_dir, "pid9453_confirming_s3d_cutouts.npz.xz"))
    s3d_res = run_s3d_moffat_crosscheck(s3d_d, s3d_meta, orb_map)
    s3d_raw = s3d_res.pop("_raw")
    del s3d_d; gc.collect()

    # 10. Diagnostic obs 002 & obs 001 summaries
    diag_visits = {
        "obs_002_unsuccessful": [
            {
                "exp_num": r["exp_num"],
                "makemake_bb_uJy": round(float(np.mean(r["prim_uJy"])), 3),
                "mk2_bb_nJy": round(float(ivw_band(r["comp_nJy"], r["comp_var"], m_all)[0] / eta1), 2),
            }
            for r in diag_002_1
        ],
        "obs_001_close_sep": [
            {
                "exp_num": r["exp_num"],
                "sep_mas": round(orb_map[("001", r["exp_num"])][2], 2),
                "makemake_bb_uJy": round(float(np.mean(r["prim_uJy"])), 3),
                "mk2_bb_nJy": round(float(ivw_band(r["comp_nJy"], r["comp_var"], m_all)[0] / eta1), 2),
            }
            for r in diag_001_1
        ],
    }

    # 11. Uncalibrated exploratory outer-field note (not a certification gate; skipped during tamper tests for speed)
    if tamper_mode == "none":
        outer_note = run_exploratory_outer_field_note(
            al_conf_1, spl1, cal1, al_conf_2, spl2, cal2,
            orb_res["dist_mean_au"], orb_res["epoch_separation_days"],
        )
    else:
        outer_note = {
            "exploratory_uncalibrated_only": True,
            "quantitative_completeness_claimed": False,
            "diameter_upper_limit_claimed": False,
            "skipped_under_tamper_mode": tamper_mode,
        }

    rate_chks = sci_meta["sky_rate_calibration_checks"]
    n_rate_ok = sum(1 for rc in rate_chks if abs(rc["ratio_median"] - 1.0) <= 1e-3 and abs(rc["ratio_p16"] - 1.0) <= 1e-3 and abs(rc["ratio_p84"] - 1.0) <= 1e-3)
    max_rate_dev = max(max(abs(rc["ratio_median"] - 1.0), abs(rc["ratio_p16"] - 1.0), abs(rc["ratio_p84"] - 1.0)) for rc in rate_chks)

    pa_003 = float(next(m["pa_aper"] for m in sci_meta["exposures"] if m["obs_id"] == "003" and m["detector"] == "nrs1"))
    pa_013 = float(next(m["pa_aper"] for m in sci_meta["exposures"] if m["obs_id"] == "013" and m["detector"] == "nrs1"))

    # Complete 15-exposure Table 1 export (all 8 confirming + 7 diagnostic MK2 and primary fluxes!)
    nrs1_lookup = {(r["obs_id"], r["exp_num"]): r for r in nom_1 + diag_002_1 + diag_001_1}
    all_15_table1_rows = []
    for er in orb_res["ephemeris_rows"]:
        r = nrs1_lookup[(er["obs_id"], er["exp_num"])]
        f_bb_e = float(ivw_band(r["comp_nJy"], r["comp_var"], m_all)[0] / eta1)
        m_bb_e = float(np.mean(r["prim_uJy"]))
        all_15_table1_rows.append({
            "obs_id": er["obs_id"],
            "exp_num": int(er["exp_num"]),
            "visit_status": er["visit_status"],
            "expmid_mjd_utc": er["expmid_mjd_utc"],
            "east_mas": er["east_mas"],
            "north_mas": er["north_mas"],
            "sep_mas": er["sep_mas"],
            "pa_deg": er["pa_deg"],
            "sigma_east_mas": er["sigma_east_mas"],
            "sigma_north_mas": er["sigma_north_mas"],
            "mk2_nrs1_bb_nJy": round(f_bb_e, 2),
            "makemake_nrs1_bb_uJy": round(m_bb_e, 3),
        })

    metrics = {
        "bundle_id": BUNDLE_ID,
        "candidate_id": CANDIDATE_ID,
        "machine_revision": MACHINE_REVISION,
        "data_acquisition_revision": DATA_ACQUISITION_REVISION,
        "archive_summary": {
            "n_upstream_products": loaded["prov"]["n_upstream_products"],
            "total_native_nrs1_samples_pre_clip": sci_meta["total_native_nrs1"],
            "total_native_nrs2_samples_pre_clip": sci_meta["total_native_nrs2"],
            "total_native_samples_pre_clip": sci_meta["total_native_nrs1"] + sci_meta["total_native_nrs2"],
            "total_compressed_groups": sci_meta["total_groups_compressed"],
            "max_gwcs_wavelength_diff_um": sci_meta["max_gwcs_wavelength_diff_um"],
            "confirming_epoch_separation_days": orb_res["epoch_separation_days"],
            "pa_aper_feb_003_deg": round(pa_003, 3),
            "pa_aper_jun_013_deg": round(pa_013, 3),
            "pa_aper_roll_rotation_deg": round((pa_013 - pa_003) % 360.0, 3),
            "horizons_time_type": orb["horizons_time_type"],
            "ut_vs_tdb_max_mk2_proj_shift_mas": orb["clock_convention_audit"]["max_mk2_relative_projection_shift_ut_vs_tdb_mas"],
        },
        "orbit_summary": {
            "period_days": round(float(orb["orbit_param_values"][0]), 8),
            "period_sigma_days": round(float(orb["orbit_param_sigma"][0]), 8),
            "a_km": round(float(orb["orbit_param_values"][1]), 2),
            "a_sigma_km": round(float(orb["orbit_param_sigma"][1]), 2),
            "mc_draws": ORBIT_MC_DRAWS,
            "ephemerides": orb_res["ephemeris_rows"],
        },
        "all_15_exposures_table1": all_15_table1_rows,
        "psf_calibration_and_nulls": {
            "lopo_strict_fold_separated": True,
            "nrs1_lopo_cal_ratio": round(cal1, 5),
            "nrs1_lopo_cal_sd": round(lopo1["cal_ratio_sd"], 5),
            "nrs2_lopo_cal_ratio": round(cal2, 5),
            "nrs2_lopo_cal_sd": round(lopo2["cal_ratio_sd"], 5),
            "n_stellar_null_positions": lopo1["n_stellar_null_positions"],
            "stellar_null_bb_max_pos_pct": round(lopo1["stellar_null_bb_max_pos_pct"], 5),
            "stellar_null_ch4_max_pos_pct": round(lopo1["stellar_null_ch4_max_pos_pct"], 5),
            "lopo_per_exposure_nrs1": lopo1["per_exposure"],
            "lopo_per_exposure_nrs2": lopo2["per_exposure"],
        },
        "mk2_nrs1_intervals": intervals,
        "mk2_nrs2_4p22_5p20_um": nrs2_summary,
        "alternating_splits": alt_splits,
        "astrometric_lock": astrom,
        "physical_distinction": {
            "estimator": "matched_inverse_variance_weights_on_both_mk2_and_makemake",
            "contrast_2.90_3.18_pct": round(c_b1, 4),
            "contrast_3.18_3.58_pct": round(ex_cmb["contrast_in_pct"], 4),
            "contrast_3.58_4.00_pct": round(c_b3, 4),
            "contrast_outside_ch4_pct": round(ex_cmb["contrast_out_pct"], 4),
            "contrast_jump_factor": round(ex_cmb["contrast_jump"], 3),
            "contrast_jump_angular_sd": round(ex_cmb["contrast_jump_angular_sd"], 3),
            "contrast_jump_jackknife_sd": round(jk_j_sd, 3),
            "contrast_jump_loo_range": [round(min(loo_js_raw), 3), round(max(loo_js_raw), 3)],
            "scaled_makemake_pred_ch4_nJy": round(ex_cmb["scaled_pred_nJy"], 2),
            "contrast_feb_ch4_pct": round(ex_feb["contrast_in_pct"], 4),
            "contrast_feb_outside_pct": round(ex_feb["contrast_out_pct"], 4),
            "contrast_jun_ch4_pct": round(ex_jun["contrast_in_pct"], 4),
            "contrast_jun_outside_pct": round(ex_jun["contrast_out_pct"], 4),
            "excess_feb_nJy": round(ex_feb["excess_nJy"], 2),
            "excess_feb_err_nJy": round(exc_feb_env, 2),
            "excess_feb_ctrl11_sd_nJy": round(ex_feb["ctrl11_sd_nJy"], 2),
            "excess_jun_nJy": round(ex_jun["excess_nJy"], 2),
            "excess_jun_err_nJy": round(exc_jun_env, 2),
            "excess_jun_ctrl11_sd_nJy": round(ex_jun["ctrl11_sd_nJy"], 2),
            "excess_combined_nJy": round(ex_cmb["excess_nJy"], 2),
            "excess_combined_err_nJy": round(exc_cmb_env, 2),
            "excess_ctrl11_mean_nJy": round(ex_cmb["ctrl11_mean_nJy"], 2),
            "excess_ctrl11_sd_nJy": round(ex_cmb["ctrl11_sd_nJy"], 2),
            "excess_ctrl11_max_pos_nJy": round(ex_cmb["ctrl11_max_pos_nJy"], 2),
            "excess_lopo_cal_scale_nJy": round(cal_exc_cmb, 2),
            "excess_lopo_psf_library_sd_nJy": round(lib_exc_cmb, 2),
            "excess_sky_reversal_half_shift_nJy": round(sky_exc_cmb, 2),
            "excess_excl_3p24_3p40_nJy": round(ex_exg["excess_nJy"], 2),
            "excess_excl_3p24_3p40_err_nJy": round(exc_exg_env, 2),
            "excess_excl_3p24_3p40_ctrl11_sd_nJy": round(ex_exg["ctrl11_sd_nJy"], 2),
            "excess_wls_outside_scale_nJy": round(exc_wls, 2),
            "alternative_ch4_masks": alt_mask_rows,
        },
        "shared_sky_verification": {
            "rate_ratio_definition": "A/B = [sci_cal / (sci_rate - bck_rate)] / [bck_cal / bck_rate]",
            "n_rate_checks_unit_verified": n_rate_ok,
            "max_abs_deviation_from_unity": round(float(max_rate_dev), 8),
            "rate_checks": rate_chks,
            "sky_subtracted_bb_nJy": intervals["2.90_4.00_um"]["combined_nJy"],
            "sky_reversed_bb_nJy": intervals["2.90_4.00_um"]["sky_reversed_nJy"],
            "sky_subtracted_excess_nJy": round(ex_cmb["excess_nJy"], 2),
            "sky_reversed_excess_nJy": round(ex_uns["excess_nJy"], 2),
            "sky_reversed_excess_err_nJy": round(ex_uns["ctrl11_sd_nJy"], 2),
        },
        "native_injections": {
            "scope_note": "Injected into aligned native binned detector rows before renewed outlier clipping and primary refitting using the extraction PSF; 11 angles on the 8 confirming exposures (not 88 independent skies). Primary-shaped bias is the pre-throughput-division differential response delta_F_in - delta_F_out*(P_in/P_out) using injected weights (separate own-weight response also recorded).",
            "n_flat_injections_total": len(inj_nrs1_recs) + len(inj_nrs2_recs),
            "n_nrs1_flat": len(inj_nrs1_recs),
            "nrs1_planted_nJy": 150.0,
            "nrs1_recovered_mean_nJy": round(nrs1_rec_mean_raw, 2),
            "nrs1_recovered_mean_exact_nJy": float(nrs1_rec_mean_raw),
            "nrs1_recovered_sd_nJy": round(float(np.std(inj_nrs1_recs, ddof=1)), 2),
            "nrs1_throughput": round(eta1, 5),
            "n_nrs2_flat": len(inj_nrs2_recs),
            "nrs2_planted_nJy": 300.0,
            "nrs2_recovered_mean_nJy": round(nrs2_rec_mean_raw, 2),
            "nrs2_recovered_mean_exact_nJy": float(nrs2_rec_mean_raw),
            "nrs2_recovered_sd_nJy": round(float(np.std(inj_nrs2_recs, ddof=1)), 2),
            "nrs2_throughput": round(eta2, 5),
            "n_primary_shaped_injections": len(inj_prim_exc_bias),
            "primary_shaped_excess_bias_nJy": round(prim_bias_mean, 2),
            "primary_shaped_excess_bias_sd_nJy": round(prim_bias_sd, 2),
            "primary_shaped_own_weights_raw_nJy": round(prim_bias_own_raw_mean, 3),
            "primary_shaped_own_weights_raw_sd_nJy": round(prim_bias_own_raw_sd, 3),
            "primary_shaped_own_weights_tcorr_nJy": round(prim_bias_own_raw_mean / eta1, 3),
            "primary_shaped_own_weights_tcorr_sd_nJy": round(prim_bias_own_raw_sd / eta1, 3),
        },
        "s3d_moffat_crosscheck": {k: v for k, v in s3d_res.items() if not k.startswith("stamp_")},
        "diagnostic_excluded_visits": diag_visits,
        "exploratory_outer_field_note": outer_note,
        "mk2_11bin_spectrum": spec_11_rows,
        "scientific_restraint": {
            "no_mk2_methane_gas_claimed": (tamper_mode != "inject_fake_gas_claim"),
            "nrs2_inconclusive_acknowledged": True,
            "no_outer_completeness_or_size_limit_claimed": True,
            "no_gaussian_tail_from_11_controls_claimed": True,
            "published_or_pushed": False,
        },
    }

    raw_unrounded = {
        "bb_feb_nJy": intervals_raw["2.90_4.00_um"]["feb_nJy"],
        "bb_jun_nJy": intervals_raw["2.90_4.00_um"]["jun_nJy"],
        "bb_cmb_nJy": intervals_raw["2.90_4.00_um"]["cmb_nJy"],
        "bb_feb_sd": intervals_raw["2.90_4.00_um"]["feb_sd"],
        "bb_jun_sd": intervals_raw["2.90_4.00_um"]["jun_sd"],
        "bb_cmb_sd": intervals_raw["2.90_4.00_um"]["cmb_sd"],
        "bb_feb_err": intervals_raw["2.90_4.00_um"]["feb_err"],
        "bb_jun_err": intervals_raw["2.90_4.00_um"]["jun_err"],
        "bb_cmb_err": intervals_raw["2.90_4.00_um"]["cmb_err"],
        "bb_per_exp_nJy": intervals_raw["2.90_4.00_um"]["per_exposure_nJy"],
        "ch4_cmb_nJy": intervals_raw["3.18_3.58_um"]["cmb_nJy"],
        "ch4_feb_sd": intervals_raw["3.18_3.58_um"]["feb_sd"],
        "ch4_jun_sd": intervals_raw["3.18_3.58_um"]["jun_sd"],
        "ch4_cmb_sd": intervals_raw["3.18_3.58_um"]["cmb_sd"],
        "ch4_feb_err": intervals_raw["3.18_3.58_um"]["feb_err"],
        "ch4_jun_err": intervals_raw["3.18_3.58_um"]["jun_err"],
        "ch4_cmb_err": intervals_raw["3.18_3.58_um"]["cmb_err"],
        "ch4_per_exp_nJy": intervals_raw["3.18_3.58_um"]["per_exposure_nJy"],
        "ell_min_nJy": float(min(ell_vals)),
        "ell_max_nJy": float(max(ell_vals)),
        "contrast_jump": float(ex_cmb["contrast_jump"]),
        "excess_cmb_nJy": float(ex_cmb["excess_nJy"]),
        "excess_cmb_env": float(exc_cmb_env),
        "excess_feb_nJy": float(ex_feb["excess_nJy"]),
        "excess_jun_nJy": float(ex_jun["excess_nJy"]),
        "excess_exg_nJy": float(ex_exg["excess_nJy"]),
        "excess_exg_env": float(exc_exg_env),
        "sky_rev_bb_nJy": intervals_raw["2.90_4.00_um"]["sky_rev_nJy"],
        "sky_rev_exc_nJy": float(ex_uns["excess_nJy"]),
        "cal1": float(cal1),
        "cal2": float(cal2),
        "stellar_null_bb_max_pos_pct": float(lopo1["stellar_null_bb_max_pos_pct"]),
        "stellar_null_ch4_max_pos_pct": float(lopo1["stellar_null_ch4_max_pos_pct"]),
        "nrs1_rec_mean_raw": nrs1_rec_mean_raw,
        "nrs2_rec_mean_raw": nrs2_rec_mean_raw,
        "eta1": float(eta1),
        "eta2": float(eta2),
        "prim_bias_mean": float(prim_bias_mean),
        "odd_bb_raw": float(odd_bb_raw),
        "evn_bb_raw": float(evn_bb_raw),
        "s3d_feb_ch4_raw": float(s3d_raw["feb_ch4"]),
        "s3d_jun_ch4_raw": float(s3d_raw["jun_ch4"]),
        "s3d_comb_bb_raw": float(s3d_raw["comb_bb"]),
    }

    verdict = classify_scale_v1(metrics, gv0, raw_unrounded=raw_unrounded)
    metrics["verdict_summary"] = {
        "classification": verdict["classification"],
        "status": verdict["status"],
        "n_gates_passed": verdict["n_gates_passed"],
        "n_gates_total": verdict["n_gates_total"],
    }

    os.makedirs(outputs_dir, exist_ok=True)
    os.makedirs(tables_dir, exist_ok=True)
    v_txt = json.dumps(verdict, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
    _atomic_write_text(os.path.join(root_dir, "VERDICT.json"), v_txt)
    _atomic_write_text(os.path.join(outputs_dir, "VERDICT.json"), v_txt)
    _atomic_write_text(
        os.path.join(outputs_dir, "verified_metrics.json"),
        json.dumps(metrics, indent=2, ensure_ascii=True, allow_nan=False) + "\n",
    )

    # Table 1: Ephemerides (UT) & Per-Exposure MK2 Fluxes (exact match to all_15_exposures_table1!)
    t1_lines = ["obs_id,exp_num,visit_status,expmid_mjd_utc,east_mas,north_mas,sep_mas,pa_deg,sigma_east_mas,sigma_north_mas,mk2_nrs1_bb_nJy,makemake_nrs1_bb_uJy"]
    for tr in all_15_table1_rows:
        t1_lines.append(
            f"{tr['obs_id']},{tr['exp_num']},{tr['visit_status']},{tr['expmid_mjd_utc']:.7f},"
            f"{tr['east_mas']:.3f},{tr['north_mas']:.3f},{tr['sep_mas']:.3f},{tr['pa_deg']:.3f},"
            f"{tr['sigma_east_mas']:.3f},{tr['sigma_north_mas']:.3f},{tr['mk2_nrs1_bb_nJy']:.2f},{tr['makemake_nrs1_bb_uJy']:.3f}"
        )
    _atomic_write_text(os.path.join(tables_dir, "table1_ephemerides_and_exposures.csv"), "\n".join(t1_lines) + "\n")

    # Table 2: MK2 11-Bin Matched-Weight NRS1 Spectrum (2.90-4.00 um)
    t2_cols = ["w_lo_um", "w_hi_um", "w_mid_um", "makemake_uJy", "scaled_makemake_nJy",
               "mk2_feb_nJy", "mk2_jun_nJy", "mk2_comb_nJy", "mk2_comb_err_nJy",
               "mk2_sky_rev_nJy", "ctrl11_mean_nJy", "contrast_pct"]
    t2_lines = [",".join(t2_cols)]
    for sr in spec_11_rows:
        t2_lines.append(
            f"{sr['w_lo_um']:.2f},{sr['w_hi_um']:.2f},{sr['w_mid_um']:.3f},{sr['makemake_uJy']:.3f},"
            f"{sr['scaled_makemake_nJy']:.2f},{sr['mk2_feb_nJy']:.2f},{sr['mk2_jun_nJy']:.2f},"
            f"{sr['mk2_comb_nJy']:.2f},{sr['mk2_comb_err_nJy']:.2f},{sr['mk2_sky_rev_nJy']:.2f},"
            f"{sr['ctrl11_mean_nJy']:.2f},{sr['contrast_pct']:.3f}"
        )
    _atomic_write_text(os.path.join(tables_dir, "table2_mk2_11bin_spectrum.csv"), "\n".join(t2_lines) + "\n")

    # Table 3: MK2 Principal Spectral Intervals & Matched Nulls ONLY (explicit per-row estimator & error definition!)
    t3_lines = ["detector,interval_label,feb_003_nJy,jun_013_nJy,combined_nJy,combined_unc_nJy,error_definition,ctrl11_mean_nJy,ctrl11_sd_nJy,ctrl11_max_pos_nJy,makemake_uJy,primary_estimator,n_exposures,n_pos_exposures"]
    for key_lbl, nice in (
        ("2.90_3.18_um", "2.90-3.18_um"),
        ("3.18_3.58_um", "3.18-3.58_um_ch4"),
        ("3.58_4.00_um", "3.58-4.00_um"),
        ("2.90_4.00_um", "2.90-4.00_um_bb"),
        ("3.18_3.58_excl_3.24_3.40_um", "3.18-3.58_excl_3.24-3.40_um"),
    ):
        ivd = intervals[key_lbl]
        t3_lines.append(
            f"nrs1,{nice},{ivd['feb_003_nJy']:.2f},{ivd['jun_013_nJy']:.2f},"
            f"{ivd['combined_nJy']:.2f},{ivd['combined_err_nJy']:.2f},quadrature_sensitivity_envelope,"
            f"{ivd['combined_ctrl11_mean_nJy']:.2f},{ivd['combined_ctrl11_sd_nJy']:.2f},"
            f"{ivd['combined_ctrl11_max_pos_nJy']:.2f},{ivd['makemake_matched_ivw_uJy']:.3f},matched_ivw,"
            f"{ivd['n_exposures']},{ivd['n_confirming_positive']}"
        )
    t3_lines.append(
        f"nrs2,4.22-5.20_um_inconclusive,{nrs2_summary['feb_003_nJy']:.2f},{nrs2_summary['jun_013_nJy']:.2f},"
        f"{nrs2_summary['combined_nJy']:.2f},{nrs2_summary['combined_err_nJy']:.2f},ctrl11_sd_only,"
        f"{nrs2_summary['combined_ctrl11_mean_nJy']:.2f},{nrs2_summary['combined_ctrl11_sd_nJy']:.2f},"
        f"{nrs2_summary['combined_ctrl11_max_pos_nJy']:.2f},{nrs2_summary['makemake_uJy']:.3f},two_visit_arithmetic_mean,"
        f"{nrs2_summary['n_exposures']},{nrs2_summary['n_confirming_positive']}"
    )
    _atomic_write_text(os.path.join(tables_dir, "table3_mk2_intervals_and_nulls.csv"), "\n".join(t3_lines) + "\n")

    # Table 4: Robustness, Exposure Influence & Uncalibrated Exploratory Outer-Field Non-Detection Note (strict single-unit rows!)
    t4_lines = ["test_group,test_label,units,primary_value,secondary_value,notes"]
    t4_lines.append(f"spectral_robustness,matched_ivw_excess,nJy,{ex_cmb['excess_nJy']:.2f},{ex_cmb['ctrl11_sd_nJy']:.2f},primary=matched_excess_secondary=11ctrl_sd")
    t4_lines.append(f"spectral_robustness,diagonal_wls_outside_scale,nJy,{exc_wls:.2f},{ex_cmb['excess_nJy']:.2f},primary=wls_excess_secondary=matched_ivw_excess")
    t4_lines.append(f"spectral_robustness,matched_contrast_jump_J,dimensionless,{ex_cmb['contrast_jump']:.3f},{ex_cmb['contrast_jump_angular_sd']:.3f},primary=matched_J_secondary=first_order_angular_sd_jk_sd_{jk_j_sd:.3f}")
    for am in alt_mask_rows:
        t4_lines.append(f"alt_ch4_mask,{am['mask_label']},nJy,{am['excess_nJy']:.2f},{am['ctrl11_sd_nJy']:.2f},primary=matched_excess_secondary=11ctrl_sd")
    t4_lines.append(f"exposure_influence,odd_exposures_1_3,nJy,{odd_bb:.2f},{odd_exc:.2f},primary=bb_secondary=matched_excess")
    t4_lines.append(f"exposure_influence,even_exposures_2_4,nJy,{evn_bb:.2f},{evn_exc:.2f},primary=bb_secondary=matched_excess")
    t4_lines.append(f"exposure_influence,jun_first_two_dithers,nJy,{jun12_bb:.2f},{jun12_exc:.2f},primary=bb_secondary=matched_excess")
    t4_lines.append(f"exposure_influence,jun_last_two_dithers,nJy,{jun34_bb:.2f},{jun34_exc:.2f},primary=bb_secondary=matched_excess")
    t4_lines.append(f"exposure_influence,drop_jun_3_and_4,nJy,{no_jun34_bb:.2f},{no_jun34_exc:.2f},primary=bb_secondary=matched_excess")
    t4_lines.append(f"exposure_influence,delete_one_jackknife_sd,nJy,{jk_bb_sd:.2f},{jk_exc_sd:.2f},primary=bb_jk_sd_secondary=excess_jk_sd")
    t4_lines.append(f"s3d_crosscheck,moffat_ch4_feb_vs_jun,nJy,{s3d_res['feb_ch4_mean_nJy']:.2f},{s3d_res['jun_ch4_mean_nJy']:.2f},primary=feb_mean_secondary=jun_mean_corroborative_only")
    if tamper_mode == "none":
        for det_l in ("nrs1", "nrs2"):
            od = outer_note[det_l]
            for ak in ("0.50_0.75", "0.75_1.00", "1.00_1.25"):
                t4_lines.append(
                    f"exploratory_outer_uncalibrated,{det_l}_{ak}_arcsec,sn_ratio,{od['annulus_max_sn'][ak]:.3f},{od['unconfirmed_single_epoch_jun_peak']['sn']:.2f},primary=annulus_max_min_two_epoch_sn_secondary=field_wide_0.50_1.25_unconfirmed_jun_peak_no_completeness_claimed"
                )
    _atomic_write_text(os.path.join(tables_dir, "table4_robustness_and_exploratory_outer.csv"), "\n".join(t4_lines) + "\n")

    plot_ctx_path = None
    if save_plot_ctx:
        fd, plot_ctx_path = tempfile.mkstemp(prefix="mk2_v3_plot_ctx_", suffix=".json")
        os.close(fd)
        plot_ctx = {
            "metrics": metrics,
            "verdict": verdict,
            "loo_excess_range_raw": [float(min(loo_excs_raw)), float(max(loo_excs_raw))],
            "stamp_feb_003_ch4": s3d_res["stamp_feb_003_ch4"],
            "stamp_jun_013_ch4": s3d_res["stamp_jun_013_ch4"],
            "track_curves": orb_res["track_curves"],
            "ctrl_ring_bb_feb": (ivw_band(fc_feb_1, vc_feb_1, m_all) / eta1).tolist(),
            "ctrl_ring_bb_jun": (ivw_band(fc_jun_1, vc_jun_1, m_all) / eta1).tolist(),
            "ctrl_ring_bb_comb": (ivw_band(fc_comb_1, vc_comb_1, m_all) / eta1).tolist(),
            "ctrl_ring_bb_unsub": (ivw_band(fc_unsub_1, vc_unsub_1, m_all) / eta1).tolist(),
            "stellar_null_bb_pct": lopo1["stellar_null_bb_pct"],
            "stellar_null_ch4_pct": lopo1["stellar_null_ch4_pct"],
            "inj_nrs1_recs": [round(float(x), 2) for x in inj_nrs1_recs],
            "inj_nrs2_recs": [round(float(x), 2) for x in inj_nrs2_recs],
            "inj_prim_exc_bias": [round(float(x), 2) for x in inj_prim_exc_bias],
        }
        _atomic_write_text(plot_ctx_path, json.dumps(plot_ctx, ensure_ascii=True, allow_nan=False))

    return metrics, verdict, plot_ctx_path


# ---------------------------------------------------------------------------
# Stage 2: Crisp 300-DPI Publication Figures (Zero Overlap, Unambiguous Labels)
# ---------------------------------------------------------------------------

def run_plot_stage(plot_ctx_path, figures_dir=FIGURES_DIR):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    import numpy as np

    ctx = load_strict_json(plot_ctx_path)
    m = ctx["metrics"]
    os.makedirs(figures_dir, exist_ok=True)

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 10.2,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.3,
        "xtick.labelsize": 8.4,
        "ytick.labelsize": 8.4,
        "legend.fontsize": 8.0,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.dpi": 300,
    })

    png_meta = {"Software": "Claudestronomy2-Makemake-MK2-P2-v3", "Title": "Makemake and MK2 JWST G395H Rev 3"}

    # --- FIGURE 1: Two-Epoch Spatial Detection, HST Orbit Track & Matched Rotated Nulls ---
    fig = plt.figure(figsize=(13.4, 9.8))
    gs = fig.add_gridspec(2, 2, wspace=0.30, hspace=0.36, left=0.07, right=0.95, top=0.90, bottom=0.07)
    fig.suptitle(
        "(136472) Makemake & MK2: Two-Epoch JWST NIRSpec G395H Detection, Orbit Lock & Matched Nulls",
        fontsize=12.0, fontweight="bold", y=0.96,
    )

    stamp_feb = np.array(ctx["stamp_feb_003_ch4"], dtype=np.float64)
    stamp_jun = np.array(ctx["stamp_jun_013_ch4"], dtype=np.float64)
    ext = [1.45, -1.45, -1.45, 1.45]
    ephs = m["orbit_summary"]["ephemerides"]
    feb_e = float(np.mean([r["east_mas"] for r in ephs if r["obs_id"] == "003"])) * 1e-3
    feb_n = float(np.mean([r["north_mas"] for r in ephs if r["obs_id"] == "003"])) * 1e-3
    jun_e = float(np.mean([r["east_mas"] for r in ephs if r["obs_id"] == "013"])) * 1e-3
    jun_n = float(np.mean([r["north_mas"] for r in ephs if r["obs_id"] == "013"])) * 1e-3

    vals_ring = np.concatenate([stamp_feb[8:21, 8:21].ravel(), stamp_jun[8:21, 8:21].ravel()])
    vmax = max(float(np.percentile(np.abs(vals_ring), 98.5)), 0.08)
    vmin = -0.35 * vmax

    for idx_p, (stamp, title_s, em_a, nm_a, f_nat, f_mof) in enumerate((
        (stamp_feb, "A. Feb 2026 S3D CH4 Residual (obs 003, PA_APER = 62.2 deg)", feb_e, feb_n,
         m["mk2_nrs1_intervals"]["3.18_3.58_um"]["feb_003_nJy"], m["s3d_moffat_crosscheck"]["feb_ch4_mean_nJy"]),
        (stamp_jun, "B. Jun 2026 S3D CH4 Residual (obs 013, PA_APER = 266.9 deg)", jun_e, jun_n,
         m["mk2_nrs1_intervals"]["3.18_3.58_um"]["jun_013_nJy"], m["s3d_moffat_crosscheck"]["jun_ch4_mean_nJy"]),
    )):
        ax = fig.add_subplot(gs[0, idx_p])
        im = ax.imshow(stamp, origin="lower", extent=ext, cmap="inferno", vmin=vmin, vmax=vmax, interpolation="nearest")
        ax.set_xlim(0.95, -0.95)
        ax.set_ylim(-0.95, 0.95)
        ax.plot(0.0, 0.0, "+", color="#38BDF8", ms=9, mew=1.8)
        ax.add_patch(Circle((em_a, nm_a), radius=0.14, fill=False, edgecolor="#FDE047", lw=1.8, ls="-"))
        sep_a = math.hypot(em_a, nm_a)
        ax.add_patch(Circle((0.0, 0.0), radius=sep_a, fill=False, edgecolor="#FFFFFF", lw=0.9, ls=":", alpha=0.65))
        ax.annotate(
            "MK2 (HST orbit)", xy=(em_a - 0.12, nm_a + 0.09), xytext=(-0.22, 0.68),
            color="#FDE047", fontsize=8.3, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="#FDE047", lw=1.2),
        )
        badge = f"Native est.: {f_nat:.1f} nJy | S3D Moffat: {f_mof:.1f} nJy\n19x19 central crop; stretch [{vmin:+.3f}, {vmax:+.3f}]"
        ax.text(0.89, -0.88, badge, color="white", fontsize=7.2, fontweight="bold",
                ha="left", va="bottom", bbox=dict(boxstyle="round,pad=0.25", fc="black", ec="none", alpha=0.72))
        ax.set_xlabel("Delta East (arcsec, East left)")
        ax.set_ylabel("Delta North (arcsec, North up)")
        ax.set_title(title_s, pad=8)
        cb = fig.colorbar(im, ax=ax, fraction=0.044, pad=0.03)
        cb.set_label("S3D Moffat residual (MJy/sr)", fontsize=8.0)

    # Panel C: Equal-aspect Independent HST Orbit & Explicit Predicted vs Measured Peak Offsets
    ax_c = fig.add_subplot(gs[1, 0])
    tc003 = ctx["track_curves"]["003"]
    tc013 = ctx["track_curves"]["013"]
    ax_c.plot(tc003["east_mas"], tc003["north_mas"], "-", color="#2563EB", lw=1.6, alpha=0.80, label="HST orbit (Feb)")
    ax_c.plot(tc013["east_mas"], tc013["north_mas"], "--", color="#D97706", lw=1.5, alpha=0.80, label="HST orbit (Jun)")
    ax_c.plot(0.0, 0.0, "*", color="#111827", ms=10, label="Makemake")
    for obs_lbl, col, mk, lbl in (
        ("003", "#1D4ED8", "o", "003 pred. (Feb)"),
        ("013", "#DC2626", "s", "013 pred. (Jun)"),
        ("002", "#6B7280", "^", "002 (unsucc.)"),
        ("001", "#059669", "D", "001 (close)"),
    ):
        sub_e = [r["east_mas"] for r in ephs if r["obs_id"] == obs_lbl]
        sub_n = [r["north_mas"] for r in ephs if r["obs_id"] == obs_lbl]
        ax_c.scatter(sub_e, sub_n, c=col, marker=mk, s=30, zorder=5, label=lbl)
    ast = m["astrometric_lock"]
    ax_c.scatter([feb_e * 1000.0 + ast["feb_peak_dE_mas"]], [feb_n * 1000.0 + ast["feb_peak_dN_mas"]],
                 marker="x", c="#1E3A8A", s=65, lw=2.0, zorder=6, label="2D peak (Feb/Jun)")
    ax_c.scatter([jun_e * 1000.0 + ast["jun_peak_dE_mas"]], [jun_n * 1000.0 + ast["jun_peak_dN_mas"]],
                 marker="x", c="#991B1B", s=65, lw=2.0, zorder=6)
    ax_c.text(
        0.02, 0.02,
        f"55-bin 2D peak vs HST prior:\n"
        f"Feb: ({ast['feb_peak_dE_mas']:+.0f}, {ast['feb_peak_dN_mas']:+.0f}) mas\n"
        f"Jun: ({ast['jun_peak_dE_mas']:+.0f}, {ast['jun_peak_dN_mas']:+.0f}) mas\n"
        f"Comb: ({ast['combined_peak_dE_mas']:+.0f}, {ast['combined_peak_dN_mas']:+.0f}) mas\n"
        f"3-sig ell.: {ast['ellipse_3sig_min_nJy']:.1f}-{ast['ellipse_3sig_max_nJy']:.1f} nJy",
        transform=ax_c.transAxes, fontsize=6.8, va="bottom", ha="left",
        bbox=dict(boxstyle="round,pad=0.24", fc="#F8FAFC", ec="#CBD5E1"),
    )
    ax_c.set_xlim(760, -760)
    ax_c.set_ylim(-660, 660)
    ax_c.set_aspect("equal", adjustable="box")
    ax_c.axhline(0, color="#E2E8F0", lw=0.8, zorder=0)
    ax_c.axvline(0, color="#E2E8F0", lw=0.8, zorder=0)
    ax_c.set_xlabel("Delta East (mas, East left; equal aspect)")
    ax_c.set_ylabel("Delta North (mas, North up)")
    ax_c.set_title("C. HST Orbit Predictions & Measured 2D Peaks", pad=8)
    ax_c.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=6.5)

    # Panel D: Matched Rotated Null Controls
    ax_d = fig.add_subplot(gs[1, 1])
    cats = ["Feb 003\n(4 exps)", "Jun 013\n(4 exps)", "Combined\n(8 exps)", "Sky-Reversed\n(sci + bck)"]
    x_pos = np.arange(len(cats))
    rings = [ctx["ctrl_ring_bb_feb"], ctx["ctrl_ring_bb_jun"], ctx["ctrl_ring_bb_comb"], ctx["ctrl_ring_bb_unsub"]]
    mk2_vals = [r[0] for r in rings]
    ctrl_means = [float(np.mean(r[1:])) for r in rings]
    ctrl_sds = [float(np.std(r[1:], ddof=1)) for r in rings]
    for xi, r in enumerate(rings):
        jitter = np.linspace(-0.14, 0.14, 11)
        ax_d.scatter(np.full(11, xi + 0.18) + jitter * 0.4, r[1:], color="#94A3B8", s=22, alpha=0.8, zorder=3,
                     label="11 rotated nulls (30 to 330 deg)" if xi == 0 else None)
    ax_d.bar(x_pos - 0.16, mk2_vals, width=0.30, color="#2563EB", edgecolor="#1E3A8A", lw=0.9, zorder=4, label="MK2 (HST orbit)")
    ax_d.errorbar(x_pos + 0.18, ctrl_means, yerr=ctrl_sds, fmt="o", color="#0F172A", capsize=4, lw=1.5, ms=5, zorder=5,
                  label="11-control mean +/- SD")
    for xi, mv in enumerate(mk2_vals):
        ax_d.text(xi - 0.16, mv + 6.0, f"{mv:.1f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#1E3A8A")
    ax_d.axhline(0.0, color="#64748B", lw=1.0, ls="--")
    ax_d.set_xticks(x_pos)
    ax_d.set_xticklabels(cats)
    ax_d.set_ylim(-60, max(mk2_vals) + 88)
    ax_d.set_ylabel("NRS1 2.90-4.00 um Flux (nJy)")
    ax_d.set_title("D. MK2 Signal vs Matched Rotated Ring Nulls", pad=8)
    ax_d.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.5)
    ax_d.grid(axis="y", color="#E2E8F0", lw=0.6)

    fig.savefig(os.path.join(figures_dir, "fig1_makemake_mk2_two_epoch_detection_and_orbit.png"), dpi=300, metadata=png_meta)
    plt.close(fig)

    # --- FIGURE 2: MK2 vs Scaled Makemake Matched-Weight Spectrum, Contrast Jump & Robustness ---
    fig = plt.figure(figsize=(14.4, 5.8))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.35, 0.90, 1.15], wspace=0.46, left=0.06, right=0.97, top=0.84, bottom=0.14)
    fig.suptitle(
        "MK2 Near-Infrared Spectral Distinction from Makemake (Matched Weights; No MK2 Methane Gas Claimed)",
        fontsize=11.6, fontweight="bold", y=0.95,
    )

    spec = m["mk2_11bin_spectrum"]
    wm = np.array([r["w_mid_um"] for r in spec])
    mk_sc = np.array([r["scaled_makemake_nJy"] for r in spec])
    f_cmb = np.array([r["mk2_comb_nJy"] for r in spec])
    e_cmb = np.array([r["mk2_comb_err_nJy"] for r in spec])
    f_feb = np.array([r["mk2_feb_nJy"] for r in spec])
    f_jun = np.array([r["mk2_jun_nJy"] for r in spec])

    ax1 = fig.add_subplot(gs[0, 0])
    ax1.axvspan(3.18, 3.58, color="#FEF3C7", alpha=0.65, label="Makemake CH4 band (3.18-3.58 um)")
    ax1.axvspan(3.24, 3.40, facecolor="none", edgecolor="#D97706", hatch="///", alpha=0.45, lw=0.5, label="Excluded 3.24-3.40 um check")
    ax1.plot(wm, mk_sc, "-", color="#475569", lw=2.0, label="Scaled Makemake (matched IVW)")
    ax1.plot(wm - 0.012, f_feb, "o", color="#2563EB", ms=4.3, alpha=0.78, label="MK2 Feb 003 (-0.012 um x-offset)")
    ax1.plot(wm + 0.012, f_jun, "s", color="#DC2626", ms=4.3, alpha=0.78, label="MK2 Jun 013 (+0.012 um x-offset)")
    ax1.errorbar(wm, f_cmb, yerr=e_cmb, fmt="D-", color="#0F172A", lw=1.6, ms=5.0, capsize=3, zorder=6, label="MK2 Combined (+/- 11-ctrl SD)")
    ax1.axhline(0.0, color="#94A3B8", lw=0.9, ls="--")
    ax1.set_xlim(2.88, 4.02)
    ax1.set_ylim(-55, 435)
    ax1.set_xlabel("Wavelength (um)")
    ax1.set_ylabel("Flux Density (nJy)")
    ax1.set_title("A. MK2 vs Scaled Makemake Spectrum", pad=8)
    ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=6.8, ncol=1)
    ax1.grid(axis="y", color="#E2E8F0", lw=0.6)

    ax2 = fig.add_subplot(gs[0, 1])
    pd_m = m["physical_distinction"]
    b_labels = ["2.90-3.18\num", "3.18-3.58\num (CH4)", "3.58-4.00\num"]
    c_vals = [pd_m["contrast_2.90_3.18_pct"], pd_m["contrast_3.18_3.58_pct"], pd_m["contrast_3.58_4.00_pct"]]
    cols_b = ["#64748B", "#D97706", "#64748B"]
    ax2.bar(np.arange(3), c_vals, width=0.56, color=cols_b, edgecolor="#1E293B", lw=0.9)
    for xi, cv in enumerate(c_vals):
        ax2.text(xi, cv + 0.08, f"{cv:.2f}%", ha="center", va="bottom", fontsize=8.8, fontweight="bold")
    ax2.axhline(pd_m["contrast_outside_ch4_pct"], color="#334155", lw=1.2, ls=":", label=f"Outside-band IVW ({pd_m['contrast_outside_ch4_pct']:.2f}%)")
    ax2.text(
        0.50, 0.96, f"Matched-weight jump:\n{pd_m['contrast_jump_factor']:.2f}x inside CH4 band",
        transform=ax2.transAxes, ha="center", va="top", fontsize=8.2, fontweight="bold",
        color="#92400E", bbox=dict(boxstyle="round,pad=0.28", fc="#FFFBEB", ec="#F59E0B"),
    )
    ax2.set_xticks(np.arange(3))
    ax2.set_xticklabels(b_labels)
    ax2.set_ylim(0, max(c_vals) * 1.56)
    ax2.set_ylabel("MK2 / Makemake Flux Ratio (%)")
    ax2.set_title("B. Matched-Weight Contrast Jump", pad=8)
    ax2.legend(loc="upper left", bbox_to_anchor=(0.01, 0.77), frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.1)
    ax2.grid(axis="y", color="#E2E8F0", lw=0.6)

    # Panel C: Consistent SD error bars, zero-line completely clear of text labels!
    ax3 = fig.add_subplot(gs[0, 2])
    forest = [
        ("Combined (env.)", pd_m["excess_combined_nJy"], pd_m["excess_combined_err_nJy"], "#0F172A"),
        ("Feb 003 (env.)", pd_m["excess_feb_nJy"], pd_m["excess_feb_err_nJy"], "#2563EB"),
        ("Jun 013 (env.)", pd_m["excess_jun_nJy"], pd_m["excess_jun_err_nJy"], "#DC2626"),
        ("Excl. 3.24-3.40", pd_m["excess_excl_3p24_3p40_nJy"], pd_m["excess_excl_3p24_3p40_err_nJy"], "#059669"),
        ("Sky Rev. (11-SD)", m["shared_sky_verification"]["sky_reversed_excess_nJy"], m["shared_sky_verification"]["sky_reversed_excess_err_nJy"], "#7C3AED"),
        ("Prim.-Inj. (88-SD)", m["native_injections"]["primary_shaped_excess_bias_nJy"], m["native_injections"]["primary_shaped_excess_bias_sd_nJy"], "#475569"),
        ("11-Ctrl Null (SD)", pd_m["excess_ctrl11_mean_nJy"], pd_m["excess_ctrl11_sd_nJy"], "#94A3B8"),
    ]
    ys_f = np.arange(len(forest))[::-1]
    for yi, (lbl, val, err_v, col) in zip(ys_f, forest):
        ax3.errorbar(val, yi, xerr=err_v, fmt="o", color=col, capsize=3.5, lw=1.7, ms=5.5, zorder=4)
        # Place every numeric label clearly to the RIGHT of its error bar (zero collision with x=0 line!)
        ax3.text(val + err_v + 4.5, yi, f"{val:+.1f} +/- {err_v:.1f}", ha="left", va="center", fontsize=7.4, color=col, fontweight="bold")
    ax3.axvline(0.0, color="#64748B", lw=1.0, ls="--", zorder=1)
    ax3.set_yticks(ys_f)
    ax3.set_yticklabels([f[0] for f in forest], fontsize=7.9)
    ax3.set_xlim(-45, max(f[1] + f[2] for f in forest) + 88)
    ax3.set_ylim(-0.6, len(forest) - 0.2)
    ax3.set_xlabel("3.18-3.58 um Excess over Scaled Makemake (nJy)")
    ax3.set_title("C. Spectral Excess Invariance & Null SDs", pad=8)
    ax3.grid(axis="x", color="#E2E8F0", lw=0.6)

    fig.savefig(os.path.join(figures_dir, "fig2_mk2_vs_makemake_g395h_spectrum_and_contrast.png"), dpi=300, metadata=png_meta)
    plt.close(fig)

    # --- FIGURE 3: Strictly Fold-Separated LOPO Calibration/Nulls, Native Injections & MK2 Robustness / Exploratory Outer Note ---
    fig = plt.figure(figsize=(14.4, 5.8))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.02, 0.98, 1.25], wspace=0.38, left=0.06, right=0.97, top=0.84, bottom=0.14)
    fig.suptitle(
        "Fold-Separated P330E Calibration & Nulls, 264 Native Injections & MK2 Robustness / Exposure Influence",
        fontsize=11.5, fontweight="bold", y=0.95,
    )

    ax1 = fig.add_subplot(gs[0, 0])
    s_bb = np.array(ctx["stellar_null_bb_pct"])
    s_ch4 = np.array(ctx["stellar_null_ch4_pct"])
    bins_h = np.linspace(-0.12, 0.12, 25)
    ax1.hist(s_bb, bins=bins_h, alpha=0.65, color="#3B82F6", edgecolor="#1E3A8A", lw=0.7, label="156 nulls (2.90-4.00 um)")
    ax1.hist(s_ch4, bins=bins_h, alpha=0.50, color="#F59E0B", edgecolor="#92400E", lw=0.7, label="156 nulls (3.18-3.58 um)")
    ax1.axvline(0.0, color="#475569", lw=1.0, ls="--")
    cal_m = m["psf_calibration_and_nulls"]
    ax1.text(
        0.03, 0.96,
        f"Strict-LOPO CALSPEC 008:\nNRS1: {cal_m['nrs1_lopo_cal_ratio']:.4f} +/- {cal_m['nrs1_lopo_cal_sd']:.4f}\n"
        f"NRS2: {cal_m['nrs2_lopo_cal_ratio']:.4f} +/- {cal_m['nrs2_lopo_cal_sd']:.4f}\n"
        f"Max pos. null: {cal_m['stellar_null_bb_max_pos_pct']:.3f}% (BB)\n"
        f"vs MK2 CH4: {pd_m['contrast_3.18_3.58_pct']:.2f}%",
        transform=ax1.transAxes, va="top", ha="left", fontsize=7.0,
        bbox=dict(boxstyle="round,pad=0.25", fc="#F8FAFC", ec="#CBD5E1"),
    )
    ax1.set_xlim(-0.18, 0.18)
    ax1.set_ylim(0, 74)
    ax1.set_xlabel("Held-Out P330E Control Residual (% of Primary)")
    ax1.set_ylabel("Control Position Count")
    ax1.set_title("A. Fold-Separated LOPO & 156 Stellar Nulls", pad=8)
    ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=6.9)
    ax1.grid(axis="y", color="#E2E8F0", lw=0.6)

    ax2 = fig.add_subplot(gs[0, 1])
    inj_m = m["native_injections"]
    r1_norm = np.array(ctx["inj_nrs1_recs"]) / 150.0
    r2_norm = np.array(ctx["inj_nrs2_recs"]) / 300.0
    bp = ax2.boxplot([r1_norm, r2_norm], positions=[0, 1], widths=0.40, patch_artist=True,
                     medianprops=dict(color="#0F172A", lw=2.0), flierprops=dict(marker="o", ms=3, alpha=0.45))
    bp["boxes"][0].set_facecolor("#BFDBFE"); bp["boxes"][0].set_edgecolor("#1D4ED8")
    bp["boxes"][1].set_facecolor("#FDE68A"); bp["boxes"][1].set_edgecolor("#B45309")
    ax2.axhline(1.0, color="#64748B", lw=1.0, ls="--")
    ax2.text(0, float(np.max(r1_norm)) + 0.032, f"eta = {inj_m['nrs1_throughput']:.4f}\n(88 @ 150 nJy)", ha="center", va="bottom", fontsize=7.9, fontweight="bold", color="#1E3A8A")
    ax2.text(1, float(np.max(r2_norm)) + 0.032, f"eta = {inj_m['nrs2_throughput']:.4f}\n(88 @ 300 nJy)", ha="center", va="bottom", fontsize=7.9, fontweight="bold", color="#92400E")
    ax2.text(
        0.50, 0.05,
        f"88 primary-shaped spectral injections (matched IVW):\nCH4 excess bias = {inj_m['primary_shaped_excess_bias_nJy']:+.2f} +/- {inj_m['primary_shaped_excess_bias_sd_nJy']:.2f} nJy (SD)",
        transform=ax2.transAxes, ha="center", va="bottom", fontsize=7.2,
        bbox=dict(boxstyle="round,pad=0.25", fc="#F8FAFC", ec="#CBD5E1"),
    )
    ax2.set_xticks([0, 1])
    ax2.set_xticklabels(["NRS1 Flat\n(2.90-4.00 um)", "NRS2 Flat\n(4.22-5.20 um)"])
    ax2.set_ylim(0.68, 1.25)
    ax2.set_ylabel("Recovered / Planted Flux Ratio")
    ax2.set_title("B. 264 Native Row-Level Injections", pad=8)
    ax2.grid(axis="y", color="#E2E8F0", lw=0.6)

    # Panel C: Honest MK2 Estimator/Exposure Influence Robustness + Uncalibrated Exploratory Outer Note (NO 136 km, NO shortcut recovery!)
    ax3 = fig.add_subplot(gs[0, 2])
    spl_m = m["alternating_splits"]
    alt_vals = [r["excess_nJy"] for r in pd_m["alternative_ch4_masks"]]
    loo_raw = ctx.get("loo_excess_range_raw", spl_m["loo_excess_range_nJy"])
    rob_rows = [
        ("Nominal (8 exps)", pd_m["excess_combined_nJy"], None, "#0F172A"),
        ("WLS outside scale", pd_m["excess_wls_outside_scale_nJy"], None, "#2563EB"),
        ("5 alt. CH4 masks", 0.5 * (min(alt_vals) + max(alt_vals)), (min(alt_vals), max(alt_vals)), "#059669"),
        ("Leave-1-out (8 exps)", 0.5 * (loo_raw[0] + loo_raw[1]), (loo_raw[0], loo_raw[1]), "#D97706"),
        ("Drop Jun 3 & 4", spl_m["drop_jun_3_4_excess_nJy"], None, "#DC2626"),
        ("Odd exps (1,3)", spl_m["split_odd_excess_nJy"], None, "#7C3AED"),
        ("Even exps (2,4)", spl_m["split_even_excess_nJy"], None, "#6D28D9"),
    ]
    ys_r = np.arange(len(rob_rows))[::-1]
    for yi, (lbl, val, rng_t, col) in zip(ys_r, rob_rows):
        if rng_t is not None:
            ax3.hlines(yi, rng_t[0], rng_t[1], color=col, lw=4.5, alpha=0.75, zorder=3)
            ax3.plot([rng_t[0], rng_t[1]], [yi, yi], "o", color=col, ms=5.0, zorder=4)
            ax3.text(rng_t[1] + 4.5, yi, f"{rng_t[0]:.1f}..{rng_t[1]:.1f}", ha="left", va="center", fontsize=7.4, color=col, fontweight="bold")
        else:
            ax3.plot(val, yi, "D", color=col, ms=6.2, zorder=4)
            ax3.text(val + 5.5, yi, f"+{val:.1f}", ha="left", va="center", fontsize=7.6, color=col, fontweight="bold")
    ax3.axvline(0.0, color="#64748B", lw=1.0, ls="--", zorder=1)
    ax3.axvline(pd_m["excess_combined_nJy"], color="#CBD5E1", lw=1.0, ls=":", zorder=1)
    out_m = m["exploratory_outer_field_note"]
    if "nrs1" in out_m and "nrs2" in out_m:
        note_txt = (
            f"Jackknife SD: {spl_m['jackknife_bb_sd_nJy']:.1f} nJy (BB) / {spl_m['jackknife_excess_sd_nJy']:.1f} nJy (exc.)\n"
            f"Exploratory 0.50-1.25\" note (uncalibrated):\n"
            f"max min(SN) = {out_m['nrs1']['max_two_epoch_sn']:.2f} (NRS1), {out_m['nrs2']['max_two_epoch_sn']:.2f} (NRS2);\n"
            f"no completeness or diameter limit claimed."
        )
    else:
        note_txt = f"Jackknife SD: {spl_m['jackknife_bb_sd_nJy']:.1f} nJy (BB) / {spl_m['jackknife_excess_sd_nJy']:.1f} nJy (exc.)"
    ax3.text(
        0.50, 0.03, note_txt, transform=ax3.transAxes, ha="center", va="bottom", fontsize=6.7,
        bbox=dict(boxstyle="round,pad=0.24", fc="#F8FAFC", ec="#CBD5E1"),
    )
    ax3.set_yticks(ys_r)
    ax3.set_yticklabels([r[0] for r in rob_rows], fontsize=7.8)
    ax3.set_xlim(-12, max(max(alt_vals), pd_m["excess_wls_outside_scale_nJy"]) + 65)
    ax3.set_ylim(-2.5, len(rob_rows) - 0.3)
    ax3.set_xlabel("Matched-Weight CH4-Band Excess (nJy)")
    ax3.set_title("C. Estimator, Mask & Exposure Influence", pad=8)
    ax3.grid(axis="x", color="#E2E8F0", lw=0.6)

    fig.savefig(os.path.join(figures_dir, "fig3_psf_calibration_injections_and_robustness.png"), dpi=300, metadata=png_meta)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description="Offline Makemake + MK2 JWST G395H Rev 3 pipeline.")
    parser.add_argument("--stage", choices=("all", "compute", "plot"), default="all")
    parser.add_argument("--tamper-mode", choices=VALID_TAMPER_MODES, default="none")
    parser.add_argument("--plot-ctx", default=None)
    args = parser.parse_args()

    if args.stage == "compute":
        _, verdict, ctx_path = run_compute_stage(tamper_mode=args.tamper_mode, save_plot_ctx=(args.plot_ctx is not None))
        if args.plot_ctx is not None and ctx_path is not None:
            shutil.move(ctx_path, args.plot_ctx)
        print(f"COMPUTE_OK classification={verdict['classification']} gates={verdict['n_gates_passed']}/{verdict['n_gates_total']}")
        return

    if args.stage == "plot":
        if not args.plot_ctx:
            raise ValueError("--plot-ctx required for --stage plot")
        run_plot_stage(args.plot_ctx, FIGURES_DIR)
        print("PLOT_OK figures=3")
        return

    fd, ctx_file = tempfile.mkstemp(prefix="mk2_v2_stage_ctx_", suffix=".json")
    os.close(fd)
    try:
        env = os.environ.copy()
        env["OPENBLAS_NUM_THREADS"] = "1"
        env["OMP_NUM_THREADS"] = "1"
        env["MKL_NUM_THREADS"] = "1"
        env["NUMEXPR_NUM_THREADS"] = "1"
        env["PYTHONHASHSEED"] = "0"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        cmd1 = [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.abspath(__file__),
                "--stage", "compute", "--tamper-mode", args.tamper_mode, "--plot-ctx", ctx_file]
        p1 = subprocess.run(cmd1, cwd=BUNDLE_DIR, env=env, capture_output=True, text=True)
        if p1.returncode != 0 or p1.stderr:
            sys.stderr.write(p1.stderr or f"compute stage failed rc={p1.returncode}\n")
            sys.exit(p1.returncode or 1)
        cmd2 = [sys.executable, "-B", "-W", "error::RuntimeWarning", os.path.abspath(__file__),
                "--stage", "plot", "--plot-ctx", ctx_file]
        p2 = subprocess.run(cmd2, cwd=BUNDLE_DIR, env=env, capture_output=True, text=True)
        if p2.returncode != 0 or p2.stderr:
            sys.stderr.write(p2.stderr or f"plot stage failed rc={p2.returncode}\n")
            sys.exit(p2.returncode or 1)
        print(p1.stdout.strip())
        print(p2.stdout.strip())
    finally:
        if os.path.exists(ctx_file):
            try:
                os.remove(ctx_file)
            except OSError:
                pass


if __name__ == "__main__":
    main()
