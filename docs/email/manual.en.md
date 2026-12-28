---
title: MarkdownReady-Email User Manual
---

# MarkdownReady-Email User Manual

**Convert Outlook and Thunderbird mail into AI-ready Markdown on Windows**

<small>Version: v3.7.1 ・ Updated: 2026-12-29</small>

## 1. Introduction

MarkdownReady-Email batch-converts Outlook (`.pst` / `.ost` / `.msg`) and Thunderbird (`.mbox` / `.eml`) mail into Markdown (`.md`) files and attachments that ChatGPT, Claude, NotebookLM, Obsidian and similar tools read well.

- **Fully offline**: conversion, cleanup and anonymization all run on your PC. The app makes no network connections at all.
- **Your mail files are never modified**: they are opened read-only, and their SHA-256 hash is compared before and after conversion to confirm that nothing changed.
- **Cleaned up for AI**: HTML styling, duplicate reply quotes, repeated signatures and disclaimers, and long Safe Links URLs are removed, so the same token budget holds more of your history.
- **Cloud AI Safe mode**: names, email addresses, phone numbers, bank numbers, passwords and more are replaced with consistent pseudonyms such as `[PERSON_01]`, using a bundled offline AI model and rules. The masking level decides whether company names are hidden too.

### Requirements

| Item | Details |
|---|---|
| OS | Windows 11 (64-bit) |
| Not needed | Python, Java or Outlook do not have to be installed |
| Distribution | Microsoft Store (MSIX), for both the full version and the Trial |
| Not supported | Windows Server, ARM64, macOS, Linux (Windows 10 is untested) |

### Full version and Trial

| Edition | Details |
|---|---|
| Full version | All features, no message limit |
| Trial | Same features as the full version, but converts only the first 30 messages (the folder tree and message counts of the whole archive are still read). No expiry |

## 2. Getting started

### Start (Microsoft Store)

Install the app from Microsoft Store and start **MarkdownReady-Email** from the Start menu.

### Before you convert

!!! info

    Back up your original mail files before converting. The app opens them read-only, but keep a copy of important data just in case.


- **Close Outlook completely** before converting `.pst` / `.ost` files. If Outlook (`OUTLOOK.EXE`) is running, the app stops for safety.
- Choose a short path on a local SSD / HDD as the output folder (for example `C:\MailOut`). Writing directly to NAS / UNC paths or OneDrive-synced folders is not recommended. Locations that cannot be written are detected before the conversion starts.
- Password-protected or encrypted PST files and repairing badly damaged PST files are not supported.

## 3. The main window

| Area | Description |
|---|---|
| Input | Mail files or folders to convert. Drag & drop them onto the window or use the browse button. You can also drag messages straight from Outlook or Thunderbird |
| Output folder | Where the Markdown files are saved. The **Conversion settings** button is on the right (3.7.1 and later) |
| Output mode & split size | How messages are grouped and the maximum size of one file |
| Masking switch | Turns anonymization of personal and secret data on or off (ON at first use), sets the masking level (**Recommended** / **Strict**), and chooses **Replace** (pseudonyms) or **Redact** (blacked out, cannot be restored) |
| Start conversion automatically on drop | ON (default): dropping starts conversion at once. OFF: items are only added to the input list; press **Start conversion** to convert them together |
| Parallel workers (`-` / `+`) | Number of merge/cleanup jobs that run at the same time after conversion. Can be changed while running |
| Log (ON / OFF) | Shows or hides the log panel at the bottom. The log is always in English |
| Start conversion | Starts converting |
| Conversion settings (`F1` opens the settings guide) | Opens the detailed settings |

The interface is available in 24 languages, with Dark and Light color themes.

## 4. Basic use

1. **Choose the input**: drop a `.pst` / `.ost` / `.mbox` / `.msg` / `.eml` file or a folder onto the window.
2. **Choose the output folder**: for example `C:\Users\<name>\Documents\Mail_MD`.
3. **Choose the output mode** (see "5. Output modes"). If unsure, keep the default **Monthly + Individual**.
4. **Choose the split size**: the default is 2 MiB. Pick a size that fits the upload limit of your AI service.
5. **Check the masking**: at first use it is already ON at the Recommended level, so you can leave it as is. It hides names, phone numbers, email addresses, passwords and similar data, and keeps company names. Choose Strict to hide company names too, or turn masking off to output the text unmasked (see "7. Cloud AI Safe mode").
6. Press **Start conversion**.

