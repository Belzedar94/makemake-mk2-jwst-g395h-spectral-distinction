#!/usr/bin/env python3
"""
Strict Offline Verification, Sealing, Dual Drained Cold-Replay & Counterfactual Tamper Suite
for the (136472) Makemake + S/2015 (136472) 1 (MK2) JWST NIRSpec IFU G395H Bundle
(bundle_p2_makemake_mk2_v4, machine_revision = 4, data_acquisition_revision = 2, W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001).

Zero network imports. Zero warnings.filterwarnings. Pure stdlib parent (minimal memory footprint).
CLI Rules:
  - allow_abbrev=False (rejects abbreviations such as --se).
  - Order-independent -h/--help precedence: any invocation containing -h or --help prints
    help and exits 0 read-only without mutating files (including --all --seal --help).
  - Duplicate --verify-pin or mixed/duplicate mode flags fail closed (exit 2, 0 B stdout, 0 mutations).
Fail-closed (exit 2, 0 B stdout, 0 mutations) on any custody, pin, hygiene, replay, or tamper failure:
  1. External --verify-pin <raw-64-lower-hex> + exact zero-exemption SHA256SUMS.txt closure
     (24 manifested payloads + SHA256SUMS.txt = 25 files), lexical reparse-point rejection,
     regular single-link files (st_nlink == 1), exact ASCII directory closure.
  2. T1/T2 Static hygiene & full semantic parity:
     - AST scan (0 network imports, 0 warnings.filterwarnings).
     - Zero U+2013/U+2014 dashes across ALL UTF-8 text files, ALL 7 standalone JSON files,
       ALL literal NPY strings AND strict RFC 8259-parsed embedded meta_json inside ALL 3 .npz.xz archives,
       and ALL decoded PNG tEXt/iTXt/zTXt chunks across ALL 3 PNGs.
     - Exact Scale v1.0 ('A · E2 · [PHYS]'), published_or_pushed=false, strict non-bool int
       machine_revision=4 and data_acquisition_revision=2, 8/8 strict bool gates + canonical
       equality across VERDICT.json and outputs/VERDICT.json, complete row-by-row numeric,
       estimator-label, unit, note, and canonical integer parity across ALL 15 Table 1 rows
       (all 15 primary + 15 MK2 fluxes), ALL 11 Table 2 rows, ALL 6 Table 3 rows, ALL 21 Table 4
       rows, and headline metric + scaled prediction (40.60 nJy) + restraint + attribution parity
       in REPORT.md, README.md, and GATE_V0_REPORT.md.
  3. T3 Dual sequential drained suspended-start outer Win32 Job Object cold replays
     (15-file cold seed with sole 'data' subdir, poisoned proxies, OPENBLAS_NUM_THREADS=1,
     -B -W error::RuntimeWarning, ActiveProcesses == 0 drained, 0 < PeakJobMemoryUsed <= 400.0 MiB,
     rc=0, 0 B stderr, 25/25 byte-identical Sealed == Cold 1 == Cold 2).
  4. T4 Counterfactual, precision-boundary & standalone validator negative-witness suite
     (in isolated subprocess, zero bare asserts, zero unexpected stderr):
     - 33 direct classify_scale_v1 counterfactual & full-precision boundary checks (including
       all 5 R2 Sec. 7.2 single-field checks plus all R3 Sec. 1/7 G1/G3/G5/G7 pre-round
       boundary and display-fidelity checks).
     - 3 positive + 31 negative tamper witnesses on validate_frozen_inputs asserting exact concrete
       ValueError (non-empty read-before-write mutations + expected reason substrings, including
       S3D key-to-exposure mismatch, S3D east-right pc_matrix, 10**399, 0xff bytes, null S3D
       meta_json, 0-D scalar array, duplicate upstream URL, null HST rows, duplicated Gate V0
       receipts, shifted S3D wavelength grid, null S3D cube metadata, and binary-constructed
       duplicate ZIP member with zero UserWarning).
     - 6 real end-to-end reproduce_all.py --stage compute --tamper-mode pipeline tests
       (rotate_mk2_180, scramble_nrs1_wavelengths failing G3 directly, zero_methane_contrast,
       inject_fake_gas_claim, g5_lopo_lower_bound failing G5 at 0.91999995 despite 0.92000 display,
       and g3_rounded_envelope_pass passing G3 at raw env 32.586 despite 32.59 display) asserting
       exact expected gate outcomes and 0 B stderr.
  5. T5 Real-subprocess CLI, custody, embedded-dash, PNG-chunk, and static-semantic fail-closed
     probes (18 probes, including self-pinned Table 1 primary & diagnostic MK2 edits, Table 2 flux
     edit, Table 4 WLS unit edit, and REPORT.md contrast & 40.60 nJy prediction edits).
"""

import argparse
import ast
import csv
import ctypes
import gc
import hashlib
import io
import json
import lzma
import math
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
import zlib
from pathlib import Path, PurePosixPath

sys.dont_write_bytecode = True

BUNDLE_DIR = Path(__file__).resolve().parent
HEX64_STRICT_RE = re.compile(r"\A[0-9a-f]{64}\Z")
MANIFEST_LINE_RE = re.compile(r"\A([0-9a-f]{64})  ([^\r\n]+)\Z")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

FORBIDDEN_IMPORTS = {
    "requests", "urllib", "urllib3", "http", "socket",
    "ftplib", "ssl", "astroquery", "aiohttp", "httpx", "pyvo",
}
GENERATED_REL_PATHS = [
    "VERDICT.json",
    "outputs/VERDICT.json",
    "outputs/verified_metrics.json",
    "tables/table1_ephemerides_and_exposures.csv",
    "tables/table2_mk2_11bin_spectrum.csv",
    "tables/table3_mk2_intervals_and_nulls.csv",
    "tables/table4_robustness_and_exploratory_outer.csv",
    "figures/fig1_makemake_mk2_two_epoch_detection_and_orbit.png",
    "figures/fig2_mk2_vs_makemake_g395h_spectrum_and_contrast.png",
    "figures/fig3_psf_calibration_injections_and_robustness.png",
]
EMBEDDED_JSON_NPY_MEMBERS = {
    ("pid9453_makemake_native_binned.npz.xz", "meta_json.npy"),
    ("p330e_stellar_psf_native_binned.npz.xz", "meta_json.npy"),
    ("pid9453_confirming_s3d_cutouts.npz.xz", "meta_json.npy"),
}
EXPECTED_BUNDLE_ID = "bundle_p2_makemake_mk2_v4"
EXPECTED_CANDIDATE_ID = "W27-MAKEMAKE-MK2-G395H-MULTIEPOCH-001"
EXPECTED_MACHINE_REVISION = 4
EXPECTED_DATA_ACQUISITION_REVISION = 2
EXPECTED_CLASSIFICATION = "A \u00b7 E2 \u00b7 [PHYS]"
EXPECTED_STATUS = "CERTIFIED_TWO_EPOCH_MAKEMAKE_MK2_G395H_SPECTRAL_DISTINCTION"
EXPECTED_GATE_KEYS = frozenset({
    "G1_two_epoch_nrs1_broadband_and_8of8_positive",
    "G2_astrometric_lock_and_orbit_ellipse",
    "G3_methane_band_contrast_jump_and_excess",
    "G4_methane_gas_exclusion_and_sky_reversal",
    "G5_psf_calspec_lopo_and_156_stellar_nulls",
    "G6_native_injections_throughput_and_spectral_bias",
    "G7_independent_s3d_moffat_and_split_consistency",
    "G8_gate_v0_receipts_and_honest_restraint",
})
MAX_JOB_PEAK_MIB = 400.0


def fail_err(msg, code=2):
    sys.stderr.write(msg.rstrip() + "\n")
    sys.stderr.flush()
    sys.exit(code)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def _is_reparse_or_symlink(p: Path) -> bool:
    try:
        st = os.lstat(p)
    except OSError:
        return True
    if stat.S_ISLNK(st.st_mode):
        return True
    if getattr(st, "st_file_attributes", 0) & 0x0400:
        return True
    return False


def _lexical_path_has_reparse_component(p: Path) -> bool:
    cur = Path(os.path.abspath(str(p)))
    while True:
        if cur.parent == cur:
            return False
        if _is_reparse_or_symlink(cur):
            return True
        cur = cur.parent


def _is_regular_single_link_file(p: Path) -> bool:
    try:
        st = os.lstat(p)
    except OSError:
        return False
    if stat.S_ISLNK(st.st_mode):
        return False
    if getattr(st, "st_file_attributes", 0) & 0x0400:
        return False
    if not stat.S_ISREG(st.st_mode):
        return False
    if getattr(st, "st_nlink", 1) != 1:
        return False
    return os.path.isfile(p)


def _validate_rel_path(rel: str) -> bool:
    if not rel or rel.startswith("/") or rel.startswith("\\") or "\\" in rel or ":" in rel:
        return False
    if rel.casefold() == "sha256sums.txt":
        return False
    for part in rel.split("/"):
        if not part or part in (".", "..") or part.startswith(".") or part.casefold() == "__pycache__":
            return False
    rcf = rel.casefold()
    if rcf.endswith(".pyc") or rcf.endswith(".pyo"):
        return False
    return True


def _parent_dirs_exact(rel_paths) -> set:
    out = set()
    for rel in rel_paths:
        for par in PurePosixPath(rel).parents:
            ps = par.as_posix()
            if ps not in ("", "."):
                if not ps.isascii():
                    raise ValueError(f"Non-ASCII directory path rejected: {ps!r}")
                out.add(ps)
    return out


def scan_bundle_files_for_seal(root: Path):
    if not os.path.lexists(root) or _lexical_path_has_reparse_component(root) or not root.is_dir():
        raise ValueError(f"Invalid bundle root: {root}")
    allowed_dirs = {"data", "figures", "outputs", "tables"}
    files = []
    seen_cf = set()
    for dp_s, dns, fns in os.walk(root, followlinks=False):
        dp = Path(dp_s)
        for dn in dns:
            sub = dp / dn
            rel_d = sub.relative_to(root).as_posix()
            if _is_reparse_or_symlink(sub) or dn.startswith(".") or dn.casefold() == "__pycache__" or rel_d not in allowed_dirs:
                raise ValueError(f"Forbidden or unexpected directory: {rel_d!r}")
        for fn in fns:
            fp = dp / fn
            rel_f = fp.relative_to(root).as_posix()
            if not _is_regular_single_link_file(fp):
                raise ValueError(f"Non-regular or linked file forbidden: {rel_f!r}")
            if fn.startswith(".") or fn.casefold().endswith((".pyc", ".pyo")):
                raise ValueError(f"Forbidden cache/dot file: {rel_f!r}")
            if rel_f == "SHA256SUMS.txt":
                continue
            cf = rel_f.casefold()
            if cf in seen_cf:
                raise ValueError(f"Case-folded filename collision: {rel_f!r}")
            seen_cf.add(cf)
            files.append(rel_f)
    return sorted(files)


def write_manifest(root: Path):
    files = scan_bundle_files_for_seal(root)
    lines = [f"{sha256_file(root / rel)}  {rel}\n" for rel in files]
    mpath = root / "SHA256SUMS.txt"
    tmp = root / "SHA256SUMS.txt.tmp"
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.writelines(lines)
    os.replace(tmp, mpath)
    return sha256_file(mpath), len(files)


