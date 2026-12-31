"""extract.mjs가 뽑은 것을 고칠 수 있는 PPTX로 만든다. 글은 글상자, 표는 표, 단색 칸은 도형, 사진과 화면은 그림.
  uv run --no-project --with python-pptx python html2pptx.py <뽑은 폴더> <나올 파일.pptx> <제목> [바꿀 말.json]
"""
import json, sys, re, copy
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
src, out, title = sys.argv[1:4]
WORDS = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}   # 화면을 눌러야 하는 안내를 PPT에 맞는 말로
D = json.load(open(src + '/slides.json')); K = 12192000 / D['W']; PT = 960 / D['W']
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = Presentation(); P.slide_width = Emu(12192000); P.slide_height = Emu(int(D['H'] * K)); P.core_properties.title = title; P.core_properties.author = '위시켓 AI 기업교육'
E = lambda v: Emu(int(round(v * K)))
hx = lambda c: '%02X%02X%02X' % tuple(int(round(v)) for v in c[:3])
def mix(c, o, bg):
    """반투명한 글자색은 배경과 섞은 불투명 색으로"""
    a = c[3] * o; return [c[i] * a + bg[i] * (1 - a) for i in range(3)]
def sub(p, tag, **kw):
    e = etree.SubElement(p, '{%s}%s' % (A, tag))
    for k, v in kw.items(): e.set(k, str(v))
    return e
def rpr(r, x, o, bg):
    rp = r._r.get_or_add_rPr(); rp.set('lang', 'ko-KR'); rp.set('sz', str(max(100, int(round(x['s'] * PT * 100 / 50) * 50)))); w = x['w']
    if w >= 600: rp.set('b', '1')
    if x['i']: rp.set('i', '1')
    if x['u']: rp.set('u', 'sng')
    if x['ls']: rp.set('spc', str(int(x['ls'] * PT * 100)))
    f = sub(rp, 'solidFill'); sub(f, 'srgbClr', val=hx(mix(x['c'], o, bg)))
    if x.get('mk'): h = sub(rp, 'highlight'); sub(h, 'srgbClr', val=hx(x['mk']))
    face = 'Nanum Myeongjo' if x['f'] == 'serif' else 'Pretendard ExtraLight' if w <= 200 else 'Pretendard Light' if w <= 300 else 'Pretendard'
    for t in ('latin', 'ea', 'cs'): sub(rp, t, typeface=face)
    if x['h']:   # 링크도 원래 글자색 그대로
        r.hyperlink.address = x['h']; h = rp.find(qn('a:hlinkClick')); el = sub(sub(h, 'extLst'), 'ext', uri='{A12FA001-AC4F-418D-AE19-62706E023703}')
        etree.SubElement(el, '{http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor}hlinkClr', nsmap={'ahyp': 'http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor'}).set('val', 'tx')