### While converting

- **Pause**: pauses processing; **Resume** continues from there.
- **Finish here**: stops after the current message, then writes the merged files and reports for what has been converted so far.
- **Cancel**: stops safely. A checkpoint is saved, so running again with the same output folder continues where it stopped.

### Resuming after an interruption

If the conversion is cancelled or the PC shuts down, unfinished temporary files (`.partial`) are removed automatically, and completed files are recorded together with their hashes. Later, press **Start conversion** again with the **same output folder**: completed messages are skipped and the conversion continues.

## 5. Output modes and splitting

| Mode | Output | Best for |
|---|---|---|
| Monthly + Individual (`both`, default) | Monthly files and one file per message | Feeding AI and keeping per-message records at the same time |
| Monthly (`monthly`) | One Markdown file per month | NotebookLM / ChatGPT / Copilot |
| Threads (`threads`) | One Markdown file per conversation | Following a case or inquiry from start to finish |
| Case number or keyword (`cases`) | One Markdown file per number or keyword found in the subject (`01_Cases`) | Reading everything about a case in one file. Unmatched messages go into Other |
| Individual (`individual`) | One file per message | Managing messages one by one in Obsidian |
| Combined (`combined`) | Everything in one file in date order (`Combined_YYYYMMDD_HHMMSS.md`) | Small to medium mailboxes |

- **Split size**: 1 / 2 (default) / 3 / 5 / 10 / 20 MiB, no split, or custom. Files over the limit are split at message boundaries into `_part001`, `_part002`, … A single message that is larger than the limit is never cut.
- MiB (1 MiB = 1,048,576 bytes) is used because Windows Explorer uses the same unit, which makes it easier to stay under the upload limits of AI services.
- **Threads that span months** (monthly output): split by month (default) / keep in the starting month / keep in the last month.
- **Skip duplicate messages** (default ON): identical messages are written only once. When several archives are converted together, duplicates across archives are skipped too.

## 6. Conversion settings

The **Conversion settings** window has three tabs (**Output & Split**, **Cleanup & Format**, and **Secret Detection**). Each item is also explained in the in-app **? Settings guide** (`F1`).

### Tab 1: Output & split

Output mode, also writing per-thread files (with `both`), split size, duplicate skipping, threads that span months, **Also save the original HTML** (default OFF), **Also save .txt files for Copilot agents** (default OFF), and attachment links.

When original HTML is ON, an `_original.html` file that shows the original layout in a browser is saved for each message in the same `…_files` folder as the attachments, and a `[View original HTML]` link is added at the top of the Markdown. Scripts and forms are removed, and images on external servers are not loaded, to prevent read tracking.

**Also save .txt files for Copilot agents** (3.7.1 and later) saves the converted Markdown as `.txt` in the `04_Copilot_Agent` folder as well. Upload the `.txt` files from this folder to your Microsoft 365 Copilot agent. An agent accepts up to 20 files, so messages are packed into as few files as possible. The Upload Readiness Gate and automatic masking cover these files too.

Attachment links have two separate settings (3.7.1 and later):

- **Standard: Link attachments in Markdown** (default ON): when OFF, attachments are still saved, but the attachment list shows names only.
- **Cloud AI Safe: Separate linked Markdown for local use only** (default OFF): for each message with attachments, a Markdown copy with links is saved in `<output name>_attachments_local\_Linked_Mail`. It is meant for viewing on your own PC. Attachments are neither checked nor masked, so do not share this folder.

### Tab 2: Quotes, signatures & format

While masking is ON (the first-run default), signatures and disclaimers are set to "Remove all".

