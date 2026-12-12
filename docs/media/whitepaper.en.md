---
title: MarkdownReady-Media Technical Whitepaper
---

# MarkdownReady-Media Technical Whitepaper

**Architecture, security, local AI engines, dependencies, and engineering trade-offs behind offline video/audio-to-Markdown conversion**

<small>Version: v1.6.1 ・ Updated: 2026-12-09<br>A PDF edition ships in the docs folder of the product ZIP.</small>

## 1. Executive Summary

MarkdownReady-Media is a 64-bit Windows desktop application that transforms recorded meetings, webinars, lectures, and voice notes into **Markdown (`.md`)** and a self-contained **offline HTML viewer (`.html`)** optimized for both AI knowledge workflows (RAG, ChatGPT, Claude, NotebookLM, Obsidian) and human review.

This whitepaper gives prospective buyers, enterprise IT teams, and security reviewers a transparent, code-verified breakdown of the application's architecture, bundled binaries and AI models, exact network behavior, data protection mechanisms, open-source licenses, and engineering limitations.

### Core Design Principles

1. **Local-First by Default**: Audio extraction, speech transcription, speaker diarization, slide change detection, OCR, and local LLM summarization all run locally on the user's Windows PC with zero external network traffic in the default configuration.
2. **Non-Destructive Input**: Source media files are accessed read-only and never altered.
3. **Process Isolation & OS-Level Safeguards**: Native compute engines (FFmpeg, whisper.cpp, llama.cpp) run in isolated child processes managed by a Win32 Job Object for guaranteed cleanup, alongside Windows DPAPI encryption for optional cloud API keys and strict redirect blocking.
4. **Safe Hybrid AI Summarization**: Local LLM summarization is the default. When a user opts into a cloud AI API, video, audio, and slide images are never transmitted—only text is sent, wrapped by default in Cloud AI Safe mode (mask before send, restore locally).

## 2. System Architecture and Module Structure

### 2.1 Runtime and Project Layout

MarkdownReady-Media is built with **C# / .NET 8 (`net8.0-windows10.0.19041.0`)** and **WPF (Windows Presentation Foundation)** as a self-contained, ReadyToRun x64 Windows application (`Microsoft.NETCore.App` / `Microsoft.WindowsDesktop.App` 8.0.34). Users do not need to install .NET, FFmpeg, or Python separately.

The solution (`MarkdownReadyMedia.sln`) cleanly separates presentation from domain logic across two projects:

```text
MarkdownReady-Media (v1.6.1 / .NET 8.0.34 Self-Contained Win-x64)
├── MarkdownReady.App (WPF / MVVM Desktop UI)
│   ├── Views/          MainWindow.xaml, RestoreMaskDialog.xaml
│   ├── ViewModels/     MainViewModel, PipelineStepViewModel, QueueItemViewModel
│   ├── Services/       LocalizationService (24 languages), BatchReportWriter
│   └── Themes/         SuiteDark / SuiteLight (DWM titlebar synchronization)
│
└── MarkdownReady.Core (UI-independent domain & conversion pipeline)
    ├── Abstractions/   IMediaProcessor, ITranscriber, IOcrEngine, ISpeakerDiarizer, ISummarizer
    ├── Models/         ConversionModels, LanguageCatalog, SupportedMediaFormats (34 formats)
    └── Services/       PipelineOrchestrator, FfmpegMediaProcessor, WhisperCppTranscriber,
                        SherpaOnnxSpeakerDiarizer, WindowsOcrEngine, LlamaServerSummarizer,
                        CloudApiSummarizer, MaskingSummarizer, SensitiveTextMasker,
                        MarkdownWriter, HtmlViewerWriter, ModelDownloadService,
                        SecretProtector, ChildProcessTracker, ProcessRunner,
                        SettingsStore, SummaryFailureClassifier
```

### 2.2 Native Integration Strategy: Subprocess Isolation vs. In-Process APIs

