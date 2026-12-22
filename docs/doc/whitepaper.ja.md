---
title: MarkdownReady-Doc 技術ホワイトペーパー
---

# MarkdownReady-Doc 技術ホワイトペーパー

**多形式ビジネス文書の構造認識変換・オフライン 12 カテゴリ＋ONNX NER 機密保護・ローカル MCP 連携を支える設計とセキュリティ**

<small>対象バージョン: v2.0.4.0 ・ 更新日: 2026-12-22<br>PDF 版は製品 ZIP 内の docs フォルダーに同梱しています。</small>

## 1. エグゼクティブサマリー

企業の業務知識は PDF・Word・Excel・PowerPoint・電子メール・ZIP アーカイブ・スキャン画像といった多様な形式に分散しています。これらを単にプレーンテキスト抽出して生成 AI（ChatGPT・Claude・NotebookLM 等）や社内 RAG に投入すると、**縦書き日本語やルビの崩れ**、**表構造の破壊**、**繰り返しヘッダー／フッターによるノイズ混入**、さらには **個人情報・社外秘の意図しないクラウド送信** という実務上の障壁が生じます。

**MarkdownReady-Doc（v2.0.4.0）** は、これらの課題を 100% ローカル処理で解決する Windows 64 ビット向けデスクトップ／CLI／ローカル MCP アプリケーションです。本ホワイトペーパーでは、ユーザー・情報システム部門・セキュリティ監査担当者が本製品の技術的信頼性を客観的に評価できるよう、モジュール構成、フォーマット別パーサーと 9 段階構造化パイプライン、ハイブリッド機密保護（ルール＋日本語辞書＋任意 ONNX NER＋送信前監査）、ネットワーク通信の実測監査、依存コンポーネント一覧、および設計上のトレードオフを、ソースコードとビルド成果物の検証結果に基づいて詳述します。

### 設計の 4 原則

1. **通常動作時ゼロ通信のローカル設計（Local-First）**：文書変換、Windows OCR、ルールベース機密マスク、ダウンロード済み ONNX NER 推論、送信前監査、AI 回答復元、ローカル MCP サーバーまで、外部ネットワーク通信やテレメトリを一切行いません。
2. **読み取り専用かつマクロ・スクリプト不実行（Passive Safe Parsing）**：入力ファイルは読み取り専用でのみ開き、Excel VBA マクロやメール内 JavaScript を実行せず、構造 XML／バイナリを直接解析します。
3. **AI / RAG 品質と損失検証（Verifiable Fidelity）**：PDFium C++ 高速抽出＋日本語縦書き・ルビ補正・9 段階構造化・疑似表検証・サイズ／トークン複合分割・テキスト保存率検証（`*_verification.json`）により、変換品質を定量化します。
4. **Human-in-the-Loop 機密保護（Layered Privacy）**：12 カテゴリ自動マスク・2,345 姓を含む日本語辞書・任意ローカル ONNX NER・2 パス文書内伝播・クラウド AI 安全モード・9 種残存リスク監査とプレビュー上での 1 クリック再マスク／解除を組み合わせ、実務で安心して使える多層防御を提供します。

## 2. システムアーキテクチャとモジュール構成

MarkdownReady-Doc は **CPython 3.13.15** と **Tkinter（Tcl/Tk 8.6.15）** を基盤とし、PyInstaller の `one-directory` 構成（GUI `MarkdownReady-Doc.exe`＋CLI `MarkdownReady-Doc-CLI.exe` が `_internal/` を共有）で配布されます。本体パッケージ `pdf_to_md/` は **48 Python モジュール** ＋ **25 ロケールモジュール（24 言語対応）** で構成され、**50 テストファイル（359 テスト関数）** により自動検証されています。

