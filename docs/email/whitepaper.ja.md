---
title: MarkdownReady-Email 技術ホワイトペーパー
---

# MarkdownReady-Email 技術ホワイトペーパー

**完全オフラインのメール構造化・5 層匿名化・原本非破壊・完全会計照合を支えるアーキテクチャと検証可能なセキュリティ設計**

<small>対象バージョン: v3.5.5 ・ 更新日: 2026-12-22<br>PDF 版は製品 ZIP 内の docs フォルダーに同梱しています。</small>

## 1. エグゼクティブサマリー

企業の業務履歴、意思決定の経緯、顧客対応、技術トラブルの解決知見の大半は、Microsoft Outlook の `.pst` / `.ost` / `.msg` や Thunderbird の `.mbox` / `.eml` の中に閉じたまま蓄積されています。しかし、これらのメールアーカイブを生のまま生成 AI（ChatGPT・Claude・Copilot・NotebookLM 等）や社内 RAG へ投入すると、**機密・個人情報の流出リスク**、**HTML 装飾・多重引用・繰り返し署名によるトークン浪費**、そして**「1 通 1 ファイル」の過度な断片化による文脈崩壊**という 3 つの壁に直面します。

**MarkdownReady-Email（v3.5.5）** は、これらの課題を根本から解決するために設計された Windows 11 64 ビット向けデスクトップ／CLI アプリケーションです。本ホワイトペーパーは、エンドユーザー・情報システム部門・セキュリティ監査担当者が本製品の技術的信頼性を客観的に評価できるよう、アーキテクチャ、採用技術と独自実装、オフライン動作の 3 重証明、5 層匿名化と Upload Readiness Gate、データ完全性保証、SBOM・LGPL 準拠、および設計上の制約事項を、ソースコードとビルド成果物の実測に基づいて網羅的に公開します。

### 設計の 4 原則

1. **検証可能な完全オフライン（Verifiable Zero-Network Execution）**：ソースコード・AST 静的監査・配布バイナリからの SSL/HTTP スタック物理除去・MSIX マニフェスト（`internetClient` 権限なし）の 3 重構造により、実行時外部通信が存在しないことを技術的に証明します。
2. **原本非破壊と 1 件単位の完全照合（Strict Immutability & Accounting）**：すべての入力アーカイブを読み取り専用で開き、変換前後の SHA-256 一致と `unexplained_diff == 0` の会計式でデータの欠落・改変がないことを保証します。
3. **AI 最適化構造化と集約の科学（AI-Native Structuring）**：検証済み重複引用の除去、技術情報を保護した署名・免責文整理、Safe Links 復元、HTML 表の 4 段階構造変換、境界非破壊の 2 MiB 分割により、トークン効率と検索精度（RAG 品質）を最大化します。
4. **ゼロ平文ボルトによる 5 層匿名化（Cloud AI Safe Mode）**：ルール・文脈学習・同梱オフライン INT8 ONNX NER モデル・一方向 HMAC-SHA256 仮名ボルト・変換後ゲート再スキャンの 5 層で、クラウド AI 投入前の漏洩リスクを多層的に低減します。

## 2. システムアーキテクチャとモジュール構成

### 2.1 ランタイムとパッケージ全体像

MarkdownReady-Email は **CPython 3.13.15** と標準 **Tkinter（Tcl/Tk 8.6）** を基盤とし、PyInstaller 6.22.3 の `one-directory` 構成（`_internal/`）で配布されます。本体パッケージ `pst_to_md/` は **56 モジュール（約 66,500 行）** で構成され、66 テストファイル（624 テスト関数）および 103 ケースの PII 評価コーパスによる自動検証で品質を維持しています。

GUI には外部フレームワーク（Qt / Electron 等）を使用せず、軽量な Tkinter と Canvas ベクターアイコン描画（Windows Tk GDI の絵文字フォント探索ボトルネックを回避）を採用しました。変換エンジン・NER ランタイム・OLE ドロップ登録を遅延ロードすることで高速起動を実現し、Per-Monitor DPI Awareness v2、DWM ダークタイトルバー同期、24 言語 UI、Dark / Light 2 テーマを備えています。

