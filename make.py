# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools", "brotli", "pillow", "python-pptx", "playwright"]
# ///
"""company/settings.toml대로 우리 회사용 장표를 만든다.
  uv run make.py          HTML과 PPT, 장마다 미리 보기
  uv run make.py --html   HTML만 (빠름)
  uv run make.py --list   부 이름과 장 제목 보기
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, tomllib
R = pathlib.Path(__file__).resolve().parent; S = R / 'formal/source'; O = R / 'company'
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8')
ENV = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
def run(*a, wait=True):
    p = subprocess.Popen([str(x) for x in a], env=ENV)
    if wait and p.wait(): sys.exit(1)
    return p
if '--list' in sys.argv:
    import re
    h = (R / 'formal/ai-basics-formal.html').read_text('utf-8'); toc = h[h.index('<div id="toc"'):]
    for a, b, i in re.findall(r'<(b|span)>(.*?)</\1><i>(\d+)</i>', toc): print(f'[{b}]' if a == 'b' else f'   {i:>2}  {b}')
    sys.exit()
html = O / 'deck.html'
run(sys.executable, S / 'build.py', O / 'settings.toml', html)
if '--html' not in sys.argv:
    import playwright
    D = pathlib.Path(playwright.__file__).parent / 'driver'; node = D / ('node.exe' if os.name == 'nt' else 'node')   # 따로 Node를 설치하지 않아도 된다
    ENV['PLAYWRIGHT'] = (D / 'package/index.mjs').as_uri()
    C = tomllib.loads((O / 'settings.toml').read_text('utf-8-sig')); W = json.loads((S / 'ppt_words.json').read_text('utf-8'))
    for a, b in C.get('words', {}).items(): W.update({k.replace(a, b): v.replace(a, b) for k, v in list(W.items())})
    shutil.rmtree(O / 'preview', ignore_errors=True)
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / 'words.json').write_text(json.dumps(W, ensure_ascii=False), 'utf-8')
        chk = run(node, R / 'tools/check.mjs', html, O / 'preview', wait=False)
        run(node, R / 'tools/extract.mjs', html, 1600, 900, t)
        run(sys.executable, R / 'tools/html2pptx.py', t, O / 'deck.pptx', C.get('title') or 'AI 활용의 기본', pathlib.Path(t) / 'words.json')
        if chk.wait(): sys.exit(1)
print('완성:', *[p for p in (html, O / 'deck.pptx') if p.exists()], sep='\n  ')
