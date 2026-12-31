---
title: MarkdownReady-Mask User Manual
---

# MarkdownReady-Mask User Manual

**A Windows app that makes a second look at masked documents easy. Standard processing runs on your PC**

<small>Version: v1.2.0 ・ Updated: 2026-12-31</small>

## 1. Introduction

MarkdownReady-Mask finds and masks personal and confidential information, such as names, contacts, companies and numbers, in documents before you give them to AI or share them outside your organization.

It also works for **rechecking documents you already masked**. Recognized placeholders such as `[PERSON_001]` and `████` are excluded from automatic detection, and you can check the terms that are left. Other notations such as `[NAME]` or `[氏名]` may be offered as candidates or replaced again. Word (.docx), Excel (.xlsx) and PowerPoint (.pptx) files can be read directly.

- **Easy review**: detected words are laid out on one screen. Each word already starts as "mask" or "keep", so you switch only the ones that are wrong and approve with one button. A word that appears many times is still one item.
- **Side-by-side comparison**: compare the original with the planned output, with replacements and leftovers highlighted. Select a missed term to mask it in every file at once.
- **Standard processing runs on your PC**: the app does not send documents outside. No account and no AI model are needed. If you use the optional AI, see chapter 7. Originals are never changed; the output goes to a separate folder.
- **Audit trail**: every export comes with an inspection report and a certificate with SHA-256 hashes.

!!! warning

    Automatic detection can miss information or flag harmless text. Always check the exported content and the file names before sharing.


### System requirements

| Item | Details |
|---|---|
| OS | Windows 11 (64-bit x64) |
| Files | Word (`.docx`), Excel (`.xlsx`), PowerPoint (`.pptx`), and UTF-8 (with or without BOM) `.md` `.markdown` `.txt` `.log` `.csv` `.tsv` `.srt` `.vtt`. Up to 16 MiB each (Office files up to 64 MiB when unpacked) |
| Not supported | PDF, legacy formats (`.doc` `.xls` `.ppt`), macro-enabled or encrypted files and so on. Some contents make an Office file unsupported (see chapter 4) |
| Editions | Microsoft Store (MSIX) |
| Interface | 24 languages (Japanese and English are complete; the others cover the main screens, with some messages in English) |

## 2. Getting started

### Launch

- **Microsoft Store edition**: start **MarkdownReady-Mask** from the Start menu. A 7-day free trial is available in the Store.

### Try the samples

Start with the four built-in fictional documents.

1. On the input screen, press **Try samples**, then **Start masking**. Fictional email addresses and names are replaced automatically.
2. On the **Review detected words** screen, check the red (mask) and gray (keep) words, switch only the wrong ones and press **Approve and continue**.
3. In the spot check, if "星舟" remains on the right side (planned output), select it and press **Search all files** to mask every match.
4. Compare the original and the planned output, choose an output folder and press **Approve and export**.
5. On the input screen, **Verify certificate** checks `audit/certificate_manifest.json` in the output folder against the actual files.

## 3. Screen layout

The app has three steps: **01 Input → 02 Review → 03 Approve and export**. The tabs at the top show where you are.

### Input screen

| Area | What it does |
|---|---|
| Files to check | Add files with **Add files…** / **Add folder…** or drag and drop. Subfolders are included |
| Automatic masking strength | Detect only, Cautious, Standard, Aggressive or All findings (see chapter 5) |
| Customize / Simple mode / Audit mode | Adjust detection categories and how you review |
| Named entity AI / Context AI… | Optional local AI (see chapter 7) |
| Output location and format | Parent output folder, Markdown or original extension, file name handling |
| Strength / Learning | Load or reset settings, turn learning on or off (see chapter 8) |
| Start masking | The large button at the bottom |

At the top right are **Restore AI reply**, **Open review**, **Verify certificate**, the theme switch (**Light** / **Dark**) and the language menu.

### Review and Approve-and-export screens

**Save review** (`Ctrl+S`), **Open review** (`Ctrl+O`), **Undo** (`Ctrl+Z`) and **Back to input** are always at the top right. Below them, **Review detected words** and **Strength: … Change…** drive the review. If you switch to the list view, **Batch review**, **Residual check** and **Edit decisions** are shown. The screen before export has **Review detected words**, **Mask multiple terms** and **Residual check**.

