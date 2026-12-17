---
title: MarkdownReady-Mask User Manual
---

# MarkdownReady-Mask User Manual

**A Windows app that makes a second look at masked documents easy. Everything stays on your PC**

<small>Version: v1.0.0 ・ Updated: 2026-12-18<br>A PDF edition ships in the docs folder of the product ZIP.</small>

## 1. Introduction

MarkdownReady-Mask finds and masks personal and confidential information, such as names, contacts, companies and numbers, in documents before you give them to AI or share them outside your organization.

It also works for **rechecking documents you already masked**. Placeholders such as `[NAME]` or `[PERSON_001]` stay as they are, and only the terms that may have been missed appear in one list.

- **Easy review**: every decision is in one list, and every row is already checked. Clear only the rows that should stay and press one button. A term that appears many times is still one row.
- **Side-by-side comparison**: compare the original with the planned output, with replacements and leftovers highlighted. Select a missed term to mask it in every file at once.
- **Fully local**: documents never leave your PC. No account and no AI model are needed. Originals are never changed; the output goes to a separate folder.
- **Audit trail**: every export comes with an inspection report and a certificate with SHA-256 hashes.

!!! warning

    Automatic detection can miss information or flag harmless text. Always check the exported content and the file names before sharing.


### System requirements

| Item | Details |
|---|---|
| OS | Windows 11 (64-bit x64) |
| Files | UTF-8 (with or without BOM) `.md` `.markdown` `.txt` `.log` `.csv` `.tsv` `.srt` `.vtt`, up to 16 MiB each |
| Not supported | Convert PDF, Word, Excel and similar files to text first (MarkdownReady-Doc / Email can do this) |
| Editions | Microsoft Store (MSIX), Gumroad (ZIP, license key) |
| Interface | 24 languages (Japanese and English are complete; the others cover the main screens, with some messages in English) |

## 2. Getting started

### Launch

- **Microsoft Store edition**: start **MarkdownReady-Mask** from the Start menu. A 7-day free trial is available in the Store.
- **Gumroad edition (ZIP)**:
  1. Right-click the ZIP → **Properties**. If the Security section shows **Unblock**, check it and press **OK**.
  2. Right-click the ZIP → **Extract All** to a local drive (do not run the app from inside the ZIP).
  3. Run `MarkdownReady-Mask.exe`. No installation is needed.
  4. If "Windows protected your PC" appears, choose **More info** → **Run anyway** (the app is not code-signed).

### License activation (Gumroad edition only)

On first launch, enter the license key from your Gumroad receipt.

- One key activates up to two PCs.
- Internet access is required for the first activation. After that, the app rechecks the license about every 30 days and otherwise works offline.
- Only licensing information goes to Gumroad. Documents are never sent.
- If you replace a PC, reply to your receipt email.

### Try the samples

Start with the four built-in fictional documents.

1. On the input screen, press **Try samples**, then **Start masking**. Fictional email addresses and names are replaced automatically.
2. If candidates appear in the list, clear only the rows that should stay and confirm.
3. In the spot check, select "星舟" on the right side (planned output) and press **Search all files**. Two matches are found; mask them all.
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

**Save review** (`Ctrl+S`), **Open review** (`Ctrl+O`), **Undo** (`Ctrl+Z`) and **Back to input** are always at the top right. Below them, **Batch review**, **Residual check**, **Edit decisions** and **Strength: … Change…** drive the review.

## 4. Basic workflow

1. **Add files**: drop files or folders and press **Start masking**. Emails, names, phone numbers, addresses, passwords and similar items are masked automatically according to the strength you chose.
2. **Review the list**: candidates that need a decision, such as company names and case numbers, appear in one list. **Every row is already checked.** Clear only the rows that should stay, then press the large button at the bottom ("Mask all N and continue") once.
   - Filter with the category buttons (organization, case number, URL parameter, …) and the search box. **Select all** / **Clear selection** apply only to the visible rows.
   - Press `Ctrl+Z` to undo the whole step.
