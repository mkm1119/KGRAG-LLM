# 렌더된 PDF의 줄 나눔을 읽어, 괄호 묶음이 줄 사이에서 끊기는 글에 줄바꿈을 넣는다(_deck_overrides.json texts 갱신)
import sys,re,json,subprocess
from pptx import Presentation
pp,pdf,ovf=sys.argv[1:4]
x=subprocess.run(['pdftotext','-bbox-layout',pdf,'-'],capture_output=True,text=True).stdout
pages=[]
for pg in re.findall(r'<page .*?</page>',x,re.S):
    lines=[]
    for ln in re.findall(r'<line (.*?)>(.*?)</line>',pg,re.S):
        ws=re.findall(r'<word[^>]*>(.*?)</word>',ln[1],re.S)
        import html
        lines.append(''.join(html.unescape(w) for w in ws))
    pages.append(lines)
N=lambda s:re.sub(r'\s+','',s)
def seg(P,lines):
    # P(공백 없는 글)를 쪽의 줄들로 나눈다 → 줄 끝 위치 목록
    res=[]
    def go(p,acc,d):
        if p==len(P): res.append(acc); return True
        if d>12: return False
        for L in sorted(set(l for l in lines if l and P.startswith(l,p)),key=len,reverse=True):
            if go(p+len(L),acc+[p+len(L)],d+1): return True
        return False
    go(0,[],0)
    return res[0] if res else None
def fix(par,lines):
    P=N(par)
    if '(' not in par or ' ' not in par: return par
    cuts=seg(P,lines)
    if not cuts or len(cuts)<2: return par
    # 원문 위치 ↔ 공백 없는 위치
    idx=[i for i,ch in enumerate(par) if not ch.isspace()]
    for c in cuts[:-1]:
        o=idx[c]            # 다음 줄 첫 글자의 원문 위치
        depth=par[:o].count('(')-par[:o].count(')')
        st=None
        if depth>0:
            st=par.rfind('(',0,o)
        elif par[o]=='(' : continue
        else:
            # 줄 첫머리에서 시작하는 묶음(붙은 말+괄호)은 그대로 굳힌다
            m=re.match(r'[^(),]{0,30}\([^()]*\)',par[o:])
            if not (m and par[o-1]==' ' and ' ' in m.group(0)[m.group(0).index('('):]): continue
            ci=cuts.index(c); prev=idx[cuts[ci-1]] if ci>0 else 0
            d=0; it=0
            for k in range(o):
                if par[k]=='(': d+=1
                elif par[k]==')': d-=1
                elif d==0 and par[k:k+2]==', ': it=k+2
            if it==o:
                if ' ' in m.group(0): return par[:o-1]+'\n'+par[o:]
                continue
            if it>prev and o-it<=30: return par[:it-1]+'\n'+par[it:]
            if ' ' in m.group(0) and re.match(r'\S*\(',par[o:]): return par[:o-1]+'\n'+par[o:]
            continue
        par_o=st
        while st>0 and not par[st-1].isspace(): st-=1
        prev=idx[cuts[cuts.index(c)-1]] if cuts.index(c)>0 else 0
        # 쉼표로 나뉜 항목의 이름이 짧으면 항목 전체를 내린다
        d=0; it=0
        for k in range(par_o):
            if par[k]=='(': d+=1
            elif par[k]==')': d-=1
            elif d==0 and par[k:k+2]==', ': it=k+2
        if it>prev and par_o-it<=30: st=it
        if st<=0: continue
        if st<=prev: continue        # 묶음이 이미 줄 첫머리 → 한 줄보다 긴 묶음
        return par[:st-1]+'\n'+par[st:]
    return par
ov=json.load(open(ovf,encoding='utf-8')); T=ov.setdefault('texts',{})
pres=Presentation(pp); n=0
def texts(s):
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip(): yield sh.text_frame.text.replace('\v','\n')
        elif getattr(sh,'has_table',False) and sh.has_table:
            for r in list(sh.table.rows)[1:]:
                for c in r.cells: yield c.text_frame.text.replace('\v','\n')
for i,s in enumerate(pres.slides):
    for t in texts(s):
        new='\n'.join(fix(p,pages[i]) for p in t.split('\n'))
        if new!=t:
            T[N(t)]=new; n+=1; print(i+1,repr(new))
json.dump(ov,open(ovf,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('changed',n)
