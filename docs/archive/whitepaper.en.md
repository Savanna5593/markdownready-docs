---
title: MarkdownReady-Archive Technical Whitepaper
---

# MarkdownReady-Archive Technical Whitepaper

**Architecture, zero-unpack in-memory archive traversal, deterministic 16-category masking, offline guarantees, and engineering trade-offs**

<small>Version: v1.0.0.0 ・ Updated: 2026-12-09<br>A PDF edition ships in the docs folder of the product ZIP.</small>

## 1. Executive Summary

Incident triage, support bundle inspection, and security audits regularly require digging into deeply nested ZIP, TAR, 7z, ISO, or OpenVOS log archives, isolating relevant log windows, and scrubbing IP addresses, hostnames, credentials, and personal data before sharing with generative AI (ChatGPT, Claude, GitHub Copilot) or external vendors. Unpacking gigabytes of archives onto disk wastes space and time while increasing the risk of accidental data leakage.

**MarkdownReady-Archive (v1.0.0.0)** is a 64-bit Windows desktop and CLI tool that mounts nested archives as a single in-memory virtual tree **without unpacking to disk**, combining full-text `grep`, time/keyword slicing, deterministic 16-category masking, and AI-ready Markdown extraction in a 100% offline environment.

This whitepaper gives prospective buyers, IT administrators, and security reviewers a transparent, code- and build-verified overview of the application's architecture, processing pipeline, offline guarantees, path-traversal defenses, third-party dependencies and license inventory, and honest engineering limitations.

### Four Design Principles

1. **Verifiably Offline (Zero Network)**: Zero network APIs, telemetry, or subprocess invocations exist in the source code, and `PySide6.QtNetwork`, `http`, and `libssl-3.dll` are physically stripped at build time.
2. **Read-Only In-Memory Traversal**: Input archives are always opened strictly read-only (`"rb"`), representing nested structures as virtual path chains and extracting only selected entries.
3. **Deterministic High-Precision Masking & Local Restore**: A 16-category rule, dictionary, checksum, entropy, context-scoring, and 2-pass propagation engine runs fast and deterministically without cloud AI, paired with an isolated mapping JSON for local restoration.
4. **Unified Core for GUI & CLI**: A Qt-free `core/` engine powers both the PySide6 desktop interface and a fast headless CLI that never imports Qt.

## 2. System Architecture and Module Structure

MarkdownReady-Archive is built on **Python 3.13.15** and **PySide6 6.12.1 (Qt for Python / Qt 6.12.1 Widgets)**, packaged with PyInstaller 6.22.3 (`optimize=2`, `upx=False`, OneDir `COLLECT` layout) for 64-bit Windows 10/11.

```text
MarkdownReady-Archive v1.0.0.0 (CPython 3.13.15 / PySide6 6.12.1 / Win x64)
├── main.py                      Entry point (routes CLI flags to core.cli without importing Qt)
│
├── core/ (GUI-independent domain engine)
│   ├── app_identity.py          App identity, versioning, legacy settings migration
│   ├── models.py                ArchiveChainLink / ArchiveEntry (nested virtual path chain)
│   ├── extractor.py             ArchiveScanner (parallel in-memory scan) & ArchiveExtractor
│   ├── masking.py               PIIMasker (16 categories, 3 modes, 2-pass) / unmask_text / profiles
│   ├── ja_name_data.py          Custom offline JP lexicon (1,142 surnames, 23 honorifics, 147 vendors)
│   ├── search.py                ArchiveContentSearcher (parallel grep) & slice_log_text
│   ├── evtx_parser.py           Direct ctypes binding to Windows wevtapi.dll (.evtx structured text)
│   ├── openvos.py               Stratus OpenVOS EVF/USAVE parser & extractor (512 MiB cap)
│   ├── markdown_merger.py       Indexed Markdown merger (fence-safe heading demotion)
│   ├── presets.py               4 built-in presets, smart wildcard generalization, JSON sharing
│   └── cli.py                   argparse headless CLI (--list / --search / --extract / --merge / --unmask)
│
└── gui/ (PySide6 Desktop UI, 24 languages, Dark/Light suite themes)
    ├── main_window.py           2-tier breadcrumb bar, tree, search, 3 settings cards, responsive toolbar
    ├── worker.py                5 QThread workers (Scan, Search, Extract, OpenVOS, Preview)
    ├── advanced_options_dialog.py / mask_preview_dialog.py / unmask_dialog.py
    ├── merge_markdown_dialog.py / preset_dialog.py / add_to_preset_dialog.py / app_settings_dialog.py
    └── theme.py / icons.py / i18n.py (781 keys, 24-language runtime translator) / log_preview.py
```

