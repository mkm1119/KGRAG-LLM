#!/usr/bin/env python3
"""HWP 5.0(.hwp) 파일의 문단 글을 바꿔 새 파일로 쓴다. 표준 라이브러리만 쓴다.
 - 본문 구역(BodyText/Section0)의 압축을 풀어 문단 레코드를 고치고 다시 압축해, 원래 스트림이 있던 자리에 써 넣는다.
   (새 스트림이 원래 자리보다 크면 멈춘다. 파일의 다른 부분은 건드리지 않는다.)
 - 글을 바꾼 문서는 줄 나눔 정보(PARA_LINE_SEG)가 맞지 않게 되므로 모든 문단에서 지운다. 한글이 열 때 줄을 다시 나눈다.
 - 미리보기 글(PrvText)도 새 글로 바꾼다(원래 길이에 맞춰 자름). 미리보기 그림은 그대로다.
사용: python3 hwp_replace_text.py 입력.hwp 출력.hwp 바꿀내용.json
  바꿀내용.json: {"set": {"문단번호": "새 글", ...}, "append": [{"text": "새 문단의 글", "like": 본뜰 문단번호}, ...]}
  문단번호는 0부터. 문단 안의 제어 문자(구역 정의, 책갈피 등)는 그대로 두고 글자만 바꾼다(제어 문자가 글 앞에 있으면 앞에, 뒤에 있으면 뒤에 둠)."""