| Component | Integration | Engineering Rationale & Safeguards |
|---|---|---|
| **FFmpeg / FFprobe** | External subprocess (`ProcessRunner`) | Maintains clean LGPL v3 process boundary and lets users swap binaries. Uses `ProcessStartInfo.ArgumentList` exclusively (zero shell injection risk) with 256 KiB ring buffers on stdout/stderr to prevent memory growth on long recordings |
| **whisper.cpp** | External subprocess (`ProcessRunner`) | Enables seamless Vulkan GPU → CPU fallback, isolates native crashes, and guarantees immediate OS-level VRAM/RAM reclamation on exit |
| **llama.cpp (`llama-server`)** | Ephemeral loopback HTTP server (`127.0.0.1`) | Loads the GGUF model once across multi-chunk summarization while using structured OpenAI-compatible JSON responses (avoiding CLI stdout prompt contamination). Binds strictly to loopback, never `0.0.0.0` |
| **sherpa-onnx** | In-process P/Invoke (`org.k2fsa.sherpa.onnx` → `sherpa-onnx-c-api.dll` + `onnxruntime.dll`) | Provides real-time progress callbacks and immediate cancellation interruption (returning `1` from the callback) |
| **Windows OCR** | In-process WinRT API (`Windows.Media.Ocr.OcrEngine`) | Zero extra binary footprint; leverages Windows-installed OCR language packs |
| **Child process lifecycle** | Win32 Job Object P/Invoke (`kernel32.dll`) | `ChildProcessTracker` sets `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` so `ffmpeg`, `whisper-cli`, and `llama-server` can never linger as orphan processes even if the host crashes or is force-killed |
| **API key protection** | Win32 DPAPI P/Invoke (`crypt32.dll`) | Zero external crypto dependencies; uses `CryptProtectData` (CurrentUser scope, `CRYPTPROTECT_UI_FORBIDDEN`, app-specific entropy) plus explicit `CryptographicOperations.ZeroMemory` clearing |

## 3. End-to-End Processing Pipeline

`PipelineOrchestrator.RunAsync` runs a 10-stage pipeline per media file with partial-failure resilience: if diarization, slide extraction, OCR, or AI summarization fails, completed transcripts are preserved and written to Markdown and HTML with clear warnings.

```text
[Source Media (34 formats, read-only)]
   │
   ├─ 1. Prepare & collision check (ffprobe duration & real-video check / .markdownready-source)
   ├─ 2. Audio extraction (FFmpeg → 16 kHz / 16-bit signed LE / mono PCM WAV)
   ├─ 3. Speech transcription (whisper.cpp: Vulkan GPU → automatic CPU fallback)
   ├─ 4. Speaker diarization [optional] (sherpa-onnx: pyannote 3.0 + 3D-Speaker CAM++, CPU, 1 MB streaming read)
   ├─ 5. Immediate temp WAV deletion (prevents disk bloat on multi-hour recordings)
   ├─ 6. Slide extraction & OCR (FFmpeg 1 fps scene diff → Windows OCR with auto language matching)
   ├─ 7. Pre-summary output masking [optional] (SensitiveTextMasker across transcript, OCR, titles)
   ├─ 8. AI summarization [optional] (Local llama-server hierarchical Map-Reduce / Cloud AI + Safe mode)
   ├─ 9. Post-summary masking finalization [optional] (re-mask summary, Redact pass, atomic map JSON)
   └─10. Synchronized outputs (UTF-8 Markdown + self-contained offline HTML viewer + processing log)
```

### 3.1 Transcription and Vulkan GPU / CPU Fallback

- **Audio normalization**: `ffmpeg -y -i <input> -vn -acodec pcm_s16le -ar 16000 -ac 1 <temp>\audio_16k.wav` normalizes all 34 video/audio formats into Whisper's native format.
- **Vulkan-first with automatic fallback**: When Vulkan acceleration is enabled and `%SystemRoot%\System32\vulkan-1.dll` is present, `tools\whisper-vulkan\whisper-cli.exe` runs with `-nfa` (disabling FlashAttention to avoid shader stalls on desktop GPUs). Any failure automatically retries on `tools\whisper\whisper-cli.exe` (CPU multi-ISA dynamic dispatch).
- **Progress & terminology hints**: Timestamps and `auto-detected language:` lines are parsed live from output streams. User-provided terminology hints are supplied via `--prompt`.

