---
title: MarkdownReady-Archive 技術ホワイトペーパー
---

# MarkdownReady-Archive 技術ホワイトペーパー

**解凍不要のインメモリ多重アーカイブ走査・16 カテゴリ機密マスク・完全オフライン保証を支えるアーキテクチャと検証済み技術仕様**

<small>対象バージョン: v1.0.0.0 ・ 更新日: 2026-12-09<br>PDF 版は製品 ZIP 内の docs フォルダーに同梱しています。</small>

## 1. エグゼクティブサマリー

サーバー障害調査・サポートバンドル解析・セキュリティ監査の現場では、ZIP・TAR・7z・ISO・OpenVOS ログが何重にも入れ子になった巨大アーカイブから、必要なログファイルだけを素早く見つけ出し、IP アドレス・ホスト名・認証情報・個人情報を確実にマスクしたうえで生成 AI（ChatGPT・Claude・GitHub Copilot 等）や外部ベンダーへ渡す作業が日常的に発生します。従来の「ディスクへ全展開 → grep → 手作業でマスク」という運用は、ディスク容量・時間・展開漏れや機密情報の誤共有リスクという課題を抱えています。

**MarkdownReady-Archive（v1.0.0.0）** は、これらの圧縮アーカイブを **ディスクへ丸ごと展開せず**、メモリ上で単一ツリーとして高速走査・全文検索・時刻/キーワード切り出し・16 カテゴリ機密マスキング・AI 向け Markdown 抽出まで完結させる Windows 64 ビット向けデスクトップ／CLI アプリケーションです。

本ホワイトペーパーは、購入検討者・IT 管理者・セキュリティ監査担当者が本製品の内部構造を透明に評価できるよう、アーキテクチャ、アルゴリズム、完全オフライン保証、パストラバーサル対策、同梱 OSS とライセンス状況、および設計上の制約事項をソースコードとビルド成果物の実測に基づいて網羅的に公開します。

### 設計の 4 原則

1. **完全オフラインとネットワーク機能の排除（Zero Network）**：ソースコード全体で外部通信・テレメトリ・サブプロセス起動を行わず、ビルド設定からも `PySide6.QtNetwork`・`http`・`libssl-3.dll` を除外しています。
2. **解凍不要のインメモリ仮想ツリーと読み取り専用保証（Read-Only In-Memory）**：入力アーカイブは常に `"rb"`（読み取り専用）で開き、多重ネスト構造を仮想パスチェーンとしてメモリ上で表現し、必要なエントリだけを狙い撃ち抽出します。
3. **決定論的高精度マスキングとローカル復元（Deterministic Masking & Unmask）**：AI/LLM に依存しない 16 カテゴリの決定論的ルール・辞書・検証・エントロピー・文脈スコア・2 パス横断伝播により、再現性・高速性・精度を両立し、別フォルダ隔離の対応表 JSON でローカル復元できます。
4. **GUI / CLI 統一コア（Dual-Mode Architecture）**：GUI 非依存の `core/` パッケージを共有し、CLI 実行時は Qt を一切インポートせず高速ヘッドレス動作します。

## 2. システムアーキテクチャとモジュール構成

MarkdownReady-Archive は **Python 3.13.15** と **PySide6 6.12.1（Qt for Python / Qt 6.12.1 Widgets）** で構築され、PyInstaller 6.22.3（`optimize=2`, `upx=False`, OneDir `COLLECT` 構成）により Windows 10/11 x64 向けにパッケージ化されています。