```text
MarkdownReady-Doc v2.0.4.0 (CPython 3.13.15 / PyInstaller one-dir / Win x64)
├── エントリポイント & UI / 連携層
│   ├── gui.py / i18n.py / suite_terms.py     24言語・Dark/Light 2テーマ・ライブ比較プレビュー・ダイアログ群
│   ├── cli.py                                9サブコマンド (convert/inspect/restore/tokens/mcp/ner-pack 等)
│   ├── mcp_server.py                         ローカル stdio MCP サーバー (JSON-RPC 2.0, プロトコル 2024-11-05)
│   └── quick_convert.py / win_context_menu.py / win_drop_target.py / win_shortcut.py
│                                             右クリック複数選択スプーラー(Mutex) / OLE IDropTarget / .lnk COM 解決
│
├── フォーマット別リーダー層（読取専用・マクロ不実行）
│   ├── converter.py                          マジックバイト優先判定・オーケストレーション・中断再開制御
│   ├── pdf_reader.py                         PDFium C++ (pypdfium2) + pypdf フォールバック・縦書き/ルビ補正・図復元
│   ├── docx_reader.py / xlsx_reader.py / pptx_reader.py   Office OOXML 直接解析 (マクロ不実行)
│   ├── eml_reader.py / msg_reader.py / email_body.py      独自 CFB/OLE2 .msg + LZFu/MELA/MEMA RTF + HTML→MD
│   ├── archive_reader.py                     ZIP 再帰展開 (Zip-Slip/256MB 爆弾対策・WinZip AES-128/192/256 復号)
│   └── text_reader.py / win_ocr.py           35種コード/字幕/CSV + Windows WinRT バッチ OCR
│
├── 構造化・出力・トークン最適化層
│   ├── structurer.py / table_formatter.py    9段階構造化パイプライン + 密度検証付き誤テーブル展開 (各 LRU 512)
│   ├── image_indexer.py / markdown_writer.py パンくず見出し・YAML Frontmatter・サイズ/トークン複合分割・原子書込
│   ├── combined_exporter.py / token_budget.py 結合ナレッジ出力 + AI モデル別トークン予算計算
│   └── integrity.py                          テキスト保存率検証 (*_verification.json)
│
└── プライバシー・PII/NER・信頼性管理層
    ├── redactor.py / pii_ja_data.py          12カテゴリ + チェックディジット + 日本語12辞書 + 2パス伝播 + 復元
    ├── ner_engine.py                         任意オフライン量子化 ONNX 日本語 NER + スパン精緻化
    ├── redaction_audit.py                    クラウドAI送信前の 9 種残存リスク監査 (ローカル専用)
    └── sanitizer.py / duplicate_manager.py / resume_manager.py / memory_manager.py / reporting.py
                                              パス無害化 / SQLite WAL 重複管理 / チェックポイント / 10ファイル毎メモリ回収
```

## 3. エンドツーエンド処理パイプライン詳細

### 3.1 入力解決とマジックバイト優先判定

