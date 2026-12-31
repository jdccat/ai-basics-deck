#!/usr/bin/env python3
"""AI 활용의 기본: content.py(글)와 notes.py(발표자 노트)를 읽어 ../ai-basics-formal.html 한 파일을 만든다.
  uv run --no-project --with fonttools --with brotli python build.py
글만 고치려면 content.py를, 색과 글자 크기는 page.css 맨 위와 맨 아래를, 노트는 notes.py를 고친다.
장을 만드는 함수: lead(왼쪽 제목, 오른쪽 내용), full(위 제목, 아래 내용), say(큰 문장), qt(인용), mod(부 표지), flip(넘기는 화면)
"""
import base64, html, io, json, pathlib, re, sys
from fontTools import subset, ttLib
H = pathlib.Path(__file__).resolve().parent; OUT = H.parent
e = lambda s: html.escape(str(s), quote=True)
def m(s): return re.sub(r'\[\[(.+?)\]\]', r'<b class="k">\1</b>', e(s)).replace(' | ', '<br>')
SL, MOD, QS, EXTRA = [], [], [''], {}
U = dict(bcg='https://web-assets.bcg.com/eb/92/4b39b729403fb6fcae4ff974b234/ai-at-work-slideshow-jun-2026-1.pdf', ms='https://doi.org/10.1145/3706598.3713778',
    wrike='https://www.wrike.com/newsroom/wrike-research-finds-one-third-of-ai-time-savings-go-to-reviewing-and-correcting-generated-work/', codex='https://developers.openai.com/codex/learn/best-practices', cc='https://code.claude.com/docs/en/best-practices',
    pr='https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices', mol='https://www.oneusefulthing.org/p/getting-started-with-ai-good-enough',
    debt='https://margaretstorey.com/blog/2026/02/09/cognitive-debt/', wil='https://simonwillison.net/2025/Mar/11/using-llms-for-code/', lut='https://simonwillison.net/2025/Jun/27/context-engineering/', eng='https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents', spec='https://addyosmani.com/blog/good-spec/', npm='https://www.npmjs.com/package/@anthropic-ai/claude-code?activeTab=versions', gh='https://github.com/topics/agent-skills', kg='https://neo4j.com/blog/knowledge-graph/taxonomy-vs-ontology-vs-knowledge-graph/',
    dq='https://code.claude.com/docs/en/desktop-quickstart', mem='https://code.claude.com/docs/en/memory', perm='https://code.claude.com/docs/en/permission-modes', gapp='https://learn.chatgpt.com/docs/app', gmd='https://learn.chatgpt.com/docs/agent-configuration/agents-md', gsb='https://learn.chatgpt.com/docs/sandboxing', gpr='https://learn.chatgpt.com/docs/pricing', amb='https://x.com/addyosmani/status/2128026328871952420',
    onto='https://tomgruber.org/writing/definition-of-ontology', rag='https://arxiv.org/abs/2005.11401',
    heg='https://doi.org/10.1111/j.1756-8765.2011.01150.x', may='https://doi.org/10.1207/S15326985EP3801_6', heer='https://homes.cs.washington.edu/~jheer/files/2010-MTurk-CHI.pdf', fra='https://doi.org/10.1177/15291006211051956')
def src(*xs): return '<p class="src">출처  ' + ', '.join(f'<a href="{U[k]}" target="_blank" rel="noopener">{e(t)}</a>' if k else e(t) for k, t in xs) + '</p>'
def add(t, body, cls): SL.append((t, body, cls, len(MOD) - 1))
def bgi(n): return f'<img class="hb" src="{img(n)}" alt="">' if n else ''
def lead(t, body, s='', sub='', ph='', cls=''): add(t.replace(' | ', ' '), f'<header>{bgi(ph)}<h2>{m(t)}</h2>{f"<p>{m(sub)}</p>" if sub else ""}</header><div class="bd">{body}{s}</div>', 'lead ' + cls)
def full(t, body, s='', sub='', cls=''): add(t, f'<header><h2>{m(t)}</h2>{f"<p>{m(sub)}</p>" if sub else ""}</header><div class="bd">{body}{s}</div>', 'full ' + cls)
def mod(t, *q, ph='', no=True):
    MOD.append((t, len(SL), 0)); QS.append(' '.join(q)); add(t, f'<div><small>{e(t)}</small><h2>{"<br>".join(m(x) for x in q)}</h2></div><figure>{bgi(ph or f"v-d{len(MOD) - 1}")}</figure>' + (f'<div class="no">{len(MOD) - 1}</div>' if no else ''), 'mod')
