"""
ICSファイルの解析モジュール
"""
from icalendar import Calendar
from datetime import datetime, date


def parse_ics(file_path):
    """
    ICSファイルを解析してイベントリストを返す

    Args:
        file_path: ICSファイルのパス

    Returns:
        イベントのリスト
    """
    with open(file_path, 'rb') as f:
        cal = Calendar.from_ical(f.read())

    events = []
    for component in cal.walk():
        if component.name == "VEVENT":
            # 開始・終了時刻の取得
            start = component.get('dtstart').dt
            end = component.get('dtend').dt

            # 全日イベントかどうかを判定
            is_all_day = isinstance(start, date) and not isinstance(start, datetime)

            # datetimeオブジェクトに統一
            if isinstance(start, date) and not isinstance(start, datetime):
                start = datetime.combine(start, datetime.min.time())
            if isinstance(end, date) and not isinstance(end, datetime):
                end = datetime.combine(end, datetime.min.time())

            event = {
                'summary': str(component.get('summary', '')),
                'start': start,
                'end': end,
                'description': str(component.get('description', '')),
                'location': str(component.get('location', '')),
                'is_all_day': is_all_day
            }
            events.append(event)

    return events


def filter_by_period(events, start_date, end_date):
    """
    期間でイベントをフィルタリング

    Args:
        events: イベントのリスト
        start_date: 開始日（datetime）
        end_date: 終了日（datetime）

    Returns:
        フィルタリングされたイベントのリスト
    """
    filtered = []
    for event in events:
        event_date = event['start']

        # タイムゾーンを除去して比較
        if hasattr(event_date, 'replace'):
            event_date_naive = event_date.replace(tzinfo=None)
        else:
            event_date_naive = event_date

        if start_date <= event_date_naive <= end_date:
            filtered.append(event)

    return filtered
