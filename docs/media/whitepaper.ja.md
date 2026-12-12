---
title: MarkdownReady-Media 技術ホワイトペーパー
---

# MarkdownReady-Media 技術ホワイトペーパー

**ローカル完結の音声認識・話者分離・スライド OCR・AI 要約を支えるアーキテクチャ、セキュリティ、依存技術と設計判断**

<small>対象バージョン: v1.6.1 ・ 更新日: 2026-12-09<br>PDF 版は製品 ZIP 内の docs フォルダーに同梱しています。</small>

## 1. エグゼクティブサマリー

MarkdownReady-Media は、会議録画・ウェビナー・講義動画・音声記録などの非構造化メディアを、AI ナレッジベース（RAG・ChatGPT・Claude・NotebookLM・Obsidian 等）および人間による監査・復習の双方に適した **Markdown（`.md`）** と **オフライン単一 HTML ビューア（`.html`）** へ変換する Windows 64 ビット向けデスクトップアプリケーションです。

本ホワイトペーパーは、購入検討者・企業の情報システム担当者・セキュリティ監査担当者が本製品の内部構成を透明に検証できるよう、使用言語・ランタイム・ネイティブエンジン・同梱 AI モデル・データフロー・ネットワーク通信の有無・機密情報保護機構・ライセンス構成・設計上の制約事項を、ソースコードおよび配布バイナリの実測に基づいて網羅的に公開するものです。

### 設計の 4 原則

1. **ローカル完結（Local-First by Default）**：音声抽出、音声認識、話者分離、スライド変化検出、文字認識（OCR）、ローカル LLM 要約までの全工程をユーザーの Windows PC 内で完結させます。既定構成では外部サーバーへ一切データを送信しません。
2. **原本非破壊（Non-Destructive Input）**：入力された動画・音声ファイルは読み取り専用でのみアクセスし、元ファイルへの書き換えは一切行いません。
3. **プロセス境界とカーネル保証（Defense in Depth）**：外部ネイティブエンジン（FFmpeg / whisper.cpp / llama.cpp）を子プロセス分離し、Win32 Job Object による異常終了時の自動回収、DPAPI による API キー暗号化、リダイレクト遮断などの多層防御を備えています。
4. **ハイブリッド AI と機密保護（Safe Hybrid Summarization）**：完全オフラインのローカル LLM を標準としつつ、任意でクラウド AI API を利用する際も動画・音声・画像は一切送信せず、テキストのみを「クラウド AI 安全モード」で送信前マスク・受信後復元する構成を既定としています。

## 2. システムアーキテクチャとモジュール構成

### 2.1 ランタイムとプロジェクト構造

MarkdownReady-Media は **C# / .NET 8（`net8.0-windows10.0.19041.0`）** と **WPF（Windows Presentation Foundation）** で構築された自己完結型（Self-Contained / ReadyToRun）の Windows x64 アプリケーションです。エンドユーザー PC に .NET ランタイム、FFmpeg、Python 等を事前導入する必要はありません。

ソリューション（`MarkdownReadyMedia.sln`）は、UI 層とドメイン・推論層を明確に分離した 2 プロジェクト構成です。

```text
MarkdownReady-Media (v1.6.1 / .NET 8.0.34 Self-Contained Win-x64)
├── MarkdownReady.App (WPF / MVVM デスクトップ UI)
│   ├── Views/          MainWindow.xaml, RestoreMaskDialog.xaml
│   ├── ViewModels/     MainViewModel, PipelineStepViewModel, QueueItemViewModel
│   ├── Services/       LocalizationService (24言語), BatchReportWriter
│   └── Themes/         SuiteDark / SuiteLight (DWM タイトルバー色同期)
│
└── MarkdownReady.Core (UI 非依存ドメイン・変換パイプライン)
    ├── Abstractions/   IMediaProcessor, ITranscriber, IOcrEngine, ISpeakerDiarizer, ISummarizer
    ├── Models/         ConversionModels, LanguageCatalog, SupportedMediaFormats (34形式)
    └── Services/       PipelineOrchestrator, FfmpegMediaProcessor, WhisperCppTranscriber,
                        SherpaOnnxSpeakerDiarizer, WindowsOcrEngine, LlamaServerSummarizer,
                        CloudApiSummarizer, MaskingSummarizer, SensitiveTextMasker,
                        MarkdownWriter, HtmlViewerWriter, ModelDownloadService,
                        SecretProtector, ChildProcessTracker, ProcessRunner,
                        SettingsStore, SummaryFailureClassifier
```