3. **Spot check**: compare the original and the planned output side by side. When a document looks right, press **Mark document as checked**. In simple mode you can also choose **Skip the remaining spot checks** (skipped documents are not recorded as checked).
4. **Approve and export**: check the summary and press **Approve and export N files**. Share only the contents of the `clean_docs` folder shown on the completion screen.

!!! tip

    When you add a document that was already masked, placeholders such as `[NAME]` or `[PERSON_001]` stay as they are and only the remaining candidates are listed. Use this to recheck documents masked by hand or with another tool.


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

Candidates that are not masked automatically appear in the review list.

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

### The list and one-by-one review

- In the list, checked rows are masked and cleared rows are approved to keep, all at once.
- IP addresses, URL parameters and numbers are grouped into one row per category once there are more than 20. Press the category button to see them one by one.
- **Review one by one** switches to a screen where you decide each candidate with its context and scope (one place / file / folder / whole group / same context). Keys: `1` mask, `2` keep, `3` decide later. **Review all together** returns to the list.

### Comparing original and output

- **Side by side**: original (orange) and planned output (green), with every line aligned.
- **Inline**: the old term struck through and the replacement token in one view.
- **Changes only**: only changed lines with two lines of context. Move with **Next replacement** (`F3`) / **Previous replacement** (`Shift+F3`); **Undo this replacement** reverts one place.
- Drag to select a term still visible in the planned output, then press **Mask selection** (that place) or **Search all files** (every file).

### Residual check

**Residual check** lists leftover items, alphanumeric IDs, Latin-script names and Japanese proper-noun candidates from the planned output of every file, most frequent first.

| Key | Action |
|---|---|
| `1` | Mask the selected items (all files) |
| `2` / `Del` | Ignore and remember (hidden next time too) |
| `3` | Ignore this time only |
| `4` / `Enter` | Show context |
| `5` | Compare documents |
| `Ctrl+Z` | Undo the last action |

!!! note

    An empty residual check does not prove that nothing was missed. Have a person check important documents.


### Fixing missed or over-masked terms

- **Mask multiple terms**: enter one term per line (up to 100), check the match count, then mask them in every file. Ignore-spaces search treats half-width, full-width and repeated spaces as equal.
- **Edit decisions**: revert over-masked terms. Search by original text, token or file name; terms are listed one per row, most frequent first, and you can revert several at once.
- **Folder status**: unchecked files, important pending candidates and remaining spot checks per folder.
- **Browse documents**: pick any document to compare.
- Before export, review each kept item and its reason one by one.

## 7. Local AI (optional)

The app works without AI. If you use it, it runs on this PC only and nothing is sent to external services.

### Named entity AI

Finds person and organization names in the text. It uses GiNZA for Japanese, a Chinese BERT model for Chinese and GLiNER multi v2.1 for English, Korean and other languages. Turn on **Named entity AI** on the input screen to run it when masking starts.

