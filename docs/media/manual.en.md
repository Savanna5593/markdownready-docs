---
title: MarkdownReady-Media User Manual
---

# MarkdownReady-Media User Manual

**Local Windows app to transcribe, extract slides and summarize video & audio into AI-ready Markdown and an offline HTML viewer**

<small>Version: v1.6.1 ・ Updated: 2026-12-09<br>A PDF edition ships in the docs folder of the product ZIP.</small>

## 1. Introduction

MarkdownReady-Media batch-converts recorded meetings, webinars, lectures, and voice memos (video and audio) into **Markdown (`.md`)** and an **offline HTML viewer (`.html`)** ready for ChatGPT, Claude, NotebookLM, Obsidian, and similar tools.

- **Local, offline processing by default**: audio extraction (FFmpeg), speech recognition (whisper.cpp), speaker diarization (sherpa-onnx), slide change detection and OCR (Windows OCR), and local LLM summarization (llama.cpp) all run on your PC with zero external network traffic in default local mode.
- **Non-destructive**: source video and audio files are read only and never modified.
- **Synchronized slides and speech**: detects slide transitions automatically, saves slide images and OCR text, and aligns the spoken transcript under each slide's time window.
- **Sensitive data protection**: supports output masking (pseudonym replacement or irreversible redaction) and Cloud AI Safe mode (automatic mask before sending to an optional cloud LLM, restored locally afterward).

### System requirements

| Item | Minimum | Recommended |
|---|---|---|
| OS | Windows 10 (version 2004 / Build 19041 or later, 64-bit) | Windows 11 (64-bit) |
| CPU | 64-bit x86-64 (4+ cores, AVX2 recommended) | 6+ cores with AVX2 |
| Memory (RAM) | 8 GB (Transcript + Slides, or Cloud AI summary) | 16 GB or more (when using Local LLM summary and speaker diarization) |
| GPU | Not required (CPU execution supported) | Vulkan-capable GPU (NVIDIA, AMD, or Intel integrated GPU) |
| Free disk space | 2 GB or more | 5 GB or more (when adding optional models) |
| Not required | No separate .NET runtime, FFmpeg, or Python installation needed | — |
| Not supported | Windows ARM64, macOS, Linux, direct URL downloads (e.g., YouTube links) | — |

### Distribution formats

| Store | Format | Notes |
|---|---|---|
| Microsoft Store | MSIX package | Signed by Microsoft; installs and uninstalls cleanly through Windows Settings |
| Gumroad / BOOTH | Portable ZIP (no installer) | Extract and run immediately; not code-signed, so SmartScreen warns on first launch |

## 2. Getting started

### Extract and launch (Portable ZIP)

1. Right-click the downloaded ZIP → **Properties**. If an **Unblock** checkbox appears under Security, check it and click **OK**.
2. Right-click the ZIP → **Extract All** to any folder. Do not run the app from inside the ZIP.
3. Double-click `MarkdownReady-Media.exe` in the extracted folder.
4. If Windows shows "Windows protected your PC" on first launch, click **More info** → **Run anyway**.

### Main files and folders included

