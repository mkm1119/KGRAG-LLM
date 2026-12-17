#!/usr/bin/env python3
"""실시간 측정값 조회. 행위 A2(실시간 측정값 읽기)가 부른다. stdlib만 사용.
자료원은 둘이고 환경변수 REALTIME_SOURCE로 고른다(기본 data_go_kr).
  data_go_kr  공공데이터포털 한국수자원공사_수문 운영 정보(hourlist). 인증키는 환경변수 DATA_GO_KR_KEY에서만 읽는다(파일과 기록에 남기지 않는다)
  mywater     K-water MyWater 사이트가 쓰는 주소(getHydr). 인증키 없음. 공식 문서가 없는 주소다
댐 코드는 KG의 stationCode를 그대로 쓴다. 응답의 항목 이름과 변수의 대응은 KG의 행위 A2 속성(fieldMap)에 있다.
시각: 응답의 시각 라벨(HH=01~24)을 그 날짜 0시 + HH시간으로 읽는다(저장 자료와 같은 약속).
"""
import json, os, sys, time, urllib.request
from datetime import datetime, timedelta

URL = 'https://apis.data.go.kr/B500001/dam/sluicePresentCondition/hourlist'
NAME = {'data_go_kr': '공공데이터포털 한국수자원공사 수문 운영 정보', 'mywater': 'K-water MyWater 댐 수문현황'}


class Unavailable(Exception):
    pass


def now_kst():
    return datetime.utcnow() + timedelta(hours=9)


def num(v):
    try:
        return float(str(v).replace(',', ''))
    except ValueError:
        return None


def _get(url, tries=3):
    last = None
    for i in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=40).read().decode('utf-8')
        except Exception as e:
            last = e; time.sleep(2 * (i + 1))
    raise Unavailable('자료원에 연결하지 못함(%s)' % type(last).__name__)


def fetch_data_go_kr(code, fieldmap):
    key = os.environ.get('DATA_GO_KR_KEY')
    if not key:
        raise Unavailable('인증키가 설정되지 않음(환경변수 DATA_GO_KR_KEY)')
    t = now_kst(); d0, d1 = (t - timedelta(days=1)).strftime('%Y-%m-%d'), t.strftime('%Y-%m-%d')
    txt = _get('%s?serviceKey=%s&pageNo=1&numOfRows=60&damcode=%s&stdt=%s&eddt=%s&_type=json' % (URL, key, code, d0, d1))
    try:
        j = json.loads(txt); head = j['response']['header']; it = (j['response']['body'].get('items') or {})
    except Exception:
        raise Unavailable('자료원의 응답을 읽지 못함')
    if str(head.get('resultCode')) != '00':
        raise Unavailable('자료원이 오류를 돌려줌(%s)' % head.get('resultMsg'))
    it = it.get('item') if isinstance(it, dict) else it; it = [it] if isinstance(it, dict) else (it or [])
    if not it:
        raise Unavailable('자료원에 최근 값이 없음')
    r = it[-1]; lab = str(r['obsrdt']).strip()                      # 예: '12-17 21시'
    mo, dd, hh = int(lab[0:2]), int(lab[3:5]), int(lab[6:8])
    year = t.year if mo <= t.month else t.year - 1                   # 라벨에 연도가 없다. 조회한 날짜로 정한다
    obs = datetime(year, mo, dd) + timedelta(hours=hh)
    return obs, {v: num(r.get(f)) for v, f in fieldmap.items()}


def fetch_mywater(code, fieldmap):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
    import measurement_store as M
    from mywater_client import post
    t = now_kst(); _, raw, j = post({'mode': 'getHydr', 'damCd': code, 'param1': 'H', 'startDate': (t - timedelta(days=1)).strftime('%Y-%m-%d'), 'endDate': t.strftime('%Y-%m-%d'), 'page': ''}, retries=2)
    L = (j or {}).get('list') or []
    if raw is None or not L:
        raise Unavailable('자료원에 연결하지 못했거나 최근 값이 없음')
    r = max(L, key=lambda x: x['SDATE']) if 'SDATE' in L[0] else L[-1]; lab = r.get('SDATE') or r.get('SDATE_raw')
    return M.label_time(lab), {v: num(r.get(c.split('_')[0])) for v, c in M.VARS.items()}


def latest(code, fieldmap, fetch=None):
    """가장 최근 관측값. 반환: (자료원 이름, 관측 시각, {변수: 값}, 조회한 시각(KST))"""
    src = os.environ.get('REALTIME_SOURCE', 'data_go_kr')
    f = fetch or {'data_go_kr': fetch_data_go_kr, 'mywater': fetch_mywater}.get(src)
    if not f:
        raise Unavailable('모르는 자료원 %r' % src)
    obs, vals = f(code, fieldmap)
    return NAME.get(src, src), obs, vals, now_kst()
