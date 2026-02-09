#!/usr/bin/env python3
"""
活動記録生成スクリプト

Usage:
    python generate_activities.py <ics_file> [--auto]
"""
import sys
import os
from datetime import datetime
import yaml
import argparse

# ライブラリのインポート
from lib import (
    parse_ics,
    filter_by_period,
    filter_seminar_events,
    preview_events,
    group_by_week,
    generate_activity_records,
    save_to_csv,
    preview_records,
)


def load_config(config_path='config.yaml'):
    """設定ファイルを読み込む"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def confirm_keywords(default_keywords, auto_mode=False):
    """
    キーワードの確認と編集

    Args:
        default_keywords: デフォルトのキーワードリスト
        auto_mode: 自動モード（ユーザー入力をスキップ）

    Returns:
        確認されたキーワードリスト
    """
    print("\n" + "=" * 80)
    print("ステップ1: フィルタリングキーワードの確認")
    print("=" * 80)
    print("\n現在のキーワード:")
    for i, kw in enumerate(default_keywords, 1):
        print(f"  {i}. {kw}")

    if auto_mode:
        print("\n✓ 自動モード: デフォルトのキーワードを使用します")
        return default_keywords

    print("\nこのキーワードでイベントを抽出します。")
    print("変更する場合は 'edit'、そのまま進む場合は Enter を押してください。")

    choice = input("> ").strip().lower()

    if choice == 'edit':
        print("\n新しいキーワードをカンマ区切りで入力してください:")
        new_keywords_str = input("> ").strip()
        if new_keywords_str:
            keywords = [kw.strip() for kw in new_keywords_str.split(',')]
            print(f"\nキーワードを更新しました: {keywords}")
            return keywords

    return default_keywords


def confirm_csv(csv_path, auto_mode=False):
    """
    生成されたCSVの確認

    Args:
        csv_path: CSVファイルのパス
        auto_mode: 自動モード（ユーザー入力をスキップ）

    Returns:
        True: 承認, False: 中止
    """
    print("\n" + "=" * 80)
    print(f"CSVファイルを生成しました: {csv_path}")
    print("=" * 80)

    if auto_mode:
        print("\n✓ 自動モード: CSVファイルを自動承認します")
        return True

    print("\nファイルを確認して、必要に応じて編集してください。")
    print("確認・編集が完了したら 'ok' と入力してください。")
    print("中止する場合は 'cancel' と入力してください。")

    while True:
        choice = input("> ").strip().lower()
        if choice == 'ok':
            return True
        elif choice == 'cancel':
            return False
        else:
            print("'ok' または 'cancel' を入力してください。")


def main():
    """メイン処理"""
    # 引数パース
    parser = argparse.ArgumentParser(description='ICSファイルから活動記録を生成')
    parser.add_argument('ics_file', help='ICSファイルのパス')
    parser.add_argument('--auto', action='store_true', help='自動モード（ユーザー入力をスキップ）')
    args = parser.parse_args()

    ics_file = args.ics_file
    auto_mode = args.auto

    if not os.path.exists(ics_file):
        print(f"Error: ファイルが見つかりません: {ics_file}")
        sys.exit(1)

    # 設定ファイルの読み込み
    try:
        config = load_config()
    except FileNotFoundError:
        print("Error: config.yaml が見つかりません")
        sys.exit(1)

    print("=" * 80)
    print("楽々指導時間 - 活動記録生成ツール")
    print("=" * 80)

    # ステップ1: キーワードの確認
    keywords = confirm_keywords(config['keywords'], auto_mode)

    # ステップ2: ICSファイルの解析
    print("\n" + "=" * 80)
    print("ステップ2: ICSファイルの解析")
    print("=" * 80)
    print(f"\nICSファイルを解析中: {ics_file}")

    events = parse_ics(ics_file)
    print(f"✓ 全イベント数: {len(events)}件")

    # 期間でフィルタリング
    period_start = datetime.strptime(config['period']['start'], '%Y/%m/%d')
    period_end = datetime.strptime(config['period']['end'], '%Y/%m/%d')
    events = filter_by_period(events, period_start, period_end)
    print(f"✓ 対象期間内のイベント: {len(events)}件")

    # ステップ3: ゼミイベントのフィルタリング
    print("\n" + "=" * 80)
    print("ステップ3: ゼミイベントの抽出")
    print("=" * 80)

    seminar_events = filter_seminar_events(
        events,
        keywords,
        config.get('exclude_keywords', [])
    )

    if not seminar_events:
        print("\n⚠ ゼミイベントが見つかりませんでした。")
        print("キーワードを変更して再実行してください。")
        sys.exit(0)

    preview_events(seminar_events)

    # ステップ4: 週単位でグループ化
    print("=" * 80)
    print("ステップ4: 週単位でグループ化")
    print("=" * 80)

    weekly_events = group_by_week(
        seminar_events,
        config['week']['start_day']
    )
    print(f"✓ {len(weekly_events)}週分の活動記録を生成します")

    # ステップ5: 活動記録の生成
    print("\n" + "=" * 80)
    print("ステップ5: 活動記録の生成")
    print("=" * 80)

    records = generate_activity_records(
        weekly_events,
        calendar_bonus=config['time']['calendar_bonus'],
        guidance_ratio=config['time']['guidance_ratio'],
        max_guidance_hours=config['time'].get('max_guidance_hours', 40.0),
        summer_bonus=config['time'].get('summer_bonus'),
        winter_bonus=config['time'].get('winter_bonus'),
        vacation_periods=config.get('vacation_periods')
    )

    preview_records(records)

    # 合計時間の表示
    total_activity = sum(r['activity_hours'] for r in records)
    total_guidance = sum(r['guidance_hours'] for r in records)
    print(f"合計活動時間: {total_activity}時間")
    print(f"合計指導時間: {total_guidance}時間")

    # ステップ6: CSV保存
    print("\n" + "=" * 80)
    print("ステップ6: CSVファイルの保存")
    print("=" * 80)

    output_path = 'output/activities.csv'
    count = save_to_csv(records, output_path)
    print(f"✓ {count}件の活動記録を保存しました")

    # ステップ7: ユーザー確認
    confirmed = confirm_csv(output_path, auto_mode)

    if confirmed:
        print("\n" + "=" * 80)
        print("次のステップ:")
        print("=" * 80)
        print("1. Webシステムにログイン（手動）")
        print("2. Claude Codeで以下のように指示:")
        print(f"   'output/activities.csv の内容を活動記録システムに登録してください'")
        print("\n処理を完了しました。")
    else:
        print("\n処理を中止しました。")
        print(f"CSVファイルは {output_path} に保存されています。")


if __name__ == '__main__':
    main()
