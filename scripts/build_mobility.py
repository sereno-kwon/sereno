#!/usr/bin/env python3
"""Build the Garage page at /garage/index.html: one drawing of a shuttered garage.

Sources
  mobility/data.json      {items: [{slug, name, maker, kind, tagline, lede, specs[[label, value]],
                                    accent, accent_dark, swatch, order, notion, edited,
                                    posts[writing slug], story[paragraph]?}]}
                          Written by the Monday sync from the Notion "Mobility" database.
  mobility/src/<slug>.md  Story body (markdown) from the Notion page body. Image placeholders
                          ![](img/<slug>-<n>.jpg) resolve to mobility/img/; unplaced images are appended.
                          Falls back to item.story paragraphs when the file is missing.
  mobility/img/<slug>-cover.jpg   Photo under the page title (optional).
  mobility/logbook.json   Public 차계부 summary from scripts/summarize_logbook.py (odometer, economy, service).
  mobility/log.json       [{date: "YYYY-MM-DD", slug, note}] newest first, from the Notion
                          "라이딩 메모" database (공개에 체크한 행만). One line each, shown under
                          the garage. Written by the same Monday sync.
  writing/index.json      Titles for posts linked through Writing's 관련 이동수단.
Style    the <head> of scripts/post_template.html, so the page moves with Writing.
Output   garage/index.html, and mobility/built.json (slugs of the old per-machine folders, kept so
         that /<slug>/ left over from the previous layout is cleaned up). Generated, do not edit
         by hand.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import markdown  # pip install markdown

from garage_svg import GARAGE_CSS, garage_svg

ROOT = Path(__file__).resolve().parent.parent
MOB = ROOT / 'mobility'
data = json.loads((MOB / 'data.json').read_text(encoding='utf-8'))
items = sorted(data['items'], key=lambda i: (i.get('order') if i.get('order') is not None else 999, i['name']))

tpl = (ROOT / 'scripts/post_template.html').read_text(encoding='utf-8')
head_tpl = tpl.split('</style>\n</head>', 1)[0] + '</style>\n'


def load_json(p, default):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default


posts_index = {p['slug']: p for p in load_json(ROOT / 'writing/index.json', [])}
logbook = load_json(MOB / 'logbook.json', {})
ridelog = load_json(MOB / 'log.json', [])
esc = html.escape

PAGE_CSS = """
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:ital,wght@1,700&display=swap">
<style>
  body { word-break: keep-all; overflow-wrap: anywhere; }
  .m-hero { padding-block: 72px 56px; }
  .m-hero .eyebrow { margin-bottom: 14px; }
  .m-hero h1 { font-family: "Poppins", var(--body); font-style: italic; font-weight: 700; font-size: clamp(38px, 7vw, 52px); line-height: 1.05; letter-spacing: -.015em; margin-bottom: 12px; }
  .m-hero .tagline { margin-bottom: 26px; }
  .m-hero .rule { width: 44px; height: 4px; background: var(--swatch, var(--accent)); box-shadow: inset 0 0 0 1px var(--line); margin: 0 0 26px; border-radius: 1px; }
  .m-hero .lede { max-width: 34ch; }
  .cover { margin: 0 0 72px; }
  .cover img { display: block; width: 100%; height: auto; background: var(--line); }
  .specs li { grid-template-columns: 8em 1fr; }
  .specs b { color: var(--muted); font-weight: 300; }
  .specs span { color: var(--fg); }
  @media (max-width: 440px) { .specs li { grid-template-columns: 1fr; } }
  .story .body p { max-width: 62ch; }
  .story .body h2, .story .body h3 { font-family: var(--body); font-size: 17px; font-weight: 500; text-transform: none; letter-spacing: 0; color: var(--fg); margin: 36px 0 12px; }
  .story .body h2::after, .story .body h3::after { display: none; }
  .story .body img { display: block; max-width: 100%; height: auto; margin: 28px 0; }
  .story .body blockquote { margin: 24px 0; padding-left: 16px; border-left: 1px solid var(--line); color: var(--muted); }
  .story .body ul, .story .body ol { padding-left: 1.2em; }
  .story .posts { margin-top: 28px; }
  .empty { color: var(--muted); font-size: 14px; }
  .log { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--line); }
  .log li { display: grid; grid-template-columns: 6.5em 1fr; gap: 16px; padding-block: 14px; border-bottom: 1px solid var(--line); }
  .log time { font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; padding-top: 3px; }
  .log b { font-weight: 400; }
  .log .who { color: var(--muted); font-size: 14px; }
  .log .note { margin: 4px 0 0; font-size: 15px; }
  .log .km { color: var(--muted); font-size: 13px; font-variant-numeric: tabular-nums; }
  .log .kind { color: var(--muted); font-size: 13px; margin-right: 8px; }
  @media (max-width: 440px) { .log li { grid-template-columns: 1fr; gap: 2px; } }
  .stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); margin-bottom: 28px; }
  .stat { padding: 16px 12px 14px 0; display: grid; gap: 2px; min-width: 0; }
  .stat + .stat { border-left: 1px solid var(--line); padding-left: 16px; }
  .stat b { font-family: var(--display); font-weight: 400; font-size: 26px; line-height: 1.1; font-variant-numeric: tabular-nums; }
  .stat b small { font-family: var(--body); font-size: 12px; color: var(--muted); margin-left: 3px; }
  .stat span { font-size: 12px; color: var(--muted); letter-spacing: .04em; }
  @media (max-width: 440px) { .stats { grid-template-columns: 1fr 1fr; } .stat:nth-child(3) { grid-column: 1 / -1; border-left: 0; padding-left: 0; border-top: 1px solid var(--line); } }
  .others { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 10px 22px; }
  .others a { font-size: 14px; }
  .others a[aria-current] { color: var(--muted); border-color: transparent; pointer-events: none; }
  nav a.active::after { background: var(--accent); }

  /* Garage: every machine on one page */
  .g-hero { padding-block: 72px 8px; }
  .g-hero h1 { font-family: "Poppins", var(--body); font-style: italic; font-weight: 700; font-size: clamp(38px, 7vw, 52px); line-height: 1.05; letter-spacing: -.015em; margin: 14px 0 12px; }
  .g-hero .lede { max-width: 44ch; }
  .kind { padding-block: 56px 0; }
  .kind > h2 { font-size: 13px; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); font-weight: 400; margin: 0 0 4px; }
  .kind > h2::after { display: none; }
  .machine { padding-block: 32px 36px; border-top: 1px solid var(--line); scroll-margin-top: 76px; }
  .machine:first-of-type { border-top: 0; padding-top: 12px; }
  .m-name { font-family: "Poppins", var(--body); font-style: italic; font-weight: 700; font-size: clamp(26px, 4.4vw, 34px); line-height: 1.1; letter-spacing: -.012em; margin: 0 0 8px; }
  .m-name::after { display: none; }
  .machine .tagline { color: var(--muted); font-size: 14px; margin: 0 0 18px; }
  .machine .rule { width: 36px; height: 4px; background: var(--swatch, var(--accent)); box-shadow: inset 0 0 0 1px var(--line); margin: 0 0 20px; border-radius: 1px; }
  .machine .lede { font-size: 17px; max-width: 46ch; margin: 0 0 22px; }
  .machine .specs { margin: 0; }
  .machine .cover { margin: 22px 0 0; }
  .machine .story { margin-top: 26px; }
  .machine .story h3, .machine .log-h { font-size: 12px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); font-weight: 400; margin: 0 0 10px; }
  .machine .log { margin-top: 10px; }
  .machine .stats { margin: 10px 0 18px; }
