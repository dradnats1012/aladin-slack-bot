from flask import Blueprint, request, jsonify
from db import get_db
from services.openai_service import get_book_summary

ai_bp = Blueprint('ai', __name__, url_prefix='/ai')


@ai_bp.route('/summary', methods=['POST'])
def summary():
    title = request.json.get('title', '')
    author = request.json.get('author', '')
    if not title:
        return jsonify({'error': '도서 정보가 없습니다.'}), 400

    # 캐시 조회
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "SELECT summary FROM ai_cache WHERE title=%s AND author=%s",
                (title, author)
            )
            cached = cur.fetchone()
        if cached:
            return jsonify({'summary': cached['summary'], 'cached': True})
    finally:
        db.close()

    # 캐시 미스 → OpenAI 호출 후 저장
    try:
        answer = get_book_summary(title, author)
        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute(
                    "INSERT IGNORE INTO ai_cache (title, author, summary) VALUES (%s, %s, %s)",
                    (title, author, answer)
                )
            db.commit()
        finally:
            db.close()
        return jsonify({'summary': answer, 'cached': False})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'AI 요약 오류: {e}'}), 500