def say(*xs, t='', sub='', s='', ph='', cls=''):
    """ph: g-는 오른쪽 반을 채우는 사진, v-는 어두운 전면 사진."""
    c = 'say' + (' dk sq' if ph[:3] == 'v-d' else ' dk' if ph[:2] == 'v-' else ' wp' if ph else '') + ' ' + cls
    add(t or re.sub(r'\[\[|\]\]', '', ' '.join(xs)), (f'<figure>{bgi(ph)}</figure>' if ph else '') + '<div class="bd"><h2>' + '<br>'.join(m(x) for x in xs) + f'</h2>{f"<p>{m(sub)}</p>" if sub else ""}{s}</div>', c)
def qt(q, who, k, ph='', sub=''): add(re.sub(r'\[\[|\]\]', '', q), (f'<figure>{bgi(ph)}</figure>' if ph else '') + f'<div class="bd">{quote(q, who, k)}{f"<p>{m(sub)}</p>" if sub else ""}{src((k, who))}</div>', 'say qt' + (' dk' if ph[:2] == 'v-' else ' wp' if ph else ' nv'))
def pic(t, n, alt, sub='', s=''): full(t, f'<img class="shot" src="{img(n)}" alt="{e(alt)}">', s, sub)
def flip(fs):
    """(그림, 짧은 이름, 설명). 다음을 누르면 한 장씩 넘어간다."""
    return '<div class="fl"><div class="fb">' + ''.join(f'<button type="button" data-f="{i}"{" class=on" if not i else ""}>{e(b)}</button>' for i, (_, b, _) in enumerate(fs)) + '</div><div class="fs">' + ''.join(f'<figure{" class=on" if not i else ""}><img src="{img(a)}" alt="{e(b)} 화면"><figcaption><b>{e(b)}</b>{m(c)}</figcaption></figure>' for i, (a, b, c) in enumerate(fs)) + '</div></div>'
def cmpv(a, b, la, lb): return f'<div class="cmp"><img src="{img(b)}" alt="{e(lb)}"><div class="ca"><img src="{img(a)}" alt="{e(la)}"></div><i></i><span>{e(la)}</span><span>{e(lb)}</span><input type="range" min="0" max="100" value="50" aria-label="두 화면 비교"></div>'
def tabs(xs): return '<div class="tabs"><div class="tl">' + ''.join(f'<button type="button" data-t="{i}"{" class=on" if not i else ""}>{e(a)}</button>' for i, (a, _) in enumerate(xs)) + '</div><div class="tp">' + ''.join(f'<div{" class=on" if not i else ""}>{b}</div>' for i, (_, b) in enumerate(xs)) + '</div></div>'
def cnt(v, u='', pre=''): return f'<strong>{pre}<span data-c="{v}">{v:,}</span>' + (f'<small>{u}</small>' if u else '') + '</strong>'
def tb(head, rows, w='', cls=''):
    cg = '<colgroup>' + ''.join(f'<col style="width:{x}%">' for x in w.split()) + '</colgroup>' if w else ''
    return f'<table class="{cls}">{cg}<thead><tr>' + ''.join(f'<th>{m(x)}</th>' for x in head) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<{"th" if not j else "td"} data-h="{e(head[j])}">{m(x)}</{"th" if not j else "td"}>' for j, x in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table>'