- With Aggressive or All findings, detected candidates are masked automatically. With Detect only, Cautious or Standard, they appear under "AI candidates" in the residual check.
- The environment is not included in the download. Install Python 3.13 (x64) and run the following in the app folder (internet needed once, about 1.8 GB).

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install-ner.ps1
```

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

- **Masked terms** are masked automatically next time.
- **Kept terms** appear at the top of the next list as "kept last time", unchecked. They are never approved automatically.
- **Changed decisions**: the last decision wins.

Learning is stored per combination of strength and settings. In **Learning · Settings** you can review and delete entries, **Copy to level**, and move keywords to another PC with **Save keywords…** / **Load keywords…** (CSV).

!!! info

    The CSV is not encrypted and contains the original text, such as real names. Never share it together with the documents you give to AI.


## 9. Replacement styles and restoring AI replies

Choose the replacement style in **Customize**: numbered (default), restorable, redacted, aliases (such as `[ALIAS_AMBER_001]`) or phone with last two digits.

To turn an AI reply back into real names:

1. Use the **restorable** style, review and export, then press **Save mapping** on the completion screen (`.mrmap`; it is never saved automatically).
2. Give the AI only the contents of `clean_docs`. Never give it the mapping file.
3. On the input screen, open the mapping with **Restore AI reply** and paste the reply. It is restored on your PC.

The mapping is encrypted for the same PC and Windows user. Names, companies, emails, phone numbers, addresses and similar items are restored; secret fields, accounts, cards and national IDs are not.

## 10. Saving and resuming a review

1. During review or before export, press **Save review** (`Ctrl+S`) and save a `.mrmask` file outside the input and output folders. There is no autosave.
2. To resume, use **Open review** (`Ctrl+O`) on the same PC, as the same Windows user, with the same app version. The originals must still be where they were.
3. The originals' hashes are compared, and resuming stops if anything changed.

The file is encrypted but contains file paths and detected text. Treat it as confidential and never give it to AI.

## 11. Output and certificate

A new `Ready_<date-time>` folder is created outside the input folder. Existing folders are never overwritten.

| Output | Contents |
|---|---|
| `clean_docs\` | The files to give to AI or share. **Share only this folder** |
| `audit\audit_report.md` / `.html` | Review ID, time, rules, statistics, approval reasons and output hashes (no original text) |
| `audit\certificate_manifest.json` | Relative paths, sizes and SHA-256 of the output files and reports |

- Choose **Keep file names** (default) or **Anonymize names** (`folder_0001` / `doc_000001`). Anonymize when file names contain personal information.
- With **Markdown (.md)**, non-Markdown files are wrapped in code blocks. With **Original extension**, original line endings and BOM are kept.
- "Check complete" means the rules you chose were applied. It does not guarantee that no undetected information remains.

## 12. Command line (CLI) and profiles

```powershell
.\MarkdownReady-Mask.exe --input "D:\Converted" --source-app email --profile default --auto-scan --output "D:\Ready\Batch01" --format markdown
.\MarkdownReady-Mask.exe --verify "D:\Ready\Batch01\audit\certificate_manifest.json"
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

Revert them with **Edit decisions**. Lower the strength by one level or clear categories in **Customize**. The Context AI option that removes over-masking also helps.

#### A file is marked "not scanned"

Unsupported formats, non-UTF-8 encodings and files over 16 MiB are not scanned. Convert or split them, or exclude them from the export. Avoid network drives, UNC paths, sync folders and online-only files.

#### A saved review does not open

It needs the same PC, the same Windows user and the same app version, and the originals must not have moved or changed.

#### ⚠ and an engine name are shown

That part could not be checked by AI. Check the Named entity AI installation.

## 14. Data locations and uninstall

| Data | Location |
|---|---|
| Learning, residual-check ignore list, theme, last settings, AI settings | `%LOCALAPPDATA%\MarkdownReady\Mask\` |
| Named entity AI environment | `%LOCALAPPDATA%\MarkdownReady\Mask\ner` / `ner-multi` |
| Your review profiles | `%APPDATA%\MarkdownReady\profiles` |

Learning data, the ignore list, saved reviews and mappings are encrypted per Windows user.

### Uninstall

- **Microsoft Store edition**: **Settings → Apps → Installed apps** → uninstall `MarkdownReady-Mask`.
- **Gumroad edition (ZIP)**: delete the extracted folder. To remove settings too, delete `%LOCALAPPDATA%\MarkdownReady\Mask`.

Exported files, saved reviews and mappings are not deleted.

## 15. License and support

- Copyright Savanna. Redistribution and resale are not permitted.
- Open-source licenses are in the `notices` folder.
- Contact: tri.harbor5593@gmail.com (Gumroad buyers can also reply to the receipt). **Do not send confidential documents.**