```text
MarkdownReady-Archive v1.0.0.0 (CPython 3.13.15 / PySide6 6.12.1 / Win x64)
├── main.py                      エントリポイント（CLI フラグ検出時は Qt 非読込で core.cli へ分岐）
│
├── core/ (GUI 非依存・純粋ドメインロジック)
│   ├── app_identity.py          製品 ID・バージョン・レガシー設定自動移行
│   ├── models.py                ArchiveChainLink / ArchiveEntry (多重ネスト仮想パスモデル)
│   ├── extractor.py             ArchiveScanner (並列インメモリ走査) / ArchiveExtractor (並列抽出・MD化)
│   ├── masking.py               PIIMasker (16カテゴリ・3方式・2パス伝播) / unmask_text / ProfileManager
│   ├── ja_name_data.py          自作オフライン日本語辞書 (姓1,142語・敬称23語・ベンダー保護147語)
│   ├── search.py                ArchiveContentSearcher (並列 grep) / slice_log_text (時刻・キーワード切出し)
│   ├── evtx_parser.py           Windows wevtapi.dll ctypes 直接バインディング (.evtx 構造化変換)
│   ├── openvos.py               Stratus OpenVOS EVF/USAVE パーサー＆完全展開 (512 MiB 上限)
│   ├── markdown_merger.py       目次・アンカー付き Markdown 統合 (コードフェンス保護見出し降格)
│   ├── presets.py               内蔵 4 プリセット・スマートワイルドカード自動汎化・JSON 共有
│   └── cli.py                   argparse ヘッドレス CLI (--list / --search / --extract / --merge / --unmask)
│
└── gui/ (PySide6 デスクトップ UI・24 言語・Dark/Light テーマ)
    ├── main_window.py           2段パンくず・ツリー・検索・3設定カード・レスポンシブツールバー
    ├── worker.py                QThread 非同期ワーカー 5 種 (Scan/Search/Extract/OpenVOS/Preview)
    ├── advanced_options_dialog.py / mask_preview_dialog.py / unmask_dialog.py
    ├── merge_markdown_dialog.py / preset_dialog.py / add_to_preset_dialog.py / app_settings_dialog.py
    └── theme.py / icons.py / i18n.py (781キー・24言語ランタイム翻訳) / log_preview.py
```

## 3. エンドツーエンド処理パイプライン

### 3.1 多重ネスト・インメモリ走査（`ArchiveScanner`）

1. **形式判定とヘッダー自動検出**：19 種の拡張子（`.zip`, `.jar`, `.war`, `.tar`, `.tar.gz`, `.tgz`, `.tar.bz2`, `.tbz2`, `.tar.xz`, `.txz`, `.7z`, `.iso`, `.gz`, `.bz2`, `.xz`, `.evf`, `.evf.gz`, `.save.evf`, `.save.evf.gz`）に加え、先頭ヘッダー（`VOS ... sequential (0|128) encapsulated not_encoded`）から OpenVOS アーカイブを自動認識します。
2. **高速並列走査と Intel ISA-L SIMD**：ルート ZIP 内に 2 個以上のネストアーカイブがある場合、`ThreadPoolExecutor(max_workers=min(4, n, max(2, cpu)))` で独立した読み取りハンドルを開いて並列走査します（C レベルの zlib/ISA-L 展開中は GIL が解放されます）。`.tar.gz` / `.tgz` は `isal.igzip.IGzipFile` と 1 MB バッファのストリーム走査（`mode="r|"`）により Python 標準 `gzip` 比 2〜5 倍で高速展開します。
3. **文字コード修復とネスト境界**：ZIP 内の非 UTF-8 日本語ファイル名（CP932 / Shift_JIS、`0x5C` バイト問題を含む）は `orig_filename` から自動補正します。再帰深度は `MAX_DEPTH = 5`（ルート含む 6 階層）、非 TAR 系ネストアーカイブの自動展開は 300 MB 上限（`MAX_NESTED_MEMORY_BYTES`）で安全に制御します。

### 3.2 高速並列抽出・特殊フォーマット変換・SHA-256 検証（`ArchiveExtractor`）