def verify_custody(bundle_root: Path, verify_pin: str = None, allow_all_generated_absent: bool = False):
    if verify_pin is not None and not HEX64_STRICT_RE.match(verify_pin):
        return False, "CUSTODY ERROR: --verify-pin must be an exact raw lowercase 64-hex SHA-256 digest.", {}
    try:
        if not os.path.lexists(bundle_root) or _lexical_path_has_reparse_component(bundle_root) or not bundle_root.is_dir():
            return False, "CUSTODY ERROR: bundle root missing, non-directory, or lexical symlink/junction.", {}
        mpath = bundle_root / "SHA256SUMS.txt"
        if not _is_regular_single_link_file(mpath):
            return False, "CUSTODY ERROR: SHA256SUMS.txt missing, non-regular, hard-linked, or symlink/junction.", {}
        actual_pin = sha256_file(mpath)
        if verify_pin is not None and actual_pin != verify_pin:
            return False, f"CUSTODY ERROR: SHA256SUMS.txt pin mismatch (expected {verify_pin}, got {actual_pin}).", {}

        raw_lines = mpath.read_text(encoding="utf-8").splitlines()
        if not raw_lines:
            return False, "CUSTODY ERROR: empty SHA256SUMS.txt.", {}
        manifest_map = {}
        seen_cf = set()
        for lineno, raw in enumerate(raw_lines, start=1):
            m = MANIFEST_LINE_RE.match(raw)
            if not m:
                return False, f"CUSTODY ERROR: malformed SHA256SUMS.txt line {lineno}: {raw!r}.", {}
            hval, rel = m.group(1), m.group(2)
            if not _validate_rel_path(rel):
                return False, f"CUSTODY ERROR: invalid relative path at line {lineno}: {rel!r}.", {}
            cf = rel.casefold()
            if rel in manifest_map or cf in seen_cf:
                return False, f"CUSTODY ERROR: duplicate manifest entry {rel!r}.", {}
            seen_cf.add(cf)
            manifest_map[rel] = hval

        missing_req = [r for r in GENERATED_REL_PATHS if r not in manifest_map]
        if missing_req:
            return False, f"CUSTODY ERROR: manifest omits required generated outputs: {missing_req}.", {}

        frozen_rels = sorted(r for r in manifest_map if r not in GENERATED_REL_PATHS)
        gen_rels = sorted(r for r in manifest_map if r in GENERATED_REL_PATHS)
        allowed_dirs_all = _parent_dirs_exact(manifest_map.keys())
        allowed_dirs_frozen = _parent_dirs_exact(frozen_rels)

        rogue = []
        walk_errs = []
        present_dirs = []
        seen_dn = set()
        seen_dcf = set()
        for dp_s, dns, fns in os.walk(bundle_root, followlinks=False, onerror=walk_errs.append):
            dp = Path(dp_s)
            if dp != bundle_root and _is_reparse_or_symlink(dp):
                rogue.append(f"symlink_dir:{dp.relative_to(bundle_root).as_posix()}")
                continue
            for dn in list(dns):
                sub = dp / dn
                rel_d = sub.relative_to(bundle_root).as_posix()
                if _is_reparse_or_symlink(sub):
                    rogue.append(f"symlink_dir:{rel_d}")
                    continue
                if dn.casefold() == "__pycache__" or dn.startswith("."):
                    rogue.append(f"forbidden_dir:{rel_d}")
                    continue
                if (not rel_d.isascii()) or (rel_d not in allowed_dirs_all):
                    rogue.append(f"extra_dir:{rel_d}")
                    continue
                nc = os.path.normcase(rel_d)
                dcf = rel_d.casefold()
                if nc in seen_dn or dcf in seen_dcf:
                    rogue.append(f"dup_dir:{rel_d}")
                    continue
                seen_dn.add(nc); seen_dcf.add(dcf)
                present_dirs.append(rel_d)
            for fn in fns:
                fp = dp / fn
                rel_f = fp.relative_to(bundle_root).as_posix()
                if not _is_regular_single_link_file(fp):
                    rogue.append(f"nonreg_or_linked:{rel_f}")
                    continue
                if fn.startswith(".") or fn.casefold().endswith((".pyc", ".pyo")) or "__pycache__" in [p.casefold() for p in rel_f.split("/")]:
                    rogue.append(f"forbidden_file:{rel_f}")
                    continue
                if rel_f == "SHA256SUMS.txt":
                    continue
                if rel_f not in manifest_map:
                    rogue.append(f"untracked:{rel_f}")

        if walk_errs:
            return False, f"CUSTODY ERROR: walk errors: {[str(e) for e in walk_errs]}.", {}
        if rogue:
            return False, f"CUSTODY ERROR: forbidden/linked/untracked items: {sorted(rogue)}.", {}

        for rel in frozen_rels:
            fp = bundle_root / rel
            if not _is_regular_single_link_file(fp) or sha256_file(fp) != manifest_map[rel]:
                return False, f"CUSTODY ERROR: frozen input mismatch or missing: {rel}.", {}

        present_gen = [r for r in gen_rels if os.path.lexists(bundle_root / r)]
        missing_gen = [r for r in gen_rels if not os.path.lexists(bundle_root / r)]
        pdir_set = set(present_dirs)

        if allow_all_generated_absent and len(present_gen) == 0:
            if pdir_set != allowed_dirs_frozen or len(present_dirs) != len(allowed_dirs_frozen):
                return False, f"CUSTODY ERROR: cold-tree dirs mismatch: present={sorted(present_dirs)}, expected={sorted(allowed_dirs_frozen)}.", {}
            return True, actual_pin, manifest_map

        if pdir_set != allowed_dirs_all or len(present_dirs) != len(allowed_dirs_all):
            return False, f"CUSTODY ERROR: directory closure mismatch: present={sorted(present_dirs)}, expected={sorted(allowed_dirs_all)}.", {}
        if missing_gen:
            return False, f"CUSTODY ERROR: missing generated outputs: {missing_gen}.", {}
        for rel in gen_rels:
            fp = bundle_root / rel
            if not _is_regular_single_link_file(fp) or sha256_file(fp) != manifest_map[rel]:
                return False, f"CUSTODY ERROR: generated output hash mismatch: {rel}.", {}
        return True, actual_pin, manifest_map
    except OSError as exc:
        return False, f"CUSTODY ERROR: OSError: {exc}", {}


# ---------------------------------------------------------------------------
# Strict RFC 8259 JSON, Embedded Archive JSON, PNG Chunk & Full Semantic Checks
# ---------------------------------------------------------------------------

def _reject_dup_pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON key: {k!r}")
        out[k] = v
    return out


def _reject_nonfinite_const(tok):
    raise ValueError(f"Non-RFC-8259 JSON constant: {tok!r}")


def _parse_strict_float(tok):
    v = float(tok)
    if not math.isfinite(v):
        raise ValueError(f"Non-finite JSON float overflow: {tok!r}")
    return v


