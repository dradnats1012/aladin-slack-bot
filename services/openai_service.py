import os
from openai import OpenAI

openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))


def get_book_summary(title, author):
    resp = openai_client.chat.completions.create(
        model='gpt-4o-mini',
        messages=[
            {
                'role': 'system',
                'content': '당신은 도서 전문가입니다. 한국어로 답변하세요.'
            },
            {
                'role': 'user',
                'content': f'"{title}" (저자: {author}) 이 책에 대해 다음을 알려줘:\n'
                           f'1. 핵심 내용 요약 (3~4문장)\n'
                           f'2. 이 책의 핵심 메시지 한 줄\n'
                           f'3. 이런 사람에게 추천\n'
                           f'4. 인상적인 명언이나 문구 하나'
            }
        ],
        max_tokens=800,
        temperature=0.7,
    )
    return resp.choices[0].message.content
