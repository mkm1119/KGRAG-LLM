#!/usr/bin/env python3
"""연구자가 틀을 고르고 표준 질문을 쓸 수 있게, templates.csv의 틀을 읽기 쉬운 순서와 말로 늘어놓는다.
자동 점검에 걸리지 않은 틀만, 관계 수가 적은 것부터, 묻는 클래스별로 묶는다. 출력: review_order.csv
사용: python3 qa/evaldb/review_list.py"""
import csv, os, re
H = os.path.dirname(os.path.abspath(__file__))
R = [r for r in csv.DictReader(open(os.path.join(H, 'templates.csv'), encoding='utf-8-sig')) if not r['자동 점검']]
ORDER = ['댐', '측정 변수', '운영기준', '방류 승인', '운영행위', '근거 출처']
FO = ['없음', '세기', '가장 큰', '가장 작은', '이상', '이하', '최댓값', '최솟값']
REL = {'hasHydrometeorologicalState': '측정 변수를 가짐', 'concernsDam': '대상 댐', 'authorizes': '허가함', 'performedOnDam': '수행 대상 댐', 'appliesToDam': '적용 대상 댐', 'supportedBy': '근거'}


def split(s):
    """'?X { a ;b }' 꼴의 틀 글에서 묻는 것과 조건을 나눈다."""
    m = re.match(r'\?(값|[^ {]+(?: [^ {]+)?) \{(.*)\}$', s); head, body = m.group(1), m.group(2).strip()
    for k, v in REL.items():
        body = body.replace('-%s→' % k, '→(%s)' % v).replace('←%s-' % k, '←(%s)' % v)
    if head == '값':
        mm = re.match(r'← (.+?)의 주인: (.*)$', body); own = mm.group(2); cls = re.match(r'([^\[{]+)', own).group(1).strip()
        return cls, '%s의 %s' % (cls, mm.group(1)), own
    return head, head, body


rows = []
for r in R:
    cls, ask, cond = split(r['틀(?는 묻는 노드, [ ]는 채운 예)'])
    rows.append((int(r['관계 수']), ORDER.index(cls) if cls in ORDER else 9, ask, cond, FO.index(r['함수']), r))
rows.sort(key=lambda x: x[:5])
with open(os.path.join(H, 'review_order.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['순서', '틀 번호', '관계 수', '묻는 것', '아는 것(조건)', '함수', '실행한 답'])
    for i, (k, _, ask, cond, _, r) in enumerate(rows, 1):
        w.writerow([i, r['번호'], k, ask, cond, r['함수'], r['실행한 답']])
print('검토할 틀', len(rows), '| 관계 1개', sum(1 for x in rows if x[0] == 1), '| 관계 2개', sum(1 for x in rows if x[0] == 2))