```text
MarkdownReady-Email v3.5.5 (CPython 3.13.15 / PyInstaller one-dir / Win11 x64)
├── エントリポイント & UI 層
│   ├── MarkdownReady-Email.exe      GUI (gui.py, win_drop_target.py, i18n.py [24言語])
│   └── MarkdownReady-Email-CLI.exe  CLI (cli.py: inspect / convert / clean-md / gui / diagnostics)
│
├── 入力・バイナリ抽出層（読取専用）
│   ├── pst_header.py / reader.py    PST/OST ヘッダー検証 + libpff-python (pypff, LGPL)
│   ├── msg_reader.py                純 Python OLE2/CFBF + LZFu 圧縮 RTF + RFC 5322 EML
│   └── mbox_reader.py               ストリーミング MBOX + Thunderbird URI/.msf 解決
│
├── 構造化・ノイズ除去・HTML 原本層
│   ├── mime_decode.py / headers.py  多候補文字コードスコアリング（ISO-2022-JP 0x1B 保護）
│   ├── html_dom.py / html_table_converter.py   標準 HTMLParser DOM + 表 4 段階フォールバック
│   ├── body.py / image_classifier.py           Safe Links 復元 + 画像 5 分類 (純 Python)
│   ├── quote_dedup.py / body_cleanup.py        検証ベース重複引用除去 + 技術情報保護署名整理
│   └── html_archive.py              自己完結オフライン HTML 原本 (_original.html) + CSP
│
├── 5 層機密検出・クラウド AI 安全モード層
│   ├── security_detection.py (L1)   認証情報・API キー・PEM・エントロピー検出
│   ├── pii_rules.py (L2)            構造化 PII（Luhn / マイナンバー検証 / 住所 / IP 等）
│   ├── entity_context.py (L3)       ヘッダー参加者学習 + カスタム辞書 + 技術用語ホワイトリスト
│   ├── ner_engine.py (L4)           同梱オフライン INT8 ONNX NER + SHA-256 検証 + LRU キャッシュ
│   ├── pseudonymizer.py (L5a)       スパン衝突クリッピング + ゼロ平文 HMAC-SHA256 ボルト
│   └── upload_readiness.py (L5b)    変換後出力フォルダ再スキャンゲート (READY/REVIEW/BLOCKED)
│
└── 結合・分割・状態管理・完全性監査層
    ├── thread_grouping.py / copilot_export.py  Union-Find スレッド結合 + 境界非破壊 2 MiB 分割
    ├── parallel_postprocess.py      動的並列ワーカー（実行中増減可・決定論的順序保証）
    ├── duplicate_manager.py         SQLite WAL 状態 DB + PID/ホスト名排他ロック
    ├── manifest_resume.py           原子書込マニフェスト (v2.0.0) + SHA-256 再開復旧
    ├── data_integrity.py / temp_manager.py     1 件単位会計照合 + 分離一時セッション管理
    └── diagnostics.py / compliance.py          厳格ホワイトリスト診断 ZIP + CycloneDX SBOM
```

### 2.2 外部依存を極小化した純 Python 内蔵エンジン

ライセンスリスクと攻撃面（Attack Surface）を抑えるため、PST 読み取り（`pypff`）とオフライン NER 推論（`onnxruntime` + `tokenizers` + `numpy`）および YAML 設定読込（`PyYAML`）以外の主要処理は、Python 標準ライブラリのみを用いた独自実装で構成しています。