import json, struct, sys, zlib
src, dst, spec = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8'))
d = bytearray(open(src, 'rb').read())
ss = 1 << struct.unpack_from('<H', d, 30)[0]; ms = 1 << struct.unpack_from('<H', d, 32)[0]
nfat, dirstart, _, mcut, ministart = struct.unpack_from('<IIIII', d, 44)
off = lambda n: 512 + n * ss
fat = []
for s in struct.unpack_from('<109I', d, 76)[:nfat]:
    fat += struct.unpack_from('<%dI' % (ss // 4), d, off(s))


def chain(start, table):
    out = []; n = start
    while n < 0xFFFFFFFE and n < len(table) and n not in out:
        out.append(n); n = table[n]
    return out


dirsec = chain(dirstart, fat); ent = {}
for i in range(len(dirsec) * ss // 128):
    o = off(dirsec[i * 128 // ss]) + (i * 128) % ss; nl = struct.unpack_from('<H', d, o + 64)[0]
    if nl:
        ent[bytes(d[o:o + nl - 2]).decode('utf-16le')] = (o, d[o + 66], struct.unpack_from('<I', d, o + 116)[0], struct.unpack_from('<Q', d, o + 120)[0])
rootsec = chain(ent['Root Entry'][2], fat); minifat = []
for s in chain(ministart, fat):
    minifat += struct.unpack_from('<%dI' % (ss // 4), d, off(s))
mini_off = lambda k: off(rootsec[k * ms // ss]) + (k * ms) % ss          # 작은 구역 k가 파일에서 놓인 자리


def read(name):
    o, typ, st, sz = ent[name]; assert sz < mcut, name + ': 작은 스트림만 다룬다'
    return b''.join(bytes(d[mini_off(k):mini_off(k) + ms]) for k in chain(st, minifat))[:sz]


def write(name, data):
    o, typ, st, sz = ent[name]; ks = chain(st, minifat)
    if len(data) > len(ks) * ms:
        sys.exit('%s: 새 내용 %d바이트가 원래 자리 %d바이트보다 큼' % (name, len(data), len(ks) * ms))
    data = data + b'\0' * (len(ks) * ms - len(data))
    for j, k in enumerate(ks):
        d[mini_off(k):mini_off(k) + ms] = data[j * ms:(j + 1) * ms]


assert struct.unpack_from('<I', read('FileHeader'), 36)[0] & 1, '압축된 문서만 다룬다'
b = zlib.decompress(read('Section0'), -15); recs = []; p = 0
while p + 4 <= len(b):
    h = struct.unpack_from('<I', b, p)[0]; tag, lvl, size = h & 0x3FF, (h >> 10) & 0x3FF, h >> 20; p += 4
    if size == 0xFFF:
        size = struct.unpack_from('<I', b, p)[0]; p += 4
    recs.append([tag, lvl, b[p:p + size]]); p += size
paras = []                                                             # 맨 위 단계의 문단마다 레코드 묶음
for r in recs:
    if r[0] == 66 and r[1] == 0:
        paras.append([])
    paras[-1].append(r)
CTRL = {1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23}   # 8글자 자리를 차지하는 제어 문자


def set_text(para, text):
    head = para[0]; old = next((r for r in para if r[0] == 67 and r[1] == 1), None)
    ws = list(struct.unpack('<%dH' % (len(old[2]) // 2), old[2])) if old else [13]
    units = []; i = 0                                                  # 원래 글을 '제어 문자 덩어리'와 '글자'로 나눔
    while i < len(ws):
        if ws[i] in CTRL:
            units.append(('c', ws[i:i + 8])); i += 8
        else:
            units.append(('t', [ws[i]])); i += 1
    first_text = next((j for j, u in enumerate(units) if u[0] == 't'), len(units))
    lead = [w for u in units[:first_text] for w in u[1]]                # 글 앞의 제어 문자
    trail = [w for u in units[first_text:] if u[0] == 'c' for w in u[1]]  # 글 뒤(사이)의 제어 문자
    tail_txt = []
    if trail:                                                          # 마지막 제어 문자 뒤에 있던 글자(줄 끝의 빈칸 등)는 그대로 둠
        last_c = max(j for j, u in enumerate(units) if u[0] == 'c'); tail_txt = [w for u in units[last_c + 1:] for w in u[1] if w != 13]
    new = list(struct.unpack('<%dH' % len(text), text.encode('utf-16le')))
    out = lead + new + trail + tail_txt + [13]
    nch, rest = struct.unpack_from('<I', head[2], 0)[0], head[2][4:]
    cs = next(r for r in para if r[0] == 68 and r[1] == 1); pairs = list(struct.unpack('<%dI' % (len(cs[2]) // 4), cs[2]))
    old_text_end = len(lead) + sum(1 for u in units[first_text:] if u[0] == 't' and u[1][0] != 13) - len(tail_txt)
    shift = (len(lead) + len(new)) - old_text_end                        # 글 뒤쪽에 걸린 글자 모양의 위치를 옮김
    for j in range(0, len(pairs), 2):
        if pairs[j] >= old_text_end and pairs[j] > 0:
            pairs[j] += shift
    keep = [(pairs[j], pairs[j + 1]) for j in range(0, len(pairs), 2) if pairs[j] < len(out)]
    keep = [keep[0]] + [q for q in keep[1:] if q[0] > len(lead)] if not trail else keep
    cs[2] = struct.pack('<%dI' % (len(keep) * 2), *[v for q in keep for v in q])
    head[2] = struct.pack('<I', (nch & 0x80000000) | len(out)) + rest
    hb = bytearray(head[2]); struct.pack_into('<H', hb, 12, len(keep)); head[2] = bytes(hb)
    body = struct.pack('<%dH' % len(out), *out)
    if old:
        old[2] = body
    else:
        para.insert(1, [67, 1, body])


for k, text in spec.get('set', {}).items():
    set_text(paras[int(k)], text)
for a in spec.get('append', []):
    like = paras[a['like']]; head = bytearray(like[0][2]); cs = next(r for r in like if r[0] == 68 and r[1] == 1)
    struct.pack_into('<I', head, 0, 1); struct.pack_into('<I', head, 4, 0)       # 글자 수는 뒤에서 채움, 제어 문자 없음
    struct.pack_into('<I', head, 18, 0)                                         # 문단 고유 번호는 0으로(본뜬 문단과 겹치지 않게)
    new = [[66, 0, bytes(head)], [68, 1, cs[2][:8]]]
    set_text(new, a['text']); paras.append(new)
for i, para in enumerate(paras):                                        # 마지막 문단 표시를 옮기고, 줄 나눔 정보를 모두 지움
    hb = bytearray(para[0][2]); nch = struct.unpack_from('<I', hb, 0)[0] & 0x7FFFFFFF
    struct.pack_into('<I', hb, 0, nch | (0x80000000 if i == len(paras) - 1 else 0)); struct.pack_into('<H', hb, 16, 0); para[0][2] = bytes(hb)
    para[:] = [r for r in para if not (r[0] == 69 and r[1] == 1)]
out = b''
for para in paras:
    for tag, lvl, body in para:
        size = len(body)
        out += struct.pack('<I', tag | (lvl << 10) | (min(size, 0xFFF) << 20)) + (struct.pack('<I', size) if size >= 0xFFF else b'') + body
c = zlib.compressobj(9, zlib.DEFLATED, -15); comp = c.compress(out) + c.flush()
write('Section0', comp); struct.pack_into('<Q', d, ent['Section0'][0] + 120, len(comp))
# 미리보기 글: 문단의 글자만 이어 붙여 원래 길이에 맞춤
txt = []
for para in paras:
    r = next((r for r in para if r[0] == 67 and r[1] == 1), None); ws = struct.unpack('<%dH' % (len(r[2]) // 2), r[2]) if r else (); s = []; i = 0
    while i < len(ws):
        if ws[i] in CTRL:
            i += 8
        else:
            s.append(chr(ws[i]) if ws[i] >= 32 else ''); i += 1
    txt.append(''.join(s))
prv = '\r\n'.join(txt).encode('utf-16le')[:ent['PrvText'][3] // 2 * 2]
write('PrvText', prv); struct.pack_into('<Q', d, ent['PrvText'][0] + 120, len(prv))
open(dst, 'wb').write(d); print('문단', len(paras), '| 본문 구역 %d → %d바이트(압축 %d)' % (len(b), len(out), len(comp)), '| 저장', dst)