## 4. Basic workflow

1. **Add files**: drop files or folders and press **Start masking**. Emails, names, phone numbers, addresses, passwords and similar items are masked automatically according to the strength you chose.
2. **Review detected words**: detected words appear as tiles. **Red means mask, gray means keep.** Click or drag across only the wrong ones to switch them, then press the large button at the bottom (**Approve and continue**) once (see chapter 6).
   - Detected words and candidates that very likely need masking start as "mask"; other candidates start as "keep". Words you kept before may start as "keep".
   - Press `Ctrl+Z` to undo one step.
3. **Spot check**: compare the original and the planned output side by side. When a document looks right, press **Mark document as checked**. In simple mode you can also choose **Skip the remaining spot checks** (skipped documents are not recorded as checked).
4. **Approve and export**: check the summary and press **Approve and export N files**. Share only the contents of the `clean_docs` folder shown on the completion screen.

!!! tip

    You can also recheck documents that were already masked. The placeholders excluded from automatic detection are bars of four or more characters (`████`), `[REDACTED]`, `[MASKED_EMAIL]` and forms like `[PERSON_001]`. Other notations such as `[NAME]` or `[氏名]` may be offered as candidates or replaced again, for example in tables.


### Word, Excel and PowerPoint files

`.docx`, `.xlsx` and `.pptx` files are read directly. Originals are never changed. If you have not chosen an output format yourself, **Original extension** is selected automatically when Office files are included, and an editable copy is exported. If you choose **Markdown (.md)**, the extracted text is exported as `.md`.

| Format | Text that is checked |
|---|---|
| Word | Body, tables, headers, footers, footnotes and similar |
| Excel | Cell values and sheet names (hidden ones included) |
| PowerPoint | Slides, tables, notes, masters and similar |

In tables, column headings (name, date of birth, phone number and so on) and the label to the left of a value are used as clues. The spot check shows the extracted text, so Excel dates appear as internal numbers (for example 31149). Dates and numbers in columns without a heading can be missed. A replacement cannot span paragraphs or cells.

**What is removed or changed in original-format output**

- Document properties, thumbnails, external hyperlinks, alternative text and Word custom XML are removed.
- Cached formula results, phonetic guides and the path of the folder the file was saved in are removed from Excel files.
- Word bookmark names, PowerPoint section names and names of shapes and similar objects become sequential names.
- Simple arithmetic and formulas such as SUM are kept and recalculated when opened. Replacing a referenced cell with text can change the result.
- Square brackets of replacements in Excel sheet names become full-width brackets.

**Not supported (the file is marked not scanned and is not exported)**

- Images and media, embedded objects, shape text such as watermarks, comments, tracked changes, charts, macros, encryption, legacy binary formats
- Word: content controls, fields such as a table of contents (some page-number fields are not supported either), mail merge
- Excel: table objects, conditional formatting, data validation, AutoFilter, headers and footers, defined names (including print areas), complex formulas such as shared formulas or references to other sheets
- Files with other additional parts, such as printer settings, can also be unsupported

!!! warning

    Only the text that could be extracted is checked. Style names, formulas themselves, file names and so on are not guaranteed to be free of confidential information. Open and check the exported files before sharing.


## 5. Masking strength and settings

### Automatic masking strength

The default is **Standard**. The strength and settings you chose last time are restored at the next launch.

| Strength | What is masked automatically |
|---|---|
| Detect only | Nothing. Candidates are shown but never replaced or approved automatically |
| Cautious | Emails, secret fields (passwords etc.), bank accounts, strong card number candidates, labeled national IDs, certificate numbers, your dictionary |
| Standard | Cautious plus names, email display names, addresses, phone numbers, postal codes, dates of birth, meeting IDs (Zoom etc.), URL passwords, email identifiers |
| Aggressive | Standard plus company names, business details (department, title, project), case numbers, IP addresses, ID candidates, candidates from AI you ran |
| All findings | Every candidate, including URL parameters, document properties and link targets |

Candidates that are not masked automatically appear on the **Review detected words** screen.

### Customize

**Customize** offers six starting templates: sales, HR, accounting, legal, medical and development. Clear any of the 25 detection categories to exclude it from automatic masking.