## 3. End-to-End Processing Pipeline

### 3.1 Nested In-Memory Scanning (`ArchiveScanner`)

1. **Format detection**: Recognizes 19 archive extensions (`.zip`, `.jar`, `.war`, `.tar`, `.tar.gz`, `.tgz`, `.tar.bz2`, `.tbz2`, `.tar.xz`, `.txz`, `.7z`, `.iso`, `.gz`, `.bz2`, `.xz`, `.evf`, `.evf.gz`, `.save.evf`, `.save.evf.gz`) plus magic-header detection for OpenVOS (`VOS ... sequential (0|128) encapsulated not_encoded`).
2. **Parallel scanning & Intel ISA-L SIMD**: When a root ZIP contains 2+ nested archives, `ThreadPoolExecutor(max_workers=min(4, n, max(2, cpu)))` scans them in parallel with independent handles (releasing the GIL inside C decompression). `.tar.gz` / `.tgz` streams through `isal.igzip.IGzipFile` with a 1 MB buffer (`mode="r|"`) for 2–5× faster scanning than Python's stdlib `gzip`.
3. **Encoding repair & depth limits**: Automatically fixes garbled CP932/Shift_JIS filenames inside ZIPs via `orig_filename` (handling `0x5C` byte issues). Enforces `MAX_DEPTH = 5` (6 levels including root) and a 300 MB size cap (`MAX_NESTED_MEMORY_BYTES`) for automatic non-TAR nested expansion.

### 3.2 Parallel Extraction, Embedded Parsers, and SHA-256 Verification (`ArchiveExtractor`)