### 3.2 Offline Speaker Diarization

- **Streaming WAV reader**: Reads the RIFF/WAVE `data` chunk in 1 MB blocks directly into normalized floats, avoiding an ~115 MB/hour intermediate byte-array copy.
- **Two-stage ONNX CPU pipeline**: `pyannote-segmentation-3.0` (INT8 ONNX) detects speech turns and `3D-Speaker CAM++` extracts speaker embeddings, clustered with automatic speaker-count estimation (`NumClusters = -1`, threshold `0.50`, `MinDurationOn = 0.3s`, `MinDurationOff = 0.5s`).
- **Alignment**: Each Whisper segment is assigned the speaker with maximum temporal overlap (falling back to the nearest speaker within 3.0 seconds), then numbered sequentially by first appearance in the selected output language.

### 3.3 Slide Extraction, Windows OCR, and Time Alignment

- **Real video detection**: `ffprobe` inspects `stream_disposition=attached_pic` so audio files carrying embedded cover art skip slide processing cleanly.
- **1 fps scene-difference extraction**: Uses `-vf fps=1,select='eq(n,0)+gt(scene,{threshold})',showinfo -fps_mode vfr slide_%03d.png`. Unlike keyframe-only skipping (`-skip_frame nokey`), 1 fps sampling prevents missed short slides and timestamp drift while always capturing the opening frame (`eq(n,0)`). Setting the working directory to the slide folder avoids FFmpeg `image2` misinterpreting `%` characters in parent folder names.
- **Adaptive Windows OCR**: In `Auto` mode, the engine picks an installed Windows OCR pack matching Whisper's detected audio language. Images exceeding `OcrEngine.MaxImageDimension` (~2,600 px) are downscaled using Fant interpolation. Post-processing removes spurious spaces inserted by Windows OCR between CJK ideographs while preserving spaces for Korean Hangul and Latin words.
- **Timeline synchronization**: Spoken segments inside `[slide[i].Timestamp, slide[i+1].Timestamp)` are grouped under each slide, with pre-first-slide speech placed in an opening section.

### 3.4 Long-Recording AI Summarization (Hierarchical Map-Reduce)

- **Terminology injection**: Combines user-supplied terminology hints with the top 25 technical identifiers extracted via regex from slide OCR (acronyms, `snake_case`, `kebab-case`; capped at 40 terms / 600 chars) and passes them in the summarization system prompt.
- **Local LLM (`LlamaServerSummarizer`)**: Launches `llama-server.exe` on an ephemeral `127.0.0.1` port (`-c 6144`, `--reasoning off`, Vulkan GPU with CPU fallback) with low temperature (`0.15`) for factual consistency. Long transcripts are chunked by 12-minute windows or a weighted character budget of `10,500` (CJK = weight 2, ASCII = weight 1) and merged via up to 6 passes of **Hierarchical Map-Reduce** (`ReduceHierarchicallyAsync`), preventing context overflow even on 3–5+ hour recordings. Any `<think>...</think>` reasoning tags (including truncated ones) are stripped before output.
- **Cloud AI API (`CloudApiSummarizer`)**: Locks OpenAI, Google Gemini, and Anthropic Claude to their official HTTPS endpoints with `AllowAutoRedirect = false` (preventing credential leakage via redirects). Automatically retries transient errors (HTTP 429 / 5xx / 529) up to 4 times honoring `Retry-After` or exponential backoff, redacts echoed API keys from error bodies, and classifies failures into 11 actionable diagnostic categories via `SummaryFailureClassifier`.

## 4. Privacy, Security, and Network Audit

Every C# source file under `src\` was audited for `HttpClient`, `WebClient`, `Socket`, `TcpListener`, `http://`, and `https://` usage.