- **Apply**: use the settings for this review.
- **Save settings**: save the settings, including your dictionary and allowed terms, as a JSON file (plain text; keep it away from input and output folders).
- **Load…** / **Reset defaults**: load saved settings or return to the defaults.

### Simple mode and audit mode

| Mode | Behavior |
|---|---|
| Simple mode (default) | "Keep" approves directly. The report records "simple approval (no reason)" |
| Audit mode | Choose a reason when keeping: `1` public information, `2` false positive, `3` business need, `4` back |

## 6. Review tools

### Review detected words (tiles)

- **Click or drag** across words to switch between mask and keep. Right-drag returns them to their starting state; **Shift+drag** draws a box and masks every word in it (right button: keep).
- Point at a word to see its context, file name and count. A larger word appears more often.
- Narrow down with **search**, **sorting** (by likelihood, by category and so on) and collapsible headings. Collapsed words are still included in the approval.
- Marks: **★** kept before, **◐** masked in some places only (unchanged unless you switch it), **✦** / **✓** Context AI recommends masking / finds it unnecessary.
- Choices are saved automatically before approval and restored when you open the same input. They are deleted after export, or after 90 days.
- Words you take out of masking are remembered on this PC and start as "keep" (★) next time. Email addresses, passwords and similar sensitive items (those covered by Cautious) are not added to remembered keeps (★). With learning off (the default), they are proposed for masking again next time. With learning on, except in Detect only mode, an earlier keep decision may be applied automatically only when the type, value, context, line content and position in the line all match. Remove remembered words with **★ Remembered keeps**.
- In audit mode, if any word is kept, you choose a reason instead of pressing the approve button.

### The list and one-by-one review

- **☰ Review as list (classic)** switches to the list view (**▦ Review as tiles** switches back). Checked rows are masked and cleared rows are approved to keep, all at once.
- IP addresses, URL parameters and numbers are grouped into one row per category once there are more than 20. Press the category button to see them one by one.
- **Review one by one** switches to a screen where you decide each candidate with its context and scope (one place / file / folder / whole group / same context). Keys: `1` mask, `2` keep, `3` decide later. **Review all together** returns to the list.

### Comparing original and output

- **Side by side**: original (orange) and planned output (green), with every line aligned.
- **Inline**: the old term struck through and the replacement token in one view.
- **Changes only**: only changed lines with two lines of context. Move with **Next replacement** (`F3`) / **Previous replacement** (`Shift+F3`); **Undo this replacement** reverts one place.
- Drag to select a term still visible in the planned output, then press **Mask selection** (that place) or **Search all files** (every file).

### Residual check

**Residual check** (on the screen before export, or at the top in the list view) lists leftover items, alphanumeric IDs, Latin-script names and Japanese proper-noun candidates from the planned output of every file, most frequent first.

| Key | Action |
|---|---|
| `1` / `M` | Mask the selected items (all files) |
| `2` / `I` / `Del` | Ignore and remember (hidden next time too) |
| `3` | Ignore this time only |
| `4` / `Enter` | Show context |
| `5` | Compare documents |
| `Ctrl+Z` | Undo the last action |

These keys apply to the list layout of the residual check. In the tile layout, `1` (mask), `2` (ignore and remember), `3` (ignore once) and `0` (eraser) choose the brush, and `Enter` confirms.

!!! note

    An empty residual check does not prove that nothing was missed. Have a person check important documents.


### Fixing missed or over-masked terms

- **Mask multiple terms**: enter one term per line (up to 100), check the match count, then mask them in every file. Ignore-spaces search treats half-width, full-width and repeated spaces as equal.
- **Over-masked words**: switch them to "keep" on **Review detected words** and approve. **Undo this replacement** in the comparison view also reverts one. **Edit decisions** in the list view lets you search by original text, token or file name and revert several at once.
- **Folder status**: unchecked files, important pending candidates and remaining spot checks per folder.
- **Browse documents**: pick any document to compare.
- Before export, review each kept item and its reason one by one.

## 7. Local AI (optional)

The app works without AI. Named entity AI processes the text with a program installed on this PC. Context AI passes the text to be checked to an AI service on this PC.

!!! info

    The AI service's own network behavior is outside the app's control. Use a local model that does not forward data, and check the service's network settings.


### Named entity AI

