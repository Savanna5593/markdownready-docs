---
title: MarkdownReady-Doc Technical Whitepaper
---

# MarkdownReady-Doc Technical Whitepaper

**Architecture, multi-format structural parsing, offline 12-category + ONNX NER privacy protection, and local stdio MCP integration**

<small>Version: v2.0.4.0 ・ Updated: 2026-12-22<br>A PDF edition ships in the docs folder of the product ZIP.</small>

## 1. Executive Summary

Enterprise knowledge is scattered across PDFs, Word documents, Excel workbooks, PowerPoint decks, emails, ZIP bundles, and scanned images. Plain text extraction breaks Japanese vertical text and ruby annotations, flattens tables, leaves repeated headers/footers as RAG noise, and risks leaking confidential or personal information when uploaded to cloud AI tools (ChatGPT, Claude, NotebookLM).

**MarkdownReady-Doc (v2.0.4.0)** is a 64-bit Windows desktop, CLI, and local MCP application designed to convert heterogeneous business documents into structured, AI-ready Markdown completely locally. This whitepaper gives buyers, IT teams, and security reviewers a code- and build-verified technical reference covering architecture, format parsers, the 9-stage structuring pipeline, hybrid offline privacy protection, network audit results, dependencies, and design trade-offs.

### Four Design Principles

1. **Local-First (Zero Network in Normal Operation)**: Document conversion, Windows OCR, rule-based sensitive data masking, downloaded ONNX NER inference, pre-upload auditing, answer restoration, and the local MCP server perform zero external network calls or telemetry.
2. **Read-Only, Macro-Free Parsing**: Inputs are accessed strictly read-only; Excel VBA macros and embedded email scripts are never executed.
3. **Verifiable AI / RAG Fidelity**: Fast PDFium C++ extraction, Japanese vertical/ruby reconstruction, 9-stage structuring, density-validated table formatting, hybrid size + token splitting, and lossless text verification (`*_verification.json`) quantify output quality.
4. **Human-in-the-Loop Privacy**: Combines 12 verified masking categories, 12 Japanese lexicons (2,345 surnames), optional local ONNX NER, 2-pass document propagation, Cloud AI Safe mode, and a 9-risk Pre-Upload Safety Check with one-click re-masking/unmasking.

## 2. System Architecture and Module Structure

MarkdownReady-Doc runs on **CPython 3.13.15** and **Tkinter (Tcl/Tk 8.6.15)** packaged in PyInstaller `one-directory` layout (`MarkdownReady-Doc.exe` + `MarkdownReady-Doc-CLI.exe` sharing `_internal/`). The `pdf_to_md/` package comprises **48 Python modules** plus **25 localization modules (24 languages)** verified by **50 automated test files (359 test functions)**.

```text
MarkdownReady-Doc v2.0.4.0 (CPython 3.13.15 / PyInstaller one-dir / Win x64)
├── Entry Points, UI & Windows Integration
│   ├── gui.py / i18n.py / suite_terms.py     24 languages, Dark/Light themes, live comparison preview
│   ├── cli.py                                9 subcommands (convert/inspect/restore/tokens/mcp/ner-pack, ...)
│   ├── mcp_server.py                         Local stdio MCP server (JSON-RPC 2.0, protocol 2024-11-05)
│   └── quick_convert.py / win_context_menu.py / win_drop_target.py / win_shortcut.py
│                                             Multi-select Mutex spooler / OLE IDropTarget / .lnk COM resolver
│
├── Format-Specific Readers (Read-Only, Macro-Free)
│   ├── converter.py                          Magic-byte detection, orchestration, pause/resume control
│   ├── pdf_reader.py                         PDFium C++ (pypdfium2) + pypdf fallback, vertical/ruby, figure capture
│   ├── docx_reader.py / xlsx_reader.py / pptx_reader.py   Direct Office OOXML parsing (no macro execution)
│   ├── eml_reader.py / msg_reader.py / email_body.py      Custom CFB/OLE2 .msg + LZFu/MELA/MEMA RTF + HTML→MD
│   ├── archive_reader.py                     Recursive ZIP (Zip-Slip / 256 MB budget / WinZip AES-128/192/256)
│   └── text_reader.py / win_ocr.py           35 code types, subtitles, CSV + Windows WinRT batch OCR
│
├── Structuring, Output & Token Optimization
│   ├── structurer.py / table_formatter.py    9-stage structuring + density-validated table unwrapping (LRU 512)
│   ├── image_indexer.py / markdown_writer.py Breadcrumbs, YAML Frontmatter, size+token split, atomic writes
│   ├── combined_exporter.py / token_budget.py Combined knowledge output + model token budget analyzer
│   └── integrity.py                          Text preservation verification (*_verification.json)
│
└── Privacy, PII/NER & Reliability Layer
    ├── redactor.py / pii_ja_data.py          12 categories, check digits, 12 JP lexicons, 2-pass propagation, restore
    ├── ner_engine.py                         Optional offline quantized ONNX Japanese NER + span refinement
    ├── redaction_audit.py                    Local 9-risk pre-upload audit engine
    └── sanitizer.py / duplicate_manager.py / resume_manager.py / memory_manager.py / reporting.py
                                              Path sanitization / SQLite WAL / checkpoints / 10-file heap trim
```