def sheet(rows): return '<dl class="sh">' + ''.join(f'<div><dt>{m(a)}</dt><dd>{m(b)}</dd></div>' for a, b in rows) + '</dl>'
def bars(rows, mx=100, u='%'): return '<div class="bars">' + ''.join(f'<div class="{c}"><span>{m(a)}</span><i><b style="width:{v / mx * 100:.1f}%"></b><em>{v}{u}</em></i></div>' for a, v, c in rows) + '</div>'
def fill(s): return re.sub(r'\[([^\]]+)\]', r'<mark>\1</mark>', e(s))
def prompt(p, c=''): return f'<div class="pr {c}"><pre>{fill(p)}</pre><button type="button" class="cp">복사</button></div>'
def steps(xs): return '<ol class="st">' + ''.join(f'<li><b>{m(a)}</b><span>{m(b)}</span></li>' for a, b in xs) + '</ol>'
def quote(q, who, k): return f'<blockquote><p>{m(q)}</p><cite>{e(who)}</cite></blockquote>'
def img(n):
    return 'data:image/jpeg;base64,' + base64.b64encode(EXTRA.get(n) or (H / 'img' / f'{n}.jpg').read_bytes()).decode()

exec(compile((H / 'content.py').read_text('utf-8'), 'content.py', 'exec'))
exec(compile((H / 'notes.py').read_text('utf-8'), 'notes.py', 'exec'))
assert [x[0] for x in SL] == [a for a, _ in NOTES], next((i + 1, x[0], a) for i, (x, (a, _)) in enumerate(zip(SL, NOTES + [('없음', '')] * 99)) if x[0] != a)

# 우리 회사용: python build.py <company/settings.toml> <나올 파일.html>. make.py가 부른다
TITLE, CSS, DEST = 'AI 활용의 기본', (H / 'page.css').read_text('utf-8'), OUT / 'ai-basics-formal.html'
if len(sys.argv) > 2:
    import company
    C = company.load(sys.argv[1]); SL, MOD, NOTES = company.apply(C, globals(), pathlib.Path(sys.argv[1]).resolve().parent)
    CSS, TITLE, DEST = company.css(C, CSS), C.get('title') or TITLE, pathlib.Path(sys.argv[2])

nav = ''.join(f'<div><button type="button" data-n="{s}"><b>{e(t)}</b><i>{s + 1}</i></button>' + ''.join(f'<button type="button" data-n="{j}"><span>{e(x[0])}</span><i>{j + 1}</i></button>' for j, x in enumerate(SL) if x[3] == k and j != s) + '</div>' for k, (t, s, _) in enumerate(MOD))
body = ''.join(f'<section class="sl {c}" id="p{j + 1}" aria-label="{e(t)}">{b}' + ('' if c.split()[0] in ('cover', 'mod') else f'<footer><span>{e(MOD[k][0])}</span><span>{j + 1}</span></footer>') + f'<aside class="note">{e(NOTES[j][1])}</aside></section>' for j, (t, b, c, k) in enumerate(SL))
text = html.unescape(re.sub(r'<[^>]+>', '\n', body))
f = ttLib.TTFont(H / 'fonts/PretendardVariable.woff2'); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga', 'tnum', 'calt']
sb = subset.Subsetter(o); sb.populate(text=text + ''.join(map(chr, range(32, 127))) + '목차전체화면이전다음인쇄복사됨←→닫기발표자노트'); sb.subset(f); buf = io.BytesIO(); f.flavor = 'woff2'; f.save(buf)
css = '@font-face{font-family:P;font-weight:45 920;src:url(data:font/woff2;base64,' + base64.b64encode(buf.getvalue()).decode() + ')}\n' + CSS
page = f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{e(TITLE)}</title><style>{css}</style></head><body><main id="st">{body}</main><nav id="bar"><button type="button" id="tc" aria-expanded="false">목차</button><span id="ct"></span><button type="button" id="pv" aria-label="이전">←</button><button type="button" id="nx" aria-label="다음">→</button><button type="button" id="nt" aria-pressed="false">노트</button><button type="button" id="pt">인쇄</button><button type="button" id="fs">전체 화면</button></nav><div id="toc" hidden>{nav}</div><script>{(H / "page.js").read_text("utf-8")}</script></body></html>'
DEST.write_text(page, 'utf-8')
print('장', len(SL), 'KB', len(page) // 1024)
