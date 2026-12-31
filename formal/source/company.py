"""company/settings.toml을 읽어 우리 회사용 장표로 바꾼다. build.py가 설정 파일을 받았을 때만 쓴다."""
import colorsys, io, pathlib, re, sys, tomllib
CASES = ['기록은 얼마나 쌓였나요?', '좋은 예시는 어떻게 찾나요?', '예시를 하나로 정하면 얼마나 달라지나요?', '어떻게 보여 주면 바로 판단할 수 있나요?', '홈페이지 첫 화면은 어떻게 바뀌었나요?', '한 문장을 몇 번이나 고쳤나요?', '어느 쪽에 더 마음이 가나요?', '소개서는 어떻게 바뀌었나요?', '막힐 때마다 무엇을 바꿨나요?', '업무 도구는 어떻게 바뀌었나요?']
SHORT = ['시작', '컨텍스트', '레퍼런스', '프롬프트']
LENGTH = {'60': (SHORT, ['모두 따라 할 필요는']), '90': (SHORT + ['에이전트', '결과 검토'], ['모두 따라 할 필요는']), '180': (SHORT + ['에이전트', '결과 검토', '직접 해 보기'], ['무엇을 넣어도 되나요'])}
END = ('오늘 맡길 일', '이 자료는 어떻게 쓰면 되나요?')
KEYS = {'company', 'title', 'subtitle', 'date', 'color', 'dark', 'length', 'drop', 'keep_wishket_cases', 'policy', 'words', 'case'}
CKEYS = {'slide', 'title', 'text', 'images', 'labels', 'texts', 'table', 'source', 'note'}
def stop(s): sys.exit('설정을 확인해 주세요: ' + s)

def load(path):
    try: C = tomllib.loads(pathlib.Path(path).read_text('utf-8-sig'))
    except tomllib.TOMLDecodeError as x: stop(f'settings.toml의 따옴표나 괄호가 맞지 않습니다 ({x})')
    if set(C) - KEYS: stop('모르는 항목 ' + ', '.join(set(C) - KEYS))
    for k in ('color', 'dark'):
        if C.get(k) and not re.fullmatch(r'#[0-9a-fA-F]{6}', C[k]): stop(f'{k}는 "#1d5fb4"처럼 적습니다')
    if str(C.get('length', 'all')) not in ('all', *LENGTH): stop('length는 all, 60, 90, 180 가운데 하나입니다')
    return C

def picture(p, box):
    """그림을 장표 칸 크기에 맞춘다. 잘라내지 않고 남는 곳은 흰색으로 둔다."""
    from PIL import Image, ImageOps
    if not p.exists(): stop(f'그림이 없습니다: {p}')
    im = ImageOps.exif_transpose(Image.open(p)).convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg.convert('RGB')
    im = ImageOps.pad(im, box, color='white') if box else ImageOps.contain(im, (2000, 1280)); b = io.BytesIO(); im.save(b, 'JPEG', quality=88); return b.getvalue()

def css(C, s):
    def mix(h, to, k): return '#%02x%02x%02x' % tuple(round(int(h[i:i + 2], 16) * (1 - k) + int(to[i:i + 2], 16) * k) for i in (1, 3, 5))
    c, d = C.get('color'), C.get('dark')
    if c:
        l = lambda h: sum(w * ((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))))
        if 1.05 / (l(c) + .05) < 4.5: print('알림: 강조색이 밝아 흰 바탕에서 글자가 잘 안 보일 수 있습니다. 더 진한 색을 권합니다.')
        s = s.replace('--b:#1d5fb4', '--b:' + c).replace('--bl:#e9f0f9', '--bl:' + mix(c, '#ffffff', .91)).replace('#8fbcf5', mix(c, '#ffffff', .6))
        for a, k in (('#dbe6f5', .85), ('#d5e3f5', .82), ('#cfdff3', .8), ('#c9d8ec', .78), ('#b9cbe3', .7), ('#8fb3df', .5), ('#9fb8d8', .55), ('#2f6fc0', .2)): s = s.replace(a, mix(c, '#ffffff', k))
    if d: s = s.replace('--n:#12233f', '--n:' + d).replace('--n2:#1c3357', '--n2:' + mix(d, '#ffffff', .1)).replace('#34507a', mix(d, '#ffffff', .25))
    return s

