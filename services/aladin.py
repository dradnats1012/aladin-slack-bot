import os
import requests as req

TTB_KEY = os.getenv('TTBKEY')
BASE_URL = 'http://www.aladin.co.kr/ttb/api'

CATEGORIES = {
    '1': '소설/시/희곡',
    '55889': '에세이',
    '170': '경제경영',
    '336': '자기계발',
    '987': '인문학',
    '798': '역사',
    '1196': '과학',
    '2913': 'IT/컴퓨터',
    '517': '사회과학',
    '1322': '여행',
}


def call_api(endpoint, params):
    params.update({
        'ttbkey': TTB_KEY,
        'output': 'js',
        'Version': '20131101',
    })
    try:
        resp = req.get(f'{BASE_URL}/{endpoint}', params=params, timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f'API error: {e}')
        return {'item': [], 'totalResults': 0}