- **OLE2 / CFBF `.msg` および LZFu 圧縮 RTF パーサー（`msg_reader.py`）**：`extract-msg` や `compressed-rtf` を用いず、FAT/MiniFAT/DIFAT/Directory 構造と MAPI プロパティ、LZFu 辞書展開を純 Python で直接解析します。
- **HTML DOM / 表変換 / サニタイザー（`html_dom.py`, `html_table_converter.py`, `html_archive.py`）**：`BeautifulSoup` や `lxml` を使わず Python 標準 `html.parser` で実装しています。
- **インライン画像寸法解析（`image_classifier.py`）**：`Pillow` を使わず、`struct` による PNG/GIF/BMP/WebP/JPEG ヘッダー直接解析で 1×1〜3×3 px のトラッキングピクセル等を高速判定します。
- **Win32 OLE ドラッグ＆ドロップ（`win_drop_target.py`）**：`pywin32` や `tkinterdnd2` を使わず、純 `ctypes` で COM `IDropTarget` 仮想テーブルを実装し、Explorer・Microsoft Outlook（ローカル COM IPC）・Thunderbird からの直接ドロップを実現しています。

## 3. エンドツーエンド処理パイプラインと AI 最適化設計

### 3.1 入力検証と文字コード保護

1. **事前安全プローブ**：`.pst` / `.ost` 処理前に Win32 `CreateToolhelp32Snapshot` で `OUTLOOK.EXE` の稼働を検知し、ロック破損事故を未然にブロックします。また出力先への書き込み権限と必要ディスク空き容量（モード別係数 `1.3x〜2.0x`＋安全マージン 64 MiB）を事前検査し、NAS/UNC パスや OneDrive 同期フォルダー指定時は警告を発します。
2. **ヘッダー検証と指紋記録**：`!BDN` シグネチャと NDB バージョン（14/15 ANSI、21/23 Unicode、36 Unicode 4K）を検証し、開始前の `size`・`mtime_ns`・`SHA-256`（8 MiB チャンク計測）を記録します。
3. **日本語・多言語文字コード復号（`mime_decode.py`）**：`UTF-8`、`ISO-2022-JP`、`CP50220`（NEC 特殊・IBM 拡張文字）、`CP932`、`EUC-JP`、`UTF-16`、`GB18030`、`Big5`、`CP949`、`Windows-1252` 等の候補をスコアリングして最適復号します。**生バイトのデコード完了後にのみ**制御文字・ANSI シーケンスを除去する設計により、エスケープバイト `0x1B` 消失による `ISO-2022-JP` 文字化けを構造的に防止しています。

### 3.2 ノイズ除去と構造認識型 Markdown 変換

- **HTML 表の 4 段階フォールバック（`html_table_converter.py`）**：HTML テーブルを「レイアウト表」と「データ表」に自動分類します。レイアウト表はセル境界を保ったまま読み順テキストへ展開して語句連結を防ぎ、データ表は複雑度に応じて ①Markdown パイプ表（列数 12 以下・セル長 500 以下）→ ②ラベル付きテキスト → ③区切りテキスト → ④緊急プレーンテキストの 4 段階で情報欠落なく構造化します。
- **検証ベースの安全な重複引用除去（`quote_dedup.py`）**：20 言語以上の返信・転送ヘッダーおよび半角 `>`・全角 `＞` 多重引用を認識し、同一変換セット内に元メールとの一致を確認できた引用ブロックのみを除去します。元メールが見つからない引用は情報保護のため残し、引用記号のみ整形します。
- **技術情報保護付きの署名・免責文整理（`body_cleanup.py`）**：送信者ごとの重複署名や外部メール警告バナー・`CONFIDENTIALITY NOTICE` を整理する際、チケット番号・IPv4・ファイル／レジストリパス・PowerShell コマンド・コードブロック・障害用語を含む段落は自動保護して誤削除を防ぎます。
- **リンク正規化と画像分類（`body.py`, `image_classifier.py`）**：Microsoft Defender Safe Links を安全に元 URL へ復元（再帰深さ上限 3、URL 長上限 8,192、スキーム検証）、`utm_*`・`fbclid` 等のトラッキングパラメータ除去、入れ子 `mailto:` の簡略化を実施し、インライン画像を `CONTENT` / `SIGNATURE` / `TRACKING` / `DECORATIVE` / `UNKNOWN` の 5 種へローカル分類します。

### 3.3 集約の科学・スレッド結合・境界非破壊分割