| Name | Purpose |
|---|---|
| `MarkdownReady-Media.exe` | Application executable |
| `models\ggml-small-q5_1.bin` | Bundled Whisper Small speech recognition model (~181 MB) |
| `models\diarization\` | Bundled offline speaker diarization ONNX models (pyannote + 3D-Speaker CAM++) |
| `tools\ffmpeg\` | FFmpeg / FFprobe (LGPL build for audio and slide extraction) |
| `tools\whisper\` / `tools\whisper-vulkan\` | whisper.cpp transcription engines (CPU / Vulkan GPU) |
| `tools\llama-vulkan\` | llama.cpp local LLM server (Vulkan GPU and CPU fallback) |
| `README.txt`, `PRIVACY_POLICY.md` | Quick overview and privacy policy |
| `THIRD_PARTY_LICENSES.txt`, `licenses\` | Third-party software notices and full license texts |

!!! note

    On first launch, the default conversion mode is **Transcript + Slides (Fast)** so you can convert immediately with the bundled models. To enable offline AI summaries, download the local LLM model (~2.3 GB, one-time) from the top banner or **Settings**.


### Supported media formats (34 extensions)

- **Video (19 formats)**: `.mp4` `.m4v` `.mkv` `.mov` `.webm` `.avi` `.wmv` `.asf` `.flv` `.ts` `.m2ts` `.mts` `.mpg` `.mpeg` `.3gp` `.3g2` `.ogv` `.vob` `.mxf`
- **Audio (15 formats)**: `.mp3` `.wav` `.m4a` `.aac` `.flac` `.ogg` `.oga` `.opus` `.wma` `.aiff` `.aif` `.amr` `.ac3` `.mka` `.weba`

Audio-only files (including MP3/M4A files with embedded album cover art) are detected automatically and skip slide extraction and OCR.

## 3. Interface overview

### Top header

| Control | Description |
|---|---|
| `Back to Convert` | Returns to the main conversion view from Settings or About |
| `Restore AI answer…` | Opens the local restoration tool to turn placeholders back into original text using a mapping JSON |
| `About` | Shows version, license, and privacy information |
| Language selector (globe icon) | Switches the UI among 24 languages |
| `Settings` (gear icon) | Configures theme, AI models, cloud APIs, sensitive data masking, performance, and engine paths |

### Main view

1. **Add Files**: Drag and drop files or folders anywhere onto the window (folders are scanned recursively), or click **Add Files...**. Duplicate paths are ignored automatically. Double-click any completed item to open its HTML viewer (or Markdown).
2. **Settings**: Choose conversion mode, audio language, output language, terminology hints, output folder, speaker diarization, and sensitive data masking.
3. **Progress**:
   - 5-step indicator (`1 Audio` → `2 Transcribe` → `3 Slides` → `4 AI summary` → `5 Output`)
   - Overall progress bar (`X / Y files done` and percentage) plus active file and step status
   - Quick shortcuts: **HTML Viewer**, **Markdown**, **Folder**, **Processing Log**, **Open Existing MD**
4. **Action bar**: **Start Conversion**, and **Cancel** on the left while converting.
5. **Details Log**: Live execution log (keeps up to 500 lines; auto-scroll pauses when you scroll upward).

## 4. Basic workflow

1. Drag and drop one or more video/audio files (or a folder) onto the window.
2. Select a **Mode**:
   - **Full (Transcript + Slides + AI Summary)**: Runs transcription, slide extraction & OCR, and AI summary.
   - **Transcript + Slides (Fast)** (default on first launch): Skips AI summary for faster conversion.
   - **Transcript Only**: Runs speech recognition (and speaker diarization if enabled) only.
3. Select **Audio Language** (`Auto` or 9 specific languages) and **Output Language** (10 languages or `Match audio`).
4. Optionally enter **Terminology Hints** (company names, acronyms, technical terms separated by commas, newlines, or semicolons).
5. Enable **Enable speaker diarization** or **Mask sensitive data** if needed.
6. Check the **Output Folder** (defaults to `Documents\MarkdownReady-Media`; leaving it blank writes next to each source file).
7. Click **Start Conversion**.

!!! tip

    When a queue contains both finished and pending files, **Start Conversion** processes only the remaining items and skips already completed ones. If every queued item is already done, a prompt asks whether to reconvert them all.


### Open an existing Markdown file in the HTML viewer

Click **Open Existing MD** in the Progress card and pick any `.md` file to generate (or regenerate, with overwrite confirmation) its companion offline `.html` viewer and open it in your browser.

## 5. Speaker diarization and offline HTML viewer

### Speaker diarization

Turn on **Enable speaker diarization** to identify speakers offline with the bundled pyannote + 3D-Speaker CAM++ ONNX models. Speakers are numbered in order of first appearance (`Speaker 1`, `Speaker 2`, … localized to your chosen output language).

- The number of speakers is estimated automatically.
- Diarization runs on CPU right after transcription. If diarization encounters an error, the transcript is still saved with a warning.

### Offline HTML viewer features

Each conversion writes a self-contained `.html` file beside the Markdown with zero external network dependencies. Open it in any modern browser to use:

| Feature | Details |
|---|---|
| Two-pane synchronized layout | Pins the slide image in the sticky left pane while you read that slide's speech segments on the right (switches to single-column below 900 px) |
| Fullscreen lightbox | Click any slide image to inspect it full-screen; click or press `Esc` to close |
| Collapsible OCR text | Expand the details panel below each slide to read or copy the Windows OCR text |
| Live full-text search | Filters across spoken text, speaker names, timestamps, slide OCR text, and slide headers in real time |
| Bulk speaker rename | Click **Bulk edit speaker names** or any speaker badge to rename `Speaker 1` → `Alice` across the whole page, optionally including the AI summary |
| Save renamed outputs | Edits persist in browser `localStorage`, and you can export **Save renamed HTML** or **Save renamed Markdown** directly from the browser |

## 6. AI models and summary engines

Open **Settings** from the header to manage speech models and summarization engines.

### Whisper speech recognition models

| Model | Approx. size | Availability | Characteristics |
|---|---|---|---|
| **Small (Default, Fast)** | ~181 MB | Bundled | Balanced speed and accuracy out of the box |
| **Medium (High Accuracy)** | ~514 MB | One-click download / manual import | Higher accuracy for domain terms and Japanese/multilingual audio |
| **Large-v3-Turbo (Best Accuracy & Fast)** | ~547 MB | One-click download / manual import | Best accuracy-to-speed ratio; recommended for long or multilingual recordings |

You can also import any local Whisper GGML `.bin` file offline via **Select File...**. With **Copy imported models to app folder** enabled (default ON), imported models are copied into `%LOCALAPPDATA%\MarkdownReady-Media\models\`.

### AI summary engines

| Engine | Network traffic | Overview |
|---|---|---|
| **Local LLM (100% Offline, Default)** | None (except optional one-time model download over HTTPS) | Runs `Qwen3-4B-Q4_K_M.gguf` (~2.3 GB) via bundled `llama-server` (Vulkan GPU with automatic CPU fallback). Any compatible `.gguf` model can be imported offline |
| **OpenAI (ChatGPT API)** | Text only to official API | Default model `gpt-5-mini`; locked to official OpenAI HTTPS endpoint |
| **Google Gemini API** | Text only to official API | Default model `gemini-3.8-flash`; locked to official Google HTTPS endpoint |
| **Anthropic Claude API** | Text only to official API | Default model `claude-sonnet-5-5`; locked to official Anthropic HTTPS endpoint |
| **OpenAI-Compatible API (Ollama / LM Studio, etc.)** | To your chosen endpoint | Supports custom local or enterprise URLs; API key optional |

For cloud providers, enter your API key and use **Fetch Models** and **Test Connection** to verify access. Saved API keys are encrypted per provider with Windows DPAPI (CurrentUser scope).

!!! info

    Even when using a cloud AI summary engine, video, audio, and slide images are never uploaded—only transcript text, slide OCR text, and terminology hints are sent. With **Cloud AI Safe mode** enabled (default ON), sensitive data is masked before transmission and restored locally in the returned summary.


## 7. Sensitive data masking and restoring AI answers

### Output masking (protects saved Markdown and HTML)

Enable **Mask sensitive data** on the main screen or under **Settings → Sensitive data masking**. Masking runs **before** AI summarization so titles, transcripts, speaker labels, slide OCR text, and terminology hints are scrubbed consistently across the entire document.

| Mode | Behavior | Best for |
|---|---|---|
| **Replace (default)** | Replaces values with consistent placeholders (`[EMAIL_1]`, `[PHONE_1]`, `[TERM_1]`, …) and optionally saves a mapping JSON | Feeding masked Markdown to external AI and restoring original names locally afterward |
| **Redact** | Replaces every match irreversibly with `[REDACTED]`; no mapping file is written | External sharing or permanent redaction where restoration is not wanted |

### Detection categories (7 built-in + custom dictionary)

| Category | Example token | Notes |
|---|---|---|
| Passwords & API keys | `[SECRET_1]` | Context keywords plus common token formats (`sk-`, `AKIA`, `ghp_`, `AIza`, `xoxb-`, JWT, etc.) |
| E-mail addresses | `[EMAIL_1]` | — |
| Phone numbers | `[PHONE_1]` | International numbers and Japanese domestic landlines/mobiles |
| IP addresses | `[IP_1]` | IPv4 addresses (reduces false positives on version numbers) |
| Credit card numbers | `[CARD_1]` | Validated with Luhn checksum |
| My Number (JP ID) | `[MYNUMBER_1]` | 12-digit check-digit validated |
| Postal codes (〒) | `[POSTAL_1]` | Japanese `〒123-4567` pattern |
| Custom dictionary | `[TERM_1]` | Project names, company names, people (one per line; ASCII terms use word boundaries to prevent partial-word false matches) |

Words that should never be masked can be placed in the **Allowlist**. **Do not export slide images when masking (save OCR text only)** (default ON) prevents unmasked text inside slide PNGs from being written to the output folder.

### Restore AI answer

1. Converting in **Replace** mode saves `<output>\_redaction\<name>_redaction_map_YYYYMMDD_HHMMSS.json`.
2. Send your masked Markdown to ChatGPT, Claude, or another AI and copy its reply.
3. Click **Restore AI answer…** in the header, load the mapping JSON (the latest run is preloaded automatically), paste the AI answer, and click **Restore**.
4. Placeholders are restored **100% locally**. Click **Copy result** to use the restored text.

!!! warning

    Mapping JSON files inside `_redaction` contain the original sensitive values—never upload them to any cloud AI or external service. Automated masking is a best-effort safeguard and cannot catch every context-dependent secret or misrecognized word. Always review outputs before sharing externally.


## 8. Performance, OCR, and engine paths

Under **Settings → Performance & OCR**:

| Setting | Default | Details |
|---|---|---|
| Show notification dialog on completion | ON | Displays a summary dialog when the batch ends (errors and summary failures still show a warning even when OFF) |
| Prefer Vulkan GPU acceleration | ON | Uses Vulkan GPU for Whisper and Local LLM; falls back automatically to CPU if unavailable |
| CPU threads | Half of logical cores (clamped 2–8) | Adjustable from 1 to total logical cores |
| Slide detection sensitivity | `0.030` | Left (`0.100`) keeps only major transitions; right (`0.010`) captures finer visual changes |
| Windows OCR language | Auto | In `Auto`, automatically picks an installed Windows OCR pack matching Whisper's detected audio language |

Expand **Engine Paths** to inspect or override individual paths for FFmpeg, FFprobe, whisper-cli, and llama-server, or click **Auto-Detect** to reset them.

## 9. Output structure

```text
<Output Folder>\
├── <Media Name>\                    (automatically numbered "<Media Name> (2)" on different-source collision)
│   ├── <Media Name>.md              (UTF-8 without BOM)
│   ├── <Media Name>.html            (self-contained offline HTML viewer)
│   └── slides\                      (created for video when slide extraction & image output are enabled)
│       ├── slide_001.png
│       └── slide_002.png
├── processing_logs\
│   └── conversion_YYYYMMDD_HHMMSS.md   (per-run summary, timings, and warnings)
└── _redaction\                         (only in Replace mode with mapping save ON)
    └── <Media Name>_redaction_map_YYYYMMDD_HHMMSS.json