- **バックプレッシャー付き並列バッチ抽出**：`ThreadPoolExecutor(max_workers=min(12, max(4, cpu)))`（同時投入上限 `workers * 2`）で、同一親アーカイブ／ネストアーカイブ配下のエントリをグルーピングし単一パスでストリーム処理します（TAR や 7z の重複展開を回避）。
- **ゼロ RAM スパイク生抽出＋読み戻し検証**：元形式・未変換の抽出時は 1 MB チャンクで直接ディスクへストリーム書き込みしながらオンザフライで SHA-256 を算出し、書き込み完了後に `hashlib.file_digest` でディスクから読み戻してビット完全性を照合、`checksums_sha256.txt` を出力します。
- **アーカイブ内特殊ファイルの自動変換**：
  - **`.evtx`（Windows イベントログ）**：`ctypes` で Windows 標準 `wevtapi.dll`（`EvtQuery` / `EvtNext` / `EvtRender` / `EvtOpenPublisherMetadata` / `EvtFormatMessage`）を呼び出し、サマリーと構造化イベントテキストへ変換します。ローカル PC にプロバイダメタデータがない他サーバー固有イベントは XML の `EventData` / `UserData` キー値へ自動フォールバックします。
  - **`.pdf`**：`pypdf` で日本語 CID フォント対応のページ区切りテキスト抽出を行います（テキスト層のないスキャン PDF は MarkdownReady-Doc の OCR を案内）。
  - **テキスト自動文字コード判定**：UTF-8 / UTF-16 / UTF-32 / ISO-2022-JP / CP932 / EUC-JP / JIS X 0213 / CP1252 を日本語スコアリング付きで自動判定し、先頭 64 KB でバイナリ判定されたファイル（PNG/JPEG/Office/EXE/ELF/SQLite 等）は種別注記のみ出力して安全にスキップします。