メールを「1 通 1 ファイル」のまま AI へ投入すると、検索チャンクが細分化されすぎてスレッドの文脈が途切れ、ハルシネーションやアップロードファイル数上限の圧迫を招きます。MarkdownReady-Email は次の設計でこの課題を解消しています。

- **Union-Find 因果スレッド結合（`thread_grouping.py`）**：`Message-ID`・`In-Reply-To`・`References` による因果関係と 30 日ウィンドウの件名フォールバックを Union-Find（素集合データ構造）で統合し、時系列・因果順に整列します。複数アーカイブ一括変換時もバッチ全体で横断統合・重複排除されます。
- **5 出力モードと添付実体共有（`copilot_export.py`）**：既定の `both`（`01_Monthly/`＋`02_Individual/`）では、添付ファイル実体を `02_Individual/` のみに配置し月別ファイルから相対リンクすることでディスク容量の二重消費をゼロにします。
- **境界非破壊の 2 MiB 分割と二段階参照インデックス**：Windows エクスプローラー表示およびクラウド AI のアップロード制限と整合する MiB 単位（既定 `2.0 MiB` = 2,097,152 バイト）で、メール区切りを壊さずに `_part001`・`_part002`… へ分割します（単一メールが上限を超える場合は切断せず `oversized_single_message: true` を記録）。各 Part に前後チェインの YAML Front Matter を付与し、月別カタログ `YYYY-MM_Index.md` と組み合わせて LLM の二段階探索（目次参照→対象 Part 読込）を支援します。
- **動的並列後処理（`parallel_postprocess.py`）**：結合・整理フェーズは処理中でも GUI から並列ワーカー数をリアルタイム増減でき、有界リオーダーバッファにより並列数に関わらず**完全な決定論的出力順序**を保証します。

### 3.4 オフライン自己完結 HTML 原本（`_original.html`）の多層防御

`html_archive.py`（既定 OFF）を有効にすると、複雑な表組みやレイアウトをブラウザで原本確認できる `_original.html` を添付と同じ `〜_files` フォルダーへ同時保存します。セキュリティのため以下を強制適用します。

- **危険要素の完全削除**：`script`・`iframe`・`object`・`applet`・`form`・`input`・`base`・`meta` 等に加え、属性改変攻撃を防ぐため SVG アニメーション要素（`animate`, `set`, `animatetransform` 等）も除去します。
- **属性・CSS 無害化と外部画像遮断**：全 `on*` イベントハンドラ、`javascript:` / `vbscript:`、`@import`、`expression()` を除去。`http:` / `https:` 外部画像は開封追跡（トラッキングピクセル）を防ぐため既定で `data-mr-blocked-src` に退避し、`cid:` インライン画像のみ 768 KiB ストリーミング Base64 で埋め込みます（単一 10 MiB / 合計 50 MiB 上限）。
- **CSP 第 2 防御線**：`<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; font-src data:; form-action 'none'; base-uri 'none'">` を埋め込み、ブラウザ側でも外部通信・スクリプト実行を二重に封じます。
- **Cloud AI Safe との隔離**：Cloud AI Safe モード時、未マスクの `_original.html` はアップロード対象外フォルダー（`<出力先名>_attachments_local`）にのみ隔離され、Markdown からはリンクしません。

## 4. プライバシー・セキュリティ・完全オフラインの 3 重証明

### 4.1 実行時外部通信ゼロの技術的証明