def _reject_decoded_dashes(obj, label):
    if isinstance(obj, str):
        if "\u2013" in obj or "\u2014" in obj:
            raise ValueError(f"Forbidden decoded U+2013/U+2014 dash in JSON: {label}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _reject_decoded_dashes(k, label)
            _reject_decoded_dashes(v, label)
    elif isinstance(obj, list):
        for x in obj:
            _reject_decoded_dashes(x, label)


def parse_strict_json_str(txt: str, label: str):
    if "\u2013" in txt or "\u2014" in txt:
        raise ValueError(f"Forbidden raw U+2013/U+2014 dash in JSON: {label}")
    obj = json.loads(txt, object_pairs_hook=_reject_dup_pairs, parse_constant=_reject_nonfinite_const, parse_float=_parse_strict_float)
    _reject_decoded_dashes(obj, label)
    return obj


def load_strict_json(path: Path):
    return parse_strict_json_str(path.read_text(encoding="utf-8"), path.name)


def _canonical_strict_equal(a, b, loc="$"):
    if type(a) is not type(b):
        raise ValueError(f"Canonical JSON type mismatch at {loc}: {type(a).__name__} vs {type(b).__name__}")
    if isinstance(a, dict):
        if set(a.keys()) != set(b.keys()):
            raise ValueError(f"Canonical JSON key mismatch at {loc}")
        for k in a:
            _canonical_strict_equal(a[k], b[k], f"{loc}.{k}")
    elif isinstance(a, list):
        if len(a) != len(b):
            raise ValueError(f"Canonical JSON length mismatch at {loc}")
        for i, (xa, xb) in enumerate(zip(a, b)):
            _canonical_strict_equal(xa, xb, f"{loc}[{i}]")
    elif a != b:
        raise ValueError(f"Canonical JSON value mismatch at {loc}: {a!r} vs {b!r}")


def _inspect_png_strict(path: Path):
    raw = path.read_bytes()
    if len(raw) < 33 or not raw.startswith(PNG_SIGNATURE):
        raise ValueError(f"Invalid PNG signature in {path.name}")
    pos = 8
    w = h = 0
    saw_iend = False
    while pos + 8 <= len(raw):
        length, ctype = struct.unpack(">I4s", raw[pos:pos + 8])
        ds = pos + 8
        de = ds + length
        if de + 4 > len(raw):
            raise ValueError(f"Truncated PNG chunk in {path.name}")
        cdata = raw[ds:de]
        if ctype == b"IHDR":
            w, h = struct.unpack(">II", cdata[:8])
        elif ctype in (b"tEXt", b"iTXt", b"zTXt"):
            decoded_txt = ""
            if ctype == b"tEXt":
                decoded_txt = cdata.decode("latin-1", errors="replace")
            elif ctype == b"iTXt":
                nul1 = cdata.find(b"\x00")
                if nul1 != -1 and nul1 + 3 <= len(cdata):
                    kw = cdata[:nul1].decode("latin-1", errors="replace")
                    cflag = cdata[nul1 + 1]
                    rest = cdata[nul1 + 3:]
                    nul2 = rest.find(b"\x00")
                    if nul2 != -1:
                        lang = rest[:nul2].decode("latin-1", errors="replace")
                        rest2 = rest[nul2 + 1:]
                        nul3 = rest2.find(b"\x00")
                        if nul3 != -1:
                            tkw = rest2[:nul3].decode("utf-8", errors="replace")
                            tb = rest2[nul3 + 1:]
                            if cflag == 1:
                                tb = zlib.decompress(tb)
                            decoded_txt = f"{kw}:{lang}:{tkw}:{tb.decode('utf-8', errors='replace')}"
                        else:
                            decoded_txt = cdata.decode("utf-8", errors="replace")
                    else:
                        decoded_txt = cdata.decode("utf-8", errors="replace")
                else:
                    decoded_txt = cdata.decode("utf-8", errors="replace")
            elif ctype == b"zTXt":
                nul = cdata.find(b"\x00")
                if nul != -1 and nul + 2 <= len(cdata):
                    kw = cdata[:nul].decode("latin-1", errors="replace")
                    decoded_txt = f"{kw}:{zlib.decompress(cdata[nul + 2:]).decode('latin-1', errors='replace')}"
            if "\u2013" in decoded_txt or "\u2014" in decoded_txt:
                raise ValueError(f"Forbidden Unicode dash inside PNG {ctype!r} chunk of {path.name}")
        elif ctype == b"IEND":
            saw_iend = True
            break
        pos = de + 4
    if not saw_iend or w < 1000 or h < 800:
        raise ValueError(f"Unexpected PNG structure/dimensions in {path.name}: {w}x{h} iend={saw_iend}")
    return w, h


def _decode_npy_string_elements(descr: str, shape: tuple, body: bytes, label: str, strict_utf8: bool = False):
    m = re.fullmatch(r"[<>|=]?([US])([0-9]+)", descr)
    if not m:
        raise ValueError(f"Unsupported string NPY dtype {descr!r} in {label}")
    kind, width_s = m.group(1), int(m.group(2))
    n_elem = 1
    for dim in shape:
        n_elem *= int(dim)
    item_bytes = width_s * (4 if kind == "U" else 1)
    if len(body) != n_elem * item_bytes:
        raise ValueError(f"NPY string payload length mismatch in {label}")
    if kind == "U":
        enc = "utf-32-be" if descr.startswith(">") else "utf-32-le"
        return [body[i * item_bytes:(i + 1) * item_bytes].decode(enc).rstrip("\x00") for i in range(n_elem)]
    enc_b = "utf-8" if strict_utf8 else "latin-1"
    return [body[i * item_bytes:(i + 1) * item_bytes].rstrip(b"\x00").decode(enc_b) for i in range(n_elem)]


def _inspect_npz_strings_strict(path: Path):
    raw = lzma.open(path, "rb").read() if path.name.endswith(".npz.xz") else path.read_bytes()
    n_str = 0
    n_emb_json = 0
    try:
        with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
            for info in zf.infolist():
                if not info.filename.endswith(".npy"):
                    continue
                b = zf.read(info.filename)
                if len(b) < 10 or b[:6] != b"\x93NUMPY":
                    raise ValueError(f"Invalid .npy header in {path.name}:{info.filename}")
                major = b[6]
                if major == 1:
                    hlen = struct.unpack("<H", b[8:10])[0]
                    hdr = ast.literal_eval(b[10:10 + hlen].decode("latin-1"))
                    body = b[10 + hlen:]
                else:
                    hlen = struct.unpack("<I", b[8:12])[0]
                    hdr = ast.literal_eval(b[12:12 + hlen].decode("utf-8"))
                    body = b[12 + hlen:]
                descr = str(hdr["descr"])
                shape = tuple(hdr["shape"])
                label = f"{path.name}:{info.filename}"
                is_emb = (path.name, info.filename) in EMBEDDED_JSON_NPY_MEMBERS or info.filename.lower().endswith("_json.npy")
                is_str = re.fullmatch(r"[<>|=]?[US][0-9]+", descr) is not None
                if is_emb and not is_str:
                    raise ValueError(f"Embedded JSON member {label} has non-string dtype {descr!r}")
                if is_str:
                    n_str += 1
                    elems = _decode_npy_string_elements(descr, shape, body, label, strict_utf8=is_emb)
                    for elem_txt in elems:
                        if "\u2013" in elem_txt or "\u2014" in elem_txt:
                            raise ValueError(f"Forbidden literal U+2013/U+2014 dash in {label}")
                        if is_emb:
                            parse_strict_json_str(elem_txt, label)
                    if is_emb:
                        if not elems:
                            raise ValueError(f"Empty embedded JSON array in {label}")
                        n_emb_json += 1
    finally:
        del raw
        gc.collect()
    return n_str, n_emb_json


def _validate_verdict_obj(v, label):
    if type(v) is not dict:
        raise ValueError(f"{label}: expected JSON object")
    if v.get("scale_version") != "1.0" or v.get("bundle_id") != EXPECTED_BUNDLE_ID or v.get("candidate_id") != EXPECTED_CANDIDATE_ID:
        raise ValueError(f"{label}: identity/version mismatch")
    if v.get("classification") != EXPECTED_CLASSIFICATION or v.get("class") != "A" or v.get("evidence") != "E2" or v.get("domain") != "PHYS":
        raise ValueError(f"{label}: Scale v1.0 grade mismatch")
    if v.get("status") != EXPECTED_STATUS:
        raise ValueError(f"{label}: unexpected status {v.get('status')!r}")
    if type(v.get("published_or_pushed")) is not bool or v.get("published_or_pushed") is not False:
        raise ValueError(f"{label}: published_or_pushed must be strict JSON boolean false")
    if type(v.get("machine_revision")) is not int or v.get("machine_revision") != EXPECTED_MACHINE_REVISION:
        raise ValueError(f"{label}: machine_revision must be strict int {EXPECTED_MACHINE_REVISION}")
    if type(v.get("data_acquisition_revision")) is not int or v.get("data_acquisition_revision") != EXPECTED_DATA_ACQUISITION_REVISION:
        raise ValueError(f"{label}: data_acquisition_revision must be strict int {EXPECTED_DATA_ACQUISITION_REVISION}")
    gates = v.get("gates")
    if type(gates) is not dict or set(gates.keys()) != EXPECTED_GATE_KEYS:
        raise ValueError(f"{label}: gate keys mismatch")
    n_true = 0
    for gk, gv in gates.items():
        if type(gv) is not bool or gv is not True:
            raise ValueError(f"{label}: gate {gk} must be strict JSON bool true, got {type(gv).__name__} ({gv!r})")
        n_true += 1
    if type(v.get("n_gates_passed")) is not int or v["n_gates_passed"] != n_true:
        raise ValueError(f"{label}: n_gates_passed mismatch")
    if type(v.get("n_gates_total")) is not int or v["n_gates_total"] != len(gates):
        raise ValueError(f"{label}: n_gates_total mismatch")


def _check_csv_float_eq(raw_tok: str, ref_val: float, fmt: str, label: str):
    expected_tok = format(float(ref_val), fmt)
    if raw_tok != expected_tok:
        raise ValueError(f"{label}: cell mismatch {raw_tok!r} != {expected_tok!r}")


def _check_csv_int_eq(raw_tok: str, ref_val: int, label: str):
    if raw_tok != str(int(ref_val)):
        raise ValueError(f"{label}: non-canonical or mismatched integer cell {raw_tok!r} != {str(int(ref_val))!r}")


def run_t1_t2_hygiene_and_parity(root: Path, manifest_map: dict):
    # AST check on all .py files
    for rel in sorted(manifest_map):
        if rel.endswith(".py"):
            src = (root / rel).read_text(encoding="utf-8")
            tree = ast.parse(src, filename=rel)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for al in node.names:
                        if al.name.split(".")[0] in FORBIDDEN_IMPORTS:
                            raise ValueError(f"Forbidden network import {al.name!r} in {rel}")
                elif isinstance(node, ast.ImportFrom):
                    if (node.module or "").split(".")[0] in FORBIDDEN_IMPORTS:
                        raise ValueError(f"Forbidden network import from {node.module!r} in {rel}")
                elif isinstance(node, ast.Attribute) and node.attr == "filterwarnings":
                    raise ValueError(f"Forbidden warnings.filterwarnings in {rel}")
                elif isinstance(node, ast.Name) and node.id == "filterwarnings":
                    raise ValueError(f"Forbidden filterwarnings reference in {rel}")

    n_json = n_png = n_emb = 0
    for rel in sorted(manifest_map):
        fp = root / rel
        if rel.endswith((".py", ".md", ".json", ".csv", ".txt")):
            txt = fp.read_text(encoding="utf-8")
            if "\u2013" in txt or "\u2014" in txt:
                raise ValueError(f"Forbidden U+2013/U+2014 dash in {rel}")
            if rel.endswith(".json"):
                load_strict_json(fp)
                n_json += 1
        elif rel.endswith(".png"):
            _inspect_png_strict(fp)
            n_png += 1
        elif rel.endswith((".npz", ".npz.xz")):
            _, emb_c = _inspect_npz_strings_strict(fp)
            n_emb += emb_c
    if n_emb != 3 or n_png != 3 or n_json != 7:
        raise ValueError(f"Expected 7 JSONs, 3 embedded archive JSONs, and 3 PNGs; got json={n_json}, emb={n_emb}, png={n_png}")

    # Strict verdict & metrics parity
    v_root = load_strict_json(root / "VERDICT.json")
    v_out = load_strict_json(root / "outputs" / "VERDICT.json")
    _validate_verdict_obj(v_root, "VERDICT.json")
    _validate_verdict_obj(v_out, "outputs/VERDICT.json")
    _canonical_strict_equal(v_root, v_out, "VERDICT")

    vm = load_strict_json(root / "outputs" / "verified_metrics.json")
    vs = vm.get("verdict_summary")
    if (
        vm.get("bundle_id") != EXPECTED_BUNDLE_ID
        or type(vm.get("machine_revision")) is not int or vm["machine_revision"] != EXPECTED_MACHINE_REVISION
        or type(vm.get("data_acquisition_revision")) is not int or vm["data_acquisition_revision"] != EXPECTED_DATA_ACQUISITION_REVISION
        or type(vs) is not dict
        or vs.get("classification") != EXPECTED_CLASSIFICATION
        or vs.get("status") != EXPECTED_STATUS
        or type(vs.get("n_gates_passed")) is not int or vs["n_gates_passed"] != 8
        or type(vs.get("n_gates_total")) is not int or vs["n_gates_total"] != 8
    ):
        raise ValueError("outputs/verified_metrics.json header/verdict_summary mismatch")

    # Table 1 complete row-by-row parity across ALL 15 rows (ALL 15 primary + ALL 15 MK2 fluxes, confirming + diagnostic!)
    with (root / "tables" / "table1_ephemerides_and_exposures.csv").open("r", encoding="utf-8", newline="") as f:
        t1 = list(csv.DictReader(f))
    all15 = vm.get("all_15_exposures_table1")
    if len(t1) != 15 or not isinstance(all15, list) or len(all15) != 15:
        raise ValueError(f"table1 expected 15 rows matching all_15_exposures_table1, got {len(t1)} / {type(all15).__name__}")
    bb_conf_exps = vm["mk2_nrs1_intervals"]["2.90_4.00_um"]["per_exposure_nJy"]
    diag_002_map = {r["exp_num"]: r for r in vm["diagnostic_excluded_visits"]["obs_002_unsuccessful"]}
    diag_001_map = {r["exp_num"]: r for r in vm["diagnostic_excluded_visits"]["obs_001_close_sep"]}
    conf_idx = 0
    for i, (r, ref, eph) in enumerate(zip(t1, all15, vm["orbit_summary"]["ephemerides"])):
        if r["obs_id"] != ref["obs_id"] or r["obs_id"] != eph["obs_id"] or r["visit_status"] != ref["visit_status"]:
            raise ValueError(f"table1 row {i} obs_id/visit_status mismatch")
        _check_csv_int_eq(r["exp_num"], ref["exp_num"], f"table1[{i}].exp_num")
        _check_csv_float_eq(r["expmid_mjd_utc"], ref["expmid_mjd_utc"], ".7f", f"table1[{i}].expmid_mjd_utc")
        for col in ("east_mas", "north_mas", "sep_mas", "pa_deg", "sigma_east_mas", "sigma_north_mas"):
            _check_csv_float_eq(r[col], ref[col], ".3f", f"table1[{i}].{col}")
        _check_csv_float_eq(r["mk2_nrs1_bb_nJy"], ref["mk2_nrs1_bb_nJy"], ".2f", f"table1[{i}].mk2_nrs1_bb_nJy")
        _check_csv_float_eq(r["makemake_nrs1_bb_uJy"], ref["makemake_nrs1_bb_uJy"], ".3f", f"table1[{i}].makemake_nrs1_bb_uJy")
        if ref["obs_id"] in ("003", "013"):
            _check_csv_float_eq(r["mk2_nrs1_bb_nJy"], bb_conf_exps[conf_idx], ".2f", f"table1[{i}].conf_mk2_cross")
            conf_idx += 1
        elif ref["obs_id"] == "002":
            dr = diag_002_map[ref["exp_num"]]
            _check_csv_float_eq(r["mk2_nrs1_bb_nJy"], dr["mk2_bb_nJy"], ".2f", f"table1[{i}].diag002_mk2")
            _check_csv_float_eq(r["makemake_nrs1_bb_uJy"], dr["makemake_bb_uJy"], ".3f", f"table1[{i}].diag002_prim")
        elif ref["obs_id"] == "001":
            dr = diag_001_map[ref["exp_num"]]
            _check_csv_float_eq(r["mk2_nrs1_bb_nJy"], dr["mk2_bb_nJy"], ".2f", f"table1[{i}].diag001_mk2")
            _check_csv_float_eq(r["makemake_nrs1_bb_uJy"], dr["makemake_bb_uJy"], ".3f", f"table1[{i}].diag001_prim")

    # Table 2 complete row-by-row parity (11 rows, EVERY cell against verified_metrics.json!)
    with (root / "tables" / "table2_mk2_11bin_spectrum.csv").open("r", encoding="utf-8", newline="") as f:
        t2 = list(csv.DictReader(f))
    if len(t2) != 11:
        raise ValueError(f"table2 expected 11 rows, got {len(t2)}")
    for i, (r, ref) in enumerate(zip(t2, vm["mk2_11bin_spectrum"])):
        for col, fmt in (
            ("w_lo_um", ".2f"), ("w_hi_um", ".2f"), ("w_mid_um", ".3f"), ("makemake_uJy", ".3f"),
            ("scaled_makemake_nJy", ".2f"), ("mk2_feb_nJy", ".2f"), ("mk2_jun_nJy", ".2f"),
            ("mk2_comb_nJy", ".2f"), ("mk2_comb_err_nJy", ".2f"), ("mk2_sky_rev_nJy", ".2f"),
            ("ctrl11_mean_nJy", ".2f"), ("contrast_pct", ".3f"),
        ):
            _check_csv_float_eq(r[col], ref[col], fmt, f"table2[{i}].{col}")

    # Table 3 complete row-by-row parity (6 unambiguous rows, including explicit error_definition & primary_estimator!)
    with (root / "tables" / "table3_mk2_intervals_and_nulls.csv").open("r", encoding="utf-8", newline="") as f:
        t3 = list(csv.DictReader(f))
    if len(t3) != 6:
        raise ValueError(f"table3 expected 6 rows, got {len(t3)}")
    t3_refs = [
        ("nrs1", "2.90-3.18_um", vm["mk2_nrs1_intervals"]["2.90_3.18_um"], "makemake_matched_ivw_uJy", "quadrature_sensitivity_envelope", "matched_ivw"),
        ("nrs1", "3.18-3.58_um_ch4", vm["mk2_nrs1_intervals"]["3.18_3.58_um"], "makemake_matched_ivw_uJy", "quadrature_sensitivity_envelope", "matched_ivw"),
        ("nrs1", "3.58-4.00_um", vm["mk2_nrs1_intervals"]["3.58_4.00_um"], "makemake_matched_ivw_uJy", "quadrature_sensitivity_envelope", "matched_ivw"),
        ("nrs1", "2.90-4.00_um_bb", vm["mk2_nrs1_intervals"]["2.90_4.00_um"], "makemake_matched_ivw_uJy", "quadrature_sensitivity_envelope", "matched_ivw"),
        ("nrs1", "3.18-3.58_excl_3.24-3.40_um", vm["mk2_nrs1_intervals"]["3.18_3.58_excl_3.24_3.40_um"], "makemake_matched_ivw_uJy", "quadrature_sensitivity_envelope", "matched_ivw"),
        ("nrs2", "4.22-5.20_um_inconclusive", vm["mk2_nrs2_4p22_5p20_um"], "makemake_uJy", "ctrl11_sd_only", "two_visit_arithmetic_mean"),
    ]
    for i, (r, (det_e, lbl_e, ref, mk_key, err_def_e, prim_est_e)) in enumerate(zip(t3, t3_refs)):
        if r["detector"] != det_e or r["interval_label"] != lbl_e:
            raise ValueError(f"table3[{i}] detector/label mismatch: {r['detector']}/{r['interval_label']}")
        if r["error_definition"] != err_def_e or r["primary_estimator"] != prim_est_e:
            raise ValueError(f"table3[{i}] estimator/error_definition mismatch: {r['error_definition']}/{r['primary_estimator']}")
        _check_csv_float_eq(r["feb_003_nJy"], ref["feb_003_nJy"], ".2f", f"table3[{i}].feb_003_nJy")
        _check_csv_float_eq(r["jun_013_nJy"], ref["jun_013_nJy"], ".2f", f"table3[{i}].jun_013_nJy")
        _check_csv_float_eq(r["combined_nJy"], ref["combined_nJy"], ".2f", f"table3[{i}].combined_nJy")
        _check_csv_float_eq(r["combined_unc_nJy"], ref["combined_err_nJy"], ".2f", f"table3[{i}].combined_unc_nJy")
        _check_csv_float_eq(r["ctrl11_mean_nJy"], ref["combined_ctrl11_mean_nJy"], ".2f", f"table3[{i}].ctrl11_mean_nJy")
        _check_csv_float_eq(r["ctrl11_sd_nJy"], ref["combined_ctrl11_sd_nJy"], ".2f", f"table3[{i}].ctrl11_sd_nJy")
        _check_csv_float_eq(r["ctrl11_max_pos_nJy"], ref["combined_ctrl11_max_pos_nJy"], ".2f", f"table3[{i}].ctrl11_max_pos_nJy")
        _check_csv_float_eq(r["makemake_uJy"], ref[mk_key], ".3f", f"table3[{i}].makemake_uJy")
        _check_csv_int_eq(r["n_exposures"], ref["n_exposures"], f"table3[{i}].n_exposures")
        _check_csv_int_eq(r["n_pos_exposures"], ref["n_confirming_positive"], f"table3[{i}].n_pos_exposures")
        if float(r["ctrl11_sd_nJy"]) <= 0.0:
            raise ValueError(f"table3[{i}] non-positive ctrl11_sd_nJy")

    # Table 4 complete row-by-row parity (21 rows, EVERY column including units & notes!)
    with (root / "tables" / "table4_robustness_and_exploratory_outer.csv").open("r", encoding="utf-8", newline="") as f:
        t4 = list(csv.DictReader(f))
    if len(t4) != 21:
        raise ValueError(f"table4 expected 21 rows, got {len(t4)}")
    pd_m = vm["physical_distinction"]
    sp_m = vm["alternating_splits"]
    s3_m = vm["s3d_moffat_crosscheck"]
    ex_m = vm["exploratory_outer_field_note"]
    t4_expected = [
        ("spectral_robustness", "matched_ivw_excess", "nJy", f"{pd_m['excess_combined_nJy']:.2f}", f"{pd_m['excess_ctrl11_sd_nJy']:.2f}", "primary=matched_excess_secondary=11ctrl_sd"),
        ("spectral_robustness", "diagonal_wls_outside_scale", "nJy", f"{pd_m['excess_wls_outside_scale_nJy']:.2f}", f"{pd_m['excess_combined_nJy']:.2f}", "primary=wls_excess_secondary=matched_ivw_excess"),
        ("spectral_robustness", "matched_contrast_jump_J", "dimensionless", f"{pd_m['contrast_jump_factor']:.3f}", f"{pd_m['contrast_jump_angular_sd']:.3f}", f"primary=matched_J_secondary=first_order_angular_sd_jk_sd_{pd_m['contrast_jump_jackknife_sd']:.3f}"),
    ] + [
        ("alt_ch4_mask", am["mask_label"], "nJy", f"{am['excess_nJy']:.2f}", f"{am['ctrl11_sd_nJy']:.2f}", "primary=matched_excess_secondary=11ctrl_sd")
        for am in pd_m["alternative_ch4_masks"]
    ] + [
        ("exposure_influence", "odd_exposures_1_3", "nJy", f"{sp_m['split_odd_nJy']:.2f}", f"{sp_m['split_odd_excess_nJy']:.2f}", "primary=bb_secondary=matched_excess"),
        ("exposure_influence", "even_exposures_2_4", "nJy", f"{sp_m['split_even_nJy']:.2f}", f"{sp_m['split_even_excess_nJy']:.2f}", "primary=bb_secondary=matched_excess"),
        ("exposure_influence", "jun_first_two_dithers", "nJy", f"{sp_m['jun_first_two_bb_nJy']:.2f}", f"{sp_m['jun_first_two_excess_nJy']:.2f}", "primary=bb_secondary=matched_excess"),
        ("exposure_influence", "jun_last_two_dithers", "nJy", f"{sp_m['jun_last_two_bb_nJy']:.2f}", f"{sp_m['jun_last_two_excess_nJy']:.2f}", "primary=bb_secondary=matched_excess"),
        ("exposure_influence", "drop_jun_3_and_4", "nJy", f"{sp_m['drop_jun_3_4_bb_nJy']:.2f}", f"{sp_m['drop_jun_3_4_excess_nJy']:.2f}", "primary=bb_secondary=matched_excess"),
        ("exposure_influence", "delete_one_jackknife_sd", "nJy", f"{sp_m['jackknife_bb_sd_nJy']:.2f}", f"{sp_m['jackknife_excess_sd_nJy']:.2f}", "primary=bb_jk_sd_secondary=excess_jk_sd"),
        ("s3d_crosscheck", "moffat_ch4_feb_vs_jun", "nJy", f"{s3_m['feb_ch4_mean_nJy']:.2f}", f"{s3_m['jun_ch4_mean_nJy']:.2f}", "primary=feb_mean_secondary=jun_mean_corroborative_only"),
    ] + [
        ("exploratory_outer_uncalibrated", f"{dl}_{ak}_arcsec", "sn_ratio", f"{ex_m[dl]['annulus_max_sn'][ak]:.3f}", f"{ex_m[dl]['unconfirmed_single_epoch_jun_peak']['sn']:.2f}", "primary=annulus_max_min_two_epoch_sn_secondary=field_wide_0.50_1.25_unconfirmed_jun_peak_no_completeness_claimed")
        for dl in ("nrs1", "nrs2") for ak in ("0.50_0.75", "0.75_1.00", "1.00_1.25")
    ]
    for i, (r, exp_tup) in enumerate(zip(t4, t4_expected)):
        got_tup = (r["test_group"], r["test_label"], r["units"], r["primary_value"], r["secondary_value"], r["notes"])
        if got_tup != exp_tup:
            raise ValueError(f"table4[{i}] mismatch: got {got_tup}, expected {exp_tup}")

    # REPORT.md, README.md, GATE_V0_REPORT.md headline numeric, scaled prediction, estimator-label, restraint, and attribution parity
    rep_lines = (root / "REPORT.md").read_text(encoding="utf-8").splitlines()
    if not rep_lines or rep_lines[0] != EXPECTED_CLASSIFICATION:
        raise ValueError(f"REPORT.md Line 1 mismatch: {rep_lines[0] if rep_lines else ''!r}")
    rep_txt = "\n".join(rep_lines)
    bb_m = vm["mk2_nrs1_intervals"]["2.90_4.00_um"]
    ch_m = vm["mk2_nrs1_intervals"]["3.18_3.58_um"]
    sk_m = vm["shared_sky_verification"]
    req_report_tokens = [
        f"{bb_m['combined_nJy']:.2f} +/- {bb_m['combined_err_nJy']:.2f} nJy",
        f"{ch_m['combined_nJy']:.2f} +/- {ch_m['combined_err_nJy']:.2f} nJy",
        f"{pd_m['contrast_jump_factor']:.3f}x",
        f"{pd_m['contrast_3.18_3.58_pct']:.4f}%",
        f"{pd_m['contrast_outside_ch4_pct']:.4f}%",
        f"predicts **`{pd_m['scaled_makemake_pred_ch4_nJy']:.2f} nJy`**",
        f"+{pd_m['excess_combined_nJy']:.2f} +/- {pd_m['excess_combined_err_nJy']:.2f} nJy",
        f"+{pd_m['excess_excl_3p24_3p40_nJy']:.2f} +/- {pd_m['excess_excl_3p24_3p40_err_nJy']:.2f} nJy",
        f"{sk_m['sky_reversed_bb_nJy']:.2f} nJy",
        f"+{sk_m['sky_reversed_excess_nJy']:.2f} +/- {sk_m['sky_reversed_excess_err_nJy']:.2f} nJy",
        f"angular sensitivity SD `{pd_m['contrast_jump_angular_sd']:.3f}`",
        f"jackknife SD `{pd_m['contrast_jump_jackknife_sd']:.3f}`",
        f"| `49.090` | `arith. mean` / `11`-ctrl SD only |",
        "A/B = [sci_cal / (sci_rate - bck_rate)] / [bck_cal / bck_rate]",
        "No MK2 methane-gas",
        "no quantitative completeness fraction",
    ]
    for tok in req_report_tokens:
        if tok not in rep_txt:
            raise ValueError(f"REPORT.md missing required verified parity/restraint token: {tok!r}")
    jump_tok = f"{pd_m['contrast_jump_factor']:.3f}x"
    alt_jumps = [r["contrast_jump_factor"] for r in pd_m["alternative_ch4_masks"]]
    expected_x_tokens = [jump_tok, jump_tok, f"{min(alt_jumps):.3f}x", f"{max(alt_jumps):.3f}x"]
    found_x_tokens = re.findall(r"\b[0-9]+\.[0-9]{3}x\b", rep_txt)
    if found_x_tokens != expected_x_tokens:
        raise ValueError(f"REPORT.md 3-decimal contrast-jump tokens mismatch: got {found_x_tokens}, expected {expected_x_tokens}")
    for tok_2x in (
        f"{bb_m['combined_nJy']:.2f} +/- {bb_m['combined_err_nJy']:.2f}",
        f"+{pd_m['excess_combined_nJy']:.2f} +/- {pd_m['excess_combined_err_nJy']:.2f} nJy",
    ):
        if rep_txt.count(tok_2x) != 2:
            raise ValueError(f"REPORT.md expected exactly 2 occurrences of {tok_2x!r}, got {rep_txt.count(tok_2x)}")
    if "136 km" in rep_txt or "6.3 sigma" in rep_txt:
        raise ValueError("REPORT.md contains retired Rev 1 overstatement ('136 km' or '6.3 sigma')")

    gv0_md = (root / "GATE_V0_REPORT.md").read_text(encoding="utf-8")
    readme_md = (root / "README.md").read_text(encoding="utf-8")
    for dname, dtxt in (("GATE_V0_REPORT.md", gv0_md), ("README.md", readme_md)):
        for req_attr in ("Gary Aryg", "Haden Wasserbaech", "10.17909/j49g-w384", "4498", "6606", "7615"):
            if req_attr not in dtxt:
                raise ValueError(f"{dname} missing required attribution token {req_attr!r}")
        if "136 km" in dtxt or "0 Makemake PRs" in dtxt:
            raise ValueError(f"{dname} contains retired Rev 1 claim")

    return n_json, n_png, n_emb


# ---------------------------------------------------------------------------
# Suspended-Start Drained Win32 Job Object Runner & Dual Cold Replay (T3)
# ---------------------------------------------------------------------------

def run_in_win32_job(cmd, cwd, env, timeout_s=480):
    if os.name != "nt":
        res = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout_s)
        return res.returncode, res.stdout, res.stderr, 0.0

    from ctypes import wintypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    CREATE_SUSPENDED = 0x00000004
    CREATE_NO_WINDOW = 0x08000000
    CREATE_UNICODE_ENVIRONMENT = 0x00000400
    STARTF_USESTDHANDLES = 0x00000100
    HANDLE_FLAG_INHERIT = 0x00000001
    WAIT_OBJECT_0 = 0x00000000
    WAIT_TIMEOUT = 0x00000102
    WAIT_FAILED = 0xFFFFFFFF
    JOB_OBJECT_INFO_BASIC = 1
    JOB_OBJECT_INFO_EXTENDED = 9

    class SECURITY_ATTRIBUTES(ctypes.Structure):
        _fields_ = [("nLength", wintypes.DWORD), ("lpSecurityDescriptor", wintypes.LPVOID), ("bInheritHandle", wintypes.BOOL)]

    class STARTUPINFOW(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD), ("lpReserved", wintypes.LPWSTR), ("lpDesktop", wintypes.LPWSTR),
            ("lpTitle", wintypes.LPWSTR), ("dwX", wintypes.DWORD), ("dwY", wintypes.DWORD),
            ("dwXSize", wintypes.DWORD), ("dwYSize", wintypes.DWORD), ("dwXCountChars", wintypes.DWORD),
            ("dwYCountChars", wintypes.DWORD), ("dwFillAttribute", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
            ("wShowWindow", wintypes.WORD), ("cbReserved2", wintypes.WORD), ("lpReserved2", ctypes.c_void_p),
            ("hStdInput", wintypes.HANDLE), ("hStdOutput", wintypes.HANDLE), ("hStdError", wintypes.HANDLE),
        ]

    class PROCESS_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("hProcess", wintypes.HANDLE), ("hThread", wintypes.HANDLE),
            ("dwProcessId", wintypes.DWORD), ("dwThreadId", wintypes.DWORD),
        ]

    class JOBOBJECT_BASIC_ACCOUNTING_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("TotalUserTime", ctypes.c_int64), ("TotalKernelTime", ctypes.c_int64),
            ("ThisPeriodTotalUserTime", ctypes.c_int64), ("ThisPeriodTotalKernelTime", ctypes.c_int64),
            ("TotalPageFaultCount", wintypes.DWORD), ("TotalProcesses", wintypes.DWORD),
            ("ActiveProcesses", wintypes.DWORD), ("TotalTerminatedProcesses", wintypes.DWORD),
        ]

    class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
            ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class IO_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("ReadOperationCount", ctypes.c_uint64), ("WriteOperationCount", ctypes.c_uint64),
            ("OtherOperationCount", ctypes.c_uint64), ("ReadTransferCount", ctypes.c_uint64),
            ("WriteTransferCount", ctypes.c_uint64), ("OtherTransferCount", ctypes.c_uint64),
        ]

    class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
            ("IoInfo", IO_COUNTERS),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    k32.CreateJobObjectW.argtypes = [wintypes.LPVOID, wintypes.LPCWSTR]
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    k32.AssignProcessToJobObject.restype = wintypes.BOOL
    k32.QueryInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    k32.QueryInformationJobObject.restype = wintypes.BOOL
    k32.CreatePipe.argtypes = [ctypes.POINTER(wintypes.HANDLE), ctypes.POINTER(wintypes.HANDLE), ctypes.POINTER(SECURITY_ATTRIBUTES), wintypes.DWORD]
    k32.CreatePipe.restype = wintypes.BOOL
    k32.SetHandleInformation.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD]
    k32.SetHandleInformation.restype = wintypes.BOOL
    k32.CreateProcessW.argtypes = [
        wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.LPVOID, wintypes.LPVOID,
        wintypes.BOOL, wintypes.DWORD, wintypes.LPVOID, wintypes.LPCWSTR,
        ctypes.POINTER(STARTUPINFOW), ctypes.POINTER(PROCESS_INFORMATION),
    ]
    k32.CreateProcessW.restype = wintypes.BOOL
    k32.ResumeThread.argtypes = [wintypes.HANDLE]
    k32.ResumeThread.restype = wintypes.DWORD
    k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k32.WaitForSingleObject.restype = wintypes.DWORD
    k32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    k32.GetExitCodeProcess.restype = wintypes.BOOL
    k32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
    k32.TerminateJobObject.restype = wintypes.BOOL
    k32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    k32.TerminateProcess.restype = wintypes.BOOL
    k32.ReadFile.argtypes = [wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
    k32.ReadFile.restype = wintypes.BOOL
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    k32.CloseHandle.restype = wintypes.BOOL

    h_job = None
    out_r, out_w = wintypes.HANDLE(), wintypes.HANDLE()
    err_r, err_w = wintypes.HANDLE(), wintypes.HANDLE()
    pi = PROCESS_INFORMATION()
    t_out = t_err = None
    out_chunks, err_chunks = [], []
    out_w_closed = err_w_closed = False

    try:
        h_job = k32.CreateJobObjectW(None, None)
        if not h_job:
            raise RuntimeError(f"CreateJobObjectW failed: {ctypes.get_last_error()}")
        sa = SECURITY_ATTRIBUTES(ctypes.sizeof(SECURITY_ATTRIBUTES), None, True)
        if not k32.CreatePipe(ctypes.byref(out_r), ctypes.byref(out_w), ctypes.byref(sa), 0):
            raise RuntimeError("CreatePipe stdout failed")
        if not k32.CreatePipe(ctypes.byref(err_r), ctypes.byref(err_w), ctypes.byref(sa), 0):
            raise RuntimeError("CreatePipe stderr failed")
        k32.SetHandleInformation(out_r, HANDLE_FLAG_INHERIT, 0)
        k32.SetHandleInformation(err_r, HANDLE_FLAG_INHERIT, 0)

        cmd_str = subprocess.list2cmdline(cmd)
        env_block = "\0".join(f"{k}={v}" for k, v in env.items()) + "\0\0"
        env_buf = ctypes.create_unicode_buffer(env_block)
        si = STARTUPINFOW()
        si.cb = ctypes.sizeof(STARTUPINFOW)
        si.dwFlags = STARTF_USESTDHANDLES
        si.hStdOutput = out_w
        si.hStdError = err_w

        ok = k32.CreateProcessW(
            None, ctypes.create_unicode_buffer(cmd_str), None, None, True,
            CREATE_SUSPENDED | CREATE_NO_WINDOW | CREATE_UNICODE_ENVIRONMENT,
            env_buf, str(cwd), ctypes.byref(si), ctypes.byref(pi),
        )
        k32.CloseHandle(out_w); out_w_closed = True
        k32.CloseHandle(err_w); err_w_closed = True
        if not ok:
            raise RuntimeError(f"CreateProcessW failed: winerr={ctypes.get_last_error()}")

        if not k32.AssignProcessToJobObject(h_job, pi.hProcess):
            err_no = ctypes.get_last_error()
            k32.TerminateProcess(pi.hProcess, 1)
            k32.WaitForSingleObject(pi.hProcess, 5000)
            raise RuntimeError(f"AssignProcessToJobObject failed: winerr={err_no}")

        def _drain(h_pipe, bucket):
            buf = ctypes.create_string_buffer(65536)
            n_read = wintypes.DWORD(0)
            while k32.ReadFile(h_pipe, buf, 65536, ctypes.byref(n_read), None) and n_read.value > 0:
                bucket.append(buf.raw[:n_read.value])

        t_out = threading.Thread(target=_drain, args=(out_r, out_chunks), daemon=True)
        t_err = threading.Thread(target=_drain, args=(err_r, err_chunks), daemon=True)
        t_out.start(); t_err.start()

        if k32.ResumeThread(pi.hThread) == 0xFFFFFFFF:
            err_no = ctypes.get_last_error()
            k32.TerminateJobObject(h_job, 1)
            raise RuntimeError(f"ResumeThread failed: winerr={err_no}")

        wait_rc = k32.WaitForSingleObject(pi.hProcess, int(timeout_s * 1000))
        if wait_rc == WAIT_TIMEOUT:
            k32.TerminateJobObject(h_job, 1)
            raise RuntimeError(f"Job timed out after {timeout_s}s")
        if wait_rc == WAIT_FAILED or wait_rc != WAIT_OBJECT_0:
            k32.TerminateJobObject(h_job, 1)
            raise RuntimeError(f"WaitForSingleObject failed: rc={wait_rc}")

        exit_code = wintypes.DWORD(0)
        if not k32.GetExitCodeProcess(pi.hProcess, ctypes.byref(exit_code)):
            raise RuntimeError("GetExitCodeProcess failed")

        basic = JOBOBJECT_BASIC_ACCOUNTING_INFORMATION()
        ret_len = wintypes.DWORD(0)
        observed_zero = False
        deadline = time.monotonic() + 30.0
        while time.monotonic() < deadline:
            if k32.QueryInformationJobObject(
                h_job, JOB_OBJECT_INFO_BASIC, ctypes.byref(basic), ctypes.sizeof(basic), ctypes.byref(ret_len)
            ) and ret_len.value == ctypes.sizeof(basic):
                if basic.ActiveProcesses == 0 and basic.TotalProcesses >= 1:
                    observed_zero = True
                    break
            time.sleep(0.05)
        if not observed_zero:
            k32.TerminateJobObject(h_job, 1)
            raise RuntimeError(f"Failed to drain ActiveProcesses==0 (Active={basic.ActiveProcesses})")

        ext = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        ret_len2 = wintypes.DWORD(0)
        if not k32.QueryInformationJobObject(
            h_job, JOB_OBJECT_INFO_EXTENDED, ctypes.byref(ext), ctypes.sizeof(ext), ctypes.byref(ret_len2)
        ) or ret_len2.value != ctypes.sizeof(ext):
            raise RuntimeError("QueryInformationJobObject(EXTENDED) failed")
        if int(ext.PeakJobMemoryUsed) <= 0:
            raise RuntimeError(f"Non-positive PeakJobMemoryUsed={ext.PeakJobMemoryUsed}")
        peak_mib = float(ext.PeakJobMemoryUsed) / (1024.0 * 1024.0)

        t_out.join(timeout=10.0); t_err.join(timeout=10.0)
        return int(exit_code.value), b"".join(out_chunks).decode("utf-8", errors="replace"), b"".join(err_chunks).decode("utf-8", errors="replace"), peak_mib
    finally:
        if t_out is not None and t_out.is_alive():
            t_out.join(timeout=2.0)
        if t_err is not None and t_err.is_alive():
            t_err.join(timeout=2.0)
        if not out_w_closed and out_w.value:
            k32.CloseHandle(out_w)
        if not err_w_closed and err_w.value:
            k32.CloseHandle(err_w)
        if out_r.value:
            k32.CloseHandle(out_r)
        if err_r.value:
            k32.CloseHandle(err_r)
        if pi.hThread:
            k32.CloseHandle(pi.hThread)
        if pi.hProcess:
            k32.CloseHandle(pi.hProcess)
        if h_job:
            k32.CloseHandle(h_job)


def _offline_env():
    env = os.environ.copy()
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    env["MKL_NUM_THREADS"] = "1"
    env["NUMEXPR_NUM_THREADS"] = "1"
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for pk in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY"):
        env[pk] = "http://127.0.0.1:9"
    env["NO_PROXY"] = ""
    return env


def run_t3_dual_cold_replays(root: Path, sealed_map: dict, sealed_pin: str):
    peaks = []
    replay_digs = []
    for run_idx in (1, 2):
        tmp_dir = Path(tempfile.mkdtemp(prefix=f"cold_mk2v2_r{run_idx}_"))
        try:
            work = tmp_dir / "bundle"
            shutil.copytree(root, work)
            for rel in GENERATED_REL_PATHS:
                p = work / rel
                if p.exists():
                    p.unlink()
            for dname in ("figures", "outputs", "tables"):
                dp = work / dname
                if dp.exists():
                    shutil.rmtree(dp)
            ok_c, msg_c, _ = verify_custody(work, sealed_pin, allow_all_generated_absent=True)
            if not ok_c:
                raise ValueError(f"Cold seed #{run_idx} custody pre-check failed: {msg_c}")
            cmd = [sys.executable, "-B", "-W", "error::RuntimeWarning", str(work / "reproduce_all.py")]
            rc, out_s, err_s, peak_mib = run_in_win32_job(cmd, work, _offline_env(), timeout_s=480)
            if rc != 0:
                raise ValueError(f"Cold replay #{run_idx} failed rc={rc}: stderr={err_s!r}")
            if err_s != "":
                raise ValueError(f"Cold replay #{run_idx} non-empty stderr ({len(err_s)} B): {err_s[:300]!r}")
            if os.name == "nt" and (peak_mib <= 0.0 or peak_mib > MAX_JOB_PEAK_MIB):
                raise ValueError(f"Cold replay #{run_idx} PeakJobMemoryUsed={peak_mib:.2f} MiB > {MAX_JOB_PEAK_MIB}")
            ok_post, msg_post, post_map = verify_custody(work, sealed_pin, allow_all_generated_absent=False)
            if not ok_post:
                raise ValueError(f"Cold replay #{run_idx} post-custody failed: {msg_post}")
            digs = {rel: sha256_file(work / rel) for rel in sorted(post_map)}
            if digs != sealed_map:
                mism = [r for r in digs if digs[r] != sealed_map[r]]
                raise ValueError(f"Cold replay #{run_idx} byte mismatch on {mism}")
            peaks.append(round(peak_mib, 2))
            replay_digs.append(digs)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
    if replay_digs[0] != replay_digs[1]:
        raise ValueError("Cold replay #1 != Cold replay #2")
    return peaks


# ---------------------------------------------------------------------------
# T4: Isolated Counterfactual, Validator Negative & Real-Pipeline Tamper Suite
# ---------------------------------------------------------------------------

PROBE_SCRIPT_T4 = r"""
import copy, hashlib, io, json, lzma, math, os, shutil, struct, subprocess, sys, tempfile, zipfile, zlib
import numpy as np

root = sys.argv[1]
sys.path.insert(0, root)
import reproduce_all as ra

def check(cond, msg):
    if not cond:
        raise RuntimeError(msg)

def sha256_f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()

def sync_prov(ddir, fn):
    pp = os.path.join(ddir, "acquisition_provenance.json")
    prov = json.load(open(pp, "r", encoding="utf-8"))
    fp = os.path.join(ddir, fn)
    prov["frozen_data_inventory"][fn]["bytes"] = os.path.getsize(fp)
    prov["frozen_data_inventory"][fn]["sha256"] = sha256_f(fp)
    with open(pp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(prov, f, indent=2, ensure_ascii=True, allow_nan=False)

def build_raw_zip_with_duplicate(entries):
    # Constructs a valid uncompressed ZIP directly via struct so duplicate member names NEVER trigger zipfile's UserWarning!
    body = bytearray()
    cd = bytearray()
    for name_s, data in entries:
        nb = name_s.encode("utf-8")
        crc = zlib.crc32(data) & 0xFFFFFFFF
        sz = len(data)
        off = len(body)
        body += struct.pack("<IHHHHHIIIHH", 0x04034B50, 20, 0, 0, 0, 0, crc, sz, sz, len(nb), 0) + nb + data
        cd += struct.pack("<IHHHHHHIIIHHHHHII", 0x02014B50, 20, 20, 0, 0, 0, 0, crc, sz, sz, len(nb), 0, 0, 0, 0, 0, off) + nb
    cd_off = len(body)
    eocd = struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, len(entries), len(entries), len(cd), cd_off, 0)
    return bytes(body + cd + eocd)

# T4a: Direct classify_scale_v1 counterfactual & precision-boundary witnesses (33 cases)
base_m = json.load(open(os.path.join(root, "outputs", "verified_metrics.json"), "r", encoding="utf-8"))
base_g0 = json.load(open(os.path.join(root, "data", "gate_v0_live_receipts.json"), "r", encoding="utf-8"))
v0 = ra.classify_scale_v1(base_m, base_g0)
check(v0["n_gates_passed"] == 8 and v0["classification"] == "A \u00b7 E2 \u00b7 [PHYS]", f"clean failed: {v0}")

def cf_case(name, mut_m, mut_g0, exp_gate_false, exp_cls):
    mm = copy.deepcopy(base_m)
    gg = copy.deepcopy(base_g0)
    if mut_m:
        mut_m(mm)
    if mut_g0:
        mut_g0(gg)
    res = ra.classify_scale_v1(mm, gg)
    check(res["gates"][exp_gate_false] is False, f"CF {name}: expected {exp_gate_false}=False, got {res['gates']}")
    check(res["classification"] == exp_cls and "E0" not in res["classification"], f"CF {name}: expected {exp_cls}, got {res['classification']}")

cf_case("g1_low_pos_count", lambda m: m["mk2_nrs1_intervals"]["2.90_4.00_um"].__setitem__("n_confirming_positive", 5), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g1_8neg_exps_stale_counter", lambda m: m["mk2_nrs1_intervals"]["2.90_4.00_um"].__setitem__("per_exposure_nJy", [-10.0]*8), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g1_neg_sd", lambda m: m["mk2_nrs1_intervals"]["2.90_4.00_um"].__setitem__("combined_ctrl11_sd_nJy", -5.0), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g1_neg_ch4_signal", lambda m: m["mk2_nrs1_intervals"]["3.18_3.58_um"].__setitem__("combined_nJy", -20.0), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g2_300mas_stale_norm", lambda m: m["astrometric_lock"].__setitem__("combined_peak_dE_mas", 300.0), None, "G2_astrometric_lock_and_orbit_ellipse", "B \u00b7 E1 \u00b7 [PHYS]")
cf_case("g3_low_jump", lambda m: m["physical_distinction"].__setitem__("contrast_jump_factor", 1.05), None, "G3_methane_band_contrast_jump_and_excess", "VALIDATION_FAILED")
cf_case("g3_neg_err", lambda m: m["physical_distinction"].__setitem__("excess_combined_err_nJy", -12.0), None, "G3_methane_band_contrast_jump_and_excess", "VALIDATION_FAILED")
cf_case("g4_gas_claimed", lambda m: m["scientific_restraint"].__setitem__("no_mk2_methane_gas_claimed", False), None, "G4_methane_gas_exclusion_and_sky_reversal", "VALIDATION_FAILED")
cf_case("g4_int1_restraint", lambda m: m["scientific_restraint"].__setitem__("no_mk2_methane_gas_claimed", 1), None, "G4_methane_gas_exclusion_and_sky_reversal", "VALIDATION_FAILED")
cf_case("g4_empty_rate_checks_stale_cnt", lambda m: m["shared_sky_verification"].__setitem__("rate_checks", []), None, "G4_methane_gas_exclusion_and_sky_reversal", "VALIDATION_FAILED")
cf_case("g5_high_stellar_null", lambda m: m["psf_calibration_and_nulls"].__setitem__("stellar_null_bb_max_pos_pct", 1.25), None, "G5_psf_calspec_lopo_and_156_stellar_nulls", "B \u00b7 E1 \u00b7 [PHYS]")
cf_case("g6_zero_nrs1_flat_stale_tot", lambda m: m["native_injections"].__setitem__("n_nrs1_flat", 0), None, "G6_native_injections_throughput_and_spectral_bias", "B \u00b7 E1 \u00b7 [PHYS]")
cf_case("g8_prior_found", None, lambda g: g.__setitem__("prior_two_epoch_jwst_g395h_mk2_spectral_distinction_found", True), "G8_gate_v0_receipts_and_honest_restraint", "B \u00b7 E1 \u00b7 [PHYS]")
cf_case("g8_empty_queries_stale_cnt", None, lambda g: g.__setitem__("queries", []), "G8_gate_v0_receipts_and_honest_restraint", "B \u00b7 E1 \u00b7 [PHYS]")
cf_case("g8_outer_completeness_claimed", lambda m: m["exploratory_outer_field_note"].__setitem__("quantitative_completeness_claimed", True), None, "G8_gate_v0_receipts_and_honest_restraint", "B \u00b7 E1 \u00b7 [PHYS]")
# 7 NEW Astra R2 Section 7.2 single-field reported-record witnesses!
cf_case("g1_band_combined_err_neg1", lambda m: m["mk2_nrs1_intervals"]["3.18_3.58_um"].__setitem__("combined_err_nJy", -1.0), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g1_bb_feb_err_zero", lambda m: m["mk2_nrs1_intervals"]["2.90_4.00_um"].__setitem__("feb_003_err_nJy", 0.0), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g1_band_jun_ctrl_sd_neg1", lambda m: m["mk2_nrs1_intervals"]["3.18_3.58_um"].__setitem__("jun_ctrl11_sd_nJy", -1.0), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g1_bb_n_exposures_zero", lambda m: m["mk2_nrs1_intervals"]["2.90_4.00_um"].__setitem__("n_exposures", 0), None, "G1_two_epoch_nrs1_broadband_and_8of8_positive", "VALIDATION_FAILED")
cf_case("g6_nrs1_planted_1e8", lambda m: m["native_injections"].__setitem__("nrs1_planted_nJy", 100000000.0), None, "G6_native_injections_throughput_and_spectral_bias", "B \u00b7 E1 \u00b7 [PHYS]")
cf_case("g5_lopo_row_mean_mismatch", lambda m: m["psf_calibration_and_nulls"]["lopo_per_exposure_nrs1"][0].__setitem__("cal_ratio", 0.50), None, "G5_psf_calspec_lopo_and_156_stellar_nulls", "B \u00b7 E1 \u00b7 [PHYS]")
cf_case("g7_s3d_stale_mean", lambda m: m["s3d_moffat_crosscheck"]["per_cube"][0].__setitem__("ch4_mk2_nJy", -500.0), None, "G7_independent_s3d_moffat_and_split_consistency", "B \u00b7 E1 \u00b7 [PHYS]")

# 11 NEW Astra R3 Section 1 & Section 7 full-precision boundary & separated-role controls!
def bnd_case(name, mut_m, raw_dict, exp_gate_name, exp_gate_val, exp_cls, also_record_only=False):
    mm = copy.deepcopy(base_m)
    if mut_m:
        mut_m(mm)
    res = ra.classify_scale_v1(mm, copy.deepcopy(base_g0), raw_unrounded=raw_dict)
    check(res["gates"][exp_gate_name] is exp_gate_val, f"BND {name}: expected {exp_gate_name}={exp_gate_val}, got {res['gates']}")
    check(res["classification"] == exp_cls and "E0" not in res["classification"], f"BND {name}: expected {exp_cls}, got {res['classification']}")
    if also_record_only:
        res_ro = ra.classify_scale_v1(mm, copy.deepcopy(base_g0), raw_unrounded=None)
        check(res_ro["gates"][exp_gate_name] is exp_gate_val and res_ro["classification"] == exp_cls,
              f"BND {name} (record-only): expected {exp_gate_name}={exp_gate_val}/{exp_cls}, got {res_ro['gates'][exp_gate_name]}/{res_ro['classification']}")

def _mut_g5_lower_bnd(m):
    lp = m["psf_calibration_and_nulls"]["lopo_per_exposure_nrs1"]
    cur_m = sum(r["cal_ratio"] for r in lp) / len(lp)
    g_scale = 0.91999995 / cur_m
    for r in lp:
        r["cal_ratio"] = r["cal_ratio"] * g_scale
    new_m = sum(r["cal_ratio"] for r in lp) / len(lp)
    new_sd = math.sqrt(sum((r["cal_ratio"] - new_m) ** 2 for r in lp) / (len(lp) - 1))
    check(abs(new_m - 0.91999995) < 1e-12 and round(new_m, 5) == 0.92, "g5 bnd setup")
    check(sum(round(r["cal_ratio"], 6) for r in lp) / len(lp) > 0.92, "g5 6-dec rounding trap setup")
    m["psf_calibration_and_nulls"]["nrs1_lopo_cal_ratio"] = round(new_m, 5)
    m["psf_calibration_and_nulls"]["nrs1_lopo_cal_sd"] = round(new_sd, 5)

def _mut_g7_s3d_sign(m, val):
    c003 = [c for c in m["s3d_moffat_crosscheck"]["per_cube"] if c["obs_id"] == "003"]
    c013 = [c for c in m["s3d_moffat_crosscheck"]["per_cube"] if c["obs_id"] == "013"]
    for c in c003:
        c["ch4_mk2_nJy"] = val
    jun_m = sum(c["ch4_mk2_nJy"] for c in c013) / 4.0
    m["s3d_moffat_crosscheck"]["feb_ch4_mean_nJy"] = round(val, 2)
    m["s3d_moffat_crosscheck"]["combined_ch4_mean_nJy"] = round(0.5 * (val + jun_m), 2)

bnd_case("g5_lopo_0p91999995_disp_0p92_fail", _mut_g5_lower_bnd, {"cal1": 0.91999995},
         "G5_psf_calspec_lopo_and_156_stellar_nulls", False, "B \u00b7 E1 \u00b7 [PHYS]", also_record_only=True)
bnd_case("g3_rounded_env_32p586_disp_32p59_pass",
         lambda m: (m["physical_distinction"].__setitem__("excess_combined_nJy", 114.06), m["physical_distinction"].__setitem__("excess_combined_err_nJy", 32.59)),
         {"excess_cmb_nJy": 114.05693097719052, "excess_cmb_env": 32.586},
         "G3_methane_band_contrast_jump_and_excess", True, "A \u00b7 E2 \u00b7 [PHYS]")
bnd_case("g3_rounded_env_114p050_vs_32p586_fail",
         lambda m: (m["physical_distinction"].__setitem__("excess_combined_nJy", 114.05), m["physical_distinction"].__setitem__("excess_combined_err_nJy", 32.59)),
         {"excess_cmb_nJy": 114.050, "excess_cmb_env": 32.586},
         "G3_methane_band_contrast_jump_and_excess", False, "VALIDATION_FAILED")
bnd_case("g3_raw_jump_2p4999_disp_2p500_fail",
         lambda m: m["physical_distinction"].__setitem__("contrast_jump_factor", 2.500),
         {"contrast_jump": 2.4999},
         "G3_methane_band_contrast_jump_and_excess", False, "VALIDATION_FAILED")
bnd_case("g5_stellar_max_0p499996_disp_0p50000_pass",
         lambda m: m["psf_calibration_and_nulls"].__setitem__("stellar_null_bb_max_pos_pct", 0.50000),
         {"stellar_null_bb_max_pos_pct": 0.499996},
         "G5_psf_calspec_lopo_and_156_stellar_nulls", True, "A \u00b7 E2 \u00b7 [PHYS]")
bnd_case("g5_stellar_max_0p500004_disp_0p50000_fail",
         lambda m: m["psf_calibration_and_nulls"].__setitem__("stellar_null_bb_max_pos_pct", 0.50000),
         {"stellar_null_bb_max_pos_pct": 0.500004},
         "G5_psf_calspec_lopo_and_156_stellar_nulls", False, "B \u00b7 E1 \u00b7 [PHYS]")
bnd_case("g7_s3d_preround_neg_0p004_disp_0_fail",
         lambda m: _mut_g7_s3d_sign(m, -0.004), {"s3d_feb_ch4_raw": -0.004},
         "G7_independent_s3d_moffat_and_split_consistency", False, "B \u00b7 E1 \u00b7 [PHYS]", also_record_only=True)
bnd_case("g7_s3d_preround_pos_0p004_disp_0_pass",
         lambda m: _mut_g7_s3d_sign(m, +0.004), {"s3d_feb_ch4_raw": +0.004},
         "G7_independent_s3d_moffat_and_split_consistency", True, "A \u00b7 E2 \u00b7 [PHYS]", also_record_only=True)
bnd_case("g1_preround_exp_neg_0p004_disp_0_fail",
         lambda m: m["mk2_nrs1_intervals"]["2.90_4.00_um"]["per_exposure_nJy"].__setitem__(0, 0.0),
         {"bb_per_exp_nJy": [-0.004] + base_m["mk2_nrs1_intervals"]["2.90_4.00_um"]["per_exposure_nJy"][1:]},
         "G1_two_epoch_nrs1_broadband_and_8of8_positive", False, "VALIDATION_FAILED")
bnd_case("g1_preround_exp_pos_0p004_disp_0_pass",
         lambda m: m["mk2_nrs1_intervals"]["2.90_4.00_um"]["per_exposure_nJy"].__setitem__(0, 0.0),
         {"bb_per_exp_nJy": [+0.004] + base_m["mk2_nrs1_intervals"]["2.90_4.00_um"]["per_exposure_nJy"][1:]},
         "G1_two_epoch_nrs1_broadband_and_8of8_positive", True, "A \u00b7 E2 \u00b7 [PHYS]")
bnd_case("g3_display_fidelity_mismatch_fail",
         lambda m: m["physical_distinction"].__setitem__("excess_combined_nJy", 115.06),
         {"excess_cmb_nJy": 114.05693097719052},
         "G3_methane_band_contrast_jump_and_excess", False, "VALIDATION_FAILED")

# T4b: Positive controls (3) on validate_frozen_inputs
base_data = os.path.join(root, "data")
n_pos = 0
for mode_p in ("clean", "minified_json", "literal_u2014_text_in_emb_json"):
    td = tempfile.mkdtemp(prefix="mk2v2_t4_pos_")
    try:
        dd = os.path.join(td, "data")
        shutil.copytree(base_data, dd)
        if mode_p == "minified_json":
            gp = os.path.join(dd, "gate_v0_live_receipts.json")
            obj = json.load(open(gp, "r", encoding="utf-8"))
            with open(gp, "w", encoding="utf-8", newline="\n") as f:
                json.dump(obj, f, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
            sync_prov(dd, "gate_v0_live_receipts.json")
        elif mode_p == "literal_u2014_text_in_emb_json":
            sp = os.path.join(dd, "pid9453_confirming_s3d_cutouts.npz.xz")
            raw_z = lzma.open(sp, "rb").read()
            buf = io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(raw_z), "r") as zin, zipfile.ZipFile(buf, "w") as zout:
                for nm in zin.namelist():
                    if nm == "meta_json.npy":
                        arr = np.load(io.BytesIO(zin.read(nm)), allow_pickle=False)
                        jobj = json.loads(str(arr.item()))
                        jobj["literal_escape_control"] = r"\u2014"
                        b = io.BytesIO(); np.save(b, np.array(json.dumps(jobj, ensure_ascii=True)), allow_pickle=False)
                        zout.writestr(nm, b.getvalue())
                    else:
                        zout.writestr(nm, zin.read(nm))
            open(sp, "wb").write(lzma.compress(buf.getvalue(), preset=1))
            sync_prov(dd, "pid9453_confirming_s3d_cutouts.npz.xz")
        ra.validate_frozen_inputs(dd)
        n_pos += 1
    finally:
        shutil.rmtree(td, ignore_errors=True)

# T4c: Negative tamper witnesses (31) asserting EXACT concrete ValueError + non-empty mutation + expected reason!
def run_neg(name, mut, exp_substr):
    td = tempfile.mkdtemp(prefix="mk2v2_t4_neg_")
    try:
        dd = os.path.join(td, "data")
        shutil.copytree(base_data, dd)
        mut(dd)
        try:
            ra.validate_frozen_inputs(dd)
        except Exception as exc:
            check(type(exc) is ValueError, f"Witness {name} raised {type(exc).__name__}, expected concrete ValueError: {exc}")
            check(exp_substr.lower() in str(exc).lower(), f"Witness {name} message {str(exc)!r} missing {exp_substr!r}")
            return
        raise RuntimeError(f"Witness {name} unexpectedly PASSED validate_frozen_inputs!")
    finally:
        shutil.rmtree(td, ignore_errors=True)

def mut_archive(dd, arch_fn, fn_mut):
    sp = os.path.join(dd, arch_fn)
    raw_z = lzma.open(sp, "rb").read()
    out_b = fn_mut(raw_z)
    open(sp, "wb").write(lzma.compress(out_b, preset=1))
    sync_prov(dd, arch_fn)

def _rewrite_zip(raw_z, modifier):
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw_z), "r") as zin, zipfile.ZipFile(buf, "w") as zout:
        modifier(zin, zout)
    return buf.getvalue()

def _mut_read_replace_write(dd, fn, old_s, new_s, binary=False):
    p = os.path.join(dd, fn)
    if binary:
        raw = open(p, "rb").read()
        mut = raw.replace(old_s, new_s)
        check(len(mut) > 100 and mut != raw, f"Empty or unchanged binary mutation on {fn}")
        open(p, "wb").write(mut)
    else:
        raw = open(p, "r", encoding="utf-8").read()
        mut = raw.replace(old_s, new_s, 1)
        check(len(mut) > 100 and mut != raw, f"Empty or unchanged text mutation on {fn}")
        open(p, "w", encoding="utf-8", newline="\n").write(mut)
    sync_prov(dd, fn)

def _mut_json(dd, fn, fn_mod):
    p = os.path.join(dd, fn)
    obj = json.load(open(p, "r", encoding="utf-8"))
    fn_mod(obj)
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(obj, indent=2, ensure_ascii=True))
    if fn != "acquisition_provenance.json":
        sync_prov(dd, fn)

def _mut_dup_zip(raw_z):
    with zipfile.ZipFile(io.BytesIO(raw_z), "r") as zin:
        entries = [(nm, zin.read(nm)) for nm in zin.namelist()]
        entries.append(("w_edges_nrs1.npy", zin.read("w_edges_nrs1.npy")))
    return build_raw_zip_with_duplicate(entries)

neg_cases = [
    ("dup_json_key", lambda dd: (open(os.path.join(dd, "gate_v0_live_receipts.json"), "w", encoding="utf-8").write('{"schema_version":2,"schema_version":2}'), sync_prov(dd, "gate_v0_live_receipts.json")), "Duplicate JSON key"),
    ("nan_json_const", lambda dd: (open(os.path.join(dd, "horizons_and_mk2_orbit.json"), "w", encoding="utf-8").write('{"schema_version":NaN}'), sync_prov(dd, "horizons_and_mk2_orbit.json")), "Non-RFC-8259"),
    ("raw_emdash_json", lambda dd: _mut_read_replace_write(dd, "gate_v0_live_receipts.json", "Makemake", "Makemake\u2014X"), "Forbidden raw"),
    ("escaped_u2014_json", lambda dd: _mut_read_replace_write(dd, "gate_v0_live_receipts.json", "Makemake", "Makemake\\u2014X"), "Forbidden decoded"),
    ("emb_json_u2014_default_dumps", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.array(json.dumps({**json.loads(str(np.load(io.BytesIO(zin.read(nm)), allow_pickle=False).item())), "bad_note": chr(8212)})), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "meta_json.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "Forbidden decoded"),
    ("dup_zip_member", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", _mut_dup_zip), "duplicate ZIP"),
    ("nested_npz_in_npy", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, rz) if nm == "c_003_1_nrs1_sci.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "magic string"),
    ("trailing_bytes_npy", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, zin.read(nm) + b"XYZ") if nm == "w_edges_nrs1.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "trailing bytes"),
    ("npy_v3_0xff_unicodedecode", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, b"\x93NUMPY\x03\x00" + struct.pack("<I", 4) + b"\xff\xff\xff\xff") if nm == "w_edges_nrs1.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "Corrupted or invalid archive"),
    ("corrupt_lzma_stream", lambda dd: (open(os.path.join(dd, "pid9453_confirming_s3d_cutouts.npz.xz"), "wb").write(b"NOT_LZMA_STREAM_BYTES"), sync_prov(dd, "pid9453_confirming_s3d_cutouts.npz.xz")), "Corrupted or invalid archive"),
    ("s3d_rank4_cube", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.zeros((55, 29, 29, 1), dtype=np.float32), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "c_003_1_nrs1_sci.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "rank-3"),
    ("s3d_rank2_cube", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.zeros((55, 29), dtype=np.float32), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "c_003_1_nrs1_sci.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "rank-3"),
    ("wave_uint32_swapped", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.arange(56, 0, -1, dtype=np.uint32), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "w_edges_nrs1.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "expected float64"),
    ("wave_U10_string", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.array(["2.90"] * 56, dtype="<U10"), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "w_edges_nrs1.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "expected float64"),
    ("s3d_dq_invalid_val", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.full((55, 29, 29), 2, dtype=np.uint8), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "c_003_1_nrs1_dq.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "values outside"),
    ("csv_bare_cr", lambda dd: _mut_read_replace_write(dd, "calspec_p330e_008_grid.csv", b"\n", b"\r", binary=True), "bare CR"),
    ("csv_131073_cell", lambda dd: (open(os.path.join(dd, "calspec_p330e_008_grid.csv"), "w", encoding="utf-8").write("wavelength_um,f_nu_uJy\n" + "1" * 131073 + ",1.0\n"), sync_prov(dd, "calspec_p330e_008_grid.csv")), "CSV parse error"),
    ("non_pd_orbit_cov", lambda dd: _mut_json(dd, "horizons_and_mk2_orbit.json", lambda o: o["orbit_covariance_5x5"][0].__setitem__(0, -1.0)), "positive definite"),
    ("sibling_sha_mismatch", lambda dd: open(os.path.join(dd, "calspec_p330e_008_grid.csv"), "a", encoding="utf-8").write("9.99999999,1.000000\n"), "sibling mismatch"),
    ("missing_credit_token", lambda dd: _mut_json(dd, "acquisition_provenance.json", lambda o: o["observational_credits"].__setitem__("primary_program", "JWST redacted")), "missing required credit"),
    # 9 NEW Astra R1 Section 7 witnesses!
    ("int_10_pow_399_orbit_param", lambda dd: _mut_json(dd, "horizons_and_mk2_orbit.json", lambda o: o["orbit_param_values"].__setitem__(1, 10**399)), "overflow"),
    ("s3d_meta_0xff_bytes", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.array(b"\xff\xff", dtype="|S2"), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "meta_json.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "invalid UTF-8"),
    ("s3d_meta_json_null", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.array("null"), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "meta_json.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "expected dict"),
    ("sci_0d_scalar_b", lambda dd: mut_archive(dd, "pid9453_makemake_native_binned.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.uint8(0), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "s_003_1_nrs1_b.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "invalid rank/dtype"),
    ("dup_upstream_url", lambda dd: _mut_json(dd, "acquisition_provenance.json", lambda o: o["upstream_products"][1].__setitem__("url", o["upstream_products"][0]["url"])), "Duplicate upstream product URL"),
    ("null_hst_rows", lambda dd: _mut_json(dd, "horizons_and_mk2_orbit.json", lambda o: o.__setitem__("vectors48_hst", [None] * 16)), "expected dict"),
    ("dup_gate_v0_receipts", lambda dd: _mut_json(dd, "gate_v0_live_receipts.json", lambda o: o.__setitem__("queries", [dict(o["queries"][0]) for _ in range(len(o["queries"]))])), "Duplicate Gate V0"),
    ("shifted_s3d_wave_grid", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.load(io.BytesIO(zin.read(nm)), allow_pickle=False) + 0.4, allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "w_edges_nrs1.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "physical wavelength grid mismatch"),
    ("null_s3d_cube_meta", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b: (np.save(b, np.array(json.dumps({"cubes": [None] * 8})), allow_pickle=False), b.getvalue())[1])(io.BytesIO())) if nm == "meta_json.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "expected dict"),
    # 2 NEW Astra R2 Section 7.1 S3D key-binding & east-left pc_matrix witnesses!
    ("s3d_key_exposure_mismatch", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b, j: (j["cubes"][0].__setitem__("obs_id", "013"), np.save(b, np.array(json.dumps(j)), allow_pickle=False), b.getvalue())[2])(io.BytesIO(), json.loads(str(np.load(io.BytesIO(zin.read(nm)), allow_pickle=False).item())))) if nm == "meta_json.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "key/exposure binding mismatch"),
    ("s3d_pc_matrix_east_right", lambda dd: mut_archive(dd, "pid9453_confirming_s3d_cutouts.npz.xz", lambda rz: _rewrite_zip(rz, lambda zin, zout: [
        zout.writestr(nm, (lambda b, j: (j["cubes"][0].__setitem__("pc_matrix", [[1.0, 0.0], [0.0, 1.0]]), np.save(b, np.array(json.dumps(j)), allow_pickle=False), b.getvalue())[2])(io.BytesIO(), json.loads(str(np.load(io.BytesIO(zin.read(nm)), allow_pickle=False).item())))) if nm == "meta_json.npy" else zout.writestr(nm, zin.read(nm))
        for nm in zin.namelist()
    ])), "east-left north-up"),
]
for nm, mut, sub in neg_cases:
    run_neg(nm, mut, sub)

print(f"T4_OK cf_direct=33 pos={n_pos} neg={len(neg_cases)}")
"""


def run_t4_and_t5_suites(root: Path, sealed_pin: str):
    env = _offline_env()
    # T4a-c: isolated subprocess for 33 direct classifier/boundary checks, 3 positives & 31 concrete-ValueError negatives
    p4 = subprocess.run([sys.executable, "-B", "-W", "error::RuntimeWarning", "-c", PROBE_SCRIPT_T4, str(root)],
                        cwd=str(root), env=env, capture_output=True, text=True, timeout=300)
    if p4.returncode != 0 or p4.stderr != "" or "T4_OK" not in p4.stdout:
        raise ValueError(f"T4 suite failed rc={p4.returncode}: out={p4.stdout!r} err={p4.stderr!r}")

    # T4d: ALL 6 real end-to-end pipeline --stage compute --tamper-mode runs spawned directly from pure-stdlib parent (low peak RAM!)
    pipe_cases = [
        ("rotate_mk2_180", "VALIDATION_FAILED", 7, "G1_two_epoch_nrs1_broadband_and_8of8_positive", False, None),
        ("scramble_nrs1_wavelengths", "VALIDATION_FAILED", 7, "G3_methane_band_contrast_jump_and_excess", False, "G1_two_epoch_nrs1_broadband_and_8of8_positive"),
        ("zero_methane_contrast", "VALIDATION_FAILED", 7, "G3_methane_band_contrast_jump_and_excess", False, None),
        ("inject_fake_gas_claim", "VALIDATION_FAILED", 7, "G4_methane_gas_exclusion_and_sky_reversal", False, None),
        ("g5_lopo_lower_bound", "B \u00b7 E1 \u00b7 [PHYS]", 7, "G5_psf_calspec_lopo_and_156_stellar_nulls", False, "G1_two_epoch_nrs1_broadband_and_8of8_positive"),
        ("g3_rounded_envelope_pass", "A \u00b7 E2 \u00b7 [PHYS]", 8, "G3_methane_band_contrast_jump_and_excess", True, "G5_psf_calspec_lopo_and_156_stellar_nulls"),
    ]
    for tmode, exp_cls, exp_npass, exp_gate, exp_gval, exp_true_g in pipe_cases:
        td = Path(tempfile.mkdtemp(prefix=f"mk2v4_t4_pipe_{tmode}_"))
        try:
            wk = td / "bundle"
            wk.mkdir()
            shutil.copytree(root / "data", wk / "data")
            shutil.copy2(root / "reproduce_all.py", wk / "reproduce_all.py")
            pr = subprocess.run(
                [sys.executable, "-B", "-W", "error::RuntimeWarning", str(wk / "reproduce_all.py"),
                 "--stage", "compute", "--tamper-mode", tmode],
                cwd=str(wk), env=env, capture_output=True, text=True, timeout=300,
            )
            if pr.returncode != 0 or pr.stderr != "":
                raise ValueError(f"T4d pipeline tamper {tmode} failed: rc={pr.returncode} err={pr.stderr!r}")
            v_t = load_strict_json(wk / "VERDICT.json")
            if v_t.get("classification") != exp_cls:
                raise ValueError(f"T4d pipeline tamper {tmode}: expected {exp_cls!r}, got {v_t.get('classification')!r}")
            if v_t.get("gates", {}).get(exp_gate) is not exp_gval:
                raise ValueError(f"T4d pipeline tamper {tmode}: expected {exp_gate}={exp_gval}, got {v_t.get('gates')}")
            if exp_true_g is not None and v_t.get("gates", {}).get(exp_true_g) is not True:
                raise ValueError(f"T4d pipeline tamper {tmode}: expected {exp_true_g}=True, got {v_t.get('gates')}")
            if tmode in ("g5_lopo_lower_bound", "g3_rounded_envelope_pass"):
                if v_t.get("n_gates_passed") != exp_npass:
                    raise ValueError(f"T4d pipeline {tmode}: expected n_gates_passed={exp_npass}, got {v_t.get('n_gates_passed')}")
                vm_t = load_strict_json(wk / "outputs" / "verified_metrics.json")
                if tmode == "g5_lopo_lower_bound":
                    lp_t = vm_t["psf_calibration_and_nulls"]["lopo_per_exposure_nrs1"]
                    m_exact = sum(r["cal_ratio"] for r in lp_t) / len(lp_t)
                    m_r6 = sum(round(r["cal_ratio"], 6) for r in lp_t) / len(lp_t)
                    if not (abs(m_exact - 0.91999995) < 1e-10 and m_r6 > 0.92 and vm_t["psf_calibration_and_nulls"]["nrs1_lopo_cal_ratio"] == 0.92):
                        raise ValueError(f"T4d g5_lopo_lower_bound arithmetic mismatch: exact={m_exact}, r6={m_r6}, disp={vm_t['psf_calibration_and_nulls']['nrs1_lopo_cal_ratio']}")
                elif tmode == "g3_rounded_envelope_pass":
                    pd_t = vm_t["physical_distinction"]
                    if not (pd_t["excess_combined_nJy"] == 114.06 and pd_t["excess_combined_err_nJy"] == 32.59):
                        raise ValueError(f"T4d g3_rounded_envelope_pass display mismatch: {pd_t['excess_combined_nJy']} / {pd_t['excess_combined_err_nJy']}")
        finally:
            shutil.rmtree(td, ignore_errors=True)
    t4_summary = f"{p4.stdout.strip()} pipe_tamper={len(pipe_cases)}"

    # T5: Real-subprocess CLI, custody, PNG-chunk, embedded-JSON & static-semantic fail-closed probes (18 probes)
    n_t5 = 0
    v_self = str(root / "verify_offline.py")

    def _expect_fail(args, cwd_p, label):
        nonlocal n_t5
        pr = subprocess.run([sys.executable, "-B", v_self] + args, cwd=str(cwd_p), env=env, capture_output=True, text=True, timeout=60)
        if pr.returncode != 2 or pr.stdout != "":
            raise ValueError(f"T5 probe {label} did not fail closed (rc={pr.returncode}, stdout={pr.stdout!r}, stderr={pr.stderr!r})")
        n_t5 += 1

    # 1. --all --seal --help exits 0 read-only
    pr_h = subprocess.run([sys.executable, "-B", v_self, "--all", "--seal", "--help"], cwd=str(root), env=env, capture_output=True, text=True, timeout=30)
    if pr_h.returncode != 0 or "usage:" not in pr_h.stdout.lower():
        raise ValueError(f"T5 help precedence failed: rc={pr_h.returncode}")
    n_t5 += 1

    # 2..5 CLI flag rejections
    _expect_fail(["--se"], root, "abbrev_se")
    _expect_fail(["--check-manifest-only", "--verify-pin", sealed_pin.upper()], root, "upper_pin")
    _expect_fail(["--check-manifest-only", "--verify-pin", sealed_pin + "\n"], root, "newline_pin")
    _expect_fail(["--all", "--seal", "--verify-pin", sealed_pin], root, "mixed_modes")

    # 6..18 Isolated copy probes under original pin or matching self-supplied test pins
    def _copy_mut_check(label, mut_fn, re_seal=True):
        nonlocal n_t5
        td = Path(tempfile.mkdtemp(prefix="mk2v3_t5_"))
        try:
            wk = td / "bundle"
            shutil.copytree(root, wk)
            before_sha = {p.relative_to(wk).as_posix(): sha256_file(p) for p in wk.rglob("*") if p.is_file()}
            before_dirs = {p.relative_to(wk).as_posix() for p in wk.rglob("*") if p.is_dir()}
            mut_fn(wk)
            after_sha = {p.relative_to(wk).as_posix(): sha256_file(p) for p in wk.rglob("*") if p.is_file()}
            after_dirs = {p.relative_to(wk).as_posix() for p in wk.rglob("*") if p.is_dir()}
            if after_sha == before_sha and after_dirs == before_dirs:
                raise ValueError(f"T5 probe {label} mutation was a no-op!")
            pin_use = write_manifest(wk)[0] if re_seal else sealed_pin
            args = ["--check-manifest-only", "--verify-pin", pin_use] if not re_seal else ["--check-static-only", "--verify-pin", pin_use]
            pr = subprocess.run([sys.executable, "-B", str(wk / "verify_offline.py")] + args, cwd=str(wk), env=env, capture_output=True, text=True, timeout=60)
            if pr.returncode != 2 or pr.stdout != "":
                raise ValueError(f"T5 probe {label} failed to reject (rc={pr.returncode}, out={pr.stdout!r}, err={pr.stderr!r})")
            n_t5 += 1
        finally:
            shutil.rmtree(td, ignore_errors=True)

    _copy_mut_check("untracked_file", lambda wk: (wk / "rogue.txt").write_text("x\n", encoding="utf-8"), re_seal=False)
    _copy_mut_check("pycache_dir", lambda wk: (wk / "__pycache__").mkdir(), re_seal=False)
    _copy_mut_check("extra_empty_dir", lambda wk: (wk / "scratch_empty").mkdir(), re_seal=False)
    _copy_mut_check("int1_verdict_gate", lambda wk: [
        (wk / p).write_text(json.dumps({**json.loads((wk / p).read_text(encoding="utf-8")), "gates": {**json.loads((wk / p).read_text(encoding="utf-8"))["gates"], "G1_two_epoch_nrs1_broadband_and_8of8_positive": 1}}, indent=2) + "\n", encoding="utf-8")
        for p in ("VERDICT.json", "outputs/VERDICT.json")
    ], re_seal=True)
    _copy_mut_check("csv_leading_zero_int", lambda wk: (wk / "tables" / "table3_mk2_intervals_and_nulls.csv").write_text(
        (wk / "tables" / "table3_mk2_intervals_and_nulls.csv").read_text(encoding="utf-8").replace(",8,8\n", ",08,8\n", 1), encoding="utf-8"
    ), re_seal=True)
    _copy_mut_check("report_contrast_edit", lambda wk: (wk / "REPORT.md").write_text(
        (wk / "REPORT.md").read_text(encoding="utf-8").replace("3.809x", "8.809x", 1), encoding="utf-8"
    ), re_seal=True)
    _copy_mut_check("table2_flux_edit", lambda wk: (wk / "tables" / "table2_mk2_11bin_spectrum.csv").write_text(
        (wk / "tables" / "table2_mk2_11bin_spectrum.csv").read_text(encoding="utf-8").replace(",68.56,", ",-666.60,", 1), encoding="utf-8"
    ), re_seal=True)
    # 4 NEW Astra R2 Section 7.4 self-pinned semantic parity probes!
    _copy_mut_check("table1_primary_edit", lambda wk: (wk / "tables" / "table1_ephemerides_and_exposures.csv").write_text(
        (wk / "tables" / "table1_ephemerides_and_exposures.csv").read_text(encoding="utf-8").replace(",18.808\n", ",88.808\n", 1), encoding="utf-8"
    ), re_seal=True)
    _copy_mut_check("table1_diag_mk2_edit", lambda wk: (wk / "tables" / "table1_ephemerides_and_exposures.csv").write_text(
        (wk / "tables" / "table1_ephemerides_and_exposures.csv").read_text(encoding="utf-8").replace(",674.84,", ",-674.84,", 1), encoding="utf-8"
    ), re_seal=True)
    _copy_mut_check("table4_wls_unit_edit", lambda wk: (wk / "tables" / "table4_robustness_and_exploratory_outer.csv").write_text(
        (wk / "tables" / "table4_robustness_and_exploratory_outer.csv").read_text(encoding="utf-8").replace("diagonal_wls_outside_scale,nJy,", "diagonal_wls_outside_scale,uJy,", 1), encoding="utf-8"
    ), re_seal=True)
    _copy_mut_check("report_pred_40p60_edit", lambda wk: (wk / "REPORT.md").write_text(
        (wk / "REPORT.md").read_text(encoding="utf-8").replace("40.60 nJy", "90.60 nJy", 1), encoding="utf-8"
    ), re_seal=True)

    def _inject_png_itxt_dash(wk):
        fp = wk / "figures" / "fig1_makemake_mk2_two_epoch_detection_and_orbit.png"
        raw = fp.read_bytes()
        iend_pos = raw.rfind(b"IEND") - 4
        comp = zlib.compress(("note \u2013 dash").encode("utf-8"))
        cdata = b"Comment\x00\x01\x00\x00\x00" + comp
        chunk = struct.pack(">I", len(cdata)) + b"iTXt" + cdata + struct.pack(">I", zlib.crc32(b"iTXt" + cdata) & 0xFFFFFFFF)
        fp.write_bytes(raw[:iend_pos] + chunk + raw[iend_pos:])

    _copy_mut_check("png_itxt_zlib_dash", _inject_png_itxt_dash, re_seal=True)

    def _inject_emb_json_dash(wk):
        sp = wk / "data" / "pid9453_confirming_s3d_cutouts.npz.xz"
        raw_z = lzma.open(sp, "rb").read()
        buf = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(raw_z), "r") as zin, zipfile.ZipFile(buf, "w") as zout:
            for nm in zin.namelist():
                if nm == "meta_json.npy":
                    b = zin.read(nm)
                    major = b[6]
                    hlen = struct.unpack("<H", b[8:10])[0] if major == 1 else struct.unpack("<I", b[8:12])[0]
                    off = (10 if major == 1 else 12) + hlen
                    hdr = ast.literal_eval(b[(10 if major == 1 else 12):off].decode("latin-1" if major == 1 else "utf-8"))
                    txt = _decode_npy_string_elements(hdr["descr"], hdr["shape"], b[off:], "t5", strict_utf8=True)[0]
                    obj = json.loads(txt)
                    obj["note"] = chr(8212)
                    s_new = json.dumps(obj, ensure_ascii=True)
                    enc_b = s_new.encode("utf-32-le")
                    hdr_s = f"{{'descr': '<U{len(s_new)}', 'fortran_order': False, 'shape': (), }}"
                    pad = (64 - ((10 + len(hdr_s) + 1) % 64)) % 64
                    hdr_b = (hdr_s + " " * pad + "\n").encode("latin-1")
                    zout.writestr(nm, b"\x93NUMPY\x01\x00" + struct.pack("<H", len(hdr_b)) + hdr_b + enc_b)
                else:
                    zout.writestr(nm, zin.read(nm))
        sp.write_bytes(lzma.compress(buf.getvalue(), preset=1))

    _copy_mut_check("emb_npz_xz_json_u2014", _inject_emb_json_dash, re_seal=True)

    return t4_summary, n_t5


