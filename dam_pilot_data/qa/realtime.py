#!/usr/bin/env python3
"""실시간 측정값 조회. 행위 A2(실시간 측정값 읽기)가 부른다. stdlib만 사용.
자료원은 둘이고 환경변수 REALTIME_SOURCE로 고른다(기본 data_go_kr).
  data_go_kr  공공데이터포털 한국수자원공사_수문 운영 정보(hourlist). 인증키는 환경변수 DATA_GO_KR_KEY에서만 읽는다(파일과 기록에 남기지 않는다)
  mywater     K-water MyWater 사이트가 쓰는 주소(getHydr). 인증키 없음. 공식 문서가 없는 주소다
댐 코드는 KG의 stationCode를 그대로 쓴다. 응답의 항목 이름과 변수의 대응은 KG의 행위 A2 속성(fieldMap)에 있다.
시각: 응답의 시각 라벨(HH=01~24)을 그 날짜 0시 + HH시간으로 읽는다(저장 자료와 같은 약속).

과거 구간도 같은 자료원에서 받는다(fetch_days, LiveStore). 기본은 전 기간을 자료원에서 받는 것이다(2026-12-18 변경. 받아 둔 저장소의 시작보다 앞선 시각도 받는다).
받은 구간은 보관해 두고 다시 쓴다(환경변수 RT_CACHE_DIR, 기본 qa/cache). 오늘이 들어 있는 구간은 보관하지 않고 매번 새로 받는다.
환경변수 MEASURE_SOURCE=hybrid 이면 저장소에 있는 구간(2026-09-28까지)은 저장소에서 읽고 그 앞과 뒤만 자료원에서 받는다(자료원을 덜 부른다).
REALTIME_CHUNK_DAYS는 한 번에 받는 날 수(기본 7). RT_MAX_CHUNKS는 한 번의 조회에서 새로 받을 수 있는 구간 수(기본 120, 약 2년 4개월). 넘으면 받지 않고 기간을 나누라고 돌려준다.
자료원이 어느 해까지 거슬러 올라가는지는 확인하지 못했다(2005년은 받아짐). 하한은 FLOOR로 넉넉히 두고, 자료원에 없는 구간은 빈 응답으로 돌아온다.
"""
import json, os, sys, time, urllib.request
from datetime import datetime, timedelta

URL = 'https://apis.data.go.kr/B500001/dam/sluicePresentCondition/hourlist'
NAME = {'data_go_kr': '공공데이터포털 한국수자원공사 수문 운영 정보', 'mywater': 'K-water MyWater 댐 수문현황'}


class Unavailable(Exception):
    pass


KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.key_data_go_kr')


def api_key():
    """인증키. 환경변수 DATA_GO_KR_KEY가 있으면 그것을, 없으면 qa/.key_data_go_kr 파일을 읽는다.
    이 파일은 돌리는 컴퓨터에만 두며 저장소에 올리지 않는다(.gitignore)."""
    k = os.environ.get('DATA_GO_KR_KEY')
    if not k and os.path.exists(KEY_FILE):
        k = open(KEY_FILE, encoding='utf-8').read().strip()
    return k or None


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
    key = api_key()
    if not key:
        raise Unavailable('인증키가 설정되지 않음(환경변수 DATA_GO_KR_KEY 또는 qa/.key_data_go_kr 파일)')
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


# ---------------------------------------------------------------- 과거 구간
CHUNK = int(os.environ.get('REALTIME_CHUNK_DAYS', '7'))
MAX_CHUNKS = int(os.environ.get('RT_MAX_CHUNKS', '120'))
FLOOR = datetime(1980, 1, 1)
FMAP = {'수위': 'lowlevel', '저수량': 'rsvwtqy', '강우량': 'rf', '유입량': 'inflowqy', '총방류량': 'totdcwtrqy', '저수율': 'rsvwtrt'}
fetch_hook = None          # 시험용: (code, d0, d1) -> {시각: {변수: 값}} 을 돌려주는 함수를 넣으면 자료원 대신 쓴다


def cache_dir():
    return os.environ.get('RT_CACHE_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')


def fetch_days(code, d0, d1):
    """날짜 d0~d1(둘 다 포함)의 시간값을 자료원에서 받는다. 반환: {시각: {변수: 값(글)}}. 시각 라벨 HH=01~24는 그 날짜 0시 + HH시간."""
    if fetch_hook:
        return fetch_hook(code, d0, d1)
    key = api_key()
    if not key:
        raise Unavailable('인증키가 설정되지 않음(환경변수 DATA_GO_KR_KEY 또는 qa/.key_data_go_kr 파일)')
    n = ((d1 - d0).days + 1) * 24 + 10
    txt = _get('%s?serviceKey=%s&pageNo=1&numOfRows=%d&damcode=%s&stdt=%s&eddt=%s&_type=json' % (URL, key, n, code, d0.strftime('%Y-%m-%d'), d1.strftime('%Y-%m-%d')), tries=5)
    try:
        j = json.loads(txt); head = j['response']['header']; it = (j['response']['body'].get('items') or {})
    except Exception:
        raise Unavailable('자료원의 응답을 읽지 못함(%s ~ %s)' % (d0.strftime('%Y-%m-%d'), d1.strftime('%Y-%m-%d')))
    if str(head.get('resultCode')) != '00':
        raise Unavailable('자료원이 오류를 돌려줌(%s)' % head.get('resultMsg'))
    it = it.get('item') if isinstance(it, dict) else it; it = [it] if isinstance(it, dict) else (it or [])
    out = {}
    for r in it:
        lab = str(r['obsrdt']).strip(); mo, dd, hh = int(lab[0:2]), int(lab[3:5]), int(lab[6:8])
        year = d0.year if (mo, dd) >= (d0.month, d0.day) else d1.year          # 라벨에 연도가 없다. 요청한 날짜로 정한다
        vals = {}
        for v, f in FMAP.items():
            x = num(r.get(f)); vals[v] = '' if x is None else ('%.4f' % x).rstrip('0').rstrip('.')
        out[datetime(year, mo, dd) + timedelta(hours=hh)] = vals
    return out


