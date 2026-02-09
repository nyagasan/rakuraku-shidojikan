# ICS ファイル配置用ディレクトリ

Google Calendar からエクスポートした ICS ファイルをここに配置してください。

## 準備方法

1. Google Calendar にアクセス
2. 設定 → インポート/エクスポート
3. カレンダーをエクスポート
4. ダウンロードされた ZIP ファイルを解凍
5. `.ics` ファイルをこのディレクトリに配置

## 実行

```bash
python generate_activities.py input/calendar.ics
```