def _parse_cli(argv):
    if "-h" in argv or "--help" in argv:
        p = argparse.ArgumentParser(prog="verify_offline.py", allow_abbrev=False, description="Offline Makemake + MK2 P2 Rev 4 verifier.")
        p.add_argument("--seal", action="store_true", help="Seal SHA256SUMS.txt over all 24 bundle payloads.")
        p.add_argument("--check-manifest-only", action="store_true", help="Verify manifest custody & pin only.")
        p.add_argument("--check-static-only", action="store_true", help="Verify manifest custody + T1/T2 static hygiene & parity.")
        p.add_argument("--all", action="store_true", help="Run full custody + T1/T2 + 2x drained cold replay (T3) + T4/T5 tamper suite.")
        p.add_argument("--verify-pin", type=str, default=None, help="External raw lowercase 64-hex SHA-256 pin for SHA256SUMS.txt.")
        p.print_help()
        sys.exit(0)

    seen_pin = 0
    seen_modes = []
    for tok in argv:
        if tok == "--verify-pin" or tok.startswith("--verify-pin="):
            seen_pin += 1
        elif tok in ("--seal", "--check-manifest-only", "--check-static-only", "--all"):
            seen_modes.append(tok)
    if seen_pin > 1:
        fail_err("CLI ERROR: duplicate --verify-pin flag forbidden.")
    if len(seen_modes) != 1:
        fail_err(f"CLI ERROR: specify exactly one mode (--seal, --check-manifest-only, --check-static-only, or --all); got {seen_modes}.")

    p = argparse.ArgumentParser(prog="verify_offline.py", allow_abbrev=False, add_help=False)
    p.add_argument("--seal", action="store_true")
    p.add_argument("--check-manifest-only", action="store_true")
    p.add_argument("--check-static-only", action="store_true")
    p.add_argument("--all", action="store_true")
    p.add_argument("--verify-pin", type=str, default=None)
    try:
        ns, extra = p.parse_known_args(argv)
    except SystemExit:
        fail_err("CLI ERROR: invalid arguments.")
    if extra:
        fail_err(f"CLI ERROR: unrecognized arguments: {extra}")
    return ns


