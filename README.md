# 알라딘 도서 탐색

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



### 1. 의존성 설치

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. 서버 실행

```bash
nohup python app.py &
```



# 실행 화면

## 메인 페이지
<img width="1470" height="879" alt="image" src="https://github.com/user-attachments/assets/c75862bf-63a1-4ed8-b284-220c5998475c" />

## 도서 상세 페이지
<img width="1470" height="878" alt="image" src="https://github.com/user-attachments/assets/a5d643fa-a8cc-4f04-ab27-b88b68ccdad3" />

## 마이 페이지

<img width="1470" height="878" alt="image" src="https://github.com/user-attachments/assets/64480f31-7377-471d-b461-3cabdc14a9c3" />

## 슬랙 책 추천
<img width="695" height="509" alt="image" src="https://github.com/user-attachments/assets/ba8e5152-1b6a-4690-a206-be311539106c" />

## 슬랙 추천 기록
<img width="529" height="204" alt="image" src="https://github.com/user-attachments/assets/3a487a4e-b3df-4623-b6ee-a59a0251a447" />

# 구조도

<img width="939" height="458" alt="image" src="https://github.com/user-attachments/assets/039050c3-6116-4336-9d45-0bb7519e4c6b" />