def fill(tf, runs, al, lh, o=1, bg=(255, 255, 255)):
    tf.word_wrap = True; p = tf.paragraphs[0]; ps = [p]
    def new():
        q = tf.add_paragraph(); ps.append(q); return q
    for x in runs:
        if x.get('br'): p = new(); continue
        for j, part in enumerate(x['t'].split('\n')):
            if j: p = new()
            if part: r = p.add_run(); r.text = part; rpr(r, x, o, bg)
    for q in ps:
        q.alignment = {'left': PP_ALIGN.LEFT, 'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}[al]; pp = q._p.get_or_add_pPr(); pp.set('eaLnBrk', '0'); pp.set('latinLnBrk', '0')
        if lh: s = etree.Element('{%s}lnSpc' % A); sub(s, 'spcPts', val=int(lh * PT * 100)); pp.insert(0, s)
def solid(sh, c, o):
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(hx(c)); a = c[3] * o
    if a < .99: sub(sh.fill._xPr.find(qn('a:solidFill'))[0], 'alpha', val=int(a * 100000))
def under(items, b, bg):
    """글 아래 깔린 가장 위 단색"""
    c = bg; x, y = b[0] + b[2] / 2, b[1] + b[3] / 2
    for t in items:
        if t['k'] == 'r' and t['c'][3] * t['o'] > .5 and t['b'][0] <= x <= t['b'][0] + t['b'][2] and t['b'][1] <= y <= t['b'][1] + t['b'][3]: c = t['c']
        if t['k'] == 'p' and t['b'][0] <= x <= t['b'][0] + t['b'][2] and t['b'][1] <= y <= t['b'][1] + t['b'][3] and t['b'][2] > 400 and t['b'][3] > 600: c = (12, 20, 36)
    return c
for S in D['slides']:
    s = P.slides.add_slide(P.slide_layouts[6]); s.background.fill.solid(); bg = S['bg'] if S['bg'][3] else [255, 255, 255, 1]; s.background.fill.fore_color.rgb = RGBColor.from_string(hx(bg)); seen = []
    big = max((max((r.get('s', 0) for r in t['r']), default=0) for t in S['items'] if t['k'] == 't'), default=0)
    for t in S['items']:
        x, y, w, h = t['b']
        if t['k'] == 'r':
            sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if t['rad'] > 2 and h > 6 else MSO_SHAPE.RECTANGLE, E(x), E(y), max(E(w), 6350), max(E(h), 6350))
            if t['rad'] > 2 and h > 6: sh.adjustments[0] = min(.5, t['rad'] / min(w, h))
            if t['c'][3]: solid(sh, t['c'], t['o'])
            else: sh.fill.background()
            if t['ln']: sh.line.width = Pt(t['ln'][0] * PT); sh.line.color.rgb = RGBColor.from_string(hx(t['ln'][1]))
            else: sh.line.fill.background()
            st = sh._element.find(qn('p:style'))
            if st is not None: sh._element.remove(st)
        elif t['k'] == 'p' and not t.get('skip'):
            pic = s.shapes.add_picture(t['f'], E(x), E(y), E(w), E(h)); pic._element.nvPicPr.cNvPr.set('descr', t['alt'])
        elif t['k'] == 't':
            one = t['n'] <= 1; pad = 0 if one else 5
            full = ''.join(r.get('t', '') for r in t['r'])
            if full in WORDS:
                if not WORDS[full]: continue
                t['r'] = [{**t['r'][0], 't': WORDS[full]}]
            if one and t['al'] == 'left': w = max(w, t['q'][2] + 12)
            sh = s.shapes.add_textbox(E(x), E(y), E(w + pad), E(h)); tf = sh.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE if one else MSO_ANCHOR.TOP
            fill(tf, t['r'], t['al'], 0 if one else t['lh'], t['o'], under(seen, t['b'], bg))
            if one: tf.word_wrap = False
        elif t['k'] == 'tb':
            R = t['rows']; n = max(len(r['c']) for r in R); fr = s.shapes.add_table(len(R), n, E(x), E(y), E(w), E(h)); tb = fr.table
            pr = tb._tbl.tblPr; [pr.attrib.pop(a, None) for a in ('firstRow', 'bandRow')]; sid = pr.find(qn('a:tableStyleId')); sid.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'
            for j, c in enumerate(R[0]['c']): tb.columns[j].width = E(c['w'])
            for i, r in enumerate(R):
                tb.rows[i].height = E(r['h'])
                for j, c in enumerate(r['c']):
                    ce = tb.cell(i, j); ce.margin_top, ce.margin_right, ce.margin_bottom, ce.margin_left = (E(v * (.8 if q % 2 == 0 else .6)) for q, v in enumerate(c['p'])); fill(ce.text_frame, c['r'], 'left', c['lh'])
                    tp = ce._tc.get_or_add_tcPr()
                    if c['bb'][0]: l = sub(tp, 'lnB', w=int(c['bb'][0] * K)); f = sub(l, 'solidFill'); sub(f, 'srgbClr', val=hx(c['bb'][1]))
        seen.append(t)
    if S['note']: s.notes_slide.notes_text_frame.text = S['note']
P.save(out); print(out, '쪽', len(P.slides))