### 2.2 外部プロセス分離とインプロセス連携の使い分け

ネイティブ計算エンジンとの連携は、ライセンス順守・メモリ解放・安定性・進捗制御の観点から 2 方式を明確に使い分けています。

| コンポーネント | 連携方式 | 技術的選定理由・安全機構 |
|---|---|---|
| **FFmpeg / FFprobe** | 外部子プロセス（`ProcessRunner`） | LGPL v3 順守（プロセス境界による分離、ユーザーによるバイナリ差し替え可能）。`ProcessStartInfo.ArgumentList` のみを使用しシェルインジェクションを構造的に排除。標準出力／エラーは各 256 KiB リング上限で長尺処理時のメモリ膨張を防止 |
| **whisper.cpp** | 外部子プロセス（`ProcessRunner`） | Vulkan GPU 版と CPU 版の動的フォールバックおよびクラッシュ分離。処理完了と同時に OS レベルで VRAM / RAM を完全解放 |
| **llama.cpp（`llama-server`）** | ローカル一時 HTTP サーバー（`127.0.0.1` エフェメラルポート） | 1 回のモデルロードで複数チャンクを連続推論し、OpenAI 互換 JSON API 経由でプロンプト出力混入を防止。ループバック専用で外部 NIC へは一切バインドしない |
| **sherpa-onnx** | インプロセス P/Invoke（`org.k2fsa.sherpa.onnx` → `sherpa-onnx-c-api.dll` + `onnxruntime.dll`） | コールバックによるリアルタイム進捗取得と、キャンセル時の即時中断（コールバック戻り値 `1`）を実現 |
| **Windows OCR** | インプロセス WinRT API（`Windows.Media.Ocr.OcrEngine`） | OS 標準機能を利用するため追加バイナリ容量ゼロ。Windows 導入済み言語パックを活用 |
| **子プロセス管理** | Win32 Job Object P/Invoke（`kernel32.dll`） | `ChildProcessTracker` が `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` を設定。親アプリが強制終了・クラッシュした場合でも `ffmpeg` / `whisper-cli` / `llama-server` のゾンビ残存をカーネルレベルで防止 |
| **API キー保護** | Win32 DPAPI P/Invoke（`crypt32.dll`） | 外部暗号ライブラリ不要。`CryptProtectData`（CurrentUser スコープ、`CRYPTPROTECT_UI_FORBIDDEN`、アプリ固有エントロピー）とメモリゼロクリア（`CryptographicOperations.ZeroMemory`）で保護 |

## 3. エンドツーエンド処理パイプライン

`PipelineOrchestrator.RunAsync` は、1 ファイルごとに以下の 10 段階パイプラインを実行します。話者分離・スライド抽出・OCR・AI 要約のいずれかで例外が発生しても、完了済みの文字起こし結果は破棄せず警告付きで Markdown と HTML を保存する部分失敗耐性を備えています。

```text
[入力メディア (34形式・読取専用)]
   │
   ├─ 1. 準備・衝突回避 (ffprobe で再生時間・実映像ストリーム判定 / .markdownready-source 照合)
   ├─ 2. 音声抽出 (FFmpeg → 16 kHz / 16-bit signed LE / mono PCM WAV)
   ├─ 3. 音声認識 (whisper.cpp: Vulkan GPU → 失敗時 CPU 自動フォールバック)
   ├─ 4. 話者分離 [任意] (sherpa-onnx: pyannote 3.0 + 3D-Speaker CAM++, CPU, 1MB ストリーミング読込)
   ├─ 5. 一時 WAV 即時破棄 (長尺動画のディスク圧迫を防止)
   ├─ 6. スライド自動抽出 & OCR (FFmpeg 1fps シーン差分 → Windows OCR / 検出言語自動選択)
   ├─ 7. 出力マスク前段 [任意] (SensitiveTextMasker: 要約前に全文・OCR・タイトルを一括マスク)
   ├─ 8. AI 要約 [任意] (Local llama-server 階層 Map-Reduce / クラウド AI + 安全モード)
   ├─ 9. 出力マスク後段 [任意] (要約へ再適用・Redact 変換・対応表 JSON アトミック保存)
   └─10. 同期構造化出力 (UTF-8 Markdown + 自己完結オフライン HTML ビューア + 処理ログ)
```

