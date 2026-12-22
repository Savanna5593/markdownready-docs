---
title: MarkdownReady-Email Technical Whitepaper
---

# MarkdownReady-Email Technical Whitepaper

**Architecture, verifiable offline execution, 5-layer local anonymization, strict immutability, and compliance engineering**

<small>Version: v3.5.5 ・ Updated: 2026-12-22<br>A PDF edition ships in the docs folder of the product ZIP.</small>

## 1. Executive Summary

Most organizational history—project decisions, customer communications, and incident resolutions—remains locked inside Microsoft Outlook (`.pst` / `.ost` / `.msg`) and Thunderbird (`.mbox` / `.eml`) archives. Feeding raw email exports directly into generative AI (ChatGPT, Claude, Copilot, NotebookLM) or enterprise RAG pipelines hits three structural barriers: **confidentiality and PII leakage risk**, **token waste from HTML markup, nested quotes, and boilerplate signatures**, and **context fragmentation caused by one-message-per-file splitting**.

**MarkdownReady-Email (v3.5.5)** is a 64-bit Windows 11 desktop and CLI application engineered to solve all three problems locally. This whitepaper provides buyers, enterprise IT teams, and security auditors with a code- and binary-verified reference covering system architecture, native vs. pure-Python components, triple-layer offline proof, the 5-layer Cloud AI Safe anonymization stack, data integrity reconciliation, SBOM and LGPL compliance, and honest engineering boundaries.

### Four Architectural Principles

1. **Verifiable Zero-Network Execution**: Confirmed across three independent layers—zero network calls in source code, automated AST static auditing in CI, and physical stripping of SSL/HTTP modules and `libssl-3.dll` from the distributed binary (plus no `internetClient` capability in MSIX).
2. **Strict Immutability & Item-Level Accounting**: Every input archive is opened read-only, verified before and after conversion via SHA-256, and reconciled to `unexplained_diff == 0`.
3. **AI-Native Structuring & Aggregation**: Verification-based duplicate quote removal, technical-info-preserving signature/disclaimer cleanup, Safe Links unwrapping, 4-stage HTML table conversion, and boundary-safe 2 MiB splitting maximize RAG signal density.
4. **5-Layer Local Anonymization with Zero-Plaintext Vault**: Rules, header-context entity learning, a bundled SHA-256-verified INT8 ONNX NER model, a one-way salted HMAC-SHA256 pseudonym vault, and a post-conversion Upload Readiness Gate work together before any file reaches a cloud AI.

## 2. System Architecture and Module Structure

### 2.1 Runtime and Package Overview

MarkdownReady-Email runs on **CPython 3.13.15** and standard **Tkinter (Tcl/Tk 8.6)**, packaged via PyInstaller 6.22.3 in a `one-directory` layout (`_internal/`). The core package `pst_to_md/` comprises **56 modules (~66,500 LOC)** backed by 66 automated test files (624 test functions) and a 103-case PII evaluation corpus.

Choosing lightweight Tkinter with Canvas vector icons (bypassing Windows Tk GDI emoji-font lookup latency) and aggressive lazy loading of conversion, NER, and OLE subsystems delivers rapid startup with Per-Monitor DPI Awareness v2, DWM dark titlebar synchronization, 24 UI languages, and Dark/Light suite themes.