- **Backpressured parallel batching**: Uses `ThreadPoolExecutor(max_workers=min(12, max(4, cpu)))` with `max_in_flight = workers * 2`, grouping entries under the same parent/nested archive to perform single-pass streaming without redundant TAR/7z decompression.
- **Zero-RAM-spike raw extraction + read-back SHA-256**: Unmodified original-format extractions stream in 1 MB chunks straight to disk while hashing on the fly, then verify disk integrity via `hashlib.file_digest` and write `checksums_sha256.txt`.
- **Embedded format parsers**:
  - **Windows Event Logs (`.evtx`)**: Calls native Windows `wevtapi.dll` (`EvtQuery` / `EvtNext` / `EvtRender` / `EvtOpenPublisherMetadata` / `EvtFormatMessage`) via `ctypes`, falling back cleanly to XML `EventData`/`UserData` key-value pairs when host publisher metadata is absent.
  - **PDF (`.pdf`)**: Extracts embedded text with page markers via `pypdf` (supporting Japanese CID fonts; scanned image-only PDFs display guidance to use MarkdownReady-Doc's OCR).
  - **Text decoding & binary detection**: Auto-detects UTF-8, UTF-16, UTF-32, ISO-2022-JP, CP932, EUC-JP, JIS X 0213, and CP1252 with Japanese scoring, while safely identifying and skipping binaries (PNG/JPEG/Office/EXE/ELF/SQLite) in the first 64 KB.
- **Log slicing (`slice_log_text`)**: Parses ISO, CLF, Syslog, and time-only timestamps within the first 80 characters of each line; continuation lines (stack traces) inherit the preceding timestamped line's inclusion state, and keyword/regex matches merge overlapping context windows (default ±3 lines).
- **Windows extended paths**: Writes via `\\?\` / `\\?\UNC\` extended paths (up to 32,767 chars) to prevent 260-character path failures.

## 4. Deterministic 16-Category Masking and Local Restoration

`core/masking.py` (~3,900 LOC) runs a strictly deterministic, AI-free **18-stage specific-to-general pipeline**:

### 4.1 Pipeline Mechanics and Anti-Collision Architecture

1. **Detection order**: Custom dictionary (`regex:` supported) → PEM private keys (16 KB bounded against ReDoS) → DB/service connection URIs → URL query secrets → HTTP Authorization/Cookie headers (preserving `Path`/`Domain`/`SameSite` attributes) → known API tokens/JWT/KV/CLI (`curl`, `mysql`, `sshpass`, `redis-cli`, `net use`, PowerShell)/SQL/XML → VMware (VMFS / bracket paths / MoRef / IQN / LUN) → emails → credit cards (**IIN/BIN + Luhn + context score**) → UUIDs (preserving zero-UUID/CLSIDs) → MACs (colon/hyphen/Cisco dotted) → IPv6 (`ipaddress.IPv6Address` validated, excluding `HH:MM:SS` times and FC WWNs) & IPv4 (excluding netmasks, public DNS, version numbers) → internal hostnames/FQDNs (16 private TLDs, custom domains, email-learned corporate domains) → Windows/Linux OS identities → personal names, organizations, addresses, postal codes → phone numbers → Japanese My Number (**modulus-11 check digit + context score**) → 2-pass cross-file propagation → high-entropy strings (Shannon entropy, default threshold `4.2`, excluding hash contexts).
2. **Private-Use-Area sentinel isolation**: Masked tokens are temporarily held behind Unicode Private Use Area sentinels (`\uE000`–`\uE07F`), making accidental double-masking by downstream rules structurally impossible.
3. **Performance & offline Japanese lexicon (`ja_name_data.py`)**: Literal pre-guards (`_GuardCtx`) skip inapplicable rules, and prefix-Trie regexes (`_build_trie_regex`) match 1,142 Japanese surnames, 23 honorifics, and 147 protected vendor names in O(word length). Surnames seen after a full name unify to the same `<PERSON_1>` token while disambiguating distinct individuals sharing a surname.
4. **Batch 2-pass propagation**: Sensitive identifiers or corporate domains discovered in later files (such as EVTX Computer/User fields or VMware paths) are retroactively propagated across earlier extracted Markdown outputs in the same batch without touching unmasked originals.
5. **Isolated mapping & single-pass restore (`unmask_text`)**: Mapping files (`pii_masking_map.json` schema v2 + `.txt`) default to a separate folder (`<output>_secret_map\`). Restoration uses a single-pass longest-key-first regex to prevent `<IP_10>` vs. `<IP_1>` collisions and restores both `<TAG_1>` and filename `[TAG_1]` tokens.

### 4.2 Internal Accuracy and ReDoS Benchmarks

Automated tests (`pii_eval_corpus.py`, `test_pii_accuracy.py`) verify **Precision 1.000 / Recall 1.000** on `PERSON`, `ORG`, and `ADDRESS` across both the 168-case evaluation corpus and the 62-case post-implementation holdout set, 0 false positives on trap logs, and ReDoS resilience (<3 s on 200,000-character pathological inputs).

## 5. Privacy, Security, and Offline Guarantees

### 5.1 Dual-Layer Offline Verification

| Layer | Verified Implementation |
|---|---|
| **Source code** | Zero calls to `socket`, `urllib`, `requests`, `http.client`, `QNetwork`, `QDesktopServices`, `webbrowser`, or `subprocess` across `main.py`, `core/`, and `gui/` (only `os.startfile()` to open the output folder in Explorer). Zero telemetry, update checks, or license server calls |
| **Build (`MarkdownReady-Archive.spec`)** | Excludes `http`, `xmlrpc`, `webbrowser`, and `PySide6.QtNetwork`, and physically removes `qt6network.dll`, `libcrypto-3.dll`, and `libssl-3.dll` from the release folder (MSIX manifest requests no `internetClient` capability) |

### 5.2 Zip-Slip Defense, Temporary Files, and Local State

- **Zip-Slip (path traversal) defense**: `ArchiveExtractor._build_target_path()` runs `sanitize_filename_component()` on every path segment—stripping illegal/control chars, `.` / `..`, and drive prefixes (`C:`). `core/openvos.py` adds explicit rejection of Windows reserved device names (`CON`, `NUL`, `COM1–9`, etc.), symlinks, encrypted nested ZIPs, >10,000 entries, and ZIP-bomb size mismatches.
- **Temporary disk writes (full disclosure)**: Processing stays in memory except for three transient cases that clean up immediately on completion: (1) `%TEMP%\*.evtx` for `wevtapi.dll` parsing, (2) `SpooledTemporaryFile` spill when a seekable nested archive inside a stream exceeds 300 MB, and (3) `<dest_parent>\.vos-extract-*` staging during full OpenVOS extraction.
- **Local storage**: Presets and custom masking profiles live in `%APPDATA%\MarkdownReady-Archive\`; UI preferences (language, theme, output folder, history, masking settings, window geometry) are stored via `QSettings` in `HKEY_CURRENT_USER\Software\MarkdownReady-Archive\Settings`.

## 6. Technology Stack, Dependencies, and Licenses (SBOM)

All components verified directly from build manifests (`PYZ-00.toc` / `COLLECT-00.toc`):

| Component | Verified Version | Role | License |
|---|---|---|---|
| Python (CPython + `libffi-8`) | `3.13.15` | Runtime | `PSF-2.0` (`libffi`: `MIT`) |
| **PySide6-Essentials** (Qt for Python) | `6.12.1` | Qt6 Python bindings + Qt6 native DLLs (Core/Gui/Widgets) | **`LGPL-3.0-only`** |
| `shiboken6` | `6.12.1` | PySide6 C++ binding layer | `LGPL-3.0-only` |
| **`py7zr`** | `1.1.4` | `.7z` reading & AES-256 decryption | **`LGPL-2.1-or-later`** |
| **`pycdlib`** | `1.22.0` | `.iso` (ISO9660/Joliet/UDF/Rock Ridge) reading | **`LGPL-2.1-only`** |
| `pypdf` | `7.2.0` | Embedded PDF text extraction | `BSD-3-Clause` |
| `isal` (`python-isal` + Intel ISA-L) | `1.9.1` | SIMD-accelerated gzip/zlib decompression | `PSF-2.0` / `BSD-3-Clause` |
| `pycryptodomex` (`Cryptodome`) | `3.24.2` | 7z AES decryption (transitive via `py7zr`) | `BSD` / Public Domain |
| `backports.zstd` | `1.8.1` | 7z Zstandard decompression | `PSF-2.0` (`zstd`: `BSD-3-Clause`) |
| `brotli` | `1.2.1` | 7z Brotli decompression | `MIT` |
| `pyppmd` / `pybcj` / `inflate64` / `multivolumefile` | `1.3.1` / `1.0.8` / `1.0.4` / `0.2.3` | 7z auxiliary filters (transitive via `py7zr`) | **`LGPL-2.1-or-later`** |
| `psutil` | `7.2.2` | System info helper (transitive via `py7zr`) | `BSD-3-Clause` |
| `typing_extensions` | `4.16.0` | Typing compatibility | `PSF-2.0` |
| `PyInstaller` (bootloader) | `6.22.3` | Windows packaging | `GPL-2.0-or-later WITH Bootloader-exception` |
| MSVC Runtime (`VCRUNTIME140*`, `MSVCP140*`) | Bundled with Qt6/Python | C/C++ runtime DLLs | Microsoft Redistributable |

!!! note

    Packages ship `THIRD_PARTY_NOTICES.txt` and a `licenses\` folder with each library's full license text (plus full LGPL-3.0 / GPL-3.0). Qt / PySide6 are used under LGPL-3.0 and shipped unmodified as separate DLLs (`_internal\PySide6`, `_internal\shiboken6`) that users can replace with a compatible build. The GPL-licensed PyQt6 is explicitly excluded from the build.


## 7. Build, Packaging, and Integrity Verification

- **Build pipeline**: `python build_portable.py` (PyInstaller OneDir `dist/MarkdownReady-Archive/`) → `python tools/package_booth.py` (Portable ZIP ~27.9 MB, 175 entries + `.sha256`) and `python tools/build_msix.py` (Windows SDK `makepri`/`makeappx` Store MSIX ~29.2 MB, 231 entries + `.sha256`).
- **Code signing**: Portable ZIP executables are currently **unsigned** (SmartScreen warns on first launch; verify integrity against the published SHA-256 hash). Microsoft Store MSIX packages are signed by Microsoft upon Store publication.
- **Note on `OpenVOS_Local_Extractor`**: The legacy v0.5 prototype folder in the repository (128 MiB limit) is not part of release builds; its enhanced successor (512 MiB limit, Intel ISA-L acceleration, nested ZIP scanning) is fully integrated in `core/openvos.py`.

## 8. Limitations, Trade-offs, and Out of Scope

| Area | Constraint / Trade-off | Guidance |
|---|---|---|
| **Encrypted ZIP** | Supports **ZipCrypto only** via Python stdlib `zipfile` (no AES-128/256 ZIP) | Use `.7z` (AES-256 supported) or extract AES ZIPs beforehand |
| **Nesting caps** | Max depth 5; non-TAR nested archives capped at 300 MB | Nested archives over 300 MB can be extracted as files and opened separately |
| **Full-text grep** | Skips files >50 MB, binaries, and `.evtx` (searches PDFs); GUI is case-insensitive | Use CLI `--case-sensitive` for case-sensitive search |
| **Embedded PDFs** | Embedded text layer only (no OCR; no AES-encrypted PDF decryption) | Pair with **MarkdownReady-Doc** for scanned or AES-encrypted PDFs |
| **EVTX message formatting** | `wevtapi.dll` resolves templates from local Windows publisher metadata | Events from external server providers fall back automatically to XML `EventData`/`UserData` |
| **Markdown code fences** | Wraps log bodies in fixed triple-backtick code fences | Logs containing literal triple-backtick lines may prematurely close fences in strict Markdown renderers |
| **Masking limits** | Deterministic rules, lexicon, and entropy only (no AI/LLM) | Unlabeled names or non-suffixed company names may be missed; use Dry-run Preview, Custom Dictionary, and Allowlist |
| **Keep-original mode** | Original-format files remain unmasked even when masking is ON | Always share only the masked `.md` files with cloud AI or external vendors |
| **General Zip-Bomb caps** | OpenVOS enforces entry-count and decompression-ratio guards; general ZIP/TAR extraction has no total-output cap | Ensure sufficient free disk space when extracting untrusted high-ratio archives |

## Appendix: License activation (Gumroad ZIP edition only)

- The ZIP edition sold on Gumroad asks for its license key on first launch. One key can be used on up to 2 PCs (a suite/bundle key is counted per PC: activating several apps on the same PC counts as one).
- The app goes online only to activate and to re-check the license about every 30 days. It calls `https://api.gumroad.com/v2/licenses/verify` and sends only the license key, the product ID and whether to count this PC — never your files, their content, file names or usage data.
- If the re-check cannot connect, the app keeps working. A refunded or revoked key stops working from the next launch after the re-check detects it.
- The activation record (license key, hashed PC ID and a tamper-detection signature) is stored in `%LOCALAPPDATA%\MarkdownReady\Licenses\`. Copying the app folder to another PC does not carry the activation over.
- The Microsoft Store, Trial and Free editions never perform this activation or any related network access.