```

A hidden `.markdownready-source` marker file is placed inside each media output folder to prevent accidental overwrites between different source files with the same name (when output masking is ON, only a SHA-256 hash of the source path is stored).

## 10. FAQ & troubleshooting

#### Windows SmartScreen warns on first launch (Portable ZIP)

The portable ZIP is unsigned. Unblock the ZIP in Properties before extracting, then choose **More info → Run anyway**. You can verify file integrity against the published SHA-256 hash:

```powershell
Get-FileHash .\MarkdownReady-Media-1.6.1-win-x64-BOOTH.zip -Algorithm SHA256
```

#### Local LLM summarization fails or runs out of memory

`Qwen3-4B-Q4_K_M.gguf` (~2.3 GB) can use up to ~6 GB of RAM during inference. On 8 GB RAM machines, close memory-heavy apps, use **Transcript + Slides (Fast)**, or switch to a cloud AI engine with **Cloud AI Safe mode** enabled.

#### Slide text in English or another language is not recognized by OCR

Windows OCR relies on language packs installed in Windows. Add the language under Windows **Settings → Time & language → Language & region**, restart the app, and confirm it appears under **Installed OCR language packs** in Settings.

#### Too many or too few slides are extracted

Adjust **Slide detection sensitivity** under **Settings → Performance & OCR**. Move left (lower sensitivity) for live camera footage or frequent animations, or right (higher sensitivity) for subtle slide updates.

#### AI summary failed—was my transcript lost?

No. If diarization, slide extraction, OCR, or AI summarization fails, the completed transcript is still saved to Markdown and HTML, and the exact cause (invalid API key, rate limit, timeout, missing local model, etc.) is shown in the dialog and recorded in `processing_logs`.

## 11. Data locations and uninstall

| Data | Location |
|---|---|
| App settings (including DPAPI-encrypted API keys) | `%LOCALAPPDATA%\MarkdownReady-Media\settings.json` (plus backup `settings.json.bak`) |
| Downloaded / imported models | `%LOCALAPPDATA%\MarkdownReady-Media\models\` |
| Temporary working files | `%TEMP%\MarkdownReady-Media\<GUID>\` (temporary WAV is deleted right after transcription/diarization; folder is cleaned up automatically on finish/cancel) |
| Default output folder | `%USERPROFILE%\Documents\MarkdownReady-Media\` |

### Uninstall

- **Microsoft Store (MSIX)**: Uninstall `MarkdownReady-Media` via Windows **Settings → Apps → Installed apps**.
- **Portable ZIP**: Delete the extracted folder (no registry entries are written). Delete `%LOCALAPPDATA%\MarkdownReady-Media` as well if you also want to remove settings and downloaded models.

Your converted Markdown, HTML, and slide files are never deleted.

## 12. License & support

- Provided as a full-edition license for personal and commercial use. Redistribution and resale are prohibited.
- Third-party software and model licenses (FFmpeg LGPL v3, whisper.cpp, llama.cpp, sherpa-onnx, ONNX Runtime, etc.) are listed in `THIRD_PARTY_LICENSES.txt`, the `licenses\` folder, and the Technical Whitepaper.
- Support covers reproducible bug reports. Reply to your purchase receipt email or use the store support channel.