- **仮想ファイル＆ショートカット解決**：`.lnk` は Windows COM `IShellLinkW` で実体を解決します。Outlook や Thunderbird からの直接ドラッグ＆ドロップは、`win_drop_target.py` の OLE `IDropTarget` が `CF_HDROP`・`FileGroupDescriptorW/A`・`IStream`・`IStorage` から仮想ファイルを抽出し、マジックバイトから拡張子を復元して `%TEMP%\markdownready_dropped_emails\` へ一時退避（7 日後自動清掃）します。
- **マジックバイト優先判定**：拡張子に依存せず、先頭署名（`%PDF-`、画像マジック、OLE2 `\xd0\xcf\x11\xe0...`、ZIP `PK\x03\x04` 内 `[Content_Types].xml`）を優先検査します。暗号化 Office は OLE2 署名＋OOXML 拡張子として明示検出し、誤って取り込まれた対応表 JSON は中身に `markdownready_redaction_map_v1` を含むか検査してリネーム済みでもブロックします。

### 3.2 フォーマット別解析エンジン

- **PDF（`pdf_reader.py`）**：高速な C++ **PDFium（`pypdfium2`）** で文字とバウンディングボックスを抽出し、空出力や英文スペース欠落（`sp_fast < 0.05` かつ `alpha_fast > 80`）を検知した場合のみ `pypdf` へ自動フォールバックします。
  - **縦書き・ルビ補正**：文字ボックス間の `dx` / `dy` 比率から縦書きを自動判定し、単文字改行の再結合、本体フォントサイズ 75% 未満かつオフセット外ルビの自動除去、縦書き括弧の回転補正を行います。
  - **画像重複排除と図スナップショット復元**：埋め込み画像を SHA-256 で重複排除し、48×48 px 以下の装飾アイコンを除外します。ページ内に図キャプション（`図` / `Fig.` 等）があるのに抽出画像が 0 件の場合は、PDFium で 144 DPI のページスナップショットを自動生成して図表の欠落を防ぎます。
  - **スキャン PDF バッチ OCR**：OCR 有効かつテキスト 15 文字未満のページを 144 DPI PNG 化し、PowerShell 1 プロセス起動によるバッチ実行で Windows WinRT OCR（`Windows.Media.Ocr.OcrEngine`）を呼び出し、CJK 文字間の不要な半角スペースを後処理除去します。
- **Office（`.docx` / `.xlsx` / `.pptx`）**：Word の `<w:txbxContent>` 回収時は `<mc:Fallback>` 重複描画を除外、Excel は `openpyxl(data_only=True)` で VBA マクロを実行せず計算値のみ読取（結合セル 10,000 セル上限・連続 500 空行打切り DoS ガード付き）、PowerPoint はグループ図形の再帰展開と発表者ノート抽出を行います。
- **メール（`.eml` / `.msg`）**：外部 COM（Outlook 本体）やサードパーティ `.msg` ライブラリに依存しない **独自読み取り専用 MS-CFB/OLE2 パーサー** を内蔵し、MS-OXRTFCP 圧縮 RTF（LZFu / MELA / MEMA、最大 64 MB）を展開して HTML 本文を復元します。`email_body.py` は ISO-2022-JP を優先した文字コード判定と、3 px 以下トラッキングピクセル・不可視 CSS（`display:none`, `font-size:0` 等）・`<script>` 除去を行います。
- **ZIP（`archive_reader.py`）**：最大ネスト深度 3・最大 200 ファイル・単体 64 MB・**累積 256 MB 共有バジェット**（ネスト ZIP 爆弾対策）および Zip-Slip パス検証を強制します。CP437 文字化けファイル名の多エンコーディング修復に加え、**WinZip AE-1/AE-2（AES-128/192/256）** の独自復号（PBKDF2-HMAC-SHA1 鍵導出＋`cryptography` AES カウンタ復号＋10 バイト HMAC-SHA1 認証＋CRC 検証）を実装しています。

### 3.3 9 段階構造化・複合分割・損失検証

- **`structurer.py`（9 段階・LRU 512）**：技術文書タイポ修復 → 図表キャプション空白修復 → 統計的ヘッダー／フッター／ページ番号除去 → Symbol フォント由来箇条書き正規化 → 多言語安全注記の `<details>` 折りたたみ → ハードウェア仕様表整形 → アウトライン見出し昇格＋CLI リファレンス整形 → GFM アラート（`> [!WARNING]` 等）化 → シェル／ログコードブロック自動検出。
- **`table_formatter.py`（LRU 512）**：疑似表検出に加え、文断片判定とデータ密度 `>= 0.30` 検証により誤変換テーブルを自動展開します。
- **サイズ＋トークン複合分割＆原子書込（`markdown_writer.py`）**：MB サイズ上限とトークン数上限（推計式 `int(CJK文字数 * 1.15 + 非CJK語数 * 1.3)`）を同時評価し、見出し／ページ境界優先で Part 分割します。書き込みは一時ファイル経由の `os.replace`（ウイルス対策ロック対策の最大 5 回バックオフリトライ付き）で原子確定します。
- **テキスト保存率検証（`integrity.py`）**：元抽出テキストと最終 Markdown の文字／単語保存率を算出し `*_verification.json` に記録します（`VERIFIED_LOSSLESS` 99.9% 以上かつ欠落 0 / `HIGH_FIDELITY` 95% 以上 / `WARNING` 未満）。

## 4. ハイブリッド機密保護・ONNX NER・ローカル MCP サーバー

### 4.1 多層機密検出と Human-in-the-Loop 監査

| 層 | モジュール | 内容・技術詳細 |
|---|---|---|
| **1. 検証付き 12 カテゴリルール** | `redactor.py` | クレジットカード（**Luhn**）、マイナンバー（**12 桁チェックディジット**）、法人番号（**13 桁チェックディジット**）、パスワード／API キー／PEM、メール、電話、IP、UNC／社内パス、銀行口座、住所、管理 ID 等を検出 |
| **2. 日本語 12 種固有辞書** | `pii_ja_data.py` | 47 都道府県、高頻度 2 文字以上姓 **2,345 件**、単独安全姓 107 件、1 文字曖昧姓 77 件、地名衝突姓 292 件、人名ストップワード 750 件（日英）、法人語幹／除外語 224 件、一般カタカナ外来語 333 件を内蔵し高精度と低誤爆を両立 |
| **3. 任意ローカル AI NER** | `ner_engine.py` | 量子化 ONNX 日本語 NER（既定 `ssl-jp/pii-ja-ner-onnx`）を `onnxruntime` (CPU) + `tokenizers` でオフライン推論。日本語助詞・役職・サブワード境界を補正する専用スパン精緻化アルゴリズムを適用（単体テスト 23 件） |
| **4. 2 パス文書内伝播** | `redactor.py` | パス 1 で敬称・文脈・NER により確定した人名・法人名（短縮名含む）を、パス 2 で文書内の呼び捨て・略称出現箇所へ漏れなく伝播 |
| **5. クラウド AI 安全モード** | `redactor.py` / `markdown_writer.py` | 出力ファイル名匿名化（`DOCUMENT_N.md`）、元ファイル名・パス除去、画像出力停止＋`[IMAGE_OMITTED]` 置換、URL 隠蔽、強伝播を一括適用 |
| **6. 送信前セーフティ監査** | `redaction_audit.py` | 変換後テキストから **9 種類の残存リスク**（未マスク画像、社内 URL/UNC、原ファイル名、高エントロピー文字列、人名／社名／カタカナ固有名詞／管理 ID 候補、金額表記）を重要度別にローカル検出。プレビューから 1 クリックで再マスク／除外／解除可能 |

評価基盤として 143 件の日本語ビジネス文書 PII 評価コーパス（`tests/fixtures/pii_eval_ja.jsonl`）と `tools/pii_benchmark.py` による継続的な Precision / Recall / F1 検証を実施しています。

### 4.2 ローカル stdio MCP サーバー（`mcp_server.py`）

- **プロトコル**：**JSON-RPC 2.0 over stdio**（プロトコルバージョン `2024-11-05`）。TCP/HTTP ポートを一切開かず、Claude Desktop・Cursor・VS Code 等のローカル子プロセスとして安全に通信します。
- **提供ツール（4 種）**：`list_documents`、`convert_document`（マスク・クラウド安全・OCR 対応）、`estimate_tokens`、`inspect_document`。
- **サンドボックス境界**：起動時の `--root` 許可ディレクトリ外へのアクセス（シンボリックリンク脱出を含む）を厳格に拒否し、ZIP パスワード等の機密をログ・レスポンスへ露出しません。

## 5. プライバシー・セキュリティ・ネットワーク挙動監査

全 48 Python モジュールに対してネットワーク API 呼び出しを網羅検証した結果は次の通りです。

| 動作・機能 | 外部通信 | 詳細 |
|---|---|---|
| 文書変換・Windows OCR・ルールマスク・取得済み NER 推論・プレビュー・送信前チェック・AI 回答復元・トークン分析・右クリック変換・MCP サーバー | **完全ゼロ（0 バイト）** | テレメトリ・利用統計・自動アップデートの通信は一切存在しません |
| ライセンス認証（Gumroad で販売する ZIP 製品版のみ。初回認証と約 30 日ごとの再確認） | あり（認証・再確認時のみ） | `mr_license.py` が Windows 標準の `curl.exe` で `https://api.gumroad.com/v2/licenses/verify` へ接続。文書の内容・ファイル名は送信しません（詳細は付録） |
| ローカル AI NER モデル取得（ユーザーが「📥 AIモデル取得」または `ner-pack --download` を実行した初回のみ） | あり（明示操作時のみ） | `ner_engine.py` が `urllib.request` で `https://huggingface.co/{model_id}/resolve/main/...` からモデルを取得し `%LOCALAPPDATA%\MarkdownReady-Doc\models\pii_ner\` へ配置 |
| Free 版のストア案内リンク（Free 版でユーザーが明示クリックしたときのみ） | あり（クリック時のみ） | `free_edition.py` が `ms-windows-store://search/?query=MarkdownReady-Doc` を OS へ渡すのみ |

