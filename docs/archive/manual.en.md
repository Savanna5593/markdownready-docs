---
title: MarkdownReady-Archive User Manual
---

# MarkdownReady-Archive User Manual

**Browse, search, slice, mask sensitive data, and extract logs from compressed archives into AI-ready Markdown without unpacking**

<small>Version: v1.0.1.0 ・ Updated: 2026-12-09<br>A PDF edition ships in the docs folder of the product ZIP.</small>

## 1. Introduction

MarkdownReady-Archive lets you inspect, search, preview, slice, mask, and extract files from massive or deeply nested compressed archives (ZIP, TAR, 7z, ISO, support bundles, and EVF logs) **without unpacking the whole archive to disk**, outputting clean **Markdown (`.md`)** or original files ready for ChatGPT, Claude, GitHub Copilot, and incident analysis.

- **Zero full-unpack browsing & search**: Navigate nested archives in a single unified in-memory tree, filter by path in real time, and run full-text `grep` searches inside compressed files.
- **Local processing & read-only**: Log contents and file names never leave your PC, and source archives are opened strictly read-only. Only the ZIP edition sold on Gumroad goes online, to activate its license key and re-check it about every 30 days, sending just the key, the product ID and whether to count this PC. The Microsoft Store edition makes no network connections.
- **16-category sensitive data masking & local restore**: Scrub IP addresses, hostnames, credentials, VMware identifiers, personal data, and more before sharing with cloud AI or external vendors, then restore placeholders in AI replies locally.
- **GUI & CLI included**: Use the desktop interface for interactive triage or the headless CLI for automated batch pipelines.

### System requirements

| Item | Details |
|---|---|
| OS | Windows 10 (version 1809 / Build 17763 or later) or Windows 11 (64-bit x64) |
| Not required | No separate Python or archiver installation required |
| Distribution | Microsoft Store (MSIX) or Portable ZIP (folder layout) |
| Not supported | 32-bit Windows, ARM64, macOS, Linux |

## 2. Getting started

### Extract and launch (Portable ZIP)

1. Right-click the downloaded ZIP → **Properties**. If an **Unblock** checkbox appears under Security, check it and click **OK**.
2. Right-click the ZIP → **Extract All** to any folder. Do not run from inside the ZIP.
3. Double-click `MarkdownReady-Archive\MarkdownReady-Archive.exe`.
4. If Windows shows "Windows protected your PC" on first launch, click **More info** → **Run anyway** (the portable build is not code-signed).

!!! info

    Keep the `_internal` folder beside `MarkdownReady-Archive.exe`. Do not move or delete it.


### Supported archive and embedded file formats

| Category | Extensions / Formats | Notes |
|---|---|---|
| ZIP family | `.zip` `.jar` `.war` | Repairs garbled Japanese CP932/Shift_JIS filenames automatically. Password-protected ZIP supports **ZipCrypto only** (AES-encrypted ZIP is not supported) |
| TAR family | `.tar` `.tar.gz` `.tgz` `.tar.bz2` `.tbz2` `.tar.xz` `.txz` | `.tar.gz` / `.tgz` accelerated via Intel ISA-L SIMD decompression |
| 7-Zip | `.7z` | Supports header encryption and AES-256 passwords |
| ISO images | `.iso` | Supports Rock Ridge, UDF, Joliet, and ISO9660 |
| Single-file compressed | `.gz` `.bz2` `.xz` | — |
| EVF logs | `.evf` `.evf.gz` `.save.evf` `.save.evf.gz` | Also auto-detected by file header (up to 512 MiB) |
| Nested archives | Up to depth 5 (6 levels total) | Non-TAR nested archives up to 300 MB are expanded automatically |
| Windows Event Logs | `.evtx` inside archives | Automatically parsed via native Windows `wevtapi.dll` into structured text + summary |
| PDF | `.pdf` inside archives | Extracts embedded text (scanned image-only PDFs and AES-encrypted PDFs are not supported) |

## 3. Interface overview

### Top header bar

