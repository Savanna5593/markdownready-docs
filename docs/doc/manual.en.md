---
title: MarkdownReady-Doc User Manual
---

# MarkdownReady-Doc User Manual

**Local Windows app to convert PDF, Office, email, ZIP, and images into AI & RAG-ready Markdown**

<small>Version: v2.0.4.0 ・ Updated: 2026-12-24<br>A PDF edition ships in the docs folder of the free/trial ZIP on BOOTH (this page is the latest).</small>

## 1. Introduction

MarkdownReady-Doc batch-converts business documents—PDF, Word, Excel, PowerPoint, email (`.eml` / `.msg`), ZIP archives, subtitles, source code, and images—into clean, structured **Markdown (`.md`)** tailored for ChatGPT, Claude, NotebookLM, Obsidian, and enterprise RAG pipelines.

- **Local-first (zero network in normal use)**: Conversion, table structuring, vertical Japanese reconstruction, Windows OCR, rule-based sensitive data masking, pre-upload safety audit, local answer restoration, and the local MCP server all run on your PC with zero external traffic *(the only optional network request is an explicit one-time download of the local AI NER model from Hugging Face)*.
- **Read-only & macro-free**: Source files are opened read-only; Excel VBA macros and embedded email scripts are never executed.
- **Built for AI & RAG**: YAML Frontmatter, automatic document-type classification, heading breadcrumbs, table of contents, page anchors, smart size + token splitting, and a Token Budget analyzer.
- **Layered sensitive data protection**: 12 built-in masking categories, custom dictionary, allowlist, optional local ONNX NER, Cloud AI Safe mode, and a Pre-Upload Safety Check dialog.

### System requirements

| Item | Details |
|---|---|
| OS | Windows 10 (version 1809 / Build 17763 or later) or Windows 11 (64-bit x64) |
| Not required | No separate Python or Microsoft Office installation needed |
| Distribution | Full edition: Microsoft Store (MSIX). Free edition: Microsoft Store or ZIP on BOOTH |
| Not supported | 32-bit Windows, ARM64, macOS, Linux |

### Full vs. Free Edition

| Feature | MarkdownReady-Doc Free | MarkdownReady-Doc (Full) |
|---|---|---|
| Pages / slides / sheets per file | Unlimited | Unlimited |
| Supported formats (PDF, Office, Email, ZIP, Image OCR, …) | Included | Included |
| Explorer right-click Quick Convert | Included (first item only) | Included (multiple files & folders) |
| Files per batch | 1 file at a time | Unlimited |
| Add Folder, subfolder batching, keep folder structure | Not included | Included |
| Combine into one Markdown file | Not included | Included |
| Offline masking, Cloud AI Safe mode, AI NER, Restore AI answer | Not included | Included |
| Token Budget analyzer & live token estimate | Not included | Included |
| AI / RAG customization (Frontmatter, doc type, breadcrumbs) | Fixed subset | Fully customizable |

## 2. Getting started

### Launch (Microsoft Store)

Install the app from Microsoft Store and start **MarkdownReady-Doc** from the Start menu.

### Extract and launch (Free edition ZIP on BOOTH)

1. Right-click the downloaded ZIP → **Properties**. If an **Unblock** checkbox appears under Security, check it and click **OK**.
2. Right-click the ZIP → **Extract All** to any folder. Do not run from inside the ZIP.
3. Double-click `MarkdownReady-Doc.exe`.
4. If Windows shows "Windows protected your PC" on first launch, click **More info** → **Run anyway** (the BOOTH ZIP is unsigned).

!!! info

    Keep the `_internal` folder beside `MarkdownReady-Doc.exe`. Do not move or delete it.


### Supported input formats

Format detection prioritizes magic bytes (file signatures) over extensions:

| Category | Extensions | Highlights & Notes |
|---|---|---|
| PDF | `.pdf` | Text, headings, tables, Japanese vertical-text reconstruction & ruby removal, image extraction, figure snapshot fallback, scanned-page OCR (when OCR is ON). Password-protected PDFs supported |
| Word | `.docx` | Headings (H1–H6), formatting, lists, tables, links, text boxes, review comments, embedded images (legacy `.doc` and encrypted `.docx` unsupported) |
| Excel | `.xlsx` | Cached values (VBA macros never run), merged-cell expansion, hidden sheets skipped by default, comments, images (legacy `.xls` and encrypted `.xlsx` unsupported) |
| PowerPoint | `.pptx` | Per-slide output, recursive grouped shapes, bullets, tables, images, speaker notes (legacy `.ppt` and encrypted `.pptx` unsupported) |
| Email | `.eml` `.msg` | Headers, cleaned HTML→MD body (tracking pixels removed), recursive attachments (depth 2), batch OCR of attached images. **Direct drag & drop from Outlook / Thunderbird supported** |
| ZIP archive | `.zip` | Recursive conversion (depth 3, up to 200 files), Japanese CP437→UTF-8/CP932 filename repair, **ZipCrypto and WinZip AES-128/192/256 password decryption** |
| Subtitles | `.vtt` `.srt` | Cleans timestamps/tags and merges consecutive utterances by the same speaker |
| Text & tables | `.txt` `.log` `.csv` `.tsv` `.md` `.rst`, … | Automatic charset detection; CSV/TSV rendered as GFM tables |
| Code & config | `.py` `.json` `.yaml` `.xml` `.html` `.sql` `.js` `.ts` `.ps1` `.sh` `.cs` `.java` `.go` `.rs`, … (35 types) | Language-tagged fenced code blocks |
| Images (Windows OCR) | `.png` `.jpg` `.jpeg` `.bmp` `.tif` `.tiff` `.webp` | Offline Windows WinRT OCR *(standalone images added directly run OCR automatically even when the OCR toggle is OFF; folder scans and ZIP/email images require OCR ON)* |
| Shortcuts | `.lnk` | Resolves link targets automatically via Windows COM |

Redaction mapping JSON files (`redaction_map_*.json` or any file containing `markdownready_redaction_map_v1`, even if renamed) are automatically blocked from being ingested as conversion inputs.

## 3. Interface overview

### Top header bar

| Control | Description |
|---|---|
| `Open output folder` | Opens the output directory in Windows Explorer |
| `📊 Token Budget` | Shows per-file token estimates and context-window usage across major AI models |
| `Restore AI answer…` | Locally restores placeholders in AI replies using your mapping JSON |
| `◫ Preview: ON / OFF` | Toggles the live side-by-side preview pane |
| `🌐` | Selects UI language (24 languages) and color theme (`Dark (Default)` / `Light`) |
| `📖` (`F1`) | Opens the bundled offline HTML manual in your browser |
| `⚙ Settings` | Opens the 4-tab Conversion Settings dialog |

### Left pane (controls)

1. **Input documents**: Drag & drop zone, **Add files…**, **Add folder…** (with extension picker), **Remove from list**, **Clear all**, and reorder arrows (`▲` `▼`).
2. **Output folder & quick masking**: Output path selector, **Mask sensitive data** toggle, **Replace** / **Redact** switch, **More settings…**, and live **Settings summary chips**.
3. **Run controls & progress**: **Start conversion** (changes dynamically to **⏸️ Pause** → **▶️ Resume** alongside **Cancel** while running), overall and per-file progress bars, and a 4-stage stepper (`Load` → `Extract` → `Mask` → `Done`).
4. **Details Log (collapsible)**: Click the card header to expand/collapse detailed color-coded completion, warning, skip, and error entries.

### Right pane (live comparison preview)

- **Top metrics ribbon**: Original size, Markdown size, size reduction, and estimated token count.
- **Toolbar**: **📋 Copy**, **🛡️ Pre-Upload Check**, **🔍 Search** (`Ctrl+F`), and **⋯ Menu** (side-by-side / stacked layout, swap panes, synchronized scrolling, compare raw text).
- **Right-click inside Markdown**: Select any text and right-click to **Add selection to mask dictionary & re-mask immediately** or **Unmask selected token (add to allowlist)**.