※ `duplicate_manager.py` の `socket` インポートはローカルロックファイルへホスト名を記録する `socket.gethostname()` のみであり、ネットワーク通信は発生しません。

### 追加のセキュリティ・信頼性防御

- **CSV 数式インジェクション防御（`reporting.py`）**：出力レポート CSV セルの先頭が `=`・`+`・`-`・`@`・`\t`・`\r` の場合、シングルクォート `'` を前置して Excel での数式誤実行を防止します。
- **長時間バッチのメモリ管理（`memory_manager.py`）**：10 ファイルごとに LRU キャッシュ解放、`gc.collect()`×2、`msvcrt._heapmin()`、Win32 `SetProcessWorkingSetSize(-1, -1)` を実行してメモリ肥大を抑止します。
- **SQLite WAL 排他制御（`duplicate_manager.py`）**：64 ビット安全な Win32 `OpenProcess` / `GetExitCodeProcess` でロック所有 PID の生存確認を行い、異常終了後の残存ロックを安全に自動回復します。

## 6. 使用技術・依存コンポーネント・ライセンス一覧

ビルド成果物（`_internal/` および `pdf_to_md.spec`）から確認されたランタイムおよびサードパーティ依存コンポーネントは以下の通りです。

| コンポーネント | 確認済みバージョン | 用途 | ライセンス |
|---|---|---|---|
| Python (CPython) | `3.13.15` | ランタイム本体 | `PSF-2.0` |
| Tcl / Tk | `8.6.15` | Tkinter デスクトップ GUI ランタイム | `TCL` |
| PDFium (`pdfium.dll` / `pypdfium2`) | `151.0.7891.0` / `5.10.1` | 高速 PDF テキスト抽出・144 DPI レンダリング | `BSD-3-Clause` / `Apache-2.0` |
| ONNX Runtime (`onnxruntime.dll`) | `1.20.20241119.2` | ローカル AI NER 用 CPU 推論ランタイム | `MIT` |
| `cryptography` (+ `cffi`) | `50.0.2` | WinZip AES-128/192/256・PDF AES 復号 | `Apache-2.0` OR `BSD-3-Clause` |
| SQLite (`sqlite3.dll`) | `3.50.4.0` | 変換重複・状態管理 DB（WAL モード） | Public Domain |
| OpenSSL (`libcrypto-3` / `libssl-3`) | `3.0.21` | `hashlib` / 初回任意 NER ダウンロード HTTPS | `Apache-2.0` |
| `zlib` (`zlib1.dll`) | `1.3.1` | 圧縮・展開ランタイム | `zlib` |
| `pypdf` | `6.21.1` | PDF 構造メタデータ・フォールバック抽出 | `BSD-3-Clause` |
| `Pillow` (`PIL`) | `10.4.0` | 画像抽出・フィルタリング・プレビュー表示 | `MIT-CMU` |
| `python-docx` / `openpyxl` / `python-pptx` / `lxml` | `1.2.0` / `3.1.5` / `1.0.2` / `6.1.3` | Word / Excel / PowerPoint OOXML 解析 | `MIT` / `BSD-3-Clause` |
| `tokenizers` / `numpy` (+ OpenBLAS) | `0.23.3` / `2.5.4` | ローカル ONNX NER トークナイザ・テンソル演算 | `Apache-2.0` / `BSD-3-Clause` |
| `PyYAML` / `charset_normalizer` | `6.0.3` / `3.5.2` | YAML 処理・文字コード自動判定 | `MIT` |
| Windows OCR (`Windows.Media.Ocr`) | OS 標準 WinRT API | スキャン PDF・画像オフライン文字認識 | Windows OS コンポーネント |
| MSVC Runtime (`VCRUNTIME140` / `MSVCP140`) | `14.51.36247.0` | C/C++ ランタイム | Microsoft Redistributable |