""" + GARAGE_CSS + """
</style>
"""


def accent_css(all_items):
    """One style block: each machine carries its own accent and swatch, scoped to its article."""
    light, dark = [], []
    for item in all_items:
        a, d, sw = item.get('accent'), item.get('accent_dark'), item.get('swatch')
        decl = []
        if a:
            decl.append(f'--accent: {a};')
        if sw:
            decl.append(f'--swatch: {sw};')
        if decl:
            light.append(f'  #{item["slug"]} {{ {" ".join(decl)} }}')
        if a:
            dark.append(f'    #{item["slug"]} {{ --accent: {d or a}; }}')
    if not light:
        return ''
    out = '<style>\n' + '\n'.join(light) + '\n'
    if dark:
        auto = '\n'.join(f'    :root:not([data-theme="light"]) {s.strip()}' for s in dark)
        forced = '\n'.join(f'  :root[data-theme="dark"] {s.strip()}' for s in dark)
        out += ('  @media (prefers-color-scheme: dark) {\n' + auto + '\n  }\n' + forced + '\n')
    return out + '</style>\n'


def ym(date):
    return (date or '')[:7].replace('-', '.')


def story_html(item):
    slug = item['slug']
    md_file = MOB / 'src' / f'{slug}.md'
    if md_file.exists():
        text = md_file.read_text(encoding='utf-8')
        m = re.match(r'^---\n.*?\n---\n?(.*)$', text, re.S)
        body = (m.group(1) if m else text).strip()
    else:
        body = '\n\n'.join(item.get('story', []))
    imgs = {int(mm.group(1)): p.name for p in (MOB / 'img').glob(f'{slug}-*.jpg')
            if (mm := re.fullmatch(rf'{re.escape(slug)}-(\d+)', p.stem))}
    used = set()

    def _ph(mm):
        n = int(mm.group(1))
        if n in imgs:
            used.add(n)
            return f'![](../mobility/img/{imgs[n]})'
        return ''
    body = re.sub(rf'!\[[^\]]*\]\((?:\.\./)?(?:mobility/)?img/{re.escape(slug)}-(\d+)[^)]*\)', _ph, body)
    extra = [imgs[n] for n in sorted(imgs) if n not in used]
    if extra:
        body = body.rstrip() + '\n\n' + '\n\n'.join(f'![](../mobility/img/{n})' for n in extra)
    if not body.strip():
        return ''
    return markdown.markdown(body, extensions=['nl2br', 'sane_lists'])


def logbook_html(slug, indent='    '):
    lb = logbook.get(slug)
    if not lb or not (lb.get('odometer') or lb.get('service')):
        return ''
    stats = []
    if lb.get('odometer'):
        stats.append(f'<div class="stat"><b>{lb["odometer"]:,}<small>km</small></b><span>누적 주행</span></div>')
    if lb.get('economy'):
        stats.append(f'<div class="stat"><b>{lb["economy"]}<small>km/L</small></b><span>평균 연비</span></div>')
    if lb.get('since'):
        stats.append(f'<div class="stat"><b>{ym(lb["since"])}</b><span>기록 시작</span></div>')
    parts = [f'{indent}<div class="stats">\n{indent}  ' + f'\n{indent}  '.join(stats) + f'\n{indent}</div>'] if stats else []
    rows = []
    for s in lb.get('service', []):
        km = f'<span class="km"> · {s["km"]:,}km</span>' if s.get('km') else ''
        rows.append(f'{indent}  <li><time datetime="{esc(s.get("date", ""))}">{esc(ym(s.get("date")))}</time>'
                    f'<div><span class="kind">{esc(s.get("kind", ""))}</span><b>{esc(s.get("title", ""))}</b>{km}</div></li>')
    if rows:
        parts.append(f'{indent}<ul class="log">\n' + '\n'.join(rows) + f'\n{indent}</ul>')
    return (f'{indent}<h3 class="log-h">Logbook</h3>\n' + '\n'.join(parts) + '\n')


KO_DATE = '{m}월 {d}일'


def ridelog_html(names):
    """One line per ride: date, what was ridden, the note."""
    if not ridelog:
        return ''
    by_slug = dict(names)
    rows = []
    for e in ridelog:
        d = (e.get('date') or '')[:10]
        label = ''
        if len(d) == 10:
            label = KO_DATE.format(m=int(d[5:7]), d=int(d[8:10]))
        slug = e.get('slug') or ''
        machine = esc(by_slug.get(slug, e.get('machine') or ''))
        rows.append(
            f'      <li>'
            f'<time datetime="{esc(d)}">{esc(label)}</time>'
            f'<span class="m" data-m="{esc(slug)}">{machine}</span>'
            f'<p>{esc(e.get("note") or "")}</p>'
            f'</li>')
    return ('  <section class="ridelog">\n    <h2>라이딩 메모</h2>\n    <ul>\n'
            + '\n'.join(rows) + '\n    </ul>\n  </section>\n\n')


def render(all_items):
    # Five fixed stalls: hatchback, sportbike, maxi-scooter, minibike, road bike.
    by_slug = {i['slug']: i['name'] for i in all_items}
    stalls = [('gti', 'Golf GTI'), ('s1000rr', 'S 1000 RR'),
              ('tmax', 'T-MAX 560'), ('monkey', 'Monkey 125'),
              ('tsubasa', 'Tsubasa Crow')]
    # Notion holds the brand name for some of these; keep the model name where the
    # stall is drawn as one particular model.
    names = [by_slug.get(slug, fallback) if len(by_slug.get(slug, '').split()) > 1 else fallback
             for slug, fallback in stalls]

    title = 'Garage'
    desc = '세레노가 타는 것들.'
    out = head_tpl.replace('[[lang]]', 'ko').replace('[[title]]', esc(title))
    out = out.replace('<meta name="viewport"',
                      f'<meta name="description" content="{esc(desc)}">\n<meta name="viewport"', 1)
    out += PAGE_CSS + accent_css(all_items) + '</head>\n<body>\n'
    out += f"""<div class="wrap">
  <header>
    <a class="mark" href="../">SERENO</a>
  </header>

  <section class="g-hero">
    <p class="eyebrow">MOTO</p>
    <h1>Garage</h1>
  </section>

  <div class="garage-wrap">
    <button type="button" class="garage-btn" aria-expanded="false" aria-controls="garage-door">
      {garage_svg(names)}
    </button>
    <p class="garage-hint" aria-live="polite">눌러서 열기</p>
  </div>