## 4. Basic workflow

1. Drag and drop files or folders onto the left pane (Outlook / Thunderbird messages also drop directly).
2. Confirm the output folder (defaults to `Documents\MarkdownReady-Doc_Output`).
3. If preparing files for a cloud AI, turn on **Mask sensitive data** (and optionally **Cloud AI Safe mode** under **More settings…**).
4. Click **Start conversion**.
5. Inspect the side-by-side preview, then click **📋 Copy** or **Open output folder**.

### Keyboard shortcuts

| Key | Action |
|---|---|
| `F1` | Open the manual |
| `Ctrl+F` | Open preview search bar (`Enter` next, `Shift+Enter` previous, `Esc` close) |
| `Delete` / `BackSpace` | Remove selected file from the list |
| `Alt+↑/↓` or `Ctrl+↑/↓` | Move selected file up or down in the list |
| `Esc` | Close active dialog |

## 5. Conversion settings (4 tabs)

### Tab 1: General & Output

| Setting | Default | Details |
|---|---|---|
| Output format | Separate files | `Separate files` or `Combine into one file` (all / per top folder / per folder / per parent folder) |
| Keep original folder structure | OFF | Reproduces subfolder hierarchy for items added via **Add folder…** |
| File size split limit | ON (`5 MB`) | 1 / 5 / 10 / 20 / 50 MB; splits into `_part1.md`, `_part2.md`, … |
| Split by token count | No split | ~10,000 / 30,000 / 50,000 / 100,000 / custom (`1,000–10,000,000`), preferring heading and page boundaries |
| Extract images, structure tables, normalize headings, strip headers/footers | All ON | Clean structural formatting for PDF and Office documents |
| Expand ZIP/email attachments, skip hidden Excel sheets, include Office comments | All ON | Controls recursive attachment extraction and Office metadata |
| Windows OCR | OFF | Runs offline OCR on scanned PDF pages (<15 chars) and images inside folders/ZIPs/emails |
| Skip duplicates / Auto-skip encrypted files | Both ON | Turn OFF auto-skip to be prompted for passwords on encrypted PDF/ZIP files |
| Save logs in a separate folder | OFF | Turn ON to store logs in a separate folder so logs are never uploaded accidentally |

### Tab 2: Sensitive data masking

Configures the 12 built-in categories, Custom Dictionary, Allowlist, Cloud AI Safe mode, and optional local AI NER (see Section 6).

### Tab 3: AI / RAG Optimization

Choose **RAG & Knowledge Search (Default)**, **Single-Context / Compact Tokens**, or **Custom**, with individual toggles for YAML Frontmatter, automatic document-type detection, heading breadcrumbs, image index details, Document Information section, Table of Contents, and page anchors (`<a id="page-N">`).

### Tab 4: Display & Tools

Configures default preview visibility, layout, synchronized scrolling, **MCP Server Setup…**, and **Explorer right-click menu** registration/removal.

## 6. Sensitive data masking, safety check, and restoration

### 12 built-in categories and 2 modes

- **Modes**: **Replace** (`[PASSWORD_1]`, `[PERSON_1]` with mapping JSON for local restoration) or **Redact** (irreversible `[REDACTED:PASSWORD]`).
- **12 categories (all ON by default)**: Passwords/API keys/tokens/private keys, email addresses, phone numbers, credit cards (Luhn-validated), Japanese My Number (check-digit validated), IPv4/IPv6 addresses, UNC/internal paths & URLs, person names, organizations, postal codes & addresses, bank account numbers, and ID numbers (employee/customer/contract/13-digit corporate IDs).
- **Cloud AI Safe mode**: Anonymizes output filenames (`DOCUMENT_1.md`), strips source filename/path metadata, suppresses image exports (`[IMAGE_OMITTED]`), obscures hyperlink URLs, and strengthens 2-pass document propagation.
- **Local AI NER (optional)**: Click **📥 Download AI model** once to save the quantized Japanese ONNX NER model (`ssl-jp/pii-ja-ner-onnx`) locally; all subsequent inference is 100% offline.