- **ログ切り出し（`slice_log_text`）**：行頭 80 文字から ISO / CLF / Syslog / 時刻のみ形式のタイムスタンプを抽出し、スタックトレース等の継続行は直前行の採用状態を継承します。キーワード／正規表現ヒット時は前後コンテキスト行数（既定 3 行）の重複区間をマージして抽出します。
- **Windows 拡張長パス対応**：出力パスには `\\?\` / `\\?\UNC\` プレフィックス（最大 32,767 文字）を適用し、260 文字制限による書き込み失敗を防ぎます。

## 4. 決定論的 16 カテゴリ機密情報マスキングとローカル復元

`core/masking.py`（約 3,900 行）は外部 AI やクラウドに一切依存しない決定論的ルールエンジンであり、**具体から汎用への厳密な 18 段階パイプライン**で検出・置換を行います。

### 4.1 検出パイプラインと誤爆・多重置換の防止機構

1. **適用順序**：カスタム辞書（`regex:` 対応）→ PEM 秘密鍵（16 KB 有界 ReDoS 対策）→ DB/サービス接続 URI → URL クエリシークレット → HTTP 認証/Cookie（`Path`/`Domain`/`SameSite` 等属性キー保護）→ 既知 API トークン/JWT/KV/CLI（`curl`, `mysql`, `sshpass`, `redis-cli`, `net use`, PowerShell）/SQL/XML → VMware（VMFS / ブラケットパス / MoRef / IQN / LUN）→ メール → クレジットカード（**IIN/BIN ＋ Luhn ＋ 文脈スコア**）→ UUID（ゼロ UUID・CLSID 保護）→ MAC（コロン/ハイフン/Cisco ドット形式）→ IPv6（`ipaddress.IPv6Address` 厳密検証＋時刻 `HH:MM:SS`/FC WWN 除外）＆ IPv4（サブネットマスク・公開 DNS・バージョン文字列除外）→ 社内ホスト名/FQDN（私設 TLD 16 種・指定ドメイン・メール学習ドメイン）→ Win/Linux OS 識別子 → 氏名・組織名・住所・〒郵便番号 → 電話番号 → マイナンバー（**モジュラス 11 チェックディジット＋文脈スコア**）→ 2 パス横断伝播 → 高エントロピー文字列（Shannon エントロピー、ハッシュ文脈除外、既定閾値 `4.2`）。
2. **私用領域センチネルによる多重置換の完全排除**：置換済みトークンを Unicode 私用領域（`\uE000`〜`\uE07F`）のセンチネルで一時隔離するため、後続ルールが既存プレースホルダーを再マッチして破壊する事故を構造的に防ぎます。
3. **高速化と日本語固有名詞辞書（`ja_name_data.py`）**：アンカー文字不在ルールを飛ばすリテラル事前ガード（`_GuardCtx`）と、プレフィックス Trie 正規表現（`_build_trie_regex`）により、自作オフライン辞書（日本姓 1,142 語、敬称・役職 23 語、ベンダー保護企業名 147 語）を O(語長) で高速照合します。さらに「山田太郎」出現後の「山田さん」を同一 `<PERSON_1>` に自動統合しつつ、同姓の別人が複数登場した場合は独立割り当てします。
4. **バッチ横断 2 パス伝播**：複数ファイル抽出時、後半ファイル（例: EVTX の Computer/User や VMware 情報）で発見された固有語・組織ドメインを、前半に出力済みの Markdown へ遡及再適用してバッチ全体の一貫性を保ちます（未マスクの原本ファイルには一切触れません）。
5. **対応表の物理分離とシングルパス復元（`unmask_text`）**：対応表（`pii_masking_map.json` スキーマ v2 ＋ `.txt`）は既定で出力先とは別の安全フォルダー（`<出力先>_secret_map\`）に保存します。復元時はキー長降順のシングルパス正規表現置換により `<IP_10>` と `<IP_1>` の部分衝突・二重復元を防ぎ、ファイル名用の `[TAG_1]` 形式も同時に復元します。

### 4.2 社内自動評価ベンチマーク実績

自動テスト（`pii_eval_corpus.py`, `test_pii_accuracy.py`）において、評価コーパス 168 ケースおよび実装後作成ホールドアウト 62 ケースの両方で `PERSON` / `ORG` / `ADDRESS` すべて **Precision 1.000 / Recall 1.000**、トラップログ群の誤検知 0 件、病的反復入力（20 万文字）に対する ReDoS 耐性（各 3 秒未満）を検証しています。

## 5. プライバシー・セキュリティ・完全オフライン保証

### 5.1 完全オフラインの二重保証

| 層 | コード・ビルド実測結果 |
|---|---|
| **ソースコード層** | `main.py`・`core/`・`gui/` 全体で `socket`, `urllib`, `requests`, `http.client`, `QNetwork`, `QDesktopServices`, `webbrowser`, `subprocess` の呼び出しは **ゼロ**（OS 連携はエクスプローラーで出力フォルダを開く `os.startfile()` のみ）。テレメトリ・自動更新・ライセンス認証通信なし |
| **ビルド層（`MarkdownReady-Archive.spec`）** | `http`, `xmlrpc`, `webbrowser`, `PySide6.QtNetwork` を除外し、`qt6network.dll`, `libcrypto-3.dll`, `libssl-3.dll` を配布物から物理削除（MSIX マニフェストにも `internetClient` 権限なし） |

### 5.2 Zip-Slip 防御・一時ファイル・保存データの透明性

- **Zip-Slip（パストラバーサル）防御**：`ArchiveExtractor._build_target_path()` は全パス要素に `sanitize_filename_component()` を適用し、禁止文字・制御文字・`.` / `..`・ドライブ指定（`C:` 等）を無害化します。`core/openvos.py` ではさらに厳格に、Windows 予約デバイス名（`CON`/`NUL`/`COM1-9` 等）・シンボリックリンク・暗号化ネスト ZIP・10,000 エントリ超・サイズ詐称（ZIP ボム）を明示拒否します。
- **一時ディスク書込が発生する 3 例外（透明開示）**：原則インメモリ処理ですが、以下の 3 ケースのみ一時ファイルを作成し完了時に即時削除します。① `.evtx` の `wevtapi.dll` 解析時（`%TEMP%\*.evtx`）、② ストリーム内のシーク必要ネストアーカイブが 300 MB 超の場合の `SpooledTemporaryFile` スピル、③ OpenVOS 完全展開のステージングディレクトリ（`<出力先親>\.vos-extract-*`）。
- **ローカル設定保存先**：プリセット・カスタムプロファイルは `%APPDATA%\MarkdownReady-Archive\` に JSON 保存し、UI 設定（言語・テーマ・出力先・履歴・マスキング設定・ウィンドウ配置）は `QSettings` により Windows レジストリ `HKEY_CURRENT_USER\Software\MarkdownReady-Archive\Settings` に保存します。

## 6. 使用技術・依存コンポーネント・ライセンス一覧（SBOM）

ビルド成果物（`PYZ-00.toc` / `COLLECT-00.toc`）から実測した全同梱コンポーネントは以下の通りです。

| コンポーネント | 実測バージョン | 用途 | ライセンス |
|---|---|---|---|
| Python (CPython + `libffi-8`) | `3.13.15` | ランタイム本体 | `PSF-2.0` (`libffi`: `MIT`) |
| **PySide6-Essentials** (Qt for Python) | `6.12.1` | Qt6 Python バインディング＋Qt6 ネイティブ DLL（Core/Gui/Widgets） | **`LGPL-3.0-only`** |
| `shiboken6` | `6.12.1` | PySide6 C++ バインディング層 | `LGPL-3.0-only` |
| **`py7zr`** | `1.1.4` | `.7z` 読み込み・AES-256 復号 | **`LGPL-2.1-or-later`** |
| **`pycdlib`** | `1.22.0` | `.iso` (ISO9660/Joliet/UDF/Rock Ridge) 読み込み | **`LGPL-2.1-only`** |
| `pypdf` | `7.2.0` | アーカイブ内 PDF テキスト抽出 | `BSD-3-Clause` |
| `isal` (`python-isal` + Intel ISA-L) | `1.9.1` | SIMD 高速 gzip/zlib 展開 | `PSF-2.0` / `BSD-3-Clause` |
| `pycryptodomex` (`Cryptodome`) | `3.24.2` | 7z AES 復号（`py7zr` 推移依存） | `BSD` / Public Domain |
| `backports.zstd` | `1.8.1` | 7z Zstandard 展開 | `PSF-2.0` (`zstd`: `BSD-3-Clause`) |
| `brotli` | `1.2.1` | 7z Brotli 展開 | `MIT` |
| `pyppmd` / `pybcj` / `inflate64` / `multivolumefile` | `1.3.1` / `1.0.8` / `1.0.4` / `0.2.3` | 7z 補助展開フィルタ（`py7zr` 推移依存） | **`LGPL-2.1-or-later`** |
| `psutil` | `7.2.2` | システム情報補助（`py7zr` 推移依存） | `BSD-3-Clause` |
| `typing_extensions` | `4.16.0` | 型定義互換 | `PSF-2.0` |
| `PyInstaller` (bootloader) | `6.22.3` | Windows EXE パッケージング | `GPL-2.0-or-later WITH Bootloader-exception` |
| MSVC Runtime (`VCRUNTIME140*`, `MSVCP140*`) | Qt6/Python 同梱 | C/C++ ランタイム | Microsoft Redistributable |

!!! note

    パッケージには `THIRD_PARTY_NOTICES.txt` と `licenses\` フォルダー（各ライブラリのライセンス全文、LGPL-3.0／GPL-3.0 全文）を同梱しています。Qt／PySide6 は LGPL-3.0 に基づき、改変せずに独立した DLL（`_internal\PySide6`・`_internal\shiboken6`）として配置しているため、利用者が互換ビルドへ差し替えることができます。GPL ライセンスの PyQt6 はビルドから明示的に除外しています。


## 7. ビルド・パッケージング・改ざん検証

- **ビルド手順**：`python build_portable.py`（PyInstaller OneDir `dist/MarkdownReady-Archive/`）→ `python tools/package_booth.py`（ポータブル ZIP 約 27.9 MB・175 ファイル＋`.sha256`）および `python tools/build_msix.py`（Windows SDK `makepri`/`makeappx` による Store 用 MSIX 約 29.2 MB・231 ファイル＋`.sha256`）。
- **コード署名**：ポータブル ZIP 版 EXE は現時点で **未署名** のため初回 SmartScreen 警告が表示されます（配布ページの SHA-256 と照合可能）。Microsoft Store MSIX 版は Partner Center 提出後に Microsoft により署名されます。
- **`OpenVOS_Local_Extractor` について**：リポジトリ内に存在する `OpenVOS_Local_Extractor/` は初期の独立試作版（v0.5、上限 128 MiB）であり配布物には含まれません。本製品では強化版（上限 512 MiB、Intel ISA-L 高速化、ネスト ZIP 再帰スキャン対応）が `core/openvos.py` として正式統合されています。

## 8. 制約事項・設計上のトレードオフ・適用外スコープ

| 項目 | 仕様・制約 | 補足・推奨対応 |
|---|---|---|
| **暗号化 ZIP** | Python 標準 `zipfile` 依存のため **ZipCrypto のみ対応**（AES-128/256 暗号化 ZIP 非対応） | AES 暗号化アーカイブは `.7z` を使用するか、事前に展開してください |
| **ネスト展開上限** | 再帰深度最大 5、非 TAR 系ネストアーカイブは 300 MB 上限 | 300 MB 超のネストアーカイブは単一ファイルとして表示されます（抽出後に個別読み込み可能） |
| **全文検索（grep）** | 1 ファイル 50 MB 超・バイナリ・`.evtx` はスキップ（PDF は対象）。GUI は大小区別なし固定 | CLI の `--case-sensitive` で大小区別指定が可能 |
| **PDF テキスト抽出** | テキスト層を持つ PDF のみ対応（スキャン画像 PDF・AES 暗号化 PDF 非対応） | スキャン PDF の OCR には **MarkdownReady-Doc** を併用してください |
| **EVTX メッセージ解決** | `wevtapi.dll` は解析 PC 本体のプロバイダメタデータを参照 | 他サーバー固有アプリのイベントは XML の `EventData`/`UserData` へ自動フォールバック出力されます |
| **Markdown コードフェンス** | ログ本文を固定の 3 連バッククォート（コードフェンス）で囲む仕様 | ログ本文自体に 3 連バッククォート行が含まれる場合、一部 Markdown ビューアでコードブロック境界がずれることがあります |
| **自動マスクの限界** | 決定論的ルール・辞書・エントロピー方式（AI/LLM 非使用） | 敬称・ラベルのない自由文中の人名や法人格なし社名等は漏れる可能性があるため、Dry-run プレビューとカスタム辞書／Allowlist を併用してください |
| **元形式同時出力時の注意** | マスク ON でも「元の形式も同時に出力」した原本ファイル自体は未マスク | クラウド AI や社外には必ずマスク済み `.md` ファイルのみ共有してください |
| **一般アーカイブの Zip Bomb 防御** | OpenVOS 展開にはエントリ数・サイズ詐称ガードあり。一般 ZIP/TAR 抽出の展開総量上限は未実装 | 信頼できない出所の極端な高圧縮アーカイブを展開する際は空きディスク容量にご注意ください |

## 付録: ライセンス認証（Gumroad で販売する ZIP 製品版のみ）

- Gumroad で購入した ZIP 製品版は、初回起動時にライセンスキーを入力して認証します。1 つのキーで使える PC は 2 台までです（セット商品のキーは PC 単位で数え、同じ PC で複数のアプリを認証しても 1 台です）。
- 通信するのは、認証の時と、その後およそ 30 日ごとの再確認の時だけです。送信先は `https://api.gumroad.com/v2/licenses/verify`、送る内容はライセンスキー・製品 ID・台数を数えるかどうかだけで、ファイルやその内容、ファイル名、利用状況は送りません。
- 再確認で通信できない時も、そのまま使い続けられます。返金・取り消しされたキーは、再確認で検出した次の起動から使えなくなります。
- 認証記録（ライセンスキー・ハッシュ化した PC の ID・改ざん検知用の署名）は `%LOCALAPPDATA%\MarkdownReady\Licenses\` に保存します。フォルダーを他の PC へコピーしても認証は引き継がれません。
- Microsoft Store 版・体験版・無料版は、この認証も通信も行いません。