def apply(C, g, base):
    """g는 build.py의 이름들. (장 목록, 부 목록, 노트 목록)을 돌려준다."""
    SL, MOD, QS, e, m = g['SL'], g['MOD'], g['QS'], g['e'], g['m']; extra = g['EXTRA']
    X = [dict(i=i, t=t, b=b, c=c, k=k, n=g['NOTES'][i][1]) for i, (t, b, c, k) in enumerate(SL)]
    titles = {x['t'] for x in X}; mods = {t for t, _, _ in MOD}; new = {}
    # 사례
    def make(z, j):
        if set(z) - CKEYS: stop('[[case]]에 모르는 항목 ' + ', '.join(set(z) - CKEYS))
        if z.get('slide') not in CASES: stop(f'바꿀 수 없는 장입니다: {z.get("slide")}\n  쓸 수 있는 장: ' + ' / '.join(CASES))
        t, P = z.get('title') or z['slide'], z.get('images', []); L = z.get('labels') or [f'{i + 1}' for i in range(len(P))]; T = z.get('texts') or [''] * len(P)
        if len(L) != len(P) or len(T) != len(P): stop(f'"{t}"의 그림, labels, texts 개수가 다릅니다')
        s = f'<p class="src">{e(z["source"])}</p>' if z.get('source') else ''; names = []
        box = {1: None, 2: (2020, 1220)}.get(len(P), (2204, 1200))
        for i, p in enumerate(P): names.append(f'@{j}-{i}'); extra[names[-1]] = picture(base / 'img' / p, box)
        n0 = len(SL)
        if P and z.get('table'): stop(f'"{t}"에는 그림과 표 가운데 하나만 넣습니다')
        if len(P) == 1: g['pic'](t, names[0], L[0] if z.get('labels') else t, z.get('text', ''), s)
        elif len(P) == 2: g['full'](t, g['cmpv'](*names, *L), s, sub=z.get('text', ''))
        elif P: g['full'](t, g['flip'](list(zip(names, L, T))), s, sub=z.get('text', ''))
        elif z.get('table'):
            R = z['table']
            if len({len(r) for r in R}) != 1 or len(R) < 2: stop(f'"{t}" 표의 칸 수가 줄마다 다릅니다')
            g['full'](t, g['tb'](R[0], R[1:], '', 'dense' if len(R) > 7 else ''), s, sub=z.get('text', ''))
        elif z.get('text'): g['say'](z['text'], t=t, s=s)
        else: stop(f'"{t}"에 images, table, text 가운데 하나가 필요합니다')
        r = SL[n0]; del SL[n0:]; return r
    for j, z in enumerate(C.get('case', [])): new[z.get('slide')] = (make(z, j), z)
    # 뺄 장
    drop = set(C.get('drop', []))
    if drop - titles - mods: stop('drop에 적은 이름을 찾지 못했습니다: ' + ', '.join(drop - titles - mods))
    ln = str(C.get('length', 'all')); keep = LENGTH.get(ln)
    def ok(x):
        t, md = x['t'], MOD[x['k']][0]
        if t.startswith(END): return t not in drop
        if t in drop or md in drop: return False
        if keep and md not in keep[0] and not t.startswith(tuple(keep[1])): return False
        return t in new or t not in CASES or C.get('keep_wishket_cases', True)
    for t in new:
        if not ok(next(x for x in X if x['t'] == t)): print(f'알림: "{t}" 사례는 고른 분량에 없는 장이라 들어가지 않습니다.')
    for x in X:
        if x['t'] in new:
            (t, b, c, _), z = new[x['t']]; x.update(t=t, b=b, c=c, n=z.get('note') or '우리 회사 사례입니다. 무엇이 왜 달라졌는지를 말합니다.')
    p = C.get('policy', {})
    for x in X:
        if x['t'] == '무엇을 넣어도 되나요?':
            for k, h in (('ok', '넣어도 되는 것'), ('no', '넣지 않는 것')):
                if p.get(k):
                    x['b'], n = re.subn(rf'(<h3>{h}</h3><ul>).*?(</ul>)', lambda q: q[1] + ''.join(f'<li>{e(v)}</li>' for v in p[k]) + q[2], x['b'], flags=re.S); assert n == 1, h
    Y = [x for x in X if ok(x)]
    # 부 번호와 이동 번호를 다시 맞춘다
    at = {x['i']: j for j, x in enumerate(Y)}; M2, no = [], 0; last = None
    for x in Y:
        k = x['k']
        if k != last:
            head = x['c'] == 'mod' or k == 0; name = MOD[k][0] if head else {'정리': '마무리', '직접 해 보기': '마무리'}.get(MOD[k][0], MOD[k][0]); last = k
            if head or M2[-1][0] != name: M2.append([name, at[x['i']], k, head])
        if x['c'] == 'mod' and '<div class="no">' in x['b']: no += 1; x['b'] = re.sub(r'<div class="no">\d+</div>', f'<div class="no">{no}</div>', x['b']); M2[-1].append(no)
        x['k'] = len(M2) - 1
    L = [q for q in M2[1:] if q[3]]; num = {0: '', **dict(enumerate('한 두 세 네 다섯 여섯 일곱 여덟'.split(), 1))}
    for x in Y:
        if '<ol class="toc2">' in x['b']:
            x['b'] = re.sub(r'<ol class="toc2">.*</ol>', f'<ol class="toc2" style="grid-template-rows:repeat({-(-len(L) // 2)},auto)">' + ''.join(f'<li><button type="button" data-n="#{q[1]}"><i>{q[4] if len(q) > 4 else "+"}</i><b>{e(q[0])}</b><span>{QS[q[2]]}</span></button></li>' for q in L) + '</ol>', x['b'], flags=re.S)
            tail = '차례로 다루고, 끝에서 직접 해 봅니다.' if any(q[0] == '직접 해 보기' for q in L) else '차례로 다룹니다.'
            x['b'] = x['b'].replace('여덟 가지 질문을 차례로 다루고, 끝에서 직접 해 봅니다.', f'{num[no]} 가지 질문을 {tail}')
        x['b'] = re.sub(r' data-n="(#?)(\d+)"', lambda q: f' data-n="{q[2]}"' if q[1] else f' data-n="{at[int(q[2])]}"' if int(q[2]) in at else '', x['b'])
    # 표지
    if Y[0]['c'] == 'cover':
        b = Y[0]['b']; t = C.get('title') or 'AI 활용의 기본'
        if C.get('company'): b = b.replace('위시켓 AI 기업교육', e(C['company']))
        if t != 'AI 활용의 기본': b = b.replace('AI 활용의<br>기본', m(t))
        if C.get('subtitle'): b = b.replace('도구가 바뀌어도 달라지지 않는 일하는 방식', e(C['subtitle']))
        if C.get('date'): b = b.replace('2026년 12월', e(C['date']))
        Y[0]['b'] = b
    # 말 바꾸기: 인용문, 출처, 링크는 그대로 둔다
    W = C.get('words', {})
    if W:
        rx = re.compile('|'.join(re.escape(e(k)) for k in sorted(W, key=len, reverse=True))); hit = set()
        def sw(s, esc=True):
            def r(q):
                k = next(a for a in W if e(a) == q[0]); hit.add(k); return e(W[k])
            return rx.sub(r, s)
        for x in Y:
            if x['t'].startswith('이 자료는 어떻게 쓰면 되나요?') or x['t'] in {z[0][0] for z in new.values()}: continue
            P = re.split(r'(<blockquote.*?</blockquote>|<p class="src">.*?</p>|<[^>]+>)', x['b'], flags=re.S); x['b'] = ''.join(v if i % 2 else sw(v) for i, v in enumerate(P))
            if 'qt' not in x['c'].split(): x['t'] = g['html'].unescape(sw(e(x['t']))); x['n'] = g['html'].unescape(sw(e(x['n'])))
        for k in set(W) - hit: print(f'알림: [words]의 "{k}"는 장표에 없는 말입니다.')
    left = [x['t'] for x in Y if x['t'] in CASES and x['t'] not in new]
    if left: print('위시켓 사례로 남은 장:', ' / '.join(left))
    return [(x['t'], x['b'], x['c'], x['k']) for x in Y], [(q[0], q[1], 0) for q in M2], [(x['t'], x['n']) for x in Y]