```text
MarkdownReady-Email v3.5.5 (CPython 3.13.15 / PyInstaller one-dir / Win11 x64)
├── Entry Points & UI Layer
│   ├── MarkdownReady-Email.exe      GUI (gui.py, win_drop_target.py, i18n.py [24 languages])
│   └── MarkdownReady-Email-CLI.exe  CLI (cli.py: inspect / convert / clean-md / gui / diagnostics)
│
├── Read-Only Ingestion & Binary Extraction Layer
│   ├── pst_header.py / reader.py    PST/OST header verification + libpff-python (pypff, LGPL)
│   ├── msg_reader.py                Pure-Python OLE2/CFBF + LZFu Compressed RTF + RFC 5322 EML
│   └── mbox_reader.py               Streaming MBOX + Thunderbird URI/.msf resolution
│
├── Structuring, Cleanup & Original HTML Layer
│   ├── mime_decode.py / headers.py  Multi-candidate charset scoring (protects ISO-2022-JP 0x1B)
│   ├── html_dom.py / html_table_converter.py   stdlib HTMLParser DOM + 4-stage table fallback
│   ├── body.py / image_classifier.py           Safe Links unwrapping + 5-class image filter
│   ├── quote_dedup.py / body_cleanup.py        Verified quote dedup + tech-safe signature cleanup
│   └── html_archive.py              Self-contained offline HTML archive (_original.html) + CSP
│
├── 5-Layer Secret Detection & Cloud AI Safe Layer
│   ├── security_detection.py (L1)   Credentials, API keys, PEM blocks, Shannon entropy
│   ├── pii_rules.py (L2)            Structured PII (Luhn / My Number check digit / address / IP)
│   ├── entity_context.py (L3)       Header participant learning + custom dictionary + tech allowlist
│   ├── ner_engine.py (L4)           Bundled offline INT8 ONNX NER + SHA-256 verify + LRU cache
│   ├── pseudonymizer.py (L5a)       Span clipping + zero-plaintext HMAC-SHA256 vault
│   └── upload_readiness.py (L5b)    Post-conversion output rescan gate (READY/REVIEW/BLOCKED)
│
└── Merging, Splitting, State & Integrity Audit Layer
    ├── thread_grouping.py / copilot_export.py  Union-Find threading + boundary-safe 2 MiB splits
    ├── parallel_postprocess.py      Dynamic worker pool (live resize, deterministic ordering)
    ├── duplicate_manager.py         SQLite WAL state DB + PID/hostname exclusive lock
    ├── manifest_resume.py           Atomic manifest (v2.0.0) + SHA-256 resume verification
    ├── data_integrity.py / temp_manager.py     Item-level reconciliation + isolated temp sessions
    └── diagnostics.py / compliance.py          Strict allow-list diagnostics ZIP + CycloneDX SBOM
```

### 2.2 Minimized External Attack Surface via Pure-Python Implementations

Aside from `pypff` (PST/OST), `onnxruntime`/`tokenizers`/`numpy` (optional local NER), and `PyYAML` (`safe_load` only), core subsystems are implemented directly on the Python standard library:

- **OLE2 / CFBF `.msg` & LZFu Compressed RTF (`msg_reader.py`)**: Parses FAT/MiniFAT/DIFAT directories, MAPI properties, and LZFu decompression without `extract-msg` or `compressed-rtf`.
- **HTML DOM, table conversion, and sanitization (`html_dom.py`, `html_table_converter.py`, `html_archive.py`)**: Built on standard `html.parser` with no `BeautifulSoup` or `lxml`.
- **Inline image inspection (`image_classifier.py`)**: Pure-Python `struct` parsing of PNG/GIF/BMP/WebP/JPEG headers (no `Pillow`) to classify tracking pixels and logos.
- **Win32 OLE Drag & Drop (`win_drop_target.py`)**: Pure `ctypes` COM `IDropTarget` vtable implementation supporting Explorer, Microsoft Outlook (local COM IPC), and Thunderbird without `pywin32` or `tkinterdnd2`.

## 3. End-to-End Processing Pipeline and AI-Native Design

### 3.1 Pre-Flight Guards and Encoding Integrity

1. **Pre-flight safety checks**: Detects running `OUTLOOK.EXE` via Win32 `CreateToolhelp32Snapshot` before opening `.pst`/`.ost` files to prevent lock corruption. Checks write permissions, estimates required disk space (`1.3x–2.0x` by mode plus 64 MiB safety margin), and warns on NAS/UNC or OneDrive-synced output paths.
2. **Header & fingerprint verification**: Validates `!BDN` magic and NDB versions (14/15 ANSI, 21/23 Unicode, 36 Unicode 4K) and captures pre-run `size`, `mtime_ns`, and 8 MiB-chunked `SHA-256`.
3. **Multi-encoding Japanese/CJK decoding (`mime_decode.py`)**: Scores candidates across `UTF-8`, `ISO-2022-JP`, `CP50220`, `CP932`, `EUC-JP`, `UTF-16`, `GB18030`, `Big5`, `CP949`, and `Windows-1252`. Control-character stripping runs **only after byte decoding completes**, preventing `0x1B` escape loss that corrupts `ISO-2022-JP`.