### 3.1 音声認識と GPU / CPU 自動フォールバック

- **音声正規化**：`ffmpeg -y -i <input> -vn -acodec pcm_s16le -ar 16000 -ac 1 <temp>\audio_16k.wav` により、34 種の動画・音声形式を Whisper 入力規格へ統一します。
- **Vulkan GPU 優先と自動フォールバック**：`Vulkan GPU 高速化を優先` が ON かつ `%SystemRoot%\System32\vulkan-1.dll` が存在する場合、`tools\whisper-vulkan\whisper-cli.exe` で GPU 推論を試行します。デスクトップ GPU でのシェーダーストールを防ぐため `-nfa`（FlashAttention 無効化）を自動付与し、実行失敗時は CPU 版（`tools\whisper\whisper-cli.exe`、CPU 命令セット自動ディスパッチ）へシームレスにフォールバックします。
- **進捗と用語ヒント**：標準出力／標準エラーのタイムスタンプおよび `auto-detected language:` をリアルタイムに解析し、進捗バーと後段 OCR の自動言語選択に活用します。ユーザーが「固有名詞ヒント」を入力した場合のみ `--prompt` として渡します。

### 3.2 話者分離とセグメント照合アルゴリズム

- **省メモリ読み込み**：一時 WAV の `data` チャンクを 1 MB ブロック単位でストリーミング読込して float 配列へ正規化します（1 時間の音声あたり約 115 MB の中間バッファを削減）。
- **2 段 ONNX 推論（CPU）**：`pyannote-segmentation-3.0`（INT8 量子化）で発話区間を分割し、`3D-Speaker CAM++` で話者埋め込みベクトルを抽出、クラスタリング（話者数自動推定 `NumClusters = -1`、閾値 `0.50`、`MinDurationOn = 0.3s`、`MinDurationOff = 0.5s`）で話者 ID を割り当てます。
- **Whisper セグメントとの照合**：各発話区間と重複時間が最大となる話者を採用し、重複がない境界発話は 3.0 秒以内の最近傍話者で補完します。初出順に 1 起算のローカライズラベル（`話者1` / `Speaker 1` 等 10 言語）へ正規化します。

### 3.3 スライド抽出・Windows OCR・時系列同期

- **実映像ストリーム判定**：`ffprobe` の `stream_disposition=attached_pic` を確認し、カバーアート埋め込みの音声ファイルで誤ってスライド抽出が走ることを防ぎます。
- **1 fps シーン差分抽出**：`ffmpeg -vf fps=1,select='eq(n,0)+gt(scene,{threshold})',showinfo -fps_mode vfr slide_%03d.png` を採用しています。キーフレーム限定方式（`-skip_frame nokey`）で起きる短いスライドの取りこぼしや時刻遅延を防ぎつつ、冒頭フレーム（`eq(n,0)`）を必ず保持します。作業ディレクトリを出力先へ移すことで、パス中の `%` 文字による FFmpeg `image2` 誤解釈も回避しています。
- **Windows OCR 最適化**：OCR 言語が「自動」の場合、Whisper が検出した音声言語に一致する導入済み Windows OCR パックを自動選択します。解像度が `OcrEngine.MaxImageDimension`（通常 2,600 px）を超える画像は Fant 補間で自動縮小し、日中文字間の不要スペース除去と韓国語・欧文の単語間スペース保持を両立させています。
- **時系列同期**：各スライドの `pts_time` を基準に `[slide[i].Timestamp, slide[i+1].Timestamp)` 区間の発言を対応づけ、冒頭スライド前の発言は「冒頭」セクションへ配置します。

### 3.4 長尺対応 AI 要約パイプライン（階層的 Map-Reduce）