Finds person and organization names in the text. It uses GiNZA for Japanese, a Chinese BERT model for Chinese and GLiNER multi v2.1 for English, Korean and other languages. Turn on **Named entity AI** on the input screen to run it when masking starts.

- With Aggressive or All findings, detected candidates are masked automatically. With Detect only, Cautious or Standard, they appear under "AI candidates" in the residual check.
- The environment is not included in the app. For the Chinese and multilingual models, install Python 3.13 (x64) and run the following in PowerShell (internet needed once, about 1.8 GB).

```powershell
$app = (Get-AppxPackage Savanna.MarkdownReady-Mask).InstallLocation
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$app\install-ner.ps1"
```

These steps do not install GiNZA, which is used for Japanese. Install it separately with the GiNZA steps in the `README.md` included with the app (in the `$app` folder above; the text is in Japanese).

### Context AI

Uses the surrounding text to find project names, customer names and more, through a local LLM server such as Ollama, LM Studio or llama-server.

1. Example with Ollama: run `ollama pull qwen2.5:7b` (or `gemma3:4b`).
2. Open **Context AI…** on the input screen, enter the endpoint (default `http://127.0.0.1:11434`) and pick a model with **Test connection and list models**.
3. Choose "Off", "Residual check only" or "Also when masking starts", then press **Save settings**.

- Only `127.0.0.1` / `localhost` / `::1` are allowed as endpoints.
- The AI never rewrites the text; it only extracts candidate terms. The app does the masking, so `Ctrl+Z` and certificate verification stay consistent.
- Turn on the option that removes over-masking with Context AI to drop product names and common words automatically. Emails, phone numbers, accounts and similar items are never removed.

!!! tip

    For hundreds of files or more, set Context AI to "Residual check only" so you reach the review screen quickly.


## 8. Learning your decisions

Press **Learning · Off** on the input screen to switch it on (off by default). Decisions are saved when **Approve and export** succeeds.

- **Masked terms** are masked automatically next time, except with Detect only and in categories you cleared in Customize.
- **Kept terms** start as "keep" next time (the list view shows them at the top as "kept last time"). With learning on, except in Detect only mode, an earlier keep decision may be applied automatically only when the type, value, context, line content and position in the line all match. Other places are not approved automatically. Email addresses, passwords and other items covered by Cautious are proposed for masking again except where the earlier decision was applied.
- **Changed decisions**: the last decision wins.

Learning is stored per combination of strength and settings. In **Learning · Settings** you can review and delete entries, **Copy to level**, and move keywords to another PC with **Save keywords…** / **Load keywords…** (CSV).

!!! info

    The CSV is not encrypted and contains the original text, such as real names. Never share it together with the documents you give to AI.


## 9. Replacement styles and restoring AI replies

Choose the replacement style in **Customize**: numbered (default), black bar `████` (replaces the original text with a fixed-length bar), reversible, redacted, aliases (such as `[ALIAS_AMBER_001]`) or phone with last two digits. With the black bar, line breaks can move depending on text length and font.

To turn an AI reply back into real names:

1. Use the **Reversible** style, review and export, then press **Save mapping** on the completion screen (`.mrmap`; it is never saved automatically).
2. Give the AI only the contents of `clean_docs`. Never give it the mapping file.
3. On the input screen, open the mapping with **Restore AI reply** and paste the reply. It is restored on your PC.

The mapping is encrypted for the same PC and Windows user. Names, companies, emails, phone numbers, addresses and similar items are restored; secret fields, accounts, cards and national IDs are not.

## 10. Saving and resuming a review

1. During review or before export, press **Save review** (`Ctrl+S`) and save a `.mrmask` file outside the input and output folders. Choices in progress on **Review detected words** are saved automatically; use Save review to keep the rest of your work.
2. To resume, use **Open review** (`Ctrl+O`) on the same PC, as the same Windows user (files saved by earlier versions also open). The originals must still be where they were.
3. The originals' hashes are compared, and resuming stops if anything changed.

The file is encrypted but contains file paths and detected text. Treat it as confidential and never give it to AI.

## 11. Output and certificate

A new `Ready_<date-time>` folder is created outside the input folder. Existing folders are never overwritten.