| Item | Details |
|---|---|
| Duplicate quote cleanup | From 3.7.1, also applies to files with one message each. Only quotes whose original message is present in the same conversion and verified to match are removed. Full-width `＞` multi-level quotes are supported as well as `>`. Quotes whose original is not found are kept to avoid losing information; only the leading quote marks are removed to make them easier to read |
| Signatures | Keep / Remove duplicates (keep the first one per sender) / Remove all. Paragraphs with technical information such as case numbers, IP addresses, paths or error logs are kept |
| Disclaimers | Keep / Remove duplicates / Remove all for boilerplate such as external-mail warnings, `CONFIDENTIALITY NOTICE` and unsubscribe footers |
| Link normalization | Simplifies `mailto:` links, restores Microsoft Safe Links to the original URL and removes tracking parameters such as `utm_*` and `fbclid` (automatic) |

### Tab 3: Secret detection

Passwords, API keys, access tokens, PEM private keys and similar secrets are detected on your PC.

| Mode | Effect on the text |
|---|---|
| `OFF` | No detection |
| `WARN` (default when masking is OFF) | Text is kept; findings are recorded in the reports |
| `REDACT` (when masking is ON, the first-run default) | Replaced with `[REDACTED]` |
| `REMOVE` | The line is deleted |

With **Record in log (values are never written)** ON, the location of each finding (file name, subject, line number, type, hash) is recorded in `_reports`. The secret values themselves are never saved.

This tab also holds the **Cloud AI Safe mode** settings (see "7. Cloud AI Safe mode").

### Execution, resume policies & external config files (CLI / Config)

In the GUI, safe defaults (manifest resume ON, SHA-256 verification ON, incremental PST updates) apply automatically. To customize execution or resume policies, use an external config file (YAML / JSON / TOML) or `MarkdownReady-Email-CLI.exe` options.

| Item | Details |
|---|---|
| Dry-run | Writes no `.md` files; only checks counts, character encodings and secret detection and writes logs (CLI `--dry-run` / `inspect`) |
| Back up the source (`.bak`) before processing | Saves a copy of the input in `_reports/backups/` first |
| External config file | Loads shared settings from YAML / JSON / TOML (CLI `--config`) |
| Resume with manifest/checkpoints (default ON) | Running again with the same output folder continues where it stopped |
| Retry failed messages only | Processes only the messages that failed last time |
| Verify existing output with SHA-256 (default ON) | Checks existing files for damage when resuming and rebuilds only damaged ones |
| Existing output | `resume` (default) / `verify_reuse` / `new_output_set` / `restart` / `abort` |
| Same message in several folders | `merge` (default) / `merge_keep_folders` / `keep_separate` |
| When settings changed | `new_output_set` (default) / `restart` / `resume_append_mixed_warn` / `cancel` |
| When the PST was updated | `incremental` (default, converts only new messages) / `new_output_set` / `restart` / `cancel` |
| TNEF encoding diagnostics | For investigating garbled `winmail.dat` or Japanese mail (default OFF). Message bodies are not saved |

## 7. Cloud AI Safe mode

A mode for mail you will upload to a cloud AI such as ChatGPT, Copilot or NotebookLM. It anonymizes personal data as well as secrets.

- **First use**: it is already ON at the Recommended level. Nothing to set up.
- **Updating from an earlier version**: your saved settings are kept. If masking is OFF, turn it on with the masking switch in the main window or in **Conversion settings → Secret detection → Enable Cloud AI Safe mode**.
- **To output the text unmasked**: turn the masking switch in the main window OFF.

While it is ON, secret detection is set to `REDACT` and signatures and disclaimers to "Remove all".

### Masking level

Choose it in the main window or in the conversion settings.

| Level | Hides | Keeps |
|---|---|---|
| **Recommended** (first-run default) | Secrets such as passwords, and personal data such as names, phone numbers, email and postal addresses | Company names, internal IP addresses and file paths |
| **Strict** | All of the above, plus company names, internal IP addresses and file paths | — |

!!! warning

    Recommended leaves company and client names readable. Choose Strict if they are confidential. To hide specific words only, add them to the custom dictionary; they are hidden at either level.


### Examples

