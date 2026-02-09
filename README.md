# ラクラク指導時間 - 活動記録自動生成・登録システム

Google CalendarのICSファイルから活動記録を自動生成し、Webシステムに登録するツール

## 機能

1. **ICS解析**: Google CalendarからエクスポートしたICSファイルを解析
2. **スマートフィルタリング**: ゼミ関連イベントを自動抽出（キーワード設定可能）
3. **活動記録生成**: 自動的にそれっぽい内容を生成
4. **CSV確認・編集**: 生成された記録をCSVで確認・編集
5. **手動登録**: Webシステムに手動でレコードを登録

## 必須要件

### Python パッケージ
- Python 3.8以上
- `icalendar`, `python-dateutil`, `pyyaml`

### Claude Code の MCP サーバー
- **chrome-devtools MCP**: Webシステムへの登録に必要

```bash
# Claude Code で chrome-devtools MCP をセットアップ
claude mcp add chrome-devtools npx chrome-devtools-mcp@latest
```

## クイックスタート

### 1. 環境準備

```bash
# 依存パッケージのインストール
pip install -r requirements.txt
```

### 2. ICSファイルの準備

Google Calendarから対象期間のICSファイルをエクスポート：
1. Google Calendar → 設定 → インポート/エクスポート
2. エクスポートしたzipを解凍
3. 該当するICSファイルを `input/` ディレクトリに配置

### 3. 活動記録の生成

```bash
python generate_activities.py input/calendar.ics
```

対話形式で以下を実行：
- ステップ1: フィルタリングキーワードの確認
- ステップ2: ICSファイルの解析
- ステップ3: ゼミイベントの抽出
- ステップ4: 週単位でグループ化
- ステップ5: 活動記録の生成
- ステップ6: CSVファイルの保存
- ステップ7: ユーザー確認

### 4. CSVの確認・編集

生成された `output/activities.csv` をテキストエディタ/Excelなどで確認・編集

### 5. ログインと登録

1. Webシステムにログイン（手動）
2. Claude Codeを使用してCSVの内容をシステムに登録
   - ブラウザ自動操作で各レコードの登録フォームに入力
   - 複数レコードを順次登録

## ディレクトリ構成

```
rakuraku-shidojikan/
├── README.md                    # このファイル
├── requirements.txt             # Python依存パッケージ
├── generate_activities.py       # メインスクリプト
├── config.yaml                  # 設定ファイル
├── input/                       # ICSファイル配置用
│   └── .gitkeep
├── output/                      # 生成されたCSVファイル
│   └── .gitkeep
└── lib/                         # ライブラリ
    ├── ics_parser.py           # ICS解析
    ├── event_filter.py         # イベントフィルタリング
    ├── content_generator.py    # 内容生成
    └── csv_generator.py        # CSV生成
```

## 設定（config.yaml）

```yaml
# フィルタリングキーワード
keywords:
  - ゼミ
  - 発表
  - 学会
  - 勉強会
  - 輪講
  - プレゼン
  - 池の平

# 除外キーワード
exclude_keywords:
  - 休講
  - キャンセル
  - 中止
  - スキップ

# 時間計算の設定
time:
  calendar_bonus: 6.1           # 通常期間のボーナス時間（h）
  summer_bonus: 20.0            # 夏休み期間のボーナス時間（h）
  winter_bonus: 20.0            # 冬休み期間のボーナス時間（h）
  guidance_ratio: 0.27          # 指導時間の割合（活動時間の何%か）
  max_guidance_hours: 10.0      # 週の最大指導時間（h）

# 休暇期間の定義
vacation_periods:
  summer:
    start: 2025/08/01
    end: 2025/09/30
  winter:
    start: 2025/12/01
    end: 2026/01/31

# 対象期間
period:
  start: 2025/04/13
  end: 2026/02/28

# 週の定義
week:
  start_day: sunday
```

## 生成されるCSVの形式

| start_date | end_date | activity_hours | activity_cointent | guidance_hours | guidance_content |
|------------|----------|----------------|------------------|----------------|------------------|
| 2025/04/06 | 2025/04/12 | 3.0 | ゼミにてPD3の進行における相談 | 2.3 | 研究テーマに関する指導と議論 |

## トラブルシューティング

### ICSファイルが読み込めない
- ファイルがUTF-8エンコーディングか確認
- Google Calendar以外のicsファイルの場合は対応していない可能性

### キーワードで拾えないイベントがある
- `config.yaml` のキーワードを追加
- または生成されたCSVを手動で編集

### 期待した活動時間が計算されていない
- `config.yaml` の `calendar_bonus`、`summer_bonus`、`winter_bonus` の値を確認
- 対象期間が `vacation_periods` で定義されているか確認
- 直接CSVを編集して時間を修正

### Webシステムへの登録が失敗する
- ログインセッションが切れている可能性
- 各フォームの必須項目（特に `guidance_content`）が空になっていないか確認
- 入力値に半角カタカナが含まれていないか確認（システムで不可）
