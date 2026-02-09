"""
活動記録の内容生成モジュール
"""
import random


# テンプレート定義
ACTIVITY_TEMPLATES = {
    'ゼミ': [
        'ゼミにてPD3の進行における相談',
        'ゼミにおける研究テーマの検討と議論',
        'ゼミでの進捗報告と今後の方針決定',
        'ゼミにて実験結果の分析と考察',
    ],
    '発表': [
        '研究発表の準備と資料作成',
        '発表スライドの作成と内容の精査',
        '発表練習とフィードバックの反映',
        '研究成果の発表と質疑応答',
    ],
    '学会': [
        '学会発表に向けた準備と資料作成',
        '学会参加と最新研究動向の調査',
        '学会発表の実施と質疑応答',
        '学会での知見を研究に活かすための検討',
    ],
    '勉強会': [
        '勉強会における専門知識の習得',
        '勉強会での文献輪講と議論',
        '専門書を用いた勉強会の実施',
        '勉強会における技術的知見の共有',
    ],
    '輪講': [
        '専門書を用いた輪講の実施',
        '輪講における文献の精読と発表',
        '輪講での議論を通じた理解の深化',
    ],
    'default': [
        'プロジェクト活動における研究推進',
        '研究テーマに関する調査と検討',
        'プロジェクトの進捗確認と方針決定',
        '研究活動における実験と分析',
    ]
}

GUIDANCE_TEMPLATES = [
    '研究テーマに関する指導と議論',
    '研究の方向性についての指導',
    '実験・分析手法に関する指導',
    'プロジェクト推進に関する助言と指導',
    '研究課題の解決に向けた指導',
    '研究成果のまとめ方についての指導',
]


def generate_activity_content(event_summary):
    """
    イベント名から活動内容を生成

    Args:
        event_summary: イベントの要約（タイトル）

    Returns:
        生成された活動内容
    """
    summary_lower = event_summary.lower()

    # キーワードに基づいてテンプレートを選択
    for keyword, templates in ACTIVITY_TEMPLATES.items():
        if keyword.lower() in summary_lower:
            return random.choice(templates)

    # マッチしない場合はデフォルト
    return random.choice(ACTIVITY_TEMPLATES['default'])


def generate_guidance_content():
    """
    指導内容を生成

    Returns:
        生成された指導内容
    """
    return random.choice(GUIDANCE_TEMPLATES)


def generate_content_for_events(events):
    """
    複数のイベントから統合された内容を生成

    Args:
        events: イベントのリスト

    Returns:
        (activity_content, guidance_content)のタプル
    """
    if len(events) == 1:
        activity_content = generate_activity_content(events[0]['summary'])
        guidance_content = generate_guidance_content()
    else:
        # 複数イベントの場合は統合
        activity_parts = []
        for event in events:
            activity_parts.append(generate_activity_content(event['summary']))

        # 重複を除去して統合
        unique_activities = list(set(activity_parts))
        if len(unique_activities) == 1:
            activity_content = unique_activities[0]
        else:
            activity_content = '、'.join(unique_activities[:2])  # 最大2つまで

        guidance_content = generate_guidance_content()

    return activity_content, guidance_content