| Target | Example |
|---|---|
| Passwords, API keys, tokens | `[REDACTED_PASSWORD]`, `[REDACTED_API_KEY]`, … |
| Email addresses, phone numbers, postal codes, addresses | `[EMAIL_01]`, `[PHONE_01]`, `[POSTAL_01]`, `[ADDRESS_01]` |
| Person and company names (headers, signatures, body) | `[PERSON_01]`, `[ORG_01]` (the same person keeps the same number in every message). Company names at Strict only |
| Credit cards, Japanese My Number, bank accounts | `[CREDIT_CARD_01]`, … |
| Internal IP addresses, local paths | `[IP_01]`, `[LOCAL_PATH_01]` (at Strict) |
| Message-ID / thread ID | A hash ID from which the original cannot be guessed |

- Because the same person or company always gets the same pseudonym, the AI can still follow who asked whom to do what.
- No table linking pseudonyms to real names is saved. To keep numbers consistent when you convert again into the same output folder, `_reports\.pseudonym_vault.sqlite` stores **only salted HMAC-SHA256 hashes**.
- Japanese surnames written without an honorific are also hidden by matching them against the sender, recipients and signature (3.5.8 and later). A surname can stay readable if the name appears in none of those places. Add names that must always be hidden to the custom dictionary.
- People named in the From, To and Cc lines of quoted mails are hidden in every message of the conversion, including messages that come before the name first appears (3.6.0 and later). Learned names are never saved to disk.
- Common Japanese surnames are hidden where the sentence clearly means a person, even if no header names them (3.6.0 and later).
- Mail reference numbers such as `Ref:MSG…`, and numbers after labels such as "Ticket number", stay readable so that you can follow a case (3.6.0 and later).
- Automatic name detection can miss names. Review the output before sharing it.
- Honorifics, technical terms (Windows / AWS / Teams, …), code blocks and URLs are kept.

### Main settings

| Item | Default | Details |
|---|---|---|
| AI named-entity detection (local NER) | ON | Detects person, company and place names in the text with the bundled AI model. When OFF, only rules and dictionaries are used |
| Do not export uninspected attachments | ON | PDF, Office and image contents cannot be inspected, so they are not exported |
| Also anonymize internal IP addresses and local paths | Follows the level | OFF at Recommended, ON at Strict |
| Also output To / CC / folder names / attachment names | OFF | When OFF, each message heading shows only subject, date and the sender's pseudonym |
| Custom dictionary | — | Words to always anonymize (denylist), words to keep (allowlist) and regular expressions, in YAML / JSON |

```yaml
denylist:
  - Project Phoenix
  - ORG:Arktech
allowlist:
  - Salesforce
regexes:
  - pattern: "CASE-\\d{6}"
    category: CASE_ID
```

### Upload Readiness Gate

After conversion, the files written by this run are inspected again. **Secrets or personal data still found in the text are masked automatically, and the files are checked once more before the verdict** (the completion screen and the report show how many). The result is saved to `_reports\cloud_ai_readiness_report.md` (and `.json`) and shown as a badge on the completion screen. The report records the file, line, type and the line's context; detected values in the context are replaced by their type, such as `«PASSWORD»`, and are never written.

| Result | Meaning |
|---|---|
| ✅ `READY` | No remaining secrets or personal data were found |
| ⚠ `REVIEW_REQUIRED` | Uninspected attachments, AI detection unavailable, or a file that could not be rewritten to mask what was left. Read the report |
| ⛔ `BLOCKED` | Remaining passwords or card numbers that could not be masked, AI detection required (`on`) but unavailable, or older unmasked output in the same folder |

#### What is checked

- The gate checks the files written by this run. Earlier output left in other folders of the same output location is not counted.
- While personal data is masked, secret detection is set to `REDACT` automatically, and personal data is removed from output file and folder names as they are created.
- If the output folder holds older unmasked output, the conversion writes to a separate `<output>_cloud_ai` folder so the two do not mix. Older files are not changed. Dropping single messages onto the EXE and the CLI `clean-md` command do not switch folders.
- Where the folder is not switched, if older **unmasked** output (for example monthly files converted without Cloud AI Safe mode) sits in the **same folder** as this run's files, the result is ⛔ with the reason "its folder also holds older unmasked output", because uploading that folder would leak it. Upload only this run's files, or convert into an empty output folder.

