from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/signup', methods=['POST'])
def signup():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    if not username or not password:
        flash('아이디와 비밀번호를 입력해주세요.', 'danger')
        return redirect(url_for('auth.login'))
    if len(username) < 2 or len(password) < 4:
        flash('아이디 2자 이상, 비밀번호 4자 이상 입력해주세요.', 'danger')
        return redirect(url_for('auth.login'))

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username=%s", (username,))
            if cur.fetchone():
                flash('이미 존재하는 아이디입니다.', 'danger')
                return redirect(url_for('auth.login'))
            cur.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, generate_password_hash(password, method='pbkdf2:sha256'))
            )
        db.commit()
        flash('회원가입 완료! 로그인해주세요.', 'success')
    finally:
        db.close()
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE username=%s", (username,))
                user = cur.fetchone()
        finally:
            db.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'{user["username"]}님, 환영합니다!', 'success')
            return redirect(url_for('main.index'))
        flash('아이디 또는 비밀번호가 올바르지 않습니다.', 'danger')
        return redirect(url_for('auth.login'))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('로그아웃되었습니다.', 'info')
    return redirect(url_for('main.index'))