## 3. End-to-End Processing Pipeline

### 3.1 Input Resolution and Magic-Byte Detection

- **Shortcuts & virtual OLE drops**: `.lnk` files are resolved via Windows COM `IShellLinkW`. Dragging messages directly from Outlook or Thunderbird is handled by `win_drop_target.py` (`IDropTarget` reading `CF_HDROP`, `FileGroupDescriptorW/A`, `IStream`, and `IStorage`), restoring extensions from magic bytes into `%TEMP%\markdownready_dropped_emails\` (auto-purged after 7 days).
- **Signature-first detection**: Checks magic bytes (`%PDF-`, image signatures, OLE2 `\xd0\xcf\x11\xe0...`, ZIP `PK\x03\x04` `[Content_Types].xml`) ahead of extensions. Encrypted Office files are explicitly identified and reported; redaction mapping JSON files (`markdownready_redaction_map_v1`) are blocked from conversion even if renamed.

### 3.2 Format-Specific Parsers

- **PDF (`pdf_reader.py`)**: Extracts characters and bounding boxes via C++ **PDFium (`pypdfium2`)**, falling back automatically to `pypdf` when output is empty or missing English word spaces (`sp_fast < 0.05` and `alpha_fast > 80`).
  - **Vertical Japanese & ruby handling**: Infers vertical writing from `dx`/`dy` box ratios, rejoins single-character line breaks, strips ruby glyphs (<75% body font size offset from baseline), and rotates vertical brackets.
  - **Image dedup & figure recovery**: Deduplicates embedded images by SHA-256, filters decorative icons ≤48×48 px, and renders a 144 DPI PDFium page snapshot whenever a page carries figure captions (`図` / `Fig.`) without extractable raster images.
  - **Batch scanned-PDF OCR**: Pages with <15 characters (when OCR is ON) render to 144 DPI PNGs and run through Windows WinRT OCR (`Windows.Media.Ocr.OcrEngine`) in a single PowerShell batch process, removing spurious spaces between CJK characters afterward.
- **Office (`.docx` / `.xlsx` / `.pptx`)**: Word skips `<mc:Fallback>` duplicate shapes when collecting text boxes; Excel reads cached values via `openpyxl(data_only=True)` without executing VBA (guarding merged cells at 10,000 cells and aborting after 500 consecutive empty rows); PowerPoint recursively unpacks grouped shapes and extracts speaker notes.
- **Email (`.eml` / `.msg`)**: Includes a **custom read-only MS-CFB/OLE2 `.msg` parser** (zero Outlook COM or third-party `.msg` dependency) with LZFu/MELA/MEMA compressed RTF decompression (64 MB cap). `email_body.py` prioritizes `ISO-2022-JP` detection and strips ≤3 px tracking pixels, hidden CSS (`display:none`, `font-size:0`), and `<script>` blocks.
- **ZIP (`archive_reader.py`)**: Enforces depth 3, max 200 files, 64 MB per file, and a **shared 256 MB cumulative decompression budget** (nested ZIP-bomb protection), Zip-Slip path validation, multi-encoding Japanese CP437 filename repair, and native **WinZip AE-1/AE-2 (AES-128/192/256)** decryption (PBKDF2-HMAC-SHA1 + `cryptography` AES counter mode + 10-byte HMAC-SHA1 + CRC check).

### 3.3 Nine-Stage Structuring, Hybrid Splitting, and Fidelity Verification

- **`structurer.py` (9 stages, LRU 512)**: Technical typo repair → figure/table caption spacing → statistical header/footer/page-number removal → Symbol-font bullet normalization → `<details>` folding for multilingual safety boilerplate → hardware spec table formatting → outline heading promotion & CLI formatting → GFM alerts (`> [!WARNING]`, etc.) → shell/log code fence detection.
- **`table_formatter.py` (LRU 512)**: Reconstructs spaced/tabbed tables and automatically unwraps false tables failing sentence-fragment or data-density (`>= 0.30`) checks.
- **Composite size + token splitting & atomic writes (`markdown_writer.py`)**: Evaluates MB size and token limits (`int(CJK_chars * 1.15 + non_CJK_words * 1.3)`) jointly, splitting cleanly at heading or page boundaries. Writes atomically via temp file + `os.replace` (up to 5 backoff retries for antivirus file locks).
- **Loss verification (`integrity.py`)**: Computes character/word preservation ratios between extracted text and final Markdown into `*_verification.json` (`VERIFIED_LOSSLESS` ≥99.9% with 0 drops, `HIGH_FIDELITY` ≥95%, or `WARNING`).

## 4. Hybrid Offline Privacy, ONNX NER, and Local MCP Server

### 4.1 Multi-Layer Sensitive Data Protection

| Layer | Module | Technical Highlights |
|---|---|---|
| **1. Verified 12-category rules** | `redactor.py` | Credit cards (**Luhn**), Japanese My Number (**12-digit check digit**), corporate numbers (**13-digit check digit**), secrets/API keys/PEM, emails, phones, IPs, UNC/internal paths, bank accounts, addresses, IDs |
| **2. 12 offline Japanese lexicons** | `pii_ja_data.py` | 47 prefectures, **2,345** multi-char surnames, 107 bare-safe surnames, 77 ambiguous 1-char surnames, 292 geo-collision surnames, 750 JA/EN person stopwords, 224 org core/exclusion terms, and 333 common katakana loanwords |
| **3. Optional local AI NER** | `ner_engine.py` | Runs quantized Japanese ONNX NER (default `ssl-jp/pii-ja-ner-onnx`) offline via `onnxruntime` (CPU) + `tokenizers`, with custom span refinement for Japanese particles, titles, and subword boundaries (23 unit tests) |
| **4. 2-pass document propagation** | `redactor.py` | Collects confirmed names/organizations (including suffix-stripped short names) in pass 1 and propagates them to bare mentions across the document in pass 2 |
| **5. Cloud AI Safe mode** | `redactor.py` / `markdown_writer.py` | Renames outputs (`DOCUMENT_N.md`), strips source paths, omits images (`[IMAGE_OMITTED]`), obscures hyperlink URLs, and strengthens propagation |
| **6. Pre-Upload Safety Audit** | `redaction_audit.py` | Scans converted output offline for **9 residual risk types** (unmasked images, internal URLs/UNC, source filenames, high-entropy strings, candidate person/org/katakana nouns, IDs, monetary amounts) with 1-click GUI re-mask/allowlist/unmask |

Continuous precision/recall/F1 benchmarking runs against a 143-case Japanese business-document PII corpus (`tests/fixtures/pii_eval_ja.jsonl`, `tools/pii_benchmark.py`).

### 4.2 Local stdio MCP Server (`mcp_server.py`)

- **Protocol**: **JSON-RPC 2.0 over stdio** (`protocolVersion: "2024-11-05"`), opening zero TCP/HTTP network ports.
- **Tools (4)**: `list_documents`, `convert_document` (with masking, Cloud Safe, and OCR), `estimate_tokens`, and `inspect_document`.
- **Sandbox enforcement**: Strictly blocks access outside the `--root` directory (including symlink escapes) and never leaks ZIP passwords or secrets into logs or responses.

## 5. Privacy, Security, and Network Audit

Auditing all 48 Python modules for network APIs confirms:

| Operation | External Network | Details |
|---|---|---|
| Conversion, Windows OCR, rule masking, downloaded NER inference, preview, safety audit, restoration, token analysis, right-click convert, MCP server | **Zero bytes** | Zero telemetry, analytics, or update checks |
| License activation (Gumroad ZIP edition only; first activation and a re-check about every 30 days) | Activation and re-check only | `mr_license.py` uses the Windows built-in `curl.exe` to call `https://api.gumroad.com/v2/licenses/verify`; document content and file names are never sent (see Appendix) |
| Optional local AI NER model download (only when user clicks Download or runs `ner-pack --download`) | Explicit opt-in | `ner_engine.py` downloads model files via `urllib.request` from `https://huggingface.co/{model_id}/resolve/main/...` into `%LOCALAPPDATA%\MarkdownReady-Doc\models\pii_ner\` |
| Free Edition Store link (Free Edition only, on explicit user click) | On click only | `free_edition.py` passes `ms-windows-store://search/?query=MarkdownReady-Doc` to Windows |