#### Findings window

When there are findings, a **Findings** window opens after you close the completion screen.

| Column | Content |
|---|---|
| State | ⛔ Block / ⚠ Review / OK (reviewed) |
| File, Line | Where it was found. File names that themselves contain personal data are withheld |
| Category | `EMAIL`, `PHONE`, `PASSWORD`, … |
| Context | The surrounding text, with detected values shown as `«CATEGORY»` |

- Double-click a row (or **Open file**) to open the file. If VS Code is installed, it jumps to the line.
- **Open report** opens `cloud_ai_readiness_report.md`.

#### Marking findings as OK

If you check a finding and it is harmless (for example a published main phone number), select it and click **Mark selected as OK**. The check runs again without it.

- The file is not changed (nothing is masked), and future conversions still mask as before.
- Decisions are saved to `_reports\cloud_ai_readiness_review.json` as hashes plus the file's timestamp and size; no values or file names are stored.
- If the file changes later, the decision no longer applies.
- Selecting high-risk findings (passwords, card numbers, …) shows a warning before recording.
- Original HTML pages (`_original.html`) and older unmasked files in the same folder cannot be marked OK; move them out of the folder.

!!! warning

    The result is an aid based on automatic detection. The final decision to upload is yours. Never upload `_reports`, `_state`, `conversion_manifest.json` or attachment folders.


Attachments are saved separately in `<output name>_attachments_local`, outside the upload folder.

## 8. Output files

| Name | Contents |
|---|---|
| `*.md` | Converted Markdown (monthly, per thread, per message or combined, depending on the mode) |
| `…_files` folders | Attachments and, when enabled, `_original.html`. While masking is ON (the first-run default) they are saved inside `<output name>_attachments_local` |
| `04_Copilot_Agent` folder | `.txt` files for Copilot agents (when enabled) |
| `<output name>_attachments_local\_Linked_Mail` | Markdown copies with attachment links for local viewing (when enabled in Cloud AI Safe mode; do not share) |
| `_reports/conversion_summary.txt` | Totals: input, converted, skipped on resume, duplicates skipped, excluded, failed, reconciliation (`unexplained_diff`) and confirmation that the source hash did not change |
| `_reports/messages.csv`, `issues_only.csv`, `failed_items.csv` | Result and error reason for each message |
| `_reports/item_audit.jsonl` | Audit record for each message |
| `_reports/cloud_ai_readiness_report.md` | Upload Readiness Gate result (Cloud AI Safe mode) |
| `conversion_manifest.json` | Record used for resuming |

!!! tip

    When `unexplained_diff` in `conversion_summary.txt` is `0`, every input message is accounted for as converted, skipped, excluded or failed.


!!! info

    After updating to 3.7.1 or later, convert into a new, empty output folder. Continuing in a folder made by an earlier version can duplicate messages, and in Cloud AI Safe mode the Upload Readiness Gate reports that the output must not be uploaded. If the PC loses power during a conversion, also start again in a new, empty folder.


Converting other messages of the same month into the same folder does not overwrite the earlier file. They are saved to a separate file such as `2026-01_2.md` (3.7.1 and later).

## 9. Command line (CLI)

`MarkdownReady-Email-CLI.exe` is the command-line edition bundled with the app.

!!! note

    The command line works in Microsoft Store version **3.5.7.0 and later**. With the app installed, just type `MarkdownReady-Email-CLI.exe` in PowerShell or Command Prompt; no folder path is needed. In the Trial the command is `MarkdownReady-Email-Trial-CLI.exe`. If you see "Access is denied" or "not recognized", update the app in the Microsoft Store.


