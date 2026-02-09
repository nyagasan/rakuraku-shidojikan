# 生成されたファイル出力用ディレクトリ

`generate_activities.py` で生成された CSV ファイルがここに出力されます。

## ファイル形式

- **活動記録 CSV**: `activities.csv`
  - 各列: start_date, end_date, activity_hours, activity_content, guidance_hours, guidance_content

## 使用方法

1. CSV ファイルをテキストエディタで確認・編集
2. 必要に応じて活動内容や時間を修正
3. Web システムに登録

## 注意事項

- CSV は UTF-8 エンコーディングで保存してください
- 半角カタカナは使用しないでください（Web システム非対応）