| Control | Function |
|---|---|
| `Open archive…` (`Ctrl+O`) | Select an archive file to inspect (you can also drag and drop onto the window) |
| `History` | Reopen up to 8 recently used archives |
| `Clear` | Resets the loaded archive and selections |
| `Merge MD` | Opens the dialog to combine existing `.md` files into a single Markdown file |
| `Restore AI answer…` | Locally restores `<IP_1>` and other placeholders in an AI response using your mapping JSON |
| Language menu (globe icon) | Choose among 24 UI languages (applied after restarting the app) |
| `Settings` | Choose color theme (`Suite Dark (default)` / `Suite Light`) and language |

### Two-tier breadcrumb bar

Shown once an archive is loaded:

- **Path**: Host PC path. Click any parent folder to switch the tree to a local directory browser and double-click another archive to load it immediately.
- **Inside**: Virtual path inside the archive. Click any folder to scope the tree, or click **Root** to return to the full archive.

### Left pane (archive tree & search)

- **Filename/path filter** (`Ctrl+F`): Filters the tree as you type (`Esc` clears). Includes **Expand all** / **Collapse all**.
- **Search file contents (grep)**: Full-text search inside compressed files with optional **Regex** (case-insensitive in GUI; skips files > 50 MB, binaries, and `.evtx`; searches PDFs). Matching files are automatically checked and sample matches appear in the Log card.
- **Tree actions**: Click the name column to toggle checkmarks, press `Space` to toggle selected rows, `Shift`-click for range selection, or **double-click a file to extract it immediately**.
- **Right-click menu**: Extract (Markdown / Original / Both), **Preview / check masking…**, **Save to preset…**, copy virtual path, open output folder, and for EVF archives: **Fully extract archive (text/binary/zip/report.json)…**.

### Right pane (3 settings cards + log)

1. **Preset**: Select from 4 built-in presets or custom presets to auto-check matching files and apply saved extraction settings.
2. **Sensitive data masking**: Master toggle, **Replace** / **Redact** switch, **Also hide role hints**, and **More settings…**.
3. **Output**: Output folder, save layout (`Keep folder structure` / `Flat`), Markdown output, keep original format, merge into one MD, SHA-256 verification, and filename prefix/suffix.
4. **Log**: Real-time timestamped log (up to 1,000 lines).

## 4. Basic workflow

1. Drag and drop an archive onto the window or click **Open archive…** (enter the password if prompted).
2. Check the files you want to extract—use a **Preset** (such as "Error and exception logs") or **Search contents (grep)** to locate relevant files quickly.
3. Click **Preview** to inspect contents and dry-run masking before extracting.
4. Review **Sensitive data masking** and **Output** settings (default: Keep folder structure + Markdown `.md`).
5. Click **Start extraction** (or **Extract N checked files**).

### Keyboard shortcuts

| Key | Action |
|---|---|
| `Ctrl+O` | Open archive |
| `Ctrl+F` | Focus filename/path filter |
| `F5` | Reload current archive |
| `Esc` | Clear filename filter when focused |
| `Space` (in tree) | Toggle checkmarks on selected items |
| `Enter` (in grep box) | Run content search |

## 5. Presets, log slicing, and merging Markdown

### Built-in presets (4) and smart wildcard saving

| Preset | Example patterns |
|---|---|
| Text, logs and config files | `*.log`, `*.txt`, `*.out`, `*.csv`, `*.json`, `*.xml`, `*.conf`, `*.yml`, `*.evtx`, … |
| Error and exception logs | `*error*`, `*fail*`, `*exception*`, `*fatal*`, `*warn*` |
| Web and API server logs | `*access*.log*`, `*access_log*`, `*request*.log*`, `*nginx*.log*`, `*/nginx/*.log*`, `*/httpd/*_log*`, … |
| System and container logs | `syslog*`, `messages*`, `journal*`, `*docker*.log`, `*kube*.log`, `*.evtx`, `*/containers/*.log*`, … |

When saving checked files as a preset (**Save preset**), dates, timestamps, UUIDs, hashes, and rotating numbers are automatically generalized into `*` wildcards (e.g., `app_2026_01_01__12_00_00.log` → `app_*.log`). Presets can be imported and exported as JSON for team sharing.

Patterns are tested against the file name. To choose files by folder, include `/` in the pattern (e.g., `*/nginx/*`).

### Log slicing (`More settings…` → `Log slicing` tab)

Extract only the relevant incident window from huge logs to save AI tokens:

- **Start time / End time**: e.g., `2026-11-23 10:00:00` or `10:00`. Non-timestamp continuation lines (such as stack traces) automatically follow the preceding timestamped line.
- **Keywords**: Supports plain text or **Regex**, **Match case**, and configurable **Context lines around keyword matches** (`0–200`, default `3`).

### Merging Markdown (`Merge MD`)

Check **Also write one merged MD file** during extraction, or use **Merge MD** in the header to combine existing `.md` files (with folder recursion and reordering) into one indexed Markdown file.

## 6. Sensitive data masking, preview, and local restoration

### Quick toggle and 5 built-in profiles

Turn on **Mask sensitive data** in the right pane to switch between **Replace** and **Redact** in one click, or open **More settings…** for 5 built-in profiles and full 16-category control:

| Profile | Mode | Mapping file | Best for |
|---|---|---|---|
| **Replace (recommended) \| Cloud AI investigation** (`cloud_ai_infra`) | Semantic placeholders + `[REDACTED]` for secrets | Separate folder | Troubleshooting with ChatGPT / Claude / Copilot (all 16 categories ON) |
| **Replace (no hints) \| Security audit** (`strict_audit`) | Role-neutral placeholders (`<HOST_1>`, …) | Separate folder | Strict external audits hiding topology hints (all 16 categories ON) |
| **Full redaction \| External vendor** (`vendor_strict`) | Irreversible `[REDACTED_...]` | None | Sharing with vendors where restoration is not needed (all 16 categories ON) |
| **Internal partial mask \| Network triage** (`network_partial`) | `10.20.x.x` partial masking | None | Internal network investigation |
| **Internal minimal** (`ai_standard`) | IPs, emails, and credentials only | Separate folder | Private internal AI |

### All 16 detection categories

IP addresses (IPv4/IPv6), email addresses, API keys / JWTs / passwords, private key blocks (PEM/RSA/SSH), DB & service connection strings, HTTP Authorization / Cookie headers, credit cards (Luhn-validated), MAC addresses, UUIDs, internal hostnames / FQDNs, Windows/Linux OS identities, VMware ESXi / vCenter artifacts, phone numbers, Japanese My Number (check-digit validated), personal names / addresses / organizations, and high-entropy string detection (default threshold `4.2`).

You can also configure a **Custom dictionary** (supporting `regex:` rules), **Internal domains**, an **Allowlist**, **2-pass discovery & propagation** across batch files, and masking of Markdown headers and output filenames.

!!! warning

    If you enable **Also keep the original format (original + MD)** while masking is ON, the original-format files remain **unmasked** (for archival and SHA-256 verification). Share only the masked `.md` files with cloud AI or external parties.


### Dry-run preview and one-click allowlisting

Click **Preview** on any file to inspect the first 120 + last 250 lines (latest 200 events for `.evtx`) with color-coded masking highlights and a detection table showing category, original value, masked token, count, and confidence. Click **Add selected item to the allowlist** to fix false positives immediately.

### Restore AI answer (Unmask)