```powershell
# Inspect an archive (no files are written)
MarkdownReady-Email-CLI.exe inspect --pst "C:\Mail\archive.pst" --report-dir "C:\Out\_inspect"

# Convert (resumes automatically after an interruption)
MarkdownReady-Email-CLI.exe convert --pst "C:\Mail\archive.pst" --output-dir "C:\Out" --mode both

# Convert in Cloud AI Safe mode
MarkdownReady-Email-CLI.exe convert --pst "C:\Mail\archive.pst" --output-dir "C:\Out" --profile CLOUD_AI_SAFE

# Anonymize an existing Markdown file
MarkdownReady-Email-CLI.exe clean-md --input notes.md --output safe\notes.md --profile CLOUD_AI_SAFE

# Diagnostics ZIP for support (contains no message bodies or attachments)
MarkdownReady-Email-CLI.exe diagnostics --zip "C:\Out\diagnostics.zip"
```

| Option | Details |
|---|---|
| `--profile CLOUD_AI_SAFE` | Cloud AI Safe mode (at the Strict level) |
| `--mask-level recommended` / `strict` | Masking level |
| `--mask-pii` / `--no-mask-pii` | Turn anonymization of personal data on / off |
| `--ner-mode auto` / `on` / `off` | AI named-entity detection. With `on`, the result is `BLOCKED` if the model cannot be used |
| `--full-headers` | Output detailed headings (To, CC, …) even when anonymizing |
| `--custom-dict PATH` | Custom dictionary |
| `--readiness-gate` / `--no-readiness-gate` | Run / skip the Upload Readiness Gate |
| `--html-archive` / `--no-html-archive` | Save the original HTML |
| `--copilot-agent-txt` / `--no-copilot-agent-txt` | Save `.txt` files for Copilot agents (3.7.1 and later) |

When the gate result is `BLOCKED`, the CLI returns exit code `3` even if the conversion itself succeeded. Add `--help` to any command to see all options.

## 10. FAQ & troubleshooting

#### The PST cannot be opened or is locked

Close Outlook completely and try again. Also check in Task Manager that `OUTLOOK.EXE` is not still running.

#### Running again with the same output folder converts nothing

Completed messages are skipped (the conversion resumes). To start over, choose a different output folder or set the existing-output policy to `restart` via the CLI or config file.

#### The gate says REVIEW_REQUIRED

Read the reason and location in `_reports\cloud_ai_readiness_report.md` or the Findings window. When attachments are exported, their contents cannot be inspected, so the result is always `REVIEW_REQUIRED`. Findings you have checked and found harmless can be marked OK.

#### The gate says BLOCKED although masking was on

If the reason is "its folder also holds older unmasked output", this run's output is masked correctly. Files from an earlier conversion without Cloud AI Safe mode are still in the same folder (normal conversions switch to `<output>_cloud_ai` automatically). Convert into an empty output folder, or upload only this run's files.

#### Japanese text is garbled

Enable TNEF encoding diagnostics via the CLI or external config file, convert again, and inspect `_reports/tnef_decode_diagnostic.*`. If you contact support, do not send message bodies or attachments.

## 11. Where data is stored / uninstall

| What | Where |
|---|---|
| App settings | `%LOCALAPPDATA%\MarkdownReady-Email\settings.json` |
| Temporary files | `%LOCALAPPDATA%\MarkdownReady-Email\temp\sessions\` (working files, removed when no longer needed) |
| App logs | `%LOCALAPPDATA%\PST-to-Markdown\logs\` |
| Allow-list diagnostics | `%LOCALAPPDATA%\MailToMarkdownConverter\diagnostics\` |
| Converted files and reports | The output folder you chose |

### Uninstall

1. **Microsoft Store**: uninstall the app in Windows **Settings → Apps → Installed apps**.
2. To remove settings and logs as well, delete `%LOCALAPPDATA%\MarkdownReady-Email`, `%LOCALAPPDATA%\PST-to-Markdown`, and `%LOCALAPPDATA%\MailToMarkdownConverter`.

Converted Markdown files and output folders are not deleted. The app writes nothing to the registry.

## 12. License & support

- See the bundled `LICENSE_TERMS.md` for the terms of use. Redistribution and resale are prohibited.
- Licenses of bundled third-party software are in the bundled license files and in the Technical Whitepaper.
- Support covers reproducible bug reports. Contact: tri.harbor5593@gmail.com. Do not send confidential documents.