### Pre-Upload Safety Check (`🛡️ Pre-Upload Check`)

Audits your converted Markdown completely offline for **9 residual risk types** (unmasked images, internal URLs/UNC paths, surviving source filenames, high-entropy strings, candidate person names, candidate companies, katakana proper nouns, management IDs, currency amounts) ranked High/Medium/Low. Click any finding to jump to its line, **re-mask immediately**, **mark safe (allowlist)**, or **unmask a false positive**, then click **Copy for cloud**.

### Restore AI answer (`Restore AI answer…`)

Uses `<output>\_redaction\redaction_map_YYYYMMDD_HHMMSS.json` to restore `[PERSON_1]` and other tokens in an AI response back to their original values 100% locally.

- **Paste to restore**: Paste the AI reply and click **🔓 Restore Now** to show the restored text, ready to copy.
- **Restore from a file**: Click **Restore from file…** and choose the Markdown or text file that holds the AI reply (`.md`, `.markdown`, or `.txt`, UTF-8). After you confirm the mapping table, match count, and destination, the result is saved in the same folder as `<original name>_restored`. The original file is not changed.

!!! warning

    Mapping JSON files in `_redaction` contain original sensitive values—never upload them to any cloud AI or external service. Automated masking is a best-effort aid; always review output before sharing externally.


## 7. Built-in tools (Token Budget, Right-Click Convert, MCP)

### Token Budget (`📊 Token Budget`)

Displays per-file estimated tokens and context-window consumption (green = OK, yellow = ≥80%, red = >100%) so you can remove oversized files before uploading:

| Model Preset | Context Limit (Estimate Reference) |
|---|---|
| GPT-4o / GPT-4.1 | 128,000 tokens |
| Claude 3.5 / 3.7 / 4 (default) | 200,000 tokens |
| NotebookLM Source | 650,000 tokens |
| Gemini 2.5 Pro | 1,000,000 tokens |
| Gemini 1.5 Pro | 2,000,000 tokens |

### Explorer right-click Quick Convert

Register the Explorer context menu under **Settings → Display & Tools** (no admin rights required). Right-click one or more files/folders in Explorer and choose **Convert to output folder with MarkdownReady-Doc** to convert immediately using your latest GUI settings.

When the after-conversion action is **Ask every time** (the default), the completion window offers **Copy for chat**, which copies the converted Markdown so you can paste it into an AI chat. It appears when the output is a single file of up to 8 MiB with no errors or skipped files.

### Local MCP Server

Includes a local **JSON-RPC 2.0 over stdio MCP server** (opens no network ports) for Claude Desktop, Cursor, and VS Code. Open **Settings → Display & Tools → MCP Server Setup…** to pick an allowed `--root` directory and masking level and copy the ready-to-paste client JSON configuration. For a limitation in the Microsoft Store edition, see "9. Command line (CLI)".

## 8. Output structure

```text
<Output Folder>\
├── <Document>.md                       (_part1.md… when split / DOCUMENT_1.md… in Cloud Safe mode)
├── <Document>_files\                   (extracted images; omitted in Cloud Safe mode)
├── _redaction\
│   └── redaction_map_YYYYMMDD_HHMMSS.json   (mapping file — never upload externally)
├── _state\
│   └── conversion_state.db, etc.       (duplicate tracking & resume checkpoints)
└── reports\                            (or custom log folder)
    ├── conversion_log.txt
    ├── pdf_conversion_report.csv
    ├── pdf_conversion_summary.txt
    └── <Document>_verification.json    (text preservation verification report)
```

## 9. Command line (CLI)

`MarkdownReady-Doc-CLI.exe` provides 9 subcommands (`convert`, `inspect`, `restore`, `tokens`, `mcp`, `quick-copy`, `context-menu`, `ner-pack`, `gui`):

!!! warning

    In the Microsoft Store edition, Windows does not let PowerShell or Command Prompt start `MarkdownReady-Doc-CLI.exe` directly (it reports "Access is denied"). The commands below, and MCP clients that start the same EXE, therefore do not work with the Store edition. Conversion, masking and restoring AI answers are available in the app window.


