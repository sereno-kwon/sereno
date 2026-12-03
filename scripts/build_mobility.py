#!/usr/bin/env python3
"""Build the Garage page: every machine on one page at /garage/index.html.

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
from pathlib import Path

import markdown  # pip install markdown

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


def machine_html(item):
    slug = item['slug']
    cover = ''
    if (MOB / 'img' / f'{slug}-cover.jpg').exists():
        cover = (f'      <figure class="cover"><img src="../mobility/img/{slug}-cover.jpg" '
                 f'alt="{esc(item["name"])}" loading="lazy"></figure>\n')

    specs = '\n'.join(f'        <li><b>{esc(k)}</b><span>{esc(v)}</span></li>'
                      for k, v in item.get('specs', []))
    specs = f'      <ul class="channels specs">\n{specs}\n      </ul>\n' if specs else ''

    story_parts = []
    body = story_html(item)
    if body:
        story_parts.append('        <div class="body">\n' + body + '\n        </div>')
    links = []
    for sl in item.get('posts', []):
        post = posts_index.get(sl)
        if post:
            links.append(f'          <li><a href="../writing/{sl}.html">{esc(post["ko"]["title"])}</a>'
                         f'<time datetime="{post["date"]}">{ym(post["date"])}</time></li>')
    if links:
        story_parts.append('        <ul class="posts">\n' + '\n'.join(links) + '\n        </ul>')
    story = ''
    if story_parts:
        story = ('      <div class="story">\n        <h3>Story</h3>\n'
                 + '\n'.join(story_parts) + '\n      </div>\n')

    tagline = f'      <p class="tagline">{esc(item["tagline"])}</p>\n' if item.get('tagline') else ''
    lede = f'      <p class="lede">{esc(item["lede"])}</p>\n' if item.get('lede') else ''

    return (f'    <article class="machine" id="{slug}">\n'
            f'      <h3 class="m-name">{esc(item["name"])}</h3>\n'
            f'{tagline}'
            f'      <div class="rule" aria-hidden="true"></div>\n'
            f'{lede}{specs}{cover}{story}{logbook_html(slug, "      ")}'
            f'    </article>\n')


def render(all_items):
    nav = '\n      '.join(f'<a href="#{o["slug"]}">{esc(o["name"])}</a>' for o in all_items)

    groups = []
    for item in all_items:
        kind = item.get('kind') or 'Machines'
        if not groups or groups[-1][0] != kind:
            groups.append((kind, []))
        groups[-1][1].append(item)

    sections = []
    for kind, members in groups:
        sections.append(f'  <section class="kind">\n    <h2>{esc(kind)}</h2>\n'
                        + ''.join(machine_html(m) for m in members) + '  </section>\n')

    title = 'Garage'
    desc = '세레노가 타는 것들. 자동차와 모터사이클, 자전거.'
    out = head_tpl.replace('[[lang]]', 'ko').replace('[[title]]', esc(title))
    out = out.replace('<meta name="viewport"',
                      f'<meta name="description" content="{esc(desc)}">\n<meta name="viewport"', 1)
    out += PAGE_CSS + accent_css(all_items) + '</head>\n<body>\n'
    out += f"""<div class="wrap">
  <header>
    <a class="mark" href="../">SERENO</a>
    <nav aria-label="Garage">
      {nav}
    </nav>
  </header>

  <section class="g-hero">
    <p class="eyebrow">GARAGE</p>
    <h1>Garage</h1>
    <p class="lede">{esc(desc)}</p>
  </section>

""" + '\n'.join(sections) + """
  <footer>
    <span>© 2026 Sereno</span>
    <span>Seoul, KR</span>
  </footer>
</div>
<script>
  const header = document.querySelector('header');
  const nav = header.querySelector('nav');
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const machines = links.map(a => document.getElementById(a.getAttribute('href').slice(1)));
  const onScroll = () => {
    header.classList.toggle('scrolled', window.scrollY > 8);
    const line = header.offsetHeight + innerHeight * 0.25;
    let current = null;
    machines.forEach((m, i) => { if (m && m.getBoundingClientRect().top <= line) current = links[i]; });
    links.forEach(a => a.classList.toggle('active', a === current));
    if (current && nav.scrollWidth > nav.clientWidth) {
      nav.scrollTo({ left: Math.max(0, current.offsetLeft - 16), behavior: 'smooth' });
    }
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
</script>
</body>
</html>
"""
    return out


RESERVED = {'writing', 'photos', 'map', 'scripts', 'mobility', 'arario', 'sehee', 'garage', '.git'}
GARAGE = ROOT / 'garage'
GARAGE.mkdir(exist_ok=True)
(GARAGE / 'index.html').write_text(render(items), encoding='utf-8')
print('built /garage/ with', len(items), 'machines')

# Clean up the per-machine folders left over from the previous layout.
built_file = MOB / 'built.json'
for gone in sorted(set(load_json(built_file, []))):
    d = ROOT / gone
    if gone not in RESERVED and d.is_dir() and {f.name for f in d.iterdir()} <= {'index.html'}:
        shutil.rmtree(d)
        print('removed', f'/{gone}/')
built_file.write_text(json.dumps([]) + '\n', encoding='utf-8')