| 防御層 | 検証手段・実装事実 |
|---|---|
| **1. ソースコード実装** | `pst_to_md/*.py` 全 56 ファイルに HTTP/HTTPS/FTP/SMTP/IMAP/TCP/UDP 通信呼び出しはゼロ。`urllib.parse` はローカル文字列解析のみ。唯一の `socket` 参照は `duplicate_manager.py` の `socket.gethostname()`（ローカル排他ロックファイルの所有者ラベル取得用、ソケット生成・DNS 通信なし）。Outlook D&D はローカル COM IPC のみ |
| **2. CI 自動 AST 静的監査** | `scripts/run_security_and_compliance_checks.py` が全 Python ファイルの抽象構文木（AST）を検査し、`requests`, `httpx`, `aiohttp`, `urllib.request`, `urllib3`, `http.client`, `ftplib`, `smtplib`, `poplib`, `imaplib`, `telnetlib`, `paramiko`, `socket.socket()`, `create_connection()`, `getaddrinfo()`, `eval`/`exec`, `subprocess(shell=True)`, 非安全 `yaml.load()` の混入を CI で自動遮断 |
| **3. 配布バイナリの物理除去** | `pst_to_md.spec` が `ssl`, `_ssl`, `http*`, `urllib.request`, `webbrowser`, `huggingface_hub`, `httpx`, `requests`, `urllib3` を除外し、配布物から `libssl-3.dll`・`_ssl.pyd` を物理削除（`libcrypto` のみ `hashlib` / SHA-256 用に保持）。Microsoft Store MSIX マニフェストにも `internetClient` 権限を要求しない |

### 4.2 原本非破壊・1 件単位会計照合・原子再開（Data Integrity）