### 3.2 Noise Removal and Structure-Aware Markdown

- **4-stage HTML table fallback (`html_table_converter.py`)**: Distinguishes layout tables (linearized cleanly without word concatenation) from data tables, converting data tables progressively through (1) Markdown pipe tables (≤12 cols, ≤500 chars/cell), (2) labeled text, (3) delimited text, or (4) emergency plain text.
- **Verification-based duplicate quote removal (`quote_dedup.py`)**: Recognizes reply/forward headers in 20+ languages and both ASCII `>` and full-width `＞` quotes, removing only blocks verified against an earlier message present in the same conversion set.
- **Tech-safe signature & disclaimer cleanup (`body_cleanup.py`)**: Deduplicates or strips sender signatures, external-mail warnings, and confidentiality footers while protecting blocks containing ticket IDs, IPv4 addresses, file/registry paths, PowerShell commands, code fences, or incident details.
- **Link normalization & image classification (`body.py`, `image_classifier.py`)**: Safely unwraps Microsoft Defender Safe Links (max recursion depth 3, max length 8,192, scheme validation), strips tracking query parameters (`utm_*`, `fbclid`), simplifies nested `mailto:` links, and classifies inline images into `CONTENT`, `SIGNATURE`, `TRACKING`, `DECORATIVE`, or `UNKNOWN`.

### 3.3 Aggregation, Threading, and Boundary-Safe Splitting

- **Union-Find causal threading (`thread_grouping.py`)**: Groups messages by `Message-ID`, `In-Reply-To`, and `References` with a 30-day subject fallback, sorting causally and merging across multiple archives in batch runs.
- **Five output modes with shared attachments (`copilot_export.py`)**: In the default `both` mode (`01_Monthly/` + `02_Individual/`), attachment binaries are written once under `02_Individual/` and linked relatively from monthly files, eliminating duplicate storage.
- **Boundary-safe 2 MiB splitting & index catalogs**: Splits merged files at message boundaries using MiB (default `2.0 MiB` = 2,097,152 bytes) into `_part001`, `_part002`, … without ever truncating a single oversized message (`oversized_single_message: true`). Chained YAML Front Matter and `YYYY-MM_Index.md` catalogs enable two-stage LLM retrieval.
- **Dynamic parallel post-processing (`parallel_postprocess.py`)**: Allows live worker-count adjustment during runs while preserving strictly deterministic output order via bounded reorder buffers.

### 3.4 Hardened Offline HTML Originals (`_original.html`)

When enabled (default OFF), `html_archive.py` writes a self-contained `_original.html` beside each message's attachments with layered defenses:

- Strips active/dangerous elements (`script`, `iframe`, `object`, `form`, `input`, `base`, `meta`, and SVG animation elements such as `animate`, `set`, `animatetransform`).
- Sanitizes all `on*` handlers, `javascript:`/`vbscript:` schemes, CSS `@import`/`expression()`, and blocks external `http:`/`https:` images by default (`data-mr-blocked-src`) to prevent read-tracking beacons while embedding `cid:` inline images via 768 KiB streaming Base64 (10 MiB per image / 50 MiB total caps).
- Embeds a strict second-line Content Security Policy: `default-src 'none'; img-src data:; style-src 'unsafe-inline'; font-src data:; form-action 'none'; base-uri 'none'`.
- Under Cloud AI Safe mode, unmasked `_original.html` files are isolated exclusively in `<output>_attachments_local` and never linked from upload-ready Markdown.

## 4. Triple-Layer Offline Proof and Data Integrity

### 4.1 Verifiable Zero External Communication

| Verification Layer | Implementation & Proof |
|---|---|
| **1. Source code** | Zero HTTP/HTTPS/FTP/SMTP/IMAP/TCP/UDP calls across all 56 modules in `pst_to_md/`. `urllib.parse` is string-only. The sole `socket` call is `socket.gethostname()` in `duplicate_manager.py` for local lock-file ownership labels (no sockets or DNS). Outlook D&D uses local COM IPC only |
| **2. CI AST static audit** | `scripts/run_security_and_compliance_checks.py` inspects the AST of the entire package and fails CI if forbidden imports (`requests`, `httpx`, `aiohttp`, `urllib.request`, `urllib3`, `http.client`, `ftplib`, `smtplib`, `poplib`, `imaplib`, `telnetlib`, `paramiko`), socket creation, `eval`/`exec`, `subprocess(shell=True)`, or unsafe `yaml.load()` appear |
| **3. Binary & manifest exclusion** | `pst_to_md.spec` excludes `ssl`, `_ssl`, `http*`, `urllib.request`, `webbrowser`, `huggingface_hub`, `httpx`, `requests`, and `urllib3`, and physically deletes `libssl-3.dll` and `_ssl.pyd` from the release folder (keeping `libcrypto` solely for `hashlib`/SHA-256). The Store MSIX manifest omits `internetClient` |

