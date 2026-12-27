#!/usr/bin/env python3
"""docx 안에 도형으로 그림을 그린다(그림 파일을 붙이지 않는다. Word에서 도형을 눌러 고칠 수 있다).
좌표는 mm. 한 그림은 도형 묶음(wpg) 하나이고 글자처럼 줄 안에 놓인다.

    f = Fig(172, 60)
    f.box(0, 0, 40, 12, [[('글', 9, True, '1F4E79')]], fill='DDEBF7', line='2E75B6')
    f.arrow(40, 6, 50, 6)
    xml = f.xml('그림 이름')
"""
from xml.sax.saxutils import escape

EMU = 36000
NS = ('xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
      'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"')
_id = [900]


def _nid():
    _id[0] += 1
    return _id[0]


def run(t, sz=9, b=False, color='262626'):
    return ('<w:r><w:rPr><w:rFonts w:ascii="맑은 고딕" w:hAnsi="맑은 고딕" w:eastAsia="맑은 고딕" w:cs="맑은 고딕"/>%s<w:color w:val="%s"/><w:sz w:val="%d"/><w:szCs w:val="%d"/>'
            '<w:lang w:eastAsia="ko-KR"/></w:rPr><w:t xml:space="preserve">%s</w:t></w:r>') % ('<w:b/>' if b else '', color, int(sz * 2), int(sz * 2), escape(t))


def para(runs, align='center', line=None):
    sp = '<w:spacing w:before="0" w:after="0"%s/>' % (' w:line="%d" w:lineRule="exact"' % int(line * 20) if line else ' w:line="240" w:lineRule="auto"')
    return '<w:p><w:pPr>%s<w:ind w:left="0" w:right="0" w:firstLine="0"/><w:jc w:val="%s"/></w:pPr>%s</w:p>' % (sp, align, ''.join(run(*r) for r in runs))


class Fig:
    def __init__(self, w, h):
        self.w, self.h, self.s = w, h, []

    def box(self, x, y, w, h, paras=(), fill='FFFFFF', line='7F7F7F', lw=0.75, shape='roundRect', adj=9000, dash=False, align='center', anchor='ctr', inset=1.0, lh=None):
        """paras: 문단의 목록. 문단은 (글, 크기pt, 굵게, 색)의 목록."""
        n = _nid()
        geom = '<a:prstGeom prst="%s"><a:avLst>%s</a:avLst></a:prstGeom>' % (shape, '<a:gd name="adj" fmla="val %d"/>' % adj if shape == 'roundRect' else '')
        fl = '<a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % fill if fill else '<a:noFill/>'
        ln = ('<a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>%s</a:ln>' % (int(lw * 12700), line, '<a:prstDash val="dash"/>' if dash else '')) if line else '<a:ln><a:noFill/></a:ln>'
        tx = '<wps:txbx><w:txbxContent>%s</w:txbxContent></wps:txbx>' % ''.join(para(p, align, lh) for p in paras) if paras else ''
        i = int(inset * EMU)
        self.s.append('<wps:wsp><wps:cNvPr id="%d" name="s%d"/><wps:cNvSpPr/><wps:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>%s%s%s</wps:spPr>%s'
                      '<wps:bodyPr rot="0" vert="horz" wrap="square" lIns="%d" tIns="%d" rIns="%d" bIns="%d" anchor="%s" anchorCtr="0"><a:noAutofit/></wps:bodyPr></wps:wsp>'
                      % (n, n, int(x * EMU), int(y * EMU), int(w * EMU), int(h * EMU), geom, fl, ln, tx, i, int(i * 0.6), i, int(i * 0.6), anchor))
        return self

    def text(self, x, y, w, h, paras, align='center', anchor='ctr', lh=None):
        return self.box(x, y, w, h, paras, fill=None, line=None, shape='rect', align=align, anchor=anchor, inset=0.3, lh=lh)

    def line(self, x1, y1, x2, y2, color='595959', lw=1.0, head=True, dash=False):
        n = _nid()
        fx = ' flipH="1"' if x2 < x1 else ''; fy = ' flipV="1"' if y2 < y1 else ''
        self.s.append('<wps:wsp><wps:cNvPr id="%d" name="l%d"/><wps:cNvCnPr/><wps:spPr><a:xfrm%s%s><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                      '<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>%s%s</a:ln></wps:spPr><wps:bodyPr/></wps:wsp>'
                      % (n, n, fx, fy, int(min(x1, x2) * EMU), int(min(y1, y2) * EMU), int(abs(x2 - x1) * EMU), int(abs(y2 - y1) * EMU), int(lw * 12700), color,
                         '<a:prstDash val="dash"/>' if dash else '', '<a:tailEnd type="triangle" w="med" len="med"/>' if head else ''))
        return self

    arrow = line

    def path(self, pts, **kw):
        """꺾인 화살표. 마지막 마디에만 화살촉."""
        for i in range(len(pts) - 1):
            k = dict(kw); k['head'] = kw.get('head', True) and i == len(pts) - 2
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], **k)
        return self

    def xml(self, name):
        n = _nid(); cx, cy = int(self.w * EMU), int(self.h * EMU)
        return ('<w:p><w:pPr><w:keepNext/><w:spacing w:before="80" w:after="40"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
                '<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:docPr id="%d" name="%s"/><wp:cNvGraphicFramePr/>'
                '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup">'
                '<wpg:wgp %s><wpg:cNvGrpSpPr/><wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/><a:chOff x="0" y="0"/><a:chExt cx="%d" cy="%d"/></a:xfrm></wpg:grpSpPr>%s</wpg:wgp>'
                '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>') % (cx, cy, n, escape(name), NS, cx, cy, cx, cy, ''.join(self.s))