class LiveStore:
    """측정자료를 읽는 곳. 저장소(scripts/measurement_store.Store)와 같은 쓰임새(range, at, span, latest)를 갖는다.
    기본은 전부 자료원에서 받는다. MEASURE_SOURCE=hybrid이면 저장소에 있는 시각은 저장소에서, 그 앞과 뒤의 시각만 자료원에서 받는다."""

    def __init__(self, base):
        self.base = base; self.api_only = os.environ.get('MEASURE_SOURCE', 'api_only') != 'hybrid'; self.mem = {}; self.calls = 0

    def range(self, code):
        return FLOOR, now_kst().replace(minute=0, second=0, microsecond=0)

    def latest(self, code):
        return self.range(code)[1]

    def _chunk(self, code, d0):
        """d0부터 CHUNK일의 시간값. 오늘 이전에 끝난 구간은 보관한 것을 쓴다."""
        d1 = d0 + timedelta(days=CHUNK - 1); k = (code, d0)
        if k in self.mem:
            return self.mem[k]
        f = os.path.join(cache_dir(), code, '%s_%s.json' % (d0.strftime('%Y%m%d'), d1.strftime('%Y%m%d'))); done = d1.date() < now_kst().date()
        if done and os.path.exists(f):
            rows = {datetime.strptime(t, '%Y-%m-%dT%H'): v for t, v in json.load(open(f, encoding='utf-8')).items()}
        else:
            rows = fetch_days(code, d0, min(d1, now_kst().replace(hour=0, minute=0, second=0, microsecond=0))); self.calls += 1
            if done and not fetch_hook:
                os.makedirs(os.path.dirname(f), exist_ok=True)
                json.dump({t.strftime('%Y-%m-%dT%H'): v for t, v in rows.items()}, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
        self.mem[k] = rows
        return rows

    def _live(self, code, t):
        """자료원에서 시각 t의 값. 시각 t는 (t - 1시간)의 날짜에 속한 라벨이다."""
        lo, _ = self.base.range(code); day = (t - timedelta(hours=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        origin = lo.replace(hour=0, minute=0, second=0, microsecond=0)
        d0 = origin + timedelta(days=((day - origin).days // CHUNK) * CHUNK)
        return self._chunk(code, d0).get(t)

    def _one(self, code, t):
        if not self.api_only and (code, t) in self.base.d:
            return self.base.d[(code, t)]
        lo, hi = self.range(code); stored_lo, stored_hi = self.base.range(code)
        if t < lo or t > hi or (not self.api_only and stored_lo <= t <= stored_hi):      # hybrid: 저장소 구간 안의 빈 시각은 결측으로 둔다
            return None
        return self._live(code, t)

    def at(self, code, t):
        ts = [t] if (t.minute == 0 and t.second == 0) else [t.replace(minute=0, second=0, microsecond=0), t.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)]
        return [(x, v) for x in ts for v in [self._one(code, x)] if v is not None]

    def _need(self, code, start, end):
        """이 기간을 읽으려면 자료원에서 새로 받아야 하는 구간 수(보관해 둔 구간과 저장소에서 읽는 구간은 세지 않는다)."""
        slo, shi = self.base.range(code); origin = slo.replace(hour=0, minute=0, second=0, microsecond=0); n = 0
        d = origin + timedelta(days=(((start - timedelta(hours=1)) - origin).days // CHUNK) * CHUNK)
        while d < end:
            d1 = d + timedelta(days=CHUNK - 1)
            inside = (not self.api_only) and d >= origin and d1 + timedelta(days=1) <= shi
            f = os.path.join(cache_dir(), code, '%s_%s.json' % (d.strftime('%Y%m%d'), d1.strftime('%Y%m%d')))
            if not inside and (code, d) not in self.mem and not os.path.exists(f):
                n += 1
            d += timedelta(days=CHUNK)
        return n

    def span(self, code, start, end):
        end = min(end, self.range(code)[1] + timedelta(hours=1))
        n = self._need(code, start, end)
        if n > MAX_CHUNKS and not fetch_hook:
            raise Unavailable('기간이 길어 자료원에서 한 번에 받지 않음(새로 받을 구간 %d개, 한도 %d개). 기간을 나누어 요청한다' % (n, MAX_CHUNKS))
        t = start.replace(minute=0, second=0, microsecond=0)
        if t < start:
            t += timedelta(hours=1)
        out = []
        while t < end:
            v = self._one(code, t)
            if v is not None:
                out.append((t, v))
            t += timedelta(hours=1)
        return out
