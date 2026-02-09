# 📚 알라딘 도서 탐색 서비스

알라딘 Open API를 활용한 도서 탐색 · 독서 기록 · AI 요약 · Slack 자동 추천 웹 서비스

## 주요 기능

| 기능 | 설명 |
|------|------|
| **베스트셀러** | 실시간 알라딘 베스트셀러 TOP 20 |
| **신간 도서** | 최신 출간 도서 목록 탐색 |
| **카테고리 탐색** | 소설, 경제경영, IT, 인문학 등 10개 장르별 베스트셀러 |
| **도서 검색** | 키워드 기반 통합 검색 (페이지네이션) |
| **도서 상세** | 표지, 저자, 출판사, 설명 등 상세 정보 |
| **AI 요약** | OpenAI 기반 핵심 내용 요약 · 추천 대상 · 명언 (DB 캐싱) |
| **독서 기록** | 별점, 리뷰, 읽은 날짜 기록 및 마이페이지 관리 |
| **Slack 봇** | 매일 09:00 랜덤 도서 추천 + `/책추천` 슬래시 커맨드 |

## 기술 스택

```
Backend     Flask · Python 3.9+
Database    MySQL (PyMySQL)
AI          OpenAI GPT-4o-mini
Scheduler   APScheduler
Slack       slack-sdk · Slash Command · Block Kit
Frontend    Jinja2 · CSS
```

## 프로젝트 구조

```
flask/
├── app.py                  # Flask 앱 진입점 + 스케줄러 + Slack 슬래시 커맨드
├── db.py                   # DB 연결, 테이블 초기화, 로그인 데코레이터
├── requirements.txt
├── routes/
│   ├── main.py             # 메인, 검색, 신간, 카테고리, 상세
│   ├── auth.py             # 회원가입, 로그인, 로그아웃
│   ├── reading.py          # 독서 기록 CRUD, 마이페이지
│   └── ai.py               # AI 요약 API
├── services/
│   ├── aladin.py           # 알라딘 API 클라이언트
│   ├── openai_service.py   # OpenAI 요약 생성
│   └── slack_bot.py        # Slack 일일 추천 + 슬래시 커맨드 핸들러
├── templates/              # Jinja2 HTML 템플릿
└── static/                 # CSS, JS
```

## 설치 및 실행

### 1. 의존성 설치

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. 환경 변수 설정

`.env` 파일을 생성하고 아래 항목을 입력합니다.

```env
TTBKEY=알라딘_API_키
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=비밀번호
MYSQL_DB=aladin_books
OPENAI_API_KEY=sk-...
SLACK_BOT_TOKEN=xoxb-...
SLACK_CHANNEL=#채널명
```

### 3. 데이터베이스 초기화

```sql
CREATE DATABASE IF NOT EXISTS aladin_books;

USE aladin_books;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reading_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    isbn VARCHAR(20) NOT NULL,
    title VARCHAR(300) NOT NULL,
    author VARCHAR(200),
    cover VARCHAR(500),
    rating INT DEFAULT 0,
    review TEXT,
    read_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE KEY unique_user_book (user_id, isbn)
);

CREATE TABLE IF NOT EXISTS ai_cache (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(300) NOT NULL,
    author VARCHAR(200) NOT NULL,
    summary TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_book (title, author)
);
```

### 4. 서버 실행

```bash
python app.py
```

## Slack 슬래시 커맨드 설정

1. [Slack API](https://api.slack.com/apps)에서 앱 생성
2. **Slash Commands** > Create New Command
   - Command: `/책추천`
   - Request URL: `https://your-domain.com/slack/recommend`
   - Description: 오늘의 책 추천입니다!
3. **OAuth & Permissions** > Bot Token Scopes에 `chat:write` 추가
4. 봇을 추천 채널에 초대