- **用語ヒント注入**：ユーザー入力の「固有名詞ヒント」と、スライド OCR テキストから正規表現抽出した技術用語（大文字略語・スネークケース・ケバブケース、上位 25 語）を結合（最大 40 語・600 文字）し、AI 要約のシステムプロンプトへ渡して専門用語の表記揺れを抑えます。
- **ローカル LLM（`LlamaServerSummarizer`）**：`llama-server.exe` を `127.0.0.1` の空きポートで一時起動し（コンテキスト長 `6144`、`--reasoning off`、Vulkan GPU → CPU 自動フォールバック）、`temperature=0.15` で事実重視の要約を生成します。長尺動画は「12 分単位」または「重み付き文字コスト上限 `10,500`（CJK 文字＝重み 2、英数字＝重み 1）」で分割してパート要約を行い、結果が収まらない場合は最大 6 パスの **階層的 Map-Reduce**（`ReduceHierarchicallyAsync`）で再帰統合するため、3〜5 時間超の録画でもコンテキスト溢れを起こしません。思考タグ（`<think>...</think>`、途中切断含む）は後処理で確実に除去します。
- **クラウド AI API（`CloudApiSummarizer`）**：OpenAI / Google Gemini / Anthropic Claude の公式 3 社は公式 HTTPS エンドポイントをコード上で固定し、`AllowAutoRedirect = false` でリダイレクト先への API キー漏洩を遮断しています。過渡エラー（HTTP 429 / 5xx / 529）は `Retry-After` 尊重または指数バックオフで最大 4 回自動リトライし、エラー応答本文に API キーが含まれた場合は `***` でマスクします。失敗原因は `SummaryFailureClassifier` が 11 種類に自動分類して提示します。

## 4. プライバシー・セキュリティ・ネットワーク通信監査

本製品の全 C# ソースコード（`src\**\*.cs`）に対し、`HttpClient`・`WebClient`・`Socket`・`TcpListener`・`http://`・`https://` の参照箇所を網羅監査した結果は次の通りです。

### 4.1 通信動作の全量一覧

| シナリオ | 外部通信 | 通信先・プロトコル | 送信されるデータ |
|---|---|---|---|
| アプリ起動・待機・画面操作 | **一切なし** | — | なし（テレメトリ・利用統計・自動アップデート確認・ライセンス認証サーバー通信は存在しません） |
| 既定のローカル変換（音声抽出・Whisper・話者分離・スライド OCR・ローカル LLM 要約） | **一切なし** | ローカル LLM 時のみ `127.0.0.1` ループバック通信 | 外部送信ゼロ |
| モデル自動取得（ユーザーが「モデルを取得」を押した場合のみ） | あり（明示操作時のみ） | `huggingface.co`（HTTPS 必須、`AllowAutoRedirect=false` で非 HTTPS へのリダイレクトを即拒否） | モデル取得 GET 要求のみ（`.part` 書込＋バイト長検証＋原子移動） |
| クラウド AI 要約／モデル一覧取得／接続テスト（設定でクラウドを選択した場合のみ） | あり（明示設定時のみ） | 選択した公式 API エンドポイント（またはユーザー指定の互換 API URL） | **文字起こしテキスト・スライド OCR テキスト・用語ヒントのみ**（動画・音声・スライド画像は一切送信しません） |
| 「APIキーを取得 ↗」リンク | あり（クリック時のみ） | 既定ブラウザで公式発行ページを開く | ブラウザ遷移のみ |

### 4.2 ローカルデータの保護と安全性