| Output | Contents |
|---|---|
| `clean_docs\` | The files to share. **Share only this folder** |
| `audit\audit_report.md` / `.html` | Review ID, time, rules, statistics, approval reasons and output hashes (no original text) |
| `audit\certificate_manifest.json` | Relative paths, sizes and SHA-256 of the output files and reports |

- Choose **Keep file names** (default) or **Anonymize names** (`folder_0001` / `doc_000001`). Anonymize when file names contain personal information.
- With **Markdown (.md)**, non-Markdown files are wrapped in code blocks. With **Original extension**, text files keep their extension, line endings and BOM, and Office files are exported in the same format. If you have not chosen a format yourself, Original extension is selected when Office files are included, and Markdown otherwise.
- "Check complete" means the rules you chose were applied. It does not guarantee that no undetected information remains.

## 12. Command line (CLI) and profiles

!!! note

    The command line works in Microsoft Store version **1.0.1.0 and later**. With the app installed, just type `MarkdownReady-Mask.exe` in PowerShell or Command Prompt; no folder path is needed. If you see "Access is denied" or "not recognized", update the app in the Microsoft Store.


```powershell
MarkdownReady-Mask.exe --input "D:\Converted" --source-app email --profile default --auto-scan --output "D:\Ready\Batch01" --format markdown
MarkdownReady-Mask.exe --verify "D:\Ready\Batch01\audit\certificate_manifest.json"
```

| Option | Meaning |
|---|---|
| `--input` | Input (can be repeated) |
| `--source-app` | Recorded source (manual / email / doc / media / archive) |
| `--profile` | Review profile name |
| `--auto-scan` | Proceed automatically up to the start of the review |
| `--output` | Output folder to create |
| `--format` | `markdown` or `original` |
| `--names` | `keep` (default) or `anonymize` |
| `--verify` | Check a certificate against the actual files |

Exit codes: `0` success, `2` cancelled, `3` export not finished, `4` invalid arguments, `5` invalid profile, `6` read error, `7` export failed, `8` certificate check failed, `9` originals changed. In PowerShell, use `Start-Process -Wait -PassThru` to get the exit code.

Copy and edit `profiles\default.json` to make a review profile and load it from the app (JSON or YAML). `dictionary` lists extra terms to detect; `allow` lists terms that are always allowed.

```yaml
schemaVersion: 1
name: Pilot project
sampleCount: 5
autoMask: true
dictionary: ["Starship"]
allow: []
```

## 13. FAQ and troubleshooting

#### A rare family name is not detected

A rare name that appears once without a title or address line can be missed. Use the residual check, **Mask multiple terms** or the dictionary in **Customize**.

#### Common words are masked

Switch them to "keep" on **Review detected words** and approve. Lower the strength by one level or clear categories in **Customize**. The Context AI option that removes over-masking also helps.

#### A Word, Excel or PowerPoint file is marked "not scanned"

Files with unsupported contents such as images, comments, tracked changes or charts are not scanned or exported (see chapter 4). Make a copy without those contents, or exclude the file from the export.

#### A file is marked "not scanned"

Unsupported formats, non-UTF-8 encodings and files over 16 MiB are not scanned. Convert or split them, or exclude them from the export. Avoid network drives, UNC paths, sync folders and online-only files.

#### A saved review does not open

It needs the same PC and the same Windows user. It does not open in a version older than the one that saved it, or if the originals were moved or changed.

#### ⚠ and an engine name are shown

That part could not be checked by AI. Check the Named entity AI installation.

## 14. Data locations and uninstall

| Data | Location |
|---|---|
| Learning, residual-check ignore list, remembered keeps, choices in progress on Review detected words, theme, last settings, AI settings | `%LOCALAPPDATA%\MarkdownReady\Mask\` |
| Named entity AI environment | `%LOCALAPPDATA%\MarkdownReady\Mask\ner` / `ner-multi` |
| Your review profiles | `%APPDATA%\MarkdownReady\profiles` |

Learning data, the ignore list, remembered keeps, choices in progress, saved reviews and mappings are encrypted per Windows user.

### Uninstall

- **Microsoft Store edition**: **Settings → Apps → Installed apps** → uninstall `MarkdownReady-Mask`.

Exported files, saved reviews and mappings are not deleted.

## 15. License and support

- Copyright Savanna. Redistribution and resale are not permitted.
- Open-source licenses are in the `notices` folder.
- Contact: tri.harbor5593@gmail.com. **Do not send confidential documents.**
