"""TC 스텝 단위 결과 기록.

설계서의 TC 스텝 번호와 자동화 스텝을 1:1로 맞춘다.
 - 스텝 안의 검증(assert)이 실패하면 그 스텝을 FAIL로 기록하고 다음 스텝을 계속 진행한다.
   (한 스텝의 결함 때문에 나머지 스텝 검증이 막히지 않도록)
 - 요소를 못 찾는 등 진행할 수 없는 오류는 FAIL로 기록하고 테스트를 멈춘다.
 - 실행이 끝나면 docs/results.json에 기록되고, npm run docs로 설계서 결과 칸이 채워진다.
"""
import json
import os
from contextlib import contextmanager
from datetime import date

RESULTS_FILE = os.path.join(os.path.dirname(__file__), '..', 'docs', 'results.json')


class Steps:
    def __init__(self, tc_id):
        self.tc_id = tc_id
        self.results = {}
        self.failures = []

    @contextmanager
    def step(self, no, title):
        try:
            yield
        except AssertionError as e:
            self.results[no] = 'FAIL'
            self.failures.append(f'스텝 {no}. {title} → {e}')
        except Exception as e:
            self.results[no] = 'FAIL'
            self.failures.append(f'스텝 {no}. {title} → 진행 불가: {e}')
            raise
        else:
            self.results[no] = 'PASS'

    def as_record(self):
        n = max(self.results) if self.results else 0
        return {
            'date': date.today().strftime('%Y.%m.%d'),
            'tester': '자동화',
            'steps': [self.results.get(i, '') for i in range(1, n + 1)],
        }


def save_results(records):
    """이번 실행에서 수행한 TC만 덮어쓴다 (다른 TC 결과는 유지)."""
    data = {}
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, encoding='utf-8') as f:
            data = json.load(f)
    data.update(records)
    with open(RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(dict(sorted(data.items())), f, ensure_ascii=False, indent=2)