```powershell
# Batch convert a folder (Cloud Safe mode, token splitting, OCR enabled)
.\MarkdownReady-Doc-CLI.exe convert "C:\Docs" -o "C:\Out" --keep-folder-structure --redact pseudonymize --cloud-safe --split-tokens 50000 --ocr

# Check token budget
.\MarkdownReady-Doc-CLI.exe tokens "C:\Out" --model claude

# Restore an AI reply locally
.\MarkdownReady-Doc-CLI.exe restore --map "C:\Out\_redaction\redaction_map_20261209_120000.json" --input "C:\Temp\reply.md" --output "C:\Temp\restored.md"

# Manage optional local AI NER model
.\MarkdownReady-Doc-CLI.exe ner-pack --status
.\MarkdownReady-Doc-CLI.exe ner-pack --download

# Start local stdio MCP server (invoked by MCP clients)
.\MarkdownReady-Doc-CLI.exe mcp --root "C:\Docs" --redact pseudonymize --cloud-safe
```

Run any subcommand with `--help` for full options.

## 10. FAQ & troubleshooting

#### Windows SmartScreen warns on first launch (Free edition ZIP on BOOTH)

The BOOTH ZIP is unsigned. Unblock the ZIP in Properties before extracting, then click **More info → Run anyway**. Verify integrity against the SHA-256 on the BOOTH product page:

```powershell
Get-FileHash .\MarkdownReady-Doc-Free-v2.0.4-win-x64.zip -Algorithm SHA256
```

#### Windows OCR does not recognize Japanese (or another language)

Open Windows **Settings → Time & language → Language & region** and confirm that the language pack with OCR support is installed.

#### Password-protected Word/Excel/PowerPoint or legacy `.doc` / `.xls` / `.ppt` files fail

Legacy binary Office formats and password-encrypted Office files are unsupported. Remove password protection or re-save as `.docx` / `.xlsx` / `.pptx` in Office first.

#### Can I resume an interrupted conversion?

In Separate-files mode, checkpoints in `_state\` let you choose **Resume** or **Start over** the next time you click **Start conversion** (not applicable in Combine mode).

## 11. Data locations and uninstall

| Data | Location |
|---|---|
| Settings, custom dictionary, allowlist | `%LOCALAPPDATA%\MarkdownReady-Doc\settings.json` |
| Optional local AI NER model | `%LOCALAPPDATA%\MarkdownReady-Doc\models\pii_ner\` |
| Right-click Quick Convert spool | `%LOCALAPPDATA%\MarkdownReady-Doc\quick_convert_spool\` |
| Outlook / Thunderbird D&D temp files | `%TEMP%\markdownready_dropped_emails\` (auto-cleaned after 7 days) |
| Explorer context menu (only if registered) | Registry `HKCU\Software\Classes\*\shell\MarkdownReadyConvert`, etc. |
| Default output folder | `%USERPROFILE%\Documents\MarkdownReady-Doc_Output\` |

### Uninstall

1. If you registered the Explorer right-click menu, remove it first under **Settings → Display & Tools** (or `MarkdownReady-Doc-CLI.exe context-menu --uninstall`).
2. **Microsoft Store (MSIX)**: Uninstall `MarkdownReady-Doc` via Windows **Settings → Apps → Installed apps**.
3. **Free edition ZIP on BOOTH**: Delete the extracted folder.
4. To remove settings and downloaded AI models as well, delete `%LOCALAPPDATA%\MarkdownReady-Doc` (converted Markdown files remain intact).

## 12. License & support

- Provided as a proprietary product for personal and commercial use. Redistribution and resale are prohibited.
- Embedded third-party open-source components and their licenses are listed in the Technical Whitepaper. Full license texts ship in `THIRD_PARTY_NOTICES.txt` and the `licenses\` folder inside the app folder.
- Support covers reproducible bug reports. Contact: tri.harbor5593@gmail.com (for the Free edition on BOOTH, BOOTH messages also work). Do not send confidential documents.