1. In Replace mode, `pii_masking_map.json` is saved by default in a separate folder (`<output>_secret_map\`) so you never accidentally upload it with your Markdown.
2. Send your masked `.md` to an AI and copy the reply.
3. Open **Restore AI answer…**, load the mapping JSON (the latest run is preloaded), and paste the reply on the left—the right pane restores original values in real time (the mapping table stays hidden by default to prevent shoulder surfing).

!!! info

    `pii_masking_map.json` and `.txt` inside `<output>_secret_map` contain original sensitive values. Never upload or share them externally.


## 7. Output files and SHA-256 verification

| Output | Contents |
|---|---|
| Extracted files (`*.md` or original) | Preserved folder hierarchy or flat layout, with optional prefix/suffix |
| `<archive>_merged.md` | Combined Markdown with table of contents and section anchors |
| `checksums_sha256.txt` | Read-back SHA-256 verification log for unmasked original-format extractions |
| `<output>_secret_map\pii_masking_map.json` / `.txt` | Replacement mapping table stored outside the output folder by default |
| `<archive>_extracted\` | Full EVF extraction (`text/`, `binary/`, `zip_contents/`, `report.json`) |

## 8. Command line (CLI)

`MarkdownReady-Archive.exe` works headlessly from PowerShell or Command Prompt (passing a single archive path launches the GUI with that archive open):

```powershell
# List files inside an archive
.\MarkdownReady-Archive.exe --list "C:\Logs\bundle.tar.gz"

# Full-text grep without unpacking
.\MarkdownReady-Archive.exe --search "C:\Logs\bundle.tar.gz" -q "Timeout|ERROR" --regex

# Extract with preset, cloud-safe masking, and merged Markdown
.\MarkdownReady-Archive.exe --extract "C:\Logs\bundle.zip" -o "C:\Out" --preset error_logs --markdown --merge-markdown --mask-pii --mask-profile cloud_ai_infra

# Time-window and keyword slicing
.\MarkdownReady-Archive.exe --extract "C:\Logs\bundle.tar.gz" -o "C:\Out" -p "*.log" --time-from "10:00" --time-to "11:30" -q "Exception" -C 5 --markdown

# Merge existing Markdown files in a folder
.\MarkdownReady-Archive.exe --merge-md-dir "C:\Out" -o "C:\Out\all_logs.md"

# Restore an AI answer locally
.\MarkdownReady-Archive.exe --unmask "C:\Out_secret_map\pii_masking_map.json" -i "C:\Temp\ai_reply.md" -o "C:\Temp\restored.md"
```

Exit codes: `0` success, `1` execution error / partial failure, `2` invalid arguments / config error, `3` password required / wrong password, `4` SHA-256 hash mismatch. Run `--help` to view all options.

## 9. FAQ & troubleshooting

#### Windows SmartScreen warns on first launch (Portable ZIP)

The portable ZIP is unsigned. Unblock the ZIP in Properties before extracting, then click **More info → Run anyway**. Verify integrity against the published SHA-256 hash:

```powershell
Get-FileHash .\MarkdownReady-Archive-v1.0.1.0-win-x64.zip -Algorithm SHA256
```

#### Cannot open a password-protected ZIP

ZIP password decryption supports **ZipCrypto only** (AES-128/256 encrypted ZIPs are not supported). Use `.7z` (AES-256 supported) or ZipCrypto ZIP archives instead.

#### Embedded PDF text is not extracted

Only PDFs containing an embedded text layer are extracted. For scanned image PDFs or AES-encrypted PDFs, use **MarkdownReady-Doc** with Windows OCR.

#### UI language did not change immediately

Restart the application after changing the language setting for the new language to take effect.

## 10. Data locations and uninstall

| Data | Location |
|---|---|
| Presets & custom masking profiles | `%APPDATA%\MarkdownReady-Archive\presets.json`, `masking_profiles.json` |
| App settings (language, theme, output path, history, layout) | Windows Registry `HKEY_CURRENT_USER\Software\MarkdownReady-Archive\Settings` |
| Temporary working files | `%TEMP%` (created only when parsing `.evtx` or spilling >300 MB nested streams; deleted immediately upon completion) |
| Default output folder | `%USERPROFILE%\Documents\ExtractedFiles\` |

### Uninstall

- **Microsoft Store (MSIX)**: Uninstall `MarkdownReady-Archive` via Windows **Settings → Apps → Installed apps**.
- **Portable ZIP**: Delete the extracted folder. To remove settings too, delete `%APPDATA%\MarkdownReady-Archive` and registry key `HKEY_CURRENT_USER\Software\MarkdownReady-Archive`.

Extracted files and mapping folders are never deleted.

## 11. License & support

- **License activation (Gumroad ZIP edition only)**: Enter the license key from your receipt email on first launch (an internet connection is needed at that point). One key covers up to 2 PCs. After activation the app works offline, and it keeps working if a re-check cannot connect. The Microsoft Store edition needs no activation.
- Refer to the bundled `README_EN.txt` / `はじめにお読みください.txt` for terms of use. Redistribution and resale are prohibited.
- The full inventory of bundled third-party open-source components and licenses is documented in the Technical Whitepaper. Full license texts ship in `THIRD_PARTY_NOTICES.txt` and the `licenses\` folder inside the app folder.
- Support covers reproducible bug reports. Reply to your purchase receipt email or use the store support channel.