### 4.1 Complete Network Activity Inventory

| Scenario | External Network | Destination / Protocol | Data Sent |
|---|---|---|---|
| Launch, idle, UI actions | **None** | — | None (no telemetry, analytics, update checks, or license server calls exist in the codebase) |
| Default local conversion (FFmpeg, Whisper, diarization, OCR, Local LLM) | **None** | Loopback `127.0.0.1` only when Local LLM runs | Zero external traffic |
| Model download (only when user clicks Download) | Explicit opt-in | `huggingface.co` (HTTPS enforced; `AllowAutoRedirect=false` rejects any non-HTTPS redirect) | Model GET request only (`.part` write + byte-length verification + atomic rename) |
| Cloud AI summary / Fetch Models / Test Connection (only when cloud provider selected) | Explicit opt-in | Selected official API endpoint (or user-configured OpenAI-compatible URL) | **Transcript text, slide OCR text, and terminology hints only** (video, audio, and slide images are never sent) |
| "Get API key ↗" link | On click only | Default web browser | Opens provider's API key page |

### 4.2 Local Data Protection and HTML Safety

- **DPAPI-encrypted API keys**: Cloud API keys are encrypted per provider via Windows DPAPI (`CurrentUser`, app-specific entropy) inside `%LOCALAPPDATA%\MarkdownReady-Media\settings.json`. Settings writes are atomic with an automatic `settings.json.bak` backup.
- **Temporary workspace hygiene**: Working files live in `%TEMP%\MarkdownReady-Media\<GUID>\`; temporary WAV files are deleted immediately after transcription/diarization, and the entire temp folder is removed in a `finally` block on completion, cancellation, or error.
- **Collision handling & source path privacy**: A hidden `.markdownready-source` marker prevents different source files with identical names from overwriting each other (`Name (2)`). When output masking is enabled, the marker stores only a `sha256:` digest rather than the raw source path.
- **Offline HTML viewer hardening**: `HtmlViewerWriter` applies `WebUtility.HtmlEncode` to all dynamic text, per-segment `Uri.EscapeDataString` to relative paths, `\u003c` escaping inside embedded JSON, and prototype-pollution guards (`__proto__` / `prototype` filtering) in client-side scripts. Zero external CDNs, fonts, or scripts are referenced.

## 5. Sensitive Data Masking and Cloud AI Safe Mode

`SensitiveTextMasker` powers both **Output Masking** (scrubbing saved Markdown/HTML) and **Cloud AI Safe Mode** (default ON for cloud summarization: masks before sending, restores locally after receiving).

### 5.1 Detection Order and Verification Rules

| Priority | Category | Placeholder | Detection Highlights |
|---|---|---|---|
| 1 | `SECRET` | `[SECRET_n]` | Context-labeled passwords/secrets plus common token formats (`sk-`, `AKIA`, `gh[pousr]_`, `AIza`, `xox[baprs]-`, JWT `eyJ...`) |
| 2 | `EMAIL` | `[EMAIL_n]` | Email address pattern |
| 3 | `CARD` | `[CARD_n]` | 13–19 digit sequences validated with the **Luhn checksum** |
| 4 | `MYNUMBER` | `[MYNUMBER_n]` | 12-digit sequences validated with Japan's **weighted modulus-11 check digit** |
| 5 | `PHONE` | `[PHONE_n]` | International (`+`) and Japanese domestic numbers |
| 6 | `POSTAL` | `[POSTAL_n]` | Japanese `〒` postal codes |
| 7 | `IP` | `[IP_n]` | Validated IPv4 octets (0–255; rejects leading-zero forms to reduce version-string false positives) |
| 8 | `TERM` | `[TERM_n]` | Custom dictionary (case-insensitive, longest-first; ASCII edges use word boundaries to prevent partial-word false matches, CJK uses substring match) |

- **Two-stage masking**: When output masking is enabled, masking runs **before** AI summarization and again on the returned summary so placeholder numbering remains consistent end-to-end. In **Redact** mode, all placeholders collapse irreversibly to `[REDACTED]` and no mapping file is saved.
- **Slide image exclusion**: Enabled by default under masking so unmasked text inside slide PNGs is never written to the output folder (OCR still runs on temporary images that are immediately discarded).
- **Resilient local restoration (`RestoreMaskDialog`)**: Loads `markdownready_redaction_map_v1` JSON (compatible across MarkdownReady Media, Doc, and Archive) and performs single-pass longest-key-first replacement tolerant of LLM formatting variations (full-width brackets, Markdown-escaped brackets, inner spaces).

## 6. Technology Stack, Dependencies, AI Models, and Licenses (SBOM)

### 6.1 Runtime, NuGet, and Native Tools

| Component | Verified Version / Build | License | Role & Compliance |
|---|---|---|---|
| .NET 8 Runtime / WPF (`Microsoft.NETCore.App` / `Microsoft.WindowsDesktop.App`) | `8.0.34` | MIT | Self-contained desktop runtime |
| `org.k2fsa.sherpa.onnx` (`sherpa-onnx.dll`, `sherpa-onnx-c-api.dll`) | `2.0.2` | Apache-2.0 | Offline speaker diarization |
| ONNX Runtime (`onnxruntime.dll`) | `1.28.2` | MIT | CPU inference runtime for `sherpa-onnx` |
| FFmpeg / FFprobe (BtbN `win64-lgpl`) | `N-129046-g3a78197c4c-20261118` | **LGPL v3** | Audio/slide extraction & probing. Built with `--enable-version3` and zero GPL features (`--enable-gpl` absent; x264/x265 etc. disabled). Runs as an isolated replaceable executable |
| `whisper.cpp` (CPU `tools\whisper\`) | `v1.9.5` | MIT | Speech recognition (9 dynamic CPU-ISA `ggml-cpu-*.dll` variants) |
| `whisper.cpp` (Vulkan GPU `tools\whisper-vulkan\`) | `v1.9.5-dev` | MIT | Vulkan GPU speech recognition |
| `llama.cpp` (`tools\llama-vulkan\llama-server.exe` etc.) | `1.0.0-dev` (build `12532`, commit `08c252e22`) | MIT | Local LLM server (Vulkan GPU + 14 dynamic CPU-ISA backends) |
| LLVM OpenMP (`libomp.dll`) | OpenMP 5.0 | Apache-2.0 with LLVM Exception | OpenMP runtime for `llama-server` |
| Microsoft Visual C++ Runtime (`vcruntime140*`, `msvcp140`, `vcomp140`) | `14.51.36247.0` | Microsoft Redistributable | App-local VC++ runtime for clean Windows / Store environments |
| Windows OCR (`Windows.Media.Ocr`) | OS WinRT API | Windows OS component | Slide text extraction (zero extra binary size) |

### 6.2 AI Models (Bundled and Optional)

| Model | File | Size | Availability | License |
|---|---|---|---|---|
| Whisper Small (q5_1 quantized) | `models\ggml-small-q5_1.bin` | 181.28 MB | **Bundled** | MIT |
| pyannote-segmentation-3.0 (INT8 ONNX) | `models\diarization\model.int8.onnx` | 1.47 MB | **Bundled** | MIT |
| 3D-Speaker CAM++ (ONNX) | `models\diarization\3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx` | 26.97 MB | **Bundled** | Apache-2.0 |
| Whisper Medium (q5_0 quantized) | `ggml-medium-q5_0.bin` | ~514 MB | Optional (one-click / manual import) | MIT |
| Whisper Large-v3-Turbo (q5_0 quantized) | `ggml-large-v3-turbo-q5_0.bin` | ~547 MB | Optional (one-click / manual import) | MIT |
| Qwen3-4B (Q4_K_M GGUF) | `Qwen3-4B-Q4_K_M.gguf` | ~2.3 GB | Optional (one-click / manual import) | Apache-2.0 |

Full license texts are bundled in `THIRD_PARTY_LICENSES.txt` and `licenses\` (`COPYING.LGPLv3.txt`, `COPYING.LGPLv2.1.txt`, `COPYING.GPLv3.txt`, `LICENSE-APACHE-2.0.txt`).

## 7. Build, Packaging, and Integrity Verification

- **Clean release builds**: `packaging\build-release.ps1` compiles with `-p:DebugType=none -p:DebugSymbols=false -p:ContinuousIntegrationBuild=true` and strips all `*.pdb` files and `createdump.exe`, ensuring no developer machine paths appear in distributed binaries.
- **Distribution & signing**:
  - **Portable ZIP (~454 MB / ~860 MB extracted, 531 files)**: Unsigned; triggers SmartScreen on first launch. Verify integrity via `Get-FileHash` against the published SHA-256 checksum.
  - **Microsoft Store MSIX (~460 MB)**: `Savanna.MarkdownReady-Media` (`runFullTrust` + `internetClient`), automatically signed by Microsoft upon Store publication.
- **Registry footprint**: The portable ZIP edition writes nothing to the Windows Registry.

## 8. Limitations, Trade-offs, and Out of Scope

| Area | Constraint / Trade-off | Rationale & Guidance |
|---|---|---|
| **Platform** | Windows 10 (2004+) / 11 x64 only (no ARM64, macOS, or Linux) | Relies on WinRT OCR, Win32 Job Objects, DPAPI, and x64 AVX2/Vulkan binaries |
| **GPU backends** | Vulkan only (no CUDA, TensorRT, or DirectML); diarization is CPU-only | Broad single-binary support across NVIDIA, AMD, and Intel GPUs with automatic CPU fallback |
| **Standalone VAD** | No standalone VAD filter enabled in Whisper CLI | Extended silence or heavy background noise may increase runtime or cause Whisper hallucinations |
| **Output formats** | Focused on Markdown (`.md`) and offline HTML viewer (`.html`) | Does not export standalone SRT, VTT, TXT, or JSON transcripts |
| **Pause/resume & CLI** | No mid-file pause/resume or CLI execution mode | Batch queues automatically skip already completed items on re-run |
| **Slide detection & OCR** | 1 fps pixel-difference detection and Windows-installed OCR packs | Adjust sensitivity for live video vs. subtle text edits; install Windows language packs for target OCR languages |
| **Masking limits** | Pattern, checksum, and dictionary based | Best-effort safeguard; cannot catch ASR-misspelled names or purely contextual secrets. Human review remains essential |
| **Package footprint** | ~454 MB ZIP (~860 MB extracted) | Deliberate trade-off for zero prerequisites, offline-out-of-the-box models, and LGPL-replaceable FFmpeg binaries |
| **Local LLM quality vs. RAM** | Recommended 4B GGUF uses up to ~6 GB RAM during inference | 16 GB RAM recommended; optional cloud AI with Safe Mode is available for higher-complexity summaries |
| **No URL downloading** | Does not bundle `yt-dlp` or download online streams | Keeps the app strictly local-file-only for copyright compliance and offline predictability |

## Appendix: License activation (Gumroad ZIP edition only)

- The ZIP edition sold on Gumroad asks for its license key on first launch. One key can be used on up to 2 PCs (a suite/bundle key is counted per PC: activating several apps on the same PC counts as one).
- The app goes online only to activate and to re-check the license about every 30 days. It calls `https://api.gumroad.com/v2/licenses/verify` and sends only the license key, the product ID and whether to count this PC — never your files, their content, file names or usage data.
- If the re-check cannot connect, the app keeps working. A refunded or revoked key stops working from the next launch after the re-check detects it.
- The activation record (license key, hashed PC ID and a tamper-detection signature) is stored in `%LOCALAPPDATA%\MarkdownReady\Licenses\`. Copying the app folder to another PC does not carry the activation over.
- The Microsoft Store, Trial and Free editions never perform this activation or any related network access.