### 4.2 Immutability, Accounting Reconciliation, and Atomic Resume

- **Source immutability**: Re-verifies source `size`, `mtime_ns`, and `SHA-256` after conversion; any discrepancy fails immediately with exit code `1`.
- **Item-level reconciliation (`data_integrity.py`)**: Tracks every discovered item in `_reports/item_audit.jsonl`, strictly separating resume skips (`already_processed_skipped`) from true archive duplicates (`cross_archive_duplicate_skipped`), asserting `unexplained_diff == 0`.
- **Atomic commits & checkpoint resume (`manifest_resume.py`, `duplicate_manager.py`)**: All Markdown outputs and `conversion_manifest.json` (schema `2.0.0`) use `.partial`/`.tmp` write → `flush()` + `os.fsync()` → schema validation → 3-generation backups (`.bak1`–`.bak3`) → atomic `os.replace()`. A SQLite WAL state DB (`_state/processing.sqlite3`) and Win32 PID-verified `.lock` prevent concurrent corruption (`E-STATE-001`).
- **Isolated temporary workspace (`temp_manager.py`)**: Session scratch files live under `%LOCALAPPDATA%\MarkdownReady-Email\temp\sessions\<conversion_id>\` and are deleted automatically upon clean completion.

### 4.3 Privacy-Preserving Logs and Allow-List Diagnostics

- **`LogPrivacyFilter` (`runtime.py`)**: Redacts secret values, local user-profile paths (`C:\Users\<user>`), and email addresses across logs and tracebacks; audit logs record `subject_hash` instead of raw subjects.
- **Strict allow-list diagnostics (`diagnostics.py`)**: User-initiated `diagnostics.zip` exports discard every field outside an explicit allow-list—omitting subjects, bodies, addresses, attachment names, full paths, and even raw exception messages—recording only error codes, exception types, stack locations, and sanitized counters.

## 5. Cloud AI Safe Mode: 5-Layer Local Anonymization

The `CLOUD_AI_SAFE` profile anonymizes credentials and personal data locally across five coordinated layers. Overlapping spans are resolved strictly by priority (`SECRET 100 > VERIFIED_PII 88 > PII_RULE 82 > CUSTOM_DENYLIST 75 > CONTEXT_ENTITY 65 > LOCAL_NER 50`), clipping lower-priority spans rather than dropping them so partial leaks (such as trailing syllables of a name) are eliminated.

| Layer | Module | Role & Mechanism |
|---|---|---|
| **Layer 1** | `security_detection.py` | Detects provider keys (AWS, Google, GitHub, Slack, Stripe, OpenAI, Anthropic, JWT), PEM private keys, Bearer/Basic/Cookie values, URL credentials, labeled passwords/OTPs/PINs (JA/EN), and high-entropy secrets (`[REDACTED_PASSWORD]`, etc.) |
| **Layer 2** | `pii_rules.py` | Runs over 1-to-1 offset-preserving full-width→half-width normalized text: credit cards (**Luhn + IIN check**), Japanese My Number (**official check digit + context**), Japanese bank accounts & katakana holders, postal codes, phone numbers, prefecture-anchored addresses, local/UNC paths, IPv4/IPv6, employee/ID numbers, and birth dates |
| **Layer 3** | `entity_context.py` | Learns participant names, romanized email local-part aliases (`taro.yamada@` ↔ `山田 太郎`), and corporate domains (excluding 33 freemail domains) from headers to unify body mentions into consistent IDs, guarded by a ~100-term technical allowlist and user YAML/JSON custom dictionaries |
| **Layer 4** | `ner_engine.py` | Runs the bundled offline INT8 ONNX NER model (`jiting/xlm-roberta-ner-japanese_onnx`, 278.7 MB) on CPU after verifying every model file's SHA-256 against `model_manifest.json` (tampered models fail closed). Blanks code blocks/URLs, uses a **20,000-paragraph SHA-256 LRU cache** to avoid redundant inference on quotes, and runs 510-token sliding windows (64-token overlap) |
| **Layer 5a** | `pseudonymizer.py` | **Zero-plaintext HMAC-SHA256 vault** (`_reports\.pseudonym_vault.sqlite`). Stores only a 256-bit random salt and `HMAC-SHA256(salt, CATEGORY:normalized_value)` → `[PERSON_01]` mappings—**no plaintext real-name lookup table ever touches disk**. Obfuscates `Message-ID`/`Thread-ID` and trims visible headers to 3 fields (`minimal_headers.py`) |
| **Layer 5b** | `upload_readiness.py` | **Upload Readiness Gate**. After conversion, re-runs the Layer 1–2 detectors at full strength on the files written by this run (file names, folder names, Markdown bodies). Anything left in the Markdown is masked by `residual_masking.py` and re-checked (up to 6 passes). It also checks for stray `_original.html`, and flags older unmasked Markdown left in the same folders, issuing `READY`, `REVIEW_REQUIRED`, or `BLOCKED` (CLI exit code `3`). Each finding carries its line with every detected value replaced by `«CATEGORY»`; reports enforce `raw_values_included: false` and withhold sensitive filenames. Users can mark reviewed findings OK; decisions are stored as hashes plus a file fingerprint and lapse when the file changes |

- **Benchmark accuracy (v3.4.2, 103-case evaluation corpus)**: Verified at **0 partial leaks, 100% rule recall, and 0.99 overall recall** across rule, context, NER, overlap, and false-positive trap scenarios.
- **Attachment isolation**: Uninspected binary attachments (PDF, Office, images) are written exclusively to `<output>_attachments_local`, outside the upload directory.

## 6. Technology Stack, Dependencies, and Licenses (SBOM)

Every release ships a **CycloneDX 1.5 SBOM (`sbom.cdx.json`)**, `licenses.json`, `THIRD_PARTY_NOTICES.txt`, and `LICENSES/` (16 license texts). All 11 runtime-bundled components are listed below (28 dev/test packages are excluded from distribution):

| Component | Version | License | Role & Compliance |
|---|---|---|---|
| CPython Runtime | `3.13.15` | `PSF-2.0` | Bundled Python interpreter & standard library |
| Tcl/Tk | `8.6` | `TCL` | Tkinter desktop GUI runtime |
| **`libpff-python` (`pypff`)** | `20260926` | **`LGPL-3.0-or-later`** | PST/OST reader. Shipped as replaceable `_internal/pypff.cp313-win_amd64.pyd` alongside exact corresponding source `SOURCE/libpff_python-20260926.tar.gz` and `LGPL_COMPLIANCE.md` |
| `PyYAML` | `6.0.3` | `MIT` | External config & custom dictionary loading (`safe_load` only) |
| `onnxruntime` | `1.32.0` | `MIT` | Offline CPU NER runtime (lazy-imported) |
| `tokenizers` | `0.23.3` | `Apache-2.0` | Local `Tokenizer.from_file()` only (`huggingface_hub` excluded at build time) |
| `numpy` | `2.5.5` | `BSD-3-Clause` and permissive | NER tensor buffers (lazy-imported) |
| `flatbuffers` | `25.12.19` | `Apache-2.0` | Transitive runtime dependency of `onnxruntime` |
| `protobuf` | `7.36.2` | `BSD-3-Clause` | Transitive runtime dependency of `onnxruntime` |
| `PyInstaller` (bootloader) | `6.22.3` | `GPL-2.0-or-later WITH Bootloader-exception` | Windows packaging (bootloader exception permits commercial distribution) |
| NER model `jiting/xlm-roberta-ner-japanese_onnx` | rev `8d70fc4d277a` | `MIT` (weights; trained on Stockmark Wikipedia NER `CC-BY-SA-3.0`) | Bundled INT8 XLM-RoBERTa Japanese NER model (`LICENSES/ner-model-NOTICE.txt`) |

### LGPL-3.0-or-later Compliance

Shipping in `one-directory` layout keeps `_internal/pypff.cp313-win_amd64.pyd` independently replaceable with any CPython 3.13 x64 ABI-compatible build, accompanied by the exact corresponding source archive (`SOURCE/libpff_python-20260926.tar.gz`), full GPL/LGPL texts, and written replacement instructions.

## 7. Build, CI Quality Gates, Verification, and Storage

- **Automated CI gates**: GitHub Actions (Windows x64 / Python 3.13) runs `pytest` (66 files, 624 test functions), `pip-audit`, `ruff`, `bandit`, `detect-secrets`, AST zero-network audit, SBOM/license verification, and packaged EXE smoke tests.
- **Editions**: Full and Trial (30-message cap) editions share the exact same conversion engine, NER model, and GUI + CLI executables (~262 MiB ZIP, 301 files).
- **Code signing & integrity**: Portable ZIP executables are currently **unsigned** (SmartScreen warns on first run); verify integrity using `SHA256SUMS.txt` (covering all 301 files) and the published ZIP SHA-256. Microsoft Store MSIX packages are signed by Microsoft upon Store publication.
- **Local storage & registry**: The application makes **zero Windows Registry calls** (`winreg` unused).
  - Settings: `%LOCALAPPDATA%\MarkdownReady-Email\settings.json`
  - Isolated temp sessions: `%LOCALAPPDATA%\MarkdownReady-Email\temp\sessions\`
  - App logs: `%LOCALAPPDATA%\PST-to-Markdown\logs\`
  - Allow-list diagnostics: `%LOCALAPPDATA%\MailToMarkdownConverter\diagnostics\`

## 8. Limitations, Trade-offs, and Out of Scope

| Area | Constraint / Trade-off | Guidance |
|---|---|---|
| **Supported OS** | Windows 11 64-bit (Windows 10 untested; Server, ARM64, macOS, Linux unsupported) | Tested and verified on Windows 11 x64 |
| **Outlook running** | Conversion stops safely if `OUTLOOK.EXE` is running | Exit Outlook completely before converting PST/OST archives |
| **Encrypted / damaged PST** | Password-protected/encrypted PST, S/MIME decryption, and severe PST repair are not supported | Decrypt or repair with `scanpst.exe` beforehand |
| **Attachment text & nested mail** | Does not OCR/extract text inside PDF/Office/image attachments, scan malware, or recursively expand `winmail.dat`/embedded `.msg` | Attachments are preserved verbatim; pair with **MarkdownReady-Doc** to convert PDF/Office files |
| **32-bit ANSI PST** | Header checks and unit tests exist, but real-world acceptance testing is unperformed | Modern 64-bit Unicode PST/OST archives are the primary verified target |
| **Automated anonymization limits** | Best-effort 4-layer + local NER detection (e.g., standalone uncontextualized abbreviations may be missed). The gate re-runs the same rule detectors, so a format the rules miss is also missed by the gate | Always review the Upload Readiness Gate report before sharing externally |
| **NAS / OneDrive targets** | Direct output to network shares or cloud-synced folders is discouraged (auto-warned) | Output to a local SSD/HDD first to avoid SQLite lock errors or unintended sync |
| **Two-stage knowledge distillation** | Scope is intentionally focused on faithful, auditable extraction | Feed the 2 MiB Markdown parts into an LLM for second-stage synthesis (decision logs, FAQs) |

## Appendix: License activation (Gumroad ZIP edition only)

- The ZIP edition sold on Gumroad asks for its license key on first launch. One key can be used on up to 2 PCs (a suite/bundle key is counted per PC: activating several apps on the same PC counts as one).
- The app goes online only to activate and to re-check the license about every 30 days. It calls `https://api.gumroad.com/v2/licenses/verify` and sends only the license key, the product ID and whether to count this PC — never your files, their content, file names or usage data.
- If the re-check cannot connect, the app keeps working. A refunded or revoked key stops working from the next launch after the re-check detects it.
- The activation record (license key, hashed PC ID and a tamper-detection signature) is stored in `%LOCALAPPDATA%\MarkdownReady\Licenses\`. Copying the app folder to another PC does not carry the activation over.
- The Microsoft Store, Trial and Free editions never perform this activation or any related network access.
