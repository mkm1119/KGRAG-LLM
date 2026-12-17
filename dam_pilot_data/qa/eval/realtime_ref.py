#!/usr/bin/env python3
"""실시간 질문의 판정에 쓸 참고값을 기록한다. 시스템(qa/actionkg.py)과 따로 자료원을 불러, 네 댐의 가장 최근 관측값과 관측 시각을 실행 폴더에 남긴다.
시스템을 돌리기 직전이나 직후에 실행한다. 판정하는 사람은 이 기록의 관측 시각과 값을 답과 견주어 본다.
사용: python3 qa/eval/realtime_ref.py qa/runs/<실행 폴더>     # 그 폴더에 realtime_ref.json을 쓴다(이미 있으면 덧붙인다)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import realtime as RT

CODES = {'1003110': '충주댐', '1012110': '소양강댐', '1006110': '횡성댐', '1001210': '광동댐'}
FMAP = {'수위': 'lowlevel', '저수량': 'rsvwtqy', '강우량': 'rf', '유입량': 'inflowqy', '총방류량': 'totdcwtrqy', '저수율': 'rsvwtrt'}


def main():
    d = sys.argv[1]; f = os.path.join(d, 'realtime_ref.json'); log = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
    for code, dam in CODES.items():
        try:
            src, obs, vals, asked = RT.latest(code, FMAP)
            log.append({'dam': dam, 'code': code, 'source': src, 'observed': obs.strftime('%Y-%m-%d %H:%M'), 'asked_kst': asked.strftime('%Y-%m-%d %H:%M'), 'values': vals})
            print(dam, '관측 시각', obs.strftime('%Y-%m-%d %H:%M'), vals)
        except RT.Unavailable as e:
            log.append({'dam': dam, 'code': code, 'error': str(e), 'asked_kst': RT.now_kst().strftime('%Y-%m-%d %H:%M')}); print(dam, '받지 못함:', e)
    json.dump(log, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
