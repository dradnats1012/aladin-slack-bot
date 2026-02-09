from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import get_db, login_required

reading_bp = Blueprint('reading', __name__)


@reading_bp.route('/log/<isbn>', methods=['POST'])
@login_required
def save_log(isbn):
    title = request.form.get('title', '')
    author = request.form.get('author', '')
    cover = request.form.get('cover', '')
    rating = request.form.get('rating', 0, type=int)
    review = request.form.get('review', '').strip()
    read_date = request.form.get('read_date', '') or None

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("""
                INSERT INTO reading_logs (user_id, isbn, title, author, cover, rating, review, read_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    rating=VALUES(rating), review=VALUES(review), read_date=VALUES(read_date)
            """, (session['user_id'], isbn, title, author, cover, rating, review, read_date))
        db.commit()
        flash('독서 기록이 저장되었습니다.', 'success')
    finally:
        db.close()
    return redirect(url_for('main.detail', isbn=isbn))


@reading_bp.route('/log/<isbn>/delete', methods=['POST'])
@login_required
def delete_log(isbn):
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "DELETE FROM reading_logs WHERE user_id=%s AND isbn=%s",
                (session['user_id'], isbn)
            )
        db.commit()
        flash('독서 기록이 삭제되었습니다.', 'info')
    finally:
        db.close()
    return redirect(url_for('main.detail', isbn=isbn))


@reading_bp.route('/mypage')
@login_required
def mypage():
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "SELECT * FROM reading_logs WHERE user_id=%s ORDER BY created_at DESC",
                (session['user_id'],)
            )
            logs = cur.fetchall()
    finally:
        db.close()
    return render_template('mypage.html', logs=logs)