!!! note

    ポータブル版 ZIP には、EXE と同じフォルダーに統合版の `THIRD_PARTY_NOTICES.txt` と、同梱コンポーネントごとのライセンス全文を収めた `licenses\` フォルダー（CPython・Tcl/Tk・PDFium・ONNX Runtime のサードパーティ表示を含む）を同梱しています。


## 7. ビルド・パッケージング・改ざん検証

- **ビルド自動化と起動高速化**：`build_exe.ps1`（PyInstaller `onedir`, `optimize=1`, `upx=False`、不要な Tcl/Tk データ約 750 ファイルを剪定し、OCR/NER を遅延インポート）により GUI＋CLI 2 EXE 共有のポータブル ZIP（約 63.3 MB・391 ファイル＋`.sha256`）をビルドし、`build_msix.ps1` で Windows SDK `makepri`/`makeappx` により Store 用 MSIX（約 65.0 MB・441 ファイル＋`.sha256`）を生成します。
- **コード署名**：ポータブル ZIP 版 EXE は現時点で **未署名** のため初回 SmartScreen 警告が表示されます（公開 SHA-256 ハッシュと照合可能）。Microsoft Store MSIX 版は Partner Center 経由で Microsoft により署名されます。
- **レジストリ**：通常利用では Windows レジストリへ書き込みません（ユーザーが「エクスプローラー右クリックメニュー登録」を明示実行した場合のみ `HKCU\Software\Classes\*\shell\MarkdownReadyConvert` 等へ登録し、解除時にクリーン削除します）。

## 8. 制約事項・設計上のトレードオフ・適用外スコープ

| 項目 | 仕様・制約 | 補足・推奨対応 |
|---|---|---|
| **対応 OS** | Windows 10 (1809+) / 11 x64 専用（ARM64 / macOS / Linux 非対応） | WinRT OCR・Win32 OLE/COM・Mutex スプーラー・x64 バイナリ前提のため |
| **旧 Office・暗号化 Office** | `.doc` / `.xls` / `.ppt` およびパスワード暗号化 `.docx` / `.xlsx` / `.pptx` 非対応 | 事前に復号または OOXML 形式へ保存し直してください |
| **自動マスクの限界** | ルール＋辞書＋軽量ローカル ONNX NER のハイブリッド | あらゆる文脈の固有名詞を 100% 自動検出することは理論上不可能なため、送信前セーフティチェック（Human-in-the-loop）による最終確認を推奨します |
| **トークン数の近似性** | 外部トークナイザ辞書（tiktoken 等）をモデル別に多数同梱せず、`CJK*1.15 + 非CJK語数*1.3` を採用 | 実トークン数に対して数%〜10%程度の誤差があり得るため UI 上で「推計」と明示しています |
| **Windows OCR 依存** | OS 導入済み WinRT OCR 言語パックに依存 | 対象言語の Windows 言語パック導入が必要です。手書き文字や極端な低解像度での精度は OS エンジン性能に依存します |
| **他領域フォーマット** | PST メールアーカイブ一括変換・動画／音声文字起こし・巨大圧縮ログの無展開 grep は対象外 | それぞれ兄弟製品の **MarkdownReady-Email**・**MarkdownReady-Media**・**MarkdownReady-Archive** をご利用ください |

## 付録: ライセンス認証（Gumroad で販売する ZIP 製品版のみ）

- Gumroad で購入した ZIP 製品版は、初回起動時にライセンスキーを入力して認証します。1 つのキーで使える PC は 2 台までです（セット商品のキーは PC 単位で数え、同じ PC で複数のアプリを認証しても 1 台です）。
- 通信するのは、認証の時と、その後およそ 30 日ごとの再確認の時だけです。送信先は `https://api.gumroad.com/v2/licenses/verify`、送る内容はライセンスキー・製品 ID・台数を数えるかどうかだけで、ファイルやその内容、ファイル名、利用状況は送りません。
- 再確認で通信できない時も、そのまま使い続けられます。返金・取り消しされたキーは、再確認で検出した次の起動から使えなくなります。
- 認証記録（ライセンスキー・ハッシュ化した PC の ID・改ざん検知用の署名）は `%LOCALAPPDATA%\MarkdownReady\Licenses\` に保存します。フォルダーを他の PC へコピーしても認証は引き継がれません。
- Microsoft Store 版・体験版・無料版は、この認証も通信も行いません。