{ridelog_html(zip([s for s, _ in stalls], names))}  <footer>
    <span>© 2026 Sereno</span>
    <span>Seoul, KR</span>
  </footer>
</div>
<script>
  const header = document.querySelector('header');
  const onScroll = () => header.classList.toggle('scrolled', window.scrollY > 8);
  addEventListener('scroll', onScroll, {{ passive: true }}); onScroll();

  const btn = document.querySelector('.garage-btn');
  const hint = document.querySelector('.garage-hint');
  btn.addEventListener('click', () => {{
    const open = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', String(!open));
    hint.textContent = open ? '눌러서 열기' : '눌러서 닫기';
  }});
</script>
</body>
</html>
"""
    return out


RESERVED = {'writing', 'photos', 'map', 'scripts', 'mobility', 'arario', 'sehee', 'garage', '.git'}
GARAGE = ROOT / 'garage'
GARAGE.mkdir(exist_ok=True)
(GARAGE / 'index.html').write_text(render(items), encoding='utf-8')
print('built /garage/ with', len(items), 'machines in data,', 5, 'drawn')

# Clean up the per-machine folders left over from the previous layout.
built_file = MOB / 'built.json'
for gone in sorted(set(load_json(built_file, []))):
    d = ROOT / gone
    if gone not in RESERVED and d.is_dir() and {f.name for f in d.iterdir()} <= {'index.html'}:
        shutil.rmtree(d)
        print('removed', f'/{gone}/')
built_file.write_text(json.dumps([]) + '\n', encoding='utf-8')
