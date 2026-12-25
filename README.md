# MADO-queue — 番号発券

> An open-source queue-ticket system for small Japanese municipalities. Part of [MADO](https://github.com/Memuro-Town/MADO).

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Flask](https://img.shields.io/badge/Flask-3.x-black)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)

> 窓口に来た住民が、名前を55回書く。
> その問題を、現場の職員が自分で作って解決した。

北海道芽室町が開発・運用している行政窓口業務支援システム **MADO** のうち、**番号発券（`queue`）** の実装リポジトリ。
受付ネットワーク上で独立して動作し、庁内システムとのネットワーク接続は不要。住民の個人情報は扱わない。

> 📦 **このリポジトリは MADO の `queue`（番号発券）です。** 芽室町の窓口で**本番稼働中**。
>
> 🧭 **MADO は役割ごとにリポジトリが分かれている。**（📍現在地）
>
> | リポジトリ | 役割 |
> |---|---|
> | [MADO](https://github.com/Memuro-Town/MADO) | なぜ作ったか・設計方針・議論の場（コードはありません） |
> | 📍 **MADO-queue（このリポジトリ）** | 実装：番号発券（受付ネットワーク・個人情報を扱わない） |
> | [MADO-packages](https://github.com/Memuro-Town/MADO-packages) | 実装：hub / form / care / move（庁内ネットワーク・住民情報を扱う。現在は hub 公開済み） |
>
> プロジェクト全体の方針・比較表・導入一覧は [MADO](https://github.com/Memuro-Town/MADO) を参照。

---

## Getting Started

### Docker で起動（推奨）

```bash
git clone https://github.com/Memuro-Town/MADO-queue.git
cd MADO-queue
docker compose up --build
```

起動後、ブラウザで `http://localhost:8000` を開くと発券画面が立ち上がる。
初回起動時に自動でDBを初期化し、データは `data/numbers.db` に保存される。バックアップはこのファイルをコピーするだけ。

### Docker から USB レシートプリンターに印刷

1. プリンターを USB で接続する。Windows + WSL 2 では [Microsoft の USB 接続手順](https://learn.microsoft.com/ja-jp/windows/wsl/connect-usb)に従い、usbipd-win でプリンターを WSL に接続する。Ubuntu を直接起動した PC では、Ubuntu に USB で接続する。
2. Docker を動かす Linux 側で対象の USB デバイスを確認する。Compose の `queue` サービスの `devices` に対象のデバイスファイル（例 `/dev/bus/usb/001/005`）だけを割り当てる。USB を差し直した場合は、デバイスファイルの番号が変わっていないか確認する。
3. プリンターの USB 識別子に合わせて Compose の `PRINTER_VID` と `PRINTER_PID` を設定し、コンテナを再作成してテスト発券する。Windows + WSL 2 の USB 直接印刷では、Windows のプリンタードライバーや印刷キューは使用しない。

プリンターが見つからない場合は、Linux 側での USB 認識、Docker のデバイス割り当て、VID/PID を順に確認する。使用中のエラーが出た場合は、ほかのアプリやコンテナが同じプリンターを開いていないか確認する。

文字は CP932 で直接送信する。漢字の印字には、その文字コードを解釈できるプリンターと必要な内蔵フォントが必要。

| 機種 | USB 直接印刷の確認状況 |
| --- | --- |
| MUNBYN ITPP047P | Windows + WSL 2 + Docker で、修正後にブラウザから発券して実機で印刷を確認。 |
| 富士通 FP-510 | 今回のUSB処理に差し替えた環境で、実機印刷を確認。漢字は `FS &`（漢字モード有効化）と `FS C 1`（Shift_JIS指定）を追加した状態で正常に印字できたとの報告あり。 |

### Docker から Bluetooth レシートプリンターに印刷（Linux）

1. Ubuntu 側でプリンターとペアリングし、Bluetooth Classic の Serial Port Profile（SPP/RFCOMM）が使えることを確認する。Windows + WSL 2 で試す場合は、USB Bluetooth アダプターを usbipd-win で WSL に渡し、WSL 側でペアリングする。
2. Compose の `queue` サービスで、`network_mode: host` を設定して既存の `ports` を外す。同じ PC のブラウザから使う場合は `LISTEN_HOST=127.0.0.1` を設定し、`http://localhost:8000` を開く。
3. `PRINTER_TRANSPORT=bluetooth` と `PRINTER_BT_ADDRESS`（ペアリングしたプリンターの Bluetooth アドレス）を設定する。RFCOMM チャネルは既定で `1`。`PRINTER_BT_CHANNEL` で変更できる。

MUNBYN ITPP047P は WSL 2 の Ubuntu 上でコンテナから直接 Bluetooth 接続し、ブラウザでの発券と実機印刷を確認した。Windows の印刷キューと仮想 COM ポートは使わない。Ubuntu を直接起動した PC での試験は未実施。

### ローカルで起動（Docker を使わない場合）

```bash
pip install -r requirements.txt
python init_db.py                                   # 初回のみ（DB初期化）
python app.py                                       # 開発サーバー
waitress-serve --host=0.0.0.0 --port=8000 app:app   # 本番起動（Waitress）
```

ビルド・テスト・DBリセット、および WSL（Windows）でのハマりどころは [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) を参照。

---

## ドキュメント

* [ドキュメント一覧（Index）](docs/README.md) — 各種ドキュメントへのポータル
* [業務要件定義書](docs/REQUIREMENTS.md) — 解決したい課題や業務仕様
* [システム設計書](docs/ARCHITECTURE.md) — 技術スタック、データベース、API
* [開発・環境構築ガイド](docs/DEVELOPMENT.md) — 環境構築、テスト、WSL固有の注意点
* [現場での使い方](docs/USE_CASES.md) — 窓口でどう使われ、なぜこの形なのか
* 導入自治体一覧 → [MADO/FORKED_SITES.md](https://github.com/Memuro-Town/MADO/blob/main/FORKED_SITES.md)（全パッケージ共通）

---

## 機能・画面構成

| URL | 説明 | 利用者 |
|-----|------|--------|
| `/` | 発券画面 | 来庁者（タブレット設置） |
| `/processing` | 処理画面 | 職員（呼び出し・対応操作） |
| `/display` | 案内表示 | ロビーモニター（大画面表示） |

導入はレシートプリンターと発券画面（`/`）のみの**スモールスタート**で始められる。

- **`/processing`** は後から追加した。待ち時間・処理時間のログ取得と、窓口を離れた職員が自席から混雑状況を把握できるようにするため。
- **`/display`** も後から追加した。音声呼び出しだけでは来庁者が気づかないケースがあるため、視覚でも呼び出し状況を確認できるように。

### カテゴリ番号帯

| カテゴリ | 番号帯 | 用途 |
|---------|--------|------|
| A | 001–499 | 一般窓口（初級） |
| B | 500–799 | 専門窓口（中級） |
| C | 800–999 | その他（正職員） |
| D | —      | 印刷なし・窓口外来庁者カウント用 |

表示番号が `CATEGORY_MAX`（A=499、B=799、C/D=999）を超えると、そのカテゴリの開始番号へ戻る（ラップ）。表示番号は窓口向けの見た目用であり、チケットの一意識別は `event_logs.id`（`event_log_id`）を使う。`config.py` の開始値は、日内で帯を使い切らないよう余裕を取って設定すること。

### フォーク時の番号設定

各自治体の窓口構成と1日の想定発券数に合わせて、config.py の CATEGORY_START・CATEGORY_MAX を調整してください。A/B/C の番号帯は重ならないように設定してください。既定の上限は A=499、B=799、C=999、D=999 です。桁数を増やす場合は、印刷券・職員画面・案内モニターの表示を確認してください。

設定変更は運用開始前に行い、稼働中に変更する場合は既存の発券番号との整合を確認してください。上限超過後は開始番号へ戻るため、表示番号は同日中に再利用されます。未対応・対応中の同じ番号が残らないよう、想定発券数に対して余裕を持たせてください。チケットの識別には event_log_id を使用します。D の来庁者数はカウンター値ではなく、当日の発券ログ件数から集計してください。

**初めて触る方:** このシステムが何のためにあるか・現場でどう使われるかは [docs/USE_CASES.md](docs/USE_CASES.md) から読むと分かりやすい。

カテゴリの設計意図・2枚印字の理由・窓口運用モデルの詳細は [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)・[docs/REQUIREMENTS.md](docs/REQUIREMENTS.md) を参照。

---

## パッケージ構成（全体像）

```mermaid
graph TD
    queue["📟 queue（このリポジトリ）<br/>番号発券 ✅ 本番稼働中"]
    hub["🗄️ hub<br/>住民情報データ出力<br/>MADO-packages ✅ 公開済み"]
    form["📄 form<br/>申請書作成支援<br/>MADO-packages・順次公開"]
    care["🕊️ care<br/>おくやみ手続き<br/>MADO-packages・順次公開"]
    move["🏠 move<br/>住民異動支援<br/>MADO-packages・順次公開"]

    hub --> form
    hub --> care
    hub --> move
    queue -.- |独立動作| hub
```

`queue` は受付ネットワーク上で独立して動作する。`hub` 以降は [MADO-packages](https://github.com/Memuro-Town/MADO-packages) にまとめており、現在は `hub` のみ公開。全体の地図は [MADO](https://github.com/Memuro-Town/MADO#パッケージ構成) が一次情報。

---

## 技術スタック

- **Framework**: Flask 3.x
- **Language**: Python 3.14
- **WSGI サーバー**: Waitress
- **Database**: SQLite（別途DBサーバー不要。接続設定の詳細は [ARCHITECTURE.md §2.4](docs/ARCHITECTURE.md#24-sqlite-接続設定pragma)）
- **USB レシートプリンター**: [確認機種と構成](#docker-から-usb-レシートプリンターに印刷)
- **ブラウザ**: Chrome / Edge（最新版）

`hub` 以降の技術スタックは [MADO-packages](https://github.com/Memuro-Town/MADO-packages) を参照。

---

## Contributing

バグ報告・ドキュメント修正・設計議論、どこからでも歓迎する。各自治体の固有仕様はフォークで自由に派生してよい。

- **このリポジトリの Issue** — 番号発券（queue）固有の話
- **[MADO](https://github.com/Memuro-Town/MADO) の Issue** — 方針・パッケージ横断の議論
- **[MADO-packages](https://github.com/Memuro-Town/MADO-packages) の Issue** — hub など住民情報まわり

リポジトリ分割と進め方の案内: [Issue #27](https://github.com/Memuro-Town/MADO-queue/issues/27)

貢献ガイドは [CONTRIBUTING.md](CONTRIBUTING.md)、行動規範は [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)、脆弱性の報告は [SECURITY.md](SECURITY.md) を参照。

---

## 導入自治体

→ [MADO/FORKED_SITES.md](https://github.com/Memuro-Town/MADO/blob/main/FORKED_SITES.md)（全パッケージ共通。プロジェクト入口で一元管理）

ローカルに残している [docs/FORKED_SITES.md](docs/FORKED_SITES.md) は参照用の控え。更新の一次情報は MADO 側。

---

## License

MIT License — Copyright (c) Memuro Town

詳細は [LICENSE](LICENSE) を参照。

本リポジトリのコードは参考実装であり、各自治体での法令適合性・業務適合性は導入主体が確認すること。
