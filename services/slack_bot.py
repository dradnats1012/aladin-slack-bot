import os
import re
import random
import threading
import traceback

import requests as req
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from services.aladin import call_api
from services.openai_service import get_book_summary
from db import get_db

slack_client = WebClient(token=os.getenv('SLACK_BOT_TOKEN'))
SLACK_CHANNEL = os.getenv('SLACK_CHANNEL', '#general')


def _pick_random_book():
    """베스트셀러 + 신간에서 랜덤 1권 선택"""
    best = call_api('ItemList.aspx', {
        'QueryType': 'Bestseller',
        'MaxResults': 20,
        'SearchTarget': 'Book',
    })
    new = call_api('ItemList.aspx', {
        'QueryType': 'ItemNewAll',
        'MaxResults': 20,
        'SearchTarget': 'Book',
    })
    books = best.get('item', []) + new.get('item', [])
    if not books:
        return None
    return random.choice(books)


def _save_recommendation_log(book, summary, source='scheduler'):
    """추천 기록을 DB에 저장"""
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO recommendation_logs (title, author, isbn, cover, link, summary, source) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    book.get('title', ''),
                    book.get('author', ''),
                    book.get('isbn13', ''),
                    book.get('cover', ''),
                    book.get('link', ''),
                    summary,
                    source,
                ),
            )
        db.commit()
    except Exception as e:
        print(f'[SlackBot] 추천 기록 저장 오류: {e}')
    finally:
        db.close()


def _send_recommendation(channel):
    """도서 추천 메시지를 지정 채널에 전송"""
    book = _pick_random_book()
    if not book:
        print('[SlackBot] 도서 목록을 가져올 수 없습니다.')
        return

    title = book.get('title', '제목 없음')
    author = book.get('author', '저자 미상')
    cover = book.get('cover', '')
    link = book.get('link', '')

    summary = _get_or_create_summary(title, author)
    blocks = _build_blocks(title, author, cover, link, summary)

    slack_client.chat_postMessage(
        channel=channel,
        text=f'오늘의 추천 도서: {title}',
        blocks=blocks,
    )
    _save_recommendation_log(book, summary, source='scheduler')
    print(f'[SlackBot] 추천 도서 전송 완료: {title}')


def send_daily_recommendation():
    try:
        _send_recommendation(SLACK_CHANNEL)
    except SlackApiError as e:
        print(f'[SlackBot] Slack API 오류: {e.response["error"]}')
    except Exception as e:
        print(f'[SlackBot] 오류: {e}')
        traceback.print_exc()


def handle_slash_command(channel_id, response_url):
    """슬래시 커맨드 백그라운드 처리: 추천 생성 후 response_url로 응답"""
    try:
        book = _pick_random_book()
        if not book:
            req.post(response_url, json={
                'response_type': 'ephemeral',
                'text': '도서 목록을 가져올 수 없습니다.',
            })
            return

        title = book.get('title', '제목 없음')
        author = book.get('author', '저자 미상')
        cover = book.get('cover', '')
        link = book.get('link', '')

        summary = _get_or_create_summary(title, author)
        blocks = _build_blocks(title, author, cover, link, summary)

        req.post(response_url, json={
            'response_type': 'in_channel',
            'text': f'오늘의 추천 도서: {title}',
            'blocks': blocks,
        })
        _save_recommendation_log(book, summary, source='slash_command')
        print(f'[SlackBot] 슬래시 커맨드 추천 완료: {title}')

    except Exception as e:
        print(f'[SlackBot] 슬래시 커맨드 오류: {e}')
        traceback.print_exc()
        req.post(response_url, json={
            'response_type': 'ephemeral',
            'text': f'오류가 발생했습니다: {e}',
        })


def handle_history_command(response_url, count=10):
    """추천 기록 조회 슬래시 커맨드 백그라운드 처리"""
    try:
        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute(
                    "SELECT title, author, link, source, created_at "
                    "FROM recommendation_logs ORDER BY created_at DESC LIMIT %s",
                    (count,),
                )
                logs = cur.fetchall()
        finally:
            db.close()

        if not logs:
            req.post(response_url, json={
                'response_type': 'ephemeral',
                'text': '아직 추천 기록이 없습니다.',
            })
            return

        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"📖 최근 추천 기록 ({len(logs)}건)",
                    "emoji": True,
                },
            },
            {"type": "divider"},
        ]

        for i, log in enumerate(logs, 1):
            date_str = log['created_at'].strftime('%Y-%m-%d %H:%M')
            source_label = '자동' if log['source'] == 'scheduler' else '수동'
            link = log.get('link', '')
            title = log.get('title', '제목 없음')
            title_text = f"<{link}|{title}>" if link else title

            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*{i}.* {title_text}\n✍️ {log.get('author', '저자 미상')} | 📅 {date_str} | 🏷️ {source_label}",
                },
            })

        blocks.append({"type": "divider"})

        req.post(response_url, json={
            'response_type': 'ephemeral',
            'text': f'최근 추천 기록 {len(logs)}건',
            'blocks': blocks,
        })
        print(f'[SlackBot] 추천 기록 조회 완료: {len(logs)}건')

    except Exception as e:
        print(f'[SlackBot] 추천 기록 조회 오류: {e}')
        traceback.print_exc()
        req.post(response_url, json={
            'response_type': 'ephemeral',
            'text': f'오류가 발생했습니다: {e}',
        })


def _get_or_create_summary(title, author):
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "SELECT summary FROM ai_cache WHERE title=%s AND author=%s",
                (title, author),
            )
            cached = cur.fetchone()
        if cached:
            return cached['summary']
    finally:
        db.close()

    summary = get_book_summary(title, author)

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "INSERT IGNORE INTO ai_cache (title, author, summary) VALUES (%s, %s, %s)",
                (title, author, summary),
            )
        db.commit()
    finally:
        db.close()

    return summary


def _to_slack_mrkdwn(text):
    """마크다운을 Slack mrkdwn 포맷으로 변환"""
    text = re.sub(r'\*\*(.+?)\*\*', r'*\1*', text)
    text = re.sub(r'__(.+?)__', r'_\1_', text)
    text = re.sub(r'#{1,6}\s*(.+)', r'*\1*', text)
    return text


def _build_blocks(title, author, cover, link, summary):
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "📚 오늘의 추천 도서",
                "emoji": True,
            },
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*<{link}|{title}>*\n✍️ {author}",
            },
        },
    ]

    if cover:
        blocks[-1]["accessory"] = {
            "type": "image",
            "image_url": cover,
            "alt_text": title,
        }

    blocks.append({
        "type": "section",
        "text": {
            "type": "mrkdwn",
            "text": f"*AI 요약*\n{_to_slack_mrkdwn(summary)}",
        },
    })
    blocks.append({"type": "divider"})
    blocks.append({
        "type": "context",
        "elements": [
            {
                "type": "mrkdwn",
                "text": "알라딘 베스트셀러 + 신간 도서에서 매일 추천해드립니다.",
            }
        ],
    })

    return blocks
