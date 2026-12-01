#!/usr/bin/env python3
"""6장(로드맵) 원고(docx를 pandoc으로 바꾼 html)를 최종보고서 hwpx의 6장에 2·3장과 같은 서식으로 넣는다.
사용: python3 insert_roadmap.py <최종보고서.hwpx> <원고.html> <그림 폴더> <출력.hwpx>"""
import sys, re, os, html, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_report_lib as L
SRC, HTML, MEDIA, OUT = sys.argv[1:5]
L._id[0] = 1960000000                               # 보고서에 이미 있는 개체 번호와 겹치지 않게 한다
KA = '가나다라마바사아자차카타파하'
# ---- 이 보고서(취합본)의 서식 번호: 2·3장에서 쓰인 값
P = lambda t, para, style, char, pb=0: L._p(t, para, style, char, pb)
H2 = lambda t, pb=0: P(t, 34, 35, 17, pb); H3 = lambda t: P(t, 35, 36, 17)
BODY = lambda t: P(t, 38, 39, 17); SQ = lambda t: P('□ ' + t, 39, 40, 17); CI = lambda t: P('◦ ' + t, 40, 41, 17)
FCAP = lambda t: P(t, 43, 44, 23)
fix = lambda x: x.replace('charPrIDRef="27"', 'charPrIDRef="23"').replace('charPrIDRef="26"', 'charPrIDRef="17"')

r = L.Report.__new__(L.Report)
r.z = zipfile.ZipFile(SRC); sec = r.z.read('Contents/section0.xml').decode('utf8')
sp = L._top_paragraphs(sec); r.head, r.tail = sec[:sp[0][0]], sec[sp[-1][1]:]; r.ps = [sec[a:b] for a, b in sp]; r.stats = {}
sty = lambda p: int(re.search(r'styleIDRef="(\d+)"', p).group(1)); T = L.text_of
h1 = [k for k, p in enumerate(r.ps) if sty(p) == 34 and T(p).startswith('6.')][0]
ref = [k for k in range(h1, len(r.ps)) if L.nospace(r.ps[k]) == '참고문헌' and 'paraPrIDRef="55"' in r.ps[k]][0]
assert all(T(p).strip() == '' and '<hp:tbl' not in p and '<hp:pic' not in p for p in r.ps[h1 + 1:ref]), '6장에 이미 내용이 있음'
c2 = [k for k, p in enumerate(r.ps) if sty(p) == 34 and T(p).startswith('2.')][0]
for p_ in r.ps[c2:h1]:                                  # 2장의 표에서 칸 테두리 번호를 읽는다(병합 칸이 없는 표)
    if '<hp:tbl' in p_ and sty(p_) == 51:
        try: L._load_borderfills(p_); break
        except KeyError: pass

# ---- 원고 읽기
h = re.sub(r'\n(?!<)', ' ', open(HTML, encoding='utf-8').read())
txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
out, toc, tabs, figs, n2, n3, pend = [], [], [], [], 0, 0, None
def head2(t):
    global n2, n3
    t = re.sub(r'^6\.\d+\s*', '', t).replace('AI (', 'AI(').replace('확보(1', '확보(1'); n3 = 0
    s = '%s. %s' % (KA[n2], t); n2 += 1; out.append(H2(s, 1 if n2 > 1 else 0)); toc.append(s)
for m in re.finditer(r'<h1[^>]*>(.*?)</h1>|<h2[^>]*>(.*?)</h2>|<ul>(.*?)</ul>|<table>(.*?)</table>|<p>(.*?)</p>', h, flags=re.S):
    a, b, ul, tb, p = m.groups()
    if a is not None: head2(txt(a))
    elif b is not None:
        n3 += 1; out.append(H3('%d) %s' % (n3, re.sub(r'^6\.\d+\.\d+\s*', '', txt(b)))))
    elif ul is not None:
        for li in re.findall(r'<li>(.*?)</li>', ul, flags=re.S):
            s = re.match(r'\s*(?:<p>)?<strong>(.*?):?</strong>:?\s*(.*)', li, flags=re.S)
            if s: out.append(SQ(txt(s.group(1)).rstrip(':'))); out.append(CI(txt(s.group(2))))
            else: out.append(CI(txt(li)))
    elif tb is not None:
        rows = [[txt(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', tr, flags=re.S)] for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', tb, flags=re.S)]
        ws = [int(w) for w in re.findall(r'width: (\d+)%', tb)] or [1] * len(rows[0])
        out.extend(fix(x) for x in L.table(pend, rows, ws)); tabs.append(pend); pend = None
    else:
        img = re.search(r'<img src="([^"]+)"', p); t = txt(p)
        if img: out.append(fix(L.PIC(os.path.join(MEDIA, os.path.basename(img.group(1))))))
        elif re.match(r'<strong>그림 6\.\d+', p): out.append(FCAP(t)); out.append(BODY('')); figs.append(t)
        elif re.match(r'<strong>표 6\.\d+', p): pend = t
        elif re.match(r'<strong>6\.\d+ ', p): head2(t)
        elif p.startswith('<strong>'):
            s = re.match(r'<strong>(.*?):?</strong>:?\s*(.*)', p, flags=re.S); out.append(SQ(txt(s.group(1)).rstrip(':'))); out.append(CI(txt(s.group(2))))
        elif t.startswith('선정된 저·중위험 업무에서'): out.append(CI(t))          # 원고에서 글머리표가 빠진 항목
        elif t: out.append(BODY(t.replace('기본 개념은 그림 6.3과 같으며', '기본 개념은 그림 6.4와 같으며')))
r.ps = r.ps[:h1 + 1] + out + r.ps[ref:]

# ---- 목차, 표 목차, 그림 목차에 줄 넣기(쪽 번호는 한글에서 넣는다)
def clone(k, text):
    return re.sub(r'<hp:t>.*?</hp:t>', lambda m_: '<hp:t>%s<hp:tab width="20000" leader="3" type="2"/></hp:t>' % L.escape(text), r.ps[k], count=1, flags=re.S)
k6 = [k for k in range(h1) if 'paraPrIDRef="56"' in r.ps[k] and T(r.ps[k]).startswith('6. 연구개발')][0]
ke = [k for k in range(k6) if 'paraPrIDRef="56"' in r.ps[k] and '다. 성능 향상 전략 제시' in T(r.ps[k])][0]
r.ps[k6 + 1:k6 + 1] = [clone(ke, ' ' + t) for t in toc]
for pref, items in (('표 5.', tabs), ('그림 5.', figs)):
    last = [k for k in range(len(r.ps)) if 'paraPrIDRef="57"' in r.ps[k] and T(r.ps[k]).startswith(pref)][-1]
    r.ps[last + 1:last + 1] = [clone(last, t) for t in items]
r.save(OUT)
print('절', len(toc), '표', len(tabs), '그림', len(figs), '문단', len(out)); print(toc)