*(Note: `socket` in `duplicate_manager.py` calls `socket.gethostname()` solely to label the local SQLite lock file; no sockets are opened.)*

### Additional Security and Resilience Controls

- **CSV formula injection defense (`reporting.py`)**: Prefixes cells starting with `=`, `+`, `-`, `@`, `\t`, or `\r` with `'` so Excel cannot execute formulas in conversion reports.
- **Long-batch memory hygiene (`memory_manager.py`)**: Every 10 files clears LRU caches, runs `gc.collect()` twice, calls `msvcrt._heapmin()`, and trims working set via Win32 `SetProcessWorkingSetSize(-1, -1)`.
- **SQLite WAL locking (`duplicate_manager.py`)**: Verifies lock-owning PID liveness using 64-bit-safe Win32 `OpenProcess` / `GetExitCodeProcess` to recover cleanly after crashes.

## 6. Technology Stack, Dependencies, and Licenses

Runtime and bundled third-party components verified from `_internal/` and `pdf_to_md.spec`:

| Component | Verified Version | Role | License |
|---|---|---|---|
| Python (CPython) | `3.13.15` | Runtime | `PSF-2.0` |
| Tcl / Tk | `8.6.15` | Tkinter GUI runtime | `TCL` |
| PDFium (`pdfium.dll` / `pypdfium2`) | `151.0.7891.0` / `5.10.1` | Fast PDF text extraction & 144 DPI rendering | `BSD-3-Clause` / `Apache-2.0` |
| ONNX Runtime (`onnxruntime.dll`) | `1.20.20241119.2` | Offline CPU inference for optional NER | `MIT` |
| `cryptography` (+ `cffi`) | `50.0.2` | WinZip AES-128/192/256 & PDF AES decryption | `Apache-2.0` OR `BSD-3-Clause` |
| SQLite (`sqlite3.dll`) | `3.50.4.0` | Duplicate & state DB (WAL mode) | Public Domain |
| OpenSSL (`libcrypto-3` / `libssl-3`) | `3.0.21` | `hashlib` & optional HTTPS model download | `Apache-2.0` |
| `zlib` (`zlib1.dll`) | `1.3.1` | Compression runtime | `zlib` |
| `pypdf` | `6.21.1` | PDF metadata & fallback text extraction | `BSD-3-Clause` |
| `Pillow` (`PIL`) | `10.4.0` | Image extraction, filtering & preview | `MIT-CMU` |
| `python-docx` / `openpyxl` / `python-pptx` / `lxml` | `1.2.0` / `3.1.5` / `1.0.2` / `6.1.3` | Office OOXML parsing | `MIT` / `BSD-3-Clause` |
| `tokenizers` / `numpy` (+ OpenBLAS) | `0.23.3` / `2.5.4` | Optional local ONNX NER tokenization & tensors | `Apache-2.0` / `BSD-3-Clause` |
| `PyYAML` / `charset_normalizer` | `6.0.3` / `3.5.2` | YAML & charset detection | `MIT` |
| Windows OCR (`Windows.Media.Ocr`) | OS WinRT API | Offline OCR for scanned PDFs & images | Windows OS component |
| MSVC Runtime (`VCRUNTIME140` / `MSVCP140`) | `14.51.36247.0` | C/C++ runtime DLLs | Microsoft Redistributable |