def main():
    args = _parse_cli(sys.argv[1:])

    if args.seal:
        if args.verify_pin is not None:
            fail_err("CLI ERROR: --verify-pin cannot be combined with --seal.")
        try:
            m_sha, n_files = write_manifest(BUNDLE_DIR)
            ok, msg, mmap = verify_custody(BUNDLE_DIR, m_sha, allow_all_generated_absent=False)
            if not ok:
                fail_err(msg)
            n_json, n_png, n_emb = run_t1_t2_hygiene_and_parity(BUNDLE_DIR, mmap)
            print(f"SEAL_OK manifest_sha256={m_sha} payloads={n_files} total_files={n_files + 1} json={n_json} png={n_png} emb_json={n_emb}")
            return
        except Exception as exc:
            fail_err(f"SEAL_ERROR: {type(exc).__name__}: {exc}")

    if args.verify_pin is None:
        fail_err("CLI ERROR: --verify-pin <64-hex> is required for verification modes.")

    if args.check_manifest_only or args.check_static_only:
        ok, pin_or_msg, mmap = verify_custody(BUNDLE_DIR, args.verify_pin, allow_all_generated_absent=False)
        if not ok:
            fail_err(pin_or_msg)
        if args.check_manifest_only:
            print(f"MANIFEST_OK manifest_sha256={pin_or_msg} payloads={len(mmap)} total_files={len(mmap) + 1}")
            return
        try:
            n_json, n_png, n_emb = run_t1_t2_hygiene_and_parity(BUNDLE_DIR, mmap)
        except Exception as exc:
            fail_err(f"STATIC_ERROR: {type(exc).__name__}: {exc}")
        print(f"STATIC_OK manifest_sha256={pin_or_msg} json={n_json} png={n_png} emb_json={n_emb}")
        return

    # --all mode: supports BOTH already-sealed full tree AND exact 15-file cold seed (sole 'data' subdir, all 10 generated absent)!
    ok, pin_or_msg, mmap = verify_custody(BUNDLE_DIR, args.verify_pin, allow_all_generated_absent=True)
    if not ok:
        fail_err(pin_or_msg)
    if all(not os.path.lexists(BUNDLE_DIR / rel) for rel in GENERATED_REL_PATHS):
        try:
            cmd_m = [sys.executable, "-B", "-W", "error::RuntimeWarning", str(BUNDLE_DIR / "reproduce_all.py")]
            rc_m, _, err_m, peak_m = run_in_win32_job(cmd_m, BUNDLE_DIR, _offline_env(), timeout_s=480)
            if rc_m != 0 or err_m != "":
                fail_err(f"COLD_MATERIALIZE_ERROR: rc={rc_m} stderr={err_m[:300]!r}")
            if os.name == "nt" and (peak_m <= 0.0 or peak_m > MAX_JOB_PEAK_MIB):
                fail_err(f"COLD_MATERIALIZE_ERROR: PeakJobMemoryUsed={peak_m:.2f} MiB > {MAX_JOB_PEAK_MIB}")
        except Exception as exc:
            fail_err(f"COLD_MATERIALIZE_ERROR: {type(exc).__name__}: {exc}")
        ok, pin_or_msg, mmap = verify_custody(BUNDLE_DIR, args.verify_pin, allow_all_generated_absent=False)
        if not ok:
            fail_err(pin_or_msg)

    try:
        n_json, n_png, n_emb = run_t1_t2_hygiene_and_parity(BUNDLE_DIR, mmap)
        gc.collect()
        peaks = run_t3_dual_cold_replays(BUNDLE_DIR, mmap, pin_or_msg)
        t4_out, n_t5 = run_t4_and_t5_suites(BUNDLE_DIR, pin_or_msg)
    except Exception as exc:
        fail_err(f"VERIFY_ERROR: {type(exc).__name__}: {exc}")

    print(
        f"VERIFY_ALL_OK manifest_sha256={pin_or_msg} payloads={len(mmap)} total_files={len(mmap) + 1} "
        f"json={n_json} png={n_png} emb_json={n_emb} cold_peaks_mib={peaks} {t4_out} t5_cli_probes={n_t5} status={EXPECTED_STATUS}"
    )


if __name__ == "__main__":
    main()
