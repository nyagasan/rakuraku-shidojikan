"""
CSV生成モジュール
"""
import csv
from datetime import timedelta
from collections import defaultdict
from .content_generator import generate_content_for_events


def get_week_range(date, start_day='sunday'):
    """
    指定された日付が属する週の開始日と終了日を取得

    Args:
        date: 対象日付
        start_day: 週の開始日 ('sunday' or 'monday')

    Returns:
        (week_start, week_end)のタプル
    """
    if start_day == 'sunday':
        # 日曜日を週の開始とする
        days_since_sunday = (date.weekday() + 1) % 7
        week_start = date - timedelta(days=days_since_sunday)
    else:
        # 月曜日を週の開始とする
        days_since_monday = date.weekday()
        week_start = date - timedelta(days=days_since_monday)

    week_end = week_start + timedelta(days=6)
    return week_start, week_end


def group_by_week(events, start_day='sunday'):
    """
    イベントを週単位でグループ化

    Args:
        events: イベントのリスト
        start_day: 週の開始日

    Returns:
        週ごとのイベント辞書 {(week_start, week_end): [events]}
    """
    weeks = defaultdict(list)

    for event in events:
        event_date = event['start'].date()
        week_start, week_end = get_week_range(event_date, start_day)
        week_key = (week_start, week_end)
        weeks[week_key].append(event)

    return dict(weeks)


def calculate_hours(events, calendar_bonus=1.0):
    """
    活動時間を計算

    Args:
        events: イベントのリスト
        calendar_bonus: カレンダー時間に追加する時間（時間単位）

    Returns:
        合計時間（小数点第1位まで）
    """
    total_hours = 0
    for event in events:
        # 全日イベントは基本的に除外（ただし「池の平」「学会」は例外）
        if event.get('is_all_day', False):
            summary = event['summary'].lower()
            # 池の平または学会が含まれる場合はカウント
            if '池の平' not in event['summary'] and '学会' not in event['summary']:
                continue

        duration = (event['end'] - event['start']).total_seconds() / 3600
        total_hours += duration

    # ボーナス時間を追加
    total_hours += calendar_bonus

    return round(total_hours, 1)


def generate_activity_records(weekly_events, calendar_bonus=1.0, guidance_ratio=0.75, max_guidance_hours=40.0,
                            summer_bonus=None, winter_bonus=None, vacation_periods=None):
    """
    週ごとのイベントから活動記録を生成

    Args:
        weekly_events: 週ごとのイベント辞書
        calendar_bonus: カレンダー時間に追加する時間（通常期間）
        guidance_ratio: 指導時間の割合
        max_guidance_hours: 週の最大指導時間
        summer_bonus: 夏休み期間のボーナス（オプション）
        winter_bonus: 冬休み期間のボーナス（オプション）
        vacation_periods: 休暇期間の辞書（オプション）

    Returns:
        活動記録のリスト
    """
    from datetime import datetime

    records = []

    for (week_start, week_end), events in sorted(weekly_events.items()):
        # 期間に応じたボーナスを決定
        bonus = calendar_bonus

        if vacation_periods and summer_bonus and winter_bonus:
            # 夏休み期間のチェック
            if vacation_periods.get('summer'):
                summer_start = datetime.strptime(vacation_periods['summer']['start'], '%Y/%m/%d').date()
                summer_end = datetime.strptime(vacation_periods['summer']['end'], '%Y/%m/%d').date()
                if summer_start <= week_start <= summer_end:
                    bonus = summer_bonus

            # 冬休み期間のチェック
            if vacation_periods.get('winter'):
                winter_start = datetime.strptime(vacation_periods['winter']['start'], '%Y/%m/%d').date()
                winter_end = datetime.strptime(vacation_periods['winter']['end'], '%Y/%m/%d').date()
                if winter_start <= week_start <= winter_end:
                    bonus = winter_bonus

        # 活動時間の計算
        activity_hours = calculate_hours(events, bonus)

        # 指導時間の計算（最大値で制限）
        guidance_hours = round(activity_hours * guidance_ratio, 1)
        if guidance_hours > max_guidance_hours:
            guidance_hours = max_guidance_hours

        # 内容の生成
        activity_content, guidance_content = generate_content_for_events(events)

        record = {
            'start_date': week_start.strftime('%Y/%m/%d'),
            'end_date': week_end.strftime('%Y/%m/%d'),
            'activity_hours': activity_hours,
            'activity_content': activity_content,
            'guidance_hours': guidance_hours,
            'guidance_content': guidance_content
        }
        records.append(record)

    return records


def save_to_csv(records, output_path):
    """
    活動記録をCSVファイルに保存

    Args:
        records: 活動記録のリスト
        output_path: 出力ファイルパス

    Returns:
        保存したレコード数
    """
    fieldnames = ['start_date', 'end_date', 'activity_hours', 'activity_content',
                 'guidance_hours', 'guidance_content']

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    return len(records)


def preview_records(records, limit=5):
    """
    生成された活動記録のプレビューを表示

    Args:
        records: 活動記録のリスト
        limit: 表示する最大件数
    """
    print(f"\n生成された活動記録: {len(records)}件")
    print("=" * 80)

    for i, record in enumerate(records[:limit]):
        print(f"{i+1}. {record['start_date']} 〜 {record['end_date']}")
        print(f"   活動時間: {record['activity_hours']}時間")
        print(f"   活動内容: {record['activity_content']}")
        print(f"   指導時間: {record['guidance_hours']}時間")
        print(f"   指導内容: {record['guidance_content']}")
        print()

    if len(records) > limit:
        print(f"... 他 {len(records) - limit}件")
        print()