!!! note

    The portable ZIP ships a consolidated `THIRD_PARTY_NOTICES.txt` next to the EXE and a `licenses\` folder holding each bundled component's full license text (including the CPython, Tcl/Tk, PDFium and ONNX Runtime third-party notices).


## 7. Build, Packaging, and Integrity Verification

- **Build & startup optimization**: `build_exe.ps1` packages GUI and CLI sharing `_internal/` via PyInstaller `onedir` (`optimize=1`, `upx=False`, pruning ~750 unused Tcl/Tk files and lazy-importing OCR/NER), producing a ~63.3 MB Portable ZIP (391 files + `.sha256`). `build_msix.ps1` builds the ~65.0 MB Store MSIX (441 files + `.sha256`) using Windows SDK `makepri`/`makeappx`.
- **Code signing**: Portable ZIP executables are currently **unsigned** (SmartScreen warns on first launch; verify integrity via published SHA-256). Microsoft Store MSIX packages are signed by Microsoft upon publication.
- **Registry footprint**: Zero registry writes during normal operation; only optional Explorer context-menu registration writes to `HKCU\Software\Classes\*\shell\MarkdownReadyConvert` (cleanly removed on unregister).

## 8. Limitations, Trade-offs, and Out of Scope

| Area | Constraint / Trade-off | Guidance |
|---|---|---|
| **Platform** | Windows 10 (1809+) / 11 x64 only (no ARM64, macOS, or Linux) | Relies on WinRT OCR, Win32 OLE/COM, Mutex spooler, and x64 native DLLs |
| **Legacy / encrypted Office** | Legacy `.doc`/`.xls`/`.ppt` and password-encrypted `.docx`/`.xlsx`/`.pptx` unsupported | Decrypt or re-save in OOXML format first |
| **Masking limits** | Hybrid rule + lexicon + lightweight local ONNX NER | No local engine guarantees 100% contextual recall; use the Pre-Upload Safety Check before sharing externally |
| **Approximate token counts** | Lightweight offline formula (`CJK*1.15 + non_CJK_words*1.3`) instead of bundling model-specific tokenizers | Typically within a few percent to ~10% of actual tokenizer counts; labeled as estimates in UI |
| **Windows OCR dependency** | Requires matching Windows OCR language packs installed in OS | Handwriting and severely degraded scans remain bounded by OS OCR engine capability |
| **Out-of-scope formats** | Bulk PST mailboxes, video/audio transcription, and huge unpacked server log archives | Handled by sister apps **MarkdownReady-Email**, **MarkdownReady-Media**, and **MarkdownReady-Archive** |

## Appendix: License activation (Gumroad ZIP edition only)

- The ZIP edition sold on Gumroad asks for its license key on first launch. One key can be used on up to 2 PCs (a suite/bundle key is counted per PC: activating several apps on the same PC counts as one).
- The app goes online only to activate and to re-check the license about every 30 days. It calls `https://api.gumroad.com/v2/licenses/verify` and sends only the license key, the product ID and whether to count this PC — never your files, their content, file names or usage data.
- If the re-check cannot connect, the app keeps working. A refunded or revoked key stops working from the next launch after the re-check detects it.
- The activation record (license key, hashed PC ID and a tamper-detection signature) is stored in `%LOCALAPPDATA%\MarkdownReady\Licenses\`. Copying the app folder to another PC does not carry the activation over.
- The Microsoft Store, Trial and Free editions never perform this activation or any related network access.
