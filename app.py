import os
import threading
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

from routes.main import main_bp
from routes.auth import auth_bp
from routes.reading import reading_bp
from routes.ai import ai_bp

app.register_blueprint(main_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(reading_bp)
app.register_blueprint(ai_bp)


@app.route('/slack/recommend', methods=['POST'])
def slack_recommend():
    from services.slack_bot import handle_slash_command

    channel_id = request.form.get('channel_id')
    response_url = request.form.get('response_url')

    thread = threading.Thread(
        target=handle_slash_command,
        args=(channel_id, response_url),
    )
    thread.start()

    return jsonify({'response_type': 'ephemeral', 'text': '📚 도서 추천을 준비 중입니다...'})


@app.route('/slack/history', methods=['POST'])
def slack_history():
    from services.slack_bot import handle_history_command

    response_url = request.form.get('response_url')
    text = request.form.get('text', '').strip()
    count = int(text) if text.isdigit() else 10

    thread = threading.Thread(
        target=handle_history_command,
        args=(response_url, count),
    )
    thread.start()

    return jsonify({'response_type': 'ephemeral', 'text': '📖 추천 기록을 조회 중입니다...'})


if __name__ == '__main__':
    # APScheduler: reloader 중복 실행 방지
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not app.debug:
        from apscheduler.schedulers.background import BackgroundScheduler
        from services.slack_bot import send_daily_recommendation

        scheduler = BackgroundScheduler(timezone='Asia/Seoul')
        scheduler.add_job(
            send_daily_recommendation,
            'cron',
            hour=9,
            minute=0,
            id='daily_book_recommendation',
        )
        scheduler.start()
        print('[Scheduler] 일일 도서 추천 스케줄러 시작 (매일 09:00)')

    app.run(debug=True)
