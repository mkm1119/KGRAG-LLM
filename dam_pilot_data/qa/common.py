#!/usr/bin/env python3
"""두 구조(기존: baseline.py, 개선: agent.py)가 함께 쓰는 부분. stdlib만 사용.
 - LLM 연결(OpenAI 호환 API), 기준 시각(오늘 날짜, 저장된 자료의 마지막 시각)
 - 시각 읽기(날짜·시각 문자열을 구간으로)
 - 측정자료 저장소와 문서 저장소(KG의 키로 읽는다)
 - 출처 번호 형식, 지시문 읽기, 실행 기록 저장
방법이 아니라 입력을 읽고 자료를 여는 기능만 둔다. 질문 해석과 근거 조회의 방법은 각 구조의 파일에 있다.
환경변수: LLM_BASE_URL, LLM_MODEL, LLM_API_KEY(선택), LLM_NO_THINK(선택), PIPELINE_TODAY(선택, 오늘 날짜 고정)
"""
import calendar, csv, importlib.util, json, os, re, urllib.request
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(HERE, '..', '03_normalized')
_s = importlib.util.spec_from_file_location('measurement_store', os.path.join(HERE, '..', 'scripts', 'measurement_store.py'))
M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
ORDER = ['수위', '저수량', '강우량', '유입량', '총방류량', '저수율']
UNITS = M.UNITS
WEEK = '월화수목금토일'


# ---- LLM
def chat(messages, temperature=0.0, max_tokens=1500):
    base, model = os.environ['LLM_BASE_URL'].rstrip('/'), os.environ['LLM_MODEL']
    body = {'model': model, 'messages': messages, 'temperature': temperature, 'max_tokens': max_tokens}
    if os.environ.get('LLM_NO_THINK'):
        body['chat_template_kwargs'] = {'enable_thinking': False}
    req = urllib.request.Request(base + '/chat/completions', data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + os.environ.get('LLM_API_KEY', 'none')})
    out = json.loads(urllib.request.urlopen(req, timeout=600).read().decode('utf-8'))
    return re.sub(r'<think>.*?</think>', '', out['choices'][0]['message']['content'] or '', flags=re.S).strip()


def prompt(name):
    return open(os.path.join(HERE, 'prompts', name + '.md'), encoding='utf-8').read()