- **原本不変性確認**：変換開始前と完了後に元アーカイブの `size`・`mtime_ns`・`SHA-256` を再計測して一致を検証し、万一変化していれば異常終了（終了コード `1`）します。
- **1 件単位の完全会計式（`data_integrity.py`）**：すべてのメール項目を監査ログ（`_reports/item_audit.jsonl`）とサマリーで照合し、再開スキップ（`already_processed_skipped`）と真の重複統合（`cross_archive_duplicate_skipped`）を明確に分離したうえで **`unexplained_diff == 0`** を検証します。
- **原子コミットとチェックポイント再開（`manifest_resume.py`, `duplicate_manager.py`）**：すべての Markdown および `conversion_manifest.json`（スキーマ `2.0.0`）は `.partial` / `.tmp` 書き込み → `flush()` + `os.fsync()` → 構造検証 → 3 世代バックアップ（`.bak1`〜`.bak3`）→ `os.replace()` で原子確定します。SQLite 状態 DB（`_state/processing.sqlite3`, WAL モード）と PID/ホスト名付き `.lock` ファイル（Win32 `OpenProcess` 死活確認）が多重起動を `E-STATE-001` で防ぎます。
- **分離一時領域（`temp_manager.py`）**：変換時の一時ファイルは `%LOCALAPPDATA%\MarkdownReady-Email\temp\sessions\<conversion_id>\` に隔離し、正常完了時に自動削除します。

### 4.3 ログ・設定・ホワイトリスト診断のプライバシー保護

- **`LogPrivacyFilter`（`runtime.py`）**：すべてのログ出力および例外トレースバックからシークレット値・ユーザープロファイルパス（`C:\Users\<user>`）・メールアドレスを自動マスクします。監査ログには件名生文ではなく `subject_hash`（SHA-256 先頭 16 桁）のみ記録します。
- **設定移行の安全保護（`settings_migration.py`）**：上位非互換スキーマでは既存設定を書き換えずに `E-CONFIG-001` で停止し、移行時に平文シークレットキーが混入していれば自動除去します。
- **厳格ホワイトリスト診断 ZIP（`diagnostics.py`）**：サポート調査用の `diagnostics.zip` はユーザーが明示的に生成した場合のみローカル作成されます。未知フィールドを破棄するホワイトリスト方式により、件名・本文・アドレス・添付名・フルパス・**例外メッセージ本文さえ一切含めず**、エラーコード・例外型名・ファイル行番号スタック・件数統計のみを二重サニタイズして収録します。

## 5. クラウド AI 安全モード（5 層匿名化アーキテクチャ）

`CLOUD_AI_SAFE` プロファイルは、クラウド AI へのアップロードを前提に、認証情報と個人情報を端末内で 5 層パイプラインにより匿名化します。重複スパンは優先度（`SECRET 100 > VERIFIED_PII 88 > PII_RULE 82 > CUSTOM_DENYLIST 75 > CONTEXT_ENTITY 65 > LOCAL_NER 50`）に従って調停され、劣位スパンも破棄せず非重複部分へクリッピングすることで**部分漏洩（例: 氏名の一部残存）を構造的に防止**します。

| 層 | モジュール | 役割と技術的特徴 |
|---|---|---|
| **Layer 1** | `security_detection.py` | API キー（AWS / Google / GitHub / Slack / Stripe / OpenAI / Anthropic / JWT）、PEM 秘密鍵、Bearer/Basic/Cookie、URL 埋込認証、日英ラベル付きパスワード・OTP・PIN、シャノンエントロピー高領域を検出し型付きマスク（`[REDACTED_PASSWORD]` 等） |
| **Layer 2** | `pii_rules.py` | 1 対 1 オフセット保持の全角→半角正規化上で構造化 PII を検出。クレジットカード（**Luhn＋ブランド IIN 検証**）、マイナンバー（**公式チェックディジット＋文脈照合**）、日本銀行口座・カタカナ名義、郵便番号、電話番号、47 都道府県アンカー日本住所、ローカルパス／UNC、IPv4/IPv6、社員番号・生年月日等 |
| **Layer 3** | `entity_context.py` | メールヘッダーから参加者氏名・ローマ字エイリアス（`taro.yamada@` ↔ `山田 太郎`）・法人ドメイン（フリーメール 33 ドメイン除外）を学習し、本文中の「山田様」や法人名を同一人物・同一組織 ID へ統合。技術用語約 100 語のホワイトリストとユーザー定義 YAML/JSON カスタム辞書（`denylist` / `allowlist` / `regexes`）を適用 |
| **Layer 4** | `ner_engine.py` | 同梱オフライン INT8 量子化 ONNX NER モデル（`jiting/xlm-roberta-ner-japanese_onnx`, 278.7 MB）で本文中の人名・組織名・地名を検出。ロード前に `model_manifest.json` で全ファイル SHA-256 を検証（改ざん時はロード拒否）。コードブロック・URL をブランク化し、SHA-256 キーの **LRU 段落キャッシュ（最大 20,000 段落）**と 510 トークン窓（64 重複）の動的バッチ推論で高速化 |
| **Layer 5a** | `pseudonymizer.py` | **ゼロ平文 HMAC-SHA256 仮名ボルト**（`_reports\.pseudonym_vault.sqlite`）。256-bit ランダムソルトと `HMAC-SHA256(salt, CATEGORY:正規化値)` → `[PERSON_01]` 等の連番のみを保存し、**ディスク上に氏名・住所・メールの平文対応表を一切残さない一方向設計**。`Message-ID` / `Thread-ID` も不透明ハッシュ化し、可視ヘッダーを最小 3 項目に制限（`minimal_headers.py`） |
| **Layer 5b** | `upload_readiness.py` | **Upload Readiness Gate**。変換後、今回書き出したファイル（ファイル名・フォルダ名・Markdown 本文）に Layer 1〜2 の検出器を最大強度で再適用し、本文の残存は `residual_masking.py` が自動で追加マスクして再検査（最大 6 回）。さらに未マスク `_original.html` の混入と、同じフォルダーに残るマスクなしの過去 Markdown も検査して `READY` / `REVIEW_REQUIRED` / `BLOCKED`（CLI 終了コード `3`）を判定。各検出には該当行の文脈を、検出値を `«種別»` に置き換えた形で付与。レポートには検出値生文を一切書かず（`raw_values_included: false`）、問題ファイル名も秘匿。ユーザーは確認済みの検出を「問題なし」にでき、記録はハッシュとファイル指紋のみで、ファイル変更時に失効 |

- **評価コーパス実測（v3.4.2 / 103 ケース）**：ルール検出・文脈・NER・重複・誤爆トラップを含む 103 ケースの評価コーパスにおいて、**部分漏洩 0 件・ルール再現率 100%・総合再現率 0.99** を自動テストで検証しています。
- **添付ファイルの分離**：未検査のバイナリ添付（PDF・Office・画像等）はアップロード対象外フォルダー（`<出力先名>_attachments_local`）へ物理分離します。

## 6. 使用技術・依存コンポーネント・ライセンス一覧（SBOM）

本製品の配布パッケージには **CycloneDX 1.5 形式の SBOM（`sbom.cdx.json`）**、`licenses.json`、`THIRD_PARTY_NOTICES.txt`、`LICENSES/`（16 ライセンス全文）を同梱しています。実行時に同梱される全 11 コンポーネントは以下の通りです（開発・テスト専用の 28 パッケージは配布物に含まれません）。

| コンポーネント | バージョン | ライセンス | 用途・準拠形態 |
|---|---|---|---|
| CPython Runtime | `3.13.15` | `PSF-2.0` | バンドル Python ランタイム |
| Tcl/Tk | `8.6` | `TCL` | Tkinter デスクトップ GUI ランタイム |
| **`libpff-python` (`pypff`)** | `20260926` | **`LGPL-3.0-or-later`** | PST/OST 読み取り。独立拡張 `_internal/pypff.cp313-win_amd64.pyd` として配置し、対応ソース `SOURCE/libpff_python-20260926.tar.gz` と交換手順（`LGPL_COMPLIANCE.md`）を同梱 |
| `PyYAML` | `6.0.3` | `MIT` | 外部設定・カスタム辞書読込（`safe_load` のみ） |
| `onnxruntime` | `1.32.0` | `MIT` | オフライン NER CPU 推論ランタイム（遅延インポート） |
| `tokenizers` | `0.23.3` | `Apache-2.0` | ローカル `Tokenizer.from_file()` 専用（`huggingface_hub` はビルド時除外） |
| `numpy` | `2.5.5` | `BSD-3-Clause` 他許容ライセンス | NER テンソルバッファ（遅延インポート） |
| `flatbuffers` | `25.12.19` | `Apache-2.0` | `onnxruntime` 推移的ランタイム依存 |
| `protobuf` | `7.36.2` | `BSD-3-Clause` | `onnxruntime` 推移的ランタイム依存 |
| `PyInstaller` (bootloader) | `6.22.3` | `GPL-2.0-or-later WITH Bootloader-exception` | Windows EXE パッケージング（商用配布を許可するブートローダ例外適用） |
| NER モデル `jiting/xlm-roberta-ner-japanese_onnx` | rev `8d70fc4d277a` | `MIT`（重み）※学習データ: Stockmark Wikipedia NER (`CC-BY-SA-3.0`) | 同梱 INT8 量子化 XLM-RoBERTa 日本語 NER モデル（`LICENSES/ner-model-NOTICE.txt` 同梱） |

### LGPL-3.0-or-later 準拠について

`libpff-python`（`pypff`）の LGPL 要件を満たすため、配布パッケージは `one-directory` 構造を採用し、利用者が CPython 3.13 x64 ABI 互換の改変版 `_internal/pypff.cp313-win_amd64.pyd` と差し替えられる設計としています。同一バージョンの完全な対応ソース（`SOURCE/libpff_python-20260926.tar.gz`、SHA-256 記録済み）とライセンス全文を同梱しています。

## 7. ビルド・CI 検証・改ざん検証・保存先

- **自動品質ゲート（CI）**：GitHub Actions（Windows x64 / Python 3.13）にて、`pytest`（66 テストファイル・624 テスト関数）、`pip-audit`、`ruff`、`bandit`、`detect-secrets`、オフライン AST 静的監査、SBOM・ライセンス整合チェック、EXE ビルド＋スモークテストを実行しています。
- **エディション構造**：製品版と無料体験版（Trial、先頭 30 通上限）は同一エンジン・同一 NER モデルを同梱し、エントリポイントの上限設定のみ異なります（両版とも GUI EXE + CLI EXE を収録、約 262 MiB ZIP / 301 ファイル）。
- **コード署名と完全性検証**：
  - ポータブル ZIP 版 EXE は現時点で **未署名** のため、初回起動時に SmartScreen 警告が表示されます。同梱の `SHA256SUMS.txt`（全 301 ファイル記録）および配布ページの ZIP SHA-256 ハッシュ照合により改ざんがないことを確認できます。
  - Microsoft Store MSIX 版は Store 提出時に Microsoft による署名が付与されます。
- **ローカルデータ保存先とレジストリ**：
  - アプリケーション本体は Windows レジストリへ**一切読み書きしません**（`winreg` 呼び出しゼロ）。
  - 設定：`%LOCALAPPDATA%\MarkdownReady-Email\settings.json`
  - 分離一時領域：`%LOCALAPPDATA%\MarkdownReady-Email\temp\sessions\`
  - アプリログ：`%LOCALAPPDATA%\PST-to-Markdown\logs\`
  - ホワイトリスト診断ログ：`%LOCALAPPDATA%\MailToMarkdownConverter\diagnostics\`

## 8. 制約事項・設計上のトレードオフ・適用外スコープ

| 項目 | 仕様・制約 | 補足・推奨運用 |
|---|---|---|
| **対象 OS** | Windows 11 64 ビット（Windows 10 未検証、Server / ARM64 / macOS / Linux 対象外） | Windows 11 x64 を対象に自動テスト・MSIX 検証を実施 |
| **Outlook 稼働中** | `OUTLOOK.EXE` 起動中は PST/OST 変換を安全停止 | 変換前に Outlook を完全終了してください |
| **暗号化・破損 PST** | パスワード保護・暗号化 PST、S/MIME 復号、深刻に破損した PST の修復は非対応 | 事前に復号または `scanpst.exe` で修復してから変換してください |
| **添付の中身・埋め込みメール** | 添付ファイル（PDF/Office/画像）のテキスト抽出・OCR・マルウェア検査、および `winmail.dat` / 埋め込み `.msg` の再帰展開は対象外 | 添付は元バイナリで保存します。PDF/Office のテキスト化は **MarkdownReady-Doc** と併用してください |
| **32-bit ANSI PST** | ヘッダー検証・コード・単体テスト実装済みだが実データ受入試験は未実施 | 現行 Outlook の主流である 64-bit Unicode PST/OST を標準検証対象としています |
| **自動匿名化の限界** | 4 層＋ローカル NER によるベストエフォート検出（文脈未出現の略称社名等は見逃す可能性あり）。判定は同じルール検出器を再適用するため、ルールが見逃す形式は判定でも見逃す | Upload Readiness Gate の結果を確認し、最終的な外部アップロード判断はユーザーが行ってください |
| **NAS / OneDrive 出力先** | ネットワークドライブや同期フォルダー直接出力は非推奨（自動警告） | SQLite ロック・原子リネーム・意図しないクラウド同期を防ぐため、ローカル SSD/HDD へ出力してください |
| **二段階ナレッジ蒸留の推奨** | 本アプリは「原本情報の忠実かつ安全な Markdown 抽出」に責務を限定 | 変換後の Markdown（2 MiB 分割単位）を LLM に渡し、意思決定ログや FAQ へ二次蒸留するワークフローを推奨します |

## 付録: ライセンス認証（Gumroad で販売する ZIP 製品版のみ）

- Gumroad で購入した ZIP 製品版は、初回起動時にライセンスキーを入力して認証します。1 つのキーで使える PC は 2 台までです（セット商品のキーは PC 単位で数え、同じ PC で複数のアプリを認証しても 1 台です）。
- 通信するのは、認証の時と、その後およそ 30 日ごとの再確認の時だけです。送信先は `https://api.gumroad.com/v2/licenses/verify`、送る内容はライセンスキー・製品 ID・台数を数えるかどうかだけで、ファイルやその内容、ファイル名、利用状況は送りません。
- 再確認で通信できない時も、そのまま使い続けられます。返金・取り消しされたキーは、再確認で検出した次の起動から使えなくなります。
- 認証記録（ライセンスキー・ハッシュ化した PC の ID・改ざん検知用の署名）は `%LOCALAPPDATA%\MarkdownReady\Licenses\` に保存します。フォルダーを他の PC へコピーしても認証は引き継がれません。
- Microsoft Store 版・体験版・無料版は、この認証も通信も行いません。