- **API キーの暗号化保存**：クラウド AI の API キーは `SecretProtector`（Win32 DPAPI `CryptProtectData`、CurrentUser スコープ、アプリ固有エントロピー）でプロバイダ別に暗号化して `%LOCALAPPDATA%\MarkdownReady-Media\settings.json` へ保存します。別ユーザーアカウントや別 PC へ設定ファイルをコピーしても復号できません。設定ファイル自体は一時ファイル経由のアトミック書き込みと `settings.json.bak` 自動バックアップで破損を防止します。
- **一時ファイルのライフサイクル**：作業領域は `%TEMP%\MarkdownReady-Media\<GUID>\` に分離し、大容量の一時 WAV は文字起こし・話者分離完了直後に即時削除、フォルダ全体も変換終了・キャンセル・例外時の `finally` ブロックで確実に破棄します。
- **出力パスの衝突回避とパス秘匿**：出力フォルダに隠しファイル `.markdownready-source` を配置し、同一ソース再変換は再利用、別ソースの同名衝突は `名前 (2)` へ自動採番します。出力マスク ON 時は元ファイルパス自体を残さず `sha256:<HEX>` ハッシュのみを記録します。
- **オフライン HTML ビューアの XSS / 汚染防御**：`HtmlViewerWriter` は全動的文字列を `WebUtility.HtmlEncode`、画像相対パスをセグメント単位 `Uri.EscapeDataString`、埋め込み JSON 内の `<` を `\u003c` へエスケープし、クライアント側 JavaScript でもプロトタイプ汚染キー（`__proto__` / `prototype`）を除外しています。外部 CDN・外部フォント・外部スクリプトへの参照はゼロです。

## 5. 機密情報マスクとクラウド AI 安全モードの仕組み

`SensitiveTextMasker` は、**出力マスク（ローカル成果物自体を保護）**と**クラウド AI 安全モード（既定 ON・送信前マスク＆受信後自動復元）**の両方で共通のルールエンジンを使用します。

### 5.1 検出カテゴリと適用優先順位

重複誤爆を避けるため、具体性の高いパターンから以下の順序で適用します。

| 優先順 | カテゴリ | プレースホルダー | 検出ロジックの特徴 |
|---|---|---|---|
| 1 | `SECRET` | `[SECRET_n]` | パスワード・API キー等の文脈キーワード周辺値、および主要トークン形式（`sk-`, `AKIA`, `gh[pousr]_`, `AIza`, `xox[baprs]-`, JWT `eyJ...`） |
| 2 | `EMAIL` | `[EMAIL_n]` | メールアドレス正規表現 |
| 3 | `CARD` | `[CARD_n]` | 13〜19 桁数字 ＋ **Luhn チェックサム検証** |
| 4 | `MYNUMBER` | `[MYNUMBER_n]` | 12 桁数字 ＋ **マイナンバー法準拠の重み付きモジュラス 11 検証** |
| 5 | `PHONE` | `[PHONE_n]` | 国際電話番号（`+`）および日本国内の固定／携帯電話 |
| 6 | `POSTAL` | `[POSTAL_n]` | `〒` 付き日本郵便番号 |
| 7 | `IP` | `[IP_n]` | IPv4（0〜255 各オクテット検証、先頭ゼロ除外によりバージョン表記の誤検出を低減） |
| 8 | `TERM` | `[TERM_n]` | カスタム辞書（大文字小文字無視・最長一致順。ASCII 英数字端には単語境界を自動付与し部分一致誤爆を防止、日本語・CJK は部分一致） |

- **除外リスト**：大文字小文字無視の完全一致で対象外にします。
- **2 段マスク保証**：出力マスク ON 時は AI 要約の**前**に文字起こし・話者ラベル・スライド OCR・タイトル・用語ヒントをマスクし、さらに AI 要約出力後にも再適用します。`伏せ字` 選択時は全プレースホルダーを不可逆な `[REDACTED]` へ一括置換し、対応表を生成しません。
- **スライド画像の保護**：既定 ON の「マスク時はスライド画像を出力しない」により、画像内に映り込んだ未マスク文字の書き出しを防ぎます（OCR は一時領域の画像から実行して破棄）。
- **耐性のあるローカル復元（`RestoreMaskDialog`）**：対応表 JSON（`markdownready_redaction_map_v1`、MarkdownReady-Doc / Archive の対応表とも互換）を読み込み、AI が返答時に付けがちな全角括弧 `［］`・Markdown エスケープ `\[`・内側スペースの揺れも許容しつつ、最長キー優先のシングルパス置換（`[IP_10]` と `[IP_1]` の衝突回避）で安全に復元します。

## 6. 使用技術・依存コンポーネント・AI モデル・ライセンス一覧（SBOM）

### 6.1 ランタイム・NuGet・ネイティブツール

| コンポーネント | 実測バージョン / ビルド | ライセンス | 用途・準拠形態 |
|---|---|---|---|
| .NET 8 Runtime / WPF (`Microsoft.NETCore.App` / `Microsoft.WindowsDesktop.App`) | `8.0.34` | MIT | 自己完結型アプリケーションランタイム |
| `org.k2fsa.sherpa.onnx`（`sherpa-onnx.dll`, `sherpa-onnx-c-api.dll`） | `2.0.2` | Apache-2.0 | オフライン話者分離エンジン |
| ONNX Runtime (`onnxruntime.dll`) | `1.28.2` | MIT | `sherpa-onnx` の CPU 推論バックエンド |
| FFmpeg / FFprobe（BtbN `win64-lgpl`） | `N-129046-g3a78197c4c-20261118` | **LGPL v3** | 音声抽出・動画解析・スライド抽出。`--enable-version3`（`--enable-gpl` 不在、x264/x265 等の GPL コンポーネント完全無効）。独立実行ファイルとしてプロセス分離・ユーザー差し替え可能 |
| `whisper.cpp`（CPU 版 `tools\whisper\`） | `v1.9.5` | MIT | 音声認識エンジン（9 種の CPU ISA 動的ディスパッチ DLL 同梱） |
| `whisper.cpp`（Vulkan GPU 版 `tools\whisper-vulkan\`） | `v1.9.5-dev` | MIT | Vulkan GPU 高速音声認識（単一バイナリ） |
| `llama.cpp`（`tools\llama-vulkan\llama-server.exe` 等） | `1.0.0-dev` (build `12532`, commit `08c252e22`) | MIT | ローカル LLM 要約サーバー（Vulkan GPU + 14 種の CPU ISA 動的ディスパッチ両対応） |
| LLVM OpenMP (`libomp.dll`) | OpenMP 5.0 | Apache-2.0 with LLVM Exception | `llama-server` 並列ランタイム |
| Microsoft Visual C++ Runtime (`vcruntime140*`, `msvcp140`, `vcomp140`) | `14.51.36247.0` | Microsoft Redistributable | VC++ 未導入環境・Store VM 互換のためアプリローカル同梱 |
| Windows OCR (`Windows.Media.Ocr`) | OS 標準 WinRT API | Windows OS コンポーネント | スライド文字認識（追加バイナリなし） |

### 6.2 AI モデル（同梱および任意取得）

| モデル | ファイル名 | サイズ | 提供形態 | ライセンス |
|---|---|---|---|---|
| Whisper Small（q5_1 量子化） | `models\ggml-small-q5_1.bin` | 181.28 MB | **初期同梱** | MIT |
| pyannote-segmentation-3.0（INT8 ONNX） | `models\diarization\model.int8.onnx` | 1.47 MB | **初期同梱** | MIT |
| 3D-Speaker CAM++（ONNX） | `models\diarization\3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx` | 26.97 MB | **初期同梱** | Apache-2.0 |
| Whisper Medium（q5_0 量子化） | `ggml-medium-q5_0.bin` | 約 514 MB | 任意（1 クリック取得 / 手動導入） | MIT |
| Whisper Large-v3-Turbo（q5_0 量子化） | `ggml-large-v3-turbo-q5_0.bin` | 約 547 MB | 任意（1 クリック取得 / 手動導入） | MIT |
| Qwen3-4B（Q4_K_M 量子化 GGUF） | `Qwen3-4B-Q4_K_M.gguf` | 約 2.3 GB | 任意（1 クリック取得 / 手動導入） | Apache-2.0 |

同梱の `THIRD_PARTY_LICENSES.txt` および `licenses\` フォルダー（`COPYING.LGPLv3.txt`、`COPYING.LGPLv2.1.txt`、`COPYING.GPLv3.txt`、`LICENSE-APACHE-2.0.txt`）にライセンス全文を収録しています。

## 7. ビルド・パッケージング・改ざん検証

- **ビルド衛生（Debug 情報の完全除去）**：`packaging\build-release.ps1` は `-p:DebugType=none -p:DebugSymbols=false -p:ContinuousIntegrationBuild=true` でコンパイルし、すべての `*.pdb` および `createdump.exe` を除去して開発環境のローカルパスを含めない構成としています。
- **配布パッケージとコード署名**：
  - **ポータブル ZIP（約 454 MB / 展開後約 860 MB・531 ファイル）**：未署名のため初回 SmartScreen 警告が表示されます。配布ページ公開の SHA-256 ハッシュと `Get-FileHash` で照合して完全性を検証できます。
  - **Microsoft Store MSIX（約 460 MB）**：`Savanna.MarkdownReady-Media`（`runFullTrust` + `internetClient`）。Partner Center 経由で Microsoft による署名が自動付与されます。
- **レジストリ**：ポータブル ZIP 版は Windows レジストリへ一切書き込みません。

## 8. 制約事項・設計上のトレードオフ・適用外スコープ

| 項目 | 設計上の仕様・制約 | 背景・推奨対応 |
|---|---|---|
| **対応環境** | Windows 10 (2004+) / 11 x64 専用（ARM64 / macOS / Linux 非対応） | WinRT OCR・Win32 Job Object・DPAPI・x64 AVX2/Vulkan バイナリを前提としているため |
| **GPU バックエンド** | Vulkan 専用（CUDA / TensorRT / DirectML 非対応）。話者分離は CPU 専用 | NVIDIA / AMD / Intel 内蔵 GPU を単一バイナリで広くサポートするため（非対応時は CPU 自動フォールバック） |
| **VAD（無音区間除去）** | Whisper CLI への独立 VAD 未統合 | 長い無音や雑音区間が多い録音ではハルシネーションや処理時間増が起きる場合があります |
| **出力形式** | Markdown（`.md`）＋オフライン HTML ビューア（`.html`）特化 | SRT / VTT / TXT / JSON 形式での書き出しには非対応 |
| **途中一時停止・CLI** | 単一ファイル処理の途中一時停止・再開、およびコマンドライン引数実行は非対応 | バッチキュー内の完了済みファイル自動スキップには対応しています |
| **スライド検出と OCR** | 1 fps ピクセル差分方式および Windows OS 導入済み OCR パックに依存 | 実写動画では感度を下げる、細かな文字追記は感度を上げるなど調整してください。対象言語の Windows 言語パック導入が必要です |
| **自動マスクの限界** | 正規表現＋チェックサム＋辞書ベースの補助機能 | 音声認識の誤変換語や文脈依存の機密情報は完全検出を保証できません。外部共有前に内容を確認してください |
| **配布サイズ** | ZIP 約 454 MB（展開後約 860 MB） | 事前導入不要・完全オフライン動作・LGPL 独立 FFmpeg 同梱・初期 AI モデル 3 種同梱とのトレードオフです |
| **ローカル LLM 要約品質と RAM** | 推奨 4B 量子化モデルは推論時に最大約 6 GB RAM を使用 | RAM 16 GB 推奨。より高度な要約が必要な場合はクラウド AI（安全モード ON）を選択できます |
| **URL ダウンロード非対応** | YouTube 等の URL からの直接取得（`yt-dlp` 等）は非搭載 | 著作権・利用規約順守およびオフライン安全設計のため、ローカルファイルのみを対象としています |

## 付録: ライセンス認証（Gumroad で販売する ZIP 製品版のみ）

- Gumroad で購入した ZIP 製品版は、初回起動時にライセンスキーを入力して認証します。1 つのキーで使える PC は 2 台までです（セット商品のキーは PC 単位で数え、同じ PC で複数のアプリを認証しても 1 台です）。
- 通信するのは、認証の時と、その後およそ 30 日ごとの再確認の時だけです。送信先は `https://api.gumroad.com/v2/licenses/verify`、送る内容はライセンスキー・製品 ID・台数を数えるかどうかだけで、ファイルやその内容、ファイル名、利用状況は送りません。
- 再確認で通信できない時も、そのまま使い続けられます。返金・取り消しされたキーは、再確認で検出した次の起動から使えなくなります。
- 認証記録（ライセンスキー・ハッシュ化した PC の ID・改ざん検知用の署名）は `%LOCALAPPDATA%\MarkdownReady\Licenses\` に保存します。フォルダーを他の PC へコピーしても認証は引き継がれません。
- Microsoft Store 版・体験版・無料版は、この認証も通信も行いません。