def parse_json(txt):
    """LLM 출력에서 JSON 객체 하나를 읽는다. 같은 키가 두 번 나오면 그 키를 알린다. 반환: (객체 또는 None, 중복된 키 목록)"""
    m = re.search(r'\{.*\}', txt or '', flags=re.S)
    if not m:
        return None, []
    dups = []

    def hook(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen and k not in dups:
                dups.append(k)
            seen[k] = v
        return seen

    try:
        j = json.loads(m.group(0), object_pairs_hook=hook, strict=False)
    except Exception:
        return None, []
    return (j if isinstance(j, dict) else None), dups


# ---- 저장소
_store = None


def store():
    global _store
    if _store is None:
        _store = M.Store()
    return _store


_docs = None


def document(locator):
    """문서 저장소: 조회 키 = EvidenceSource.sourceLocator."""
    global _docs
    if _docs is None:
        _docs = {r['sourceLocator']: r for r in csv.DictReader(open(os.path.join(N, 'kgv4_documents.csv'), encoding='utf-8-sig'))}
    return _docs.get(locator)


# ---- 기준 시각
def today():
    v = os.environ.get('PIPELINE_TODAY')
    return datetime.strptime(v, '%Y-%m-%d') if v else datetime.now()


def now_block():
    """지시문 끝에 붙이는 기준 시각. 두 구조가 같은 글을 쓴다."""
    t = today()
    return '\n'.join(['## 기준 시각',
                      '- 오늘 날짜: %s (%s요일)' % (t.strftime('%Y-%m-%d'), WEEK[t.weekday()]),
                      '- 측정자료는 실시간이 아니고 저장된 자료다. 가장 최근 값의 시각: ' +
                      ', '.join('%s %s' % (n, store().latest(c).strftime('%Y-%m-%d %H:%M')) for c, n in M.CODES.items())])


# ---- 시각 읽기
_KO = re.compile(r'^(\d{4})년(?:(\d{1,2})월(?:(\d{1,2})일(?:(\d{1,2})시(?:(\d{1,2})분)?)?)?)?$')
_ISO = re.compile(r'^(\d{4})(?:[-./](\d{1,2})(?:[-./](\d{1,2})(?:[T ](\d{1,2})(?::(\d{1,2})(?::\d{1,2}(?:\.\d+)?)?)?)?)?)?$')


def parse_t(v):
    """시점 문자열을 (시작, 끝, 단위)로 읽는다. 끝은 포함하지 않는다. 단위: year, month, day, time.
    받는 형식: 2020, 2020-08, 2020-08-02, 2020-08-02T18, 2020-08-02T18:00(:00), 2020.08.02, 2020/08/02, '2020년 8월 2일 18시'."""
    if not isinstance(v, str):
        raise ValueError('시점 값이 문자열이 아님: %r' % (v,))
    t = v.strip().rstrip('Z')
    m = _ISO.match(t) or _KO.match(re.sub(r'\s+', '', t))
    if not m:
        raise ValueError('날짜로 읽을 수 없는 값 %r' % v)
    y, mo, d, h, mi = [int(x) if x is not None else None for x in m.groups()]
    if not 1900 <= y <= 2100:
        raise ValueError('연도가 범위(1900~2100) 밖 %r' % v)
    if mo is None:
        return datetime(y, 1, 1), datetime(y + 1, 1, 1), 'year'
    if d is None:
        return datetime(y, mo, 1), datetime(y, mo, 1) + timedelta(days=calendar.monthrange(y, mo)[1]), 'month'
    if h is None:
        return datetime(y, mo, d), datetime(y, mo, d) + timedelta(days=1), 'day'
    t0 = datetime(y, mo, d) + timedelta(days=1) if h == 24 else datetime(y, mo, d, h, mi or 0)
    return t0, t0 + timedelta(hours=1), 'time'


def period(p):
    """period를 (시작, 끝)으로 만든다. 끝은 포함하지 않는다. '전체'이면 (None, None). 날짜만 쓴 end는 그 날(달, 해) 전체다."""
    if p in (None, '', '전체') or (isinstance(p, dict) and (not p or set(p.values()) <= {'전체', None, ''})):
        return None, None
    if isinstance(p, str):
        p = {'at': p}
    if not isinstance(p, dict):
        raise ValueError('period 형식 오류: %r' % (p,))
    if p.get('at'):
        s, e, _ = parse_t(p['at'])
        return s, e
    if p.get('start') and p.get('end'):
        s = parse_t(p['start'])[0]; e0, e1, unit = parse_t(p['end']); e = e0 if unit == 'time' else e1
        if e <= s:
            raise ValueError('기간의 끝이 시작보다 앞섬: %s ~ %s' % (p['start'], p['end']))
        return s, e
    raise ValueError('period에 at 또는 start·end가 없음: %r' % (p,))


# ---- 출처 번호와 측정값 표기
def mea_tag(code, t):
    return '[MEA:%s:%s]' % (code, t.strftime('%Y%m%d%H'))


def mea_line(code, t, v, names=ORDER):
    return '%s %s  %s' % (mea_tag(code, t), t.strftime('%Y-%m-%d %H:%M'),
                          ', '.join('%s %s %s' % (n, v[n] if v[n] != '' else '없음', UNITS[n]) for n in names))


# ---- 실행 기록
def run_dir(structure, out=None):
    d = out or os.path.join(HERE, 'runs', '%s_%s' % (structure, datetime.now().strftime('%Y%m%d_%H%M%S')))
    os.makedirs(d, exist_ok=True)
    return d


def save(d, qid, tr):
    json.dump(tr, open(os.path.join(d, qid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
