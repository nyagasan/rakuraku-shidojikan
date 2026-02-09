"""
イベントのフィルタリングモジュール
"""


def filter_seminar_events(events, keywords, exclude_keywords=None):
    """
    キーワードでゼミ関連イベントをフィルタリング

    Args:
        events: イベントのリスト
        keywords: 抽出キーワードのリスト
        exclude_keywords: 除外キーワードのリスト（オプション）

    Returns:
        フィルタリングされたイベントのリスト
    """
    if exclude_keywords is None:
        exclude_keywords = []

    seminar_events = []
    for event in events:
        summary = event['summary'].lower()
        description = event.get('description', '').lower()

        # 除外キーワードチェック
        if any(exclude_kw.lower() in summary or exclude_kw.lower() in description
               for exclude_kw in exclude_keywords):
            continue

        # 抽出キーワードチェック
        if any(kw.lower() in summary or kw.lower() in description for kw in keywords):
            seminar_events.append(event)

    return seminar_events


def preview_events(events, limit=10):
    """
    イベントのプレビューを表示

    Args:
        events: イベントのリスト
        limit: 表示する最大件数
    """
    print(f"\n抽出されたイベント: {len(events)}件")
    print("=" * 80)

    for i, event in enumerate(events[:limit]):
        start = event['start'].strftime('%Y/%m/%d %H:%M')
        end = event['end'].strftime('%H:%M')
        duration = (event['end'] - event['start']).total_seconds() / 3600

        print(f"{i+1}. {event['summary']}")
        if event.get('is_all_day', False):
            print(f"   日時: {start} - {end} (全日イベント)")
        else:
            print(f"   日時: {start} - {end} ({duration:.1f}時間)")
        if event.get('location'):
            print(f"   場所: {event['location']}")
        print()

    if len(events) > limit:
        print(f"... 他 {len(events) - limit}件")
        print()
