#!/usr/bin/env python3
"""Shared builder for the site's writing sections: Writing (/writing/) and Moto Diary (/diary/).

Both sections work the same way, so they share this module and differ only in the
SECTIONS entry below. build_writing.py and build_diary.py are thin wrappers.

Sources
  <dir>/src/<slug>.md         Korean original (front matter: title, date, slug, summary, notion, edited)
  <dir>/src/en/<slug>.md      English version   (front matter adds: translated: auto | manual)
  <dir>/src/ja/<slug>.md      Japanese version

Outputs
  <dir>/<slug>.html, <dir>/en/<slug>.html, <dir>/ja/<slug>.html
  <dir>/index.html, <dir>/en/index.html, <dir>/ja/index.html
  <dir>/index.json  [{slug, date, ko:{title,summary}, en:{title,summary,translated}?, ja:{...}?}]

Images: <dir>/img/<slug>-<n>.jpg. Placeholders ![](img/<slug>-<n>.*) in any language's body
resolve to the real file (dropped if missing); unreferenced image files are appended at the end.
Language pages use ../img/ paths.

Each page carries its own canonical, description, Open Graph and Twitter tags and a JSON-LD
blob, and the section is written into sitemap.xml by scripts/build_sitemap.py.
"""
import json, re, pathlib, html
import markdown  # pip install markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://sereno.cc'
LANGS = ['ko', 'en', 'ja']
OG_LOCALE = {'ko': 'ko_KR', 'en': 'en_US', 'ja': 'ja_JP'}
AUTO_NOTE = {
    'ko': '이 글은 한국어 원문을 자동으로 번역한 것입니다.',
    'en': 'This is an automatic translation of the Korean original.',
    'ja': 'この記事は韓国語の原文を自動翻訳したものです。',
}

SECTIONS = {
    'writing': {
        'dir': 'writing',
        'label': 'Writing',
        'home_anchor': '#writing',
        'list_title': {'ko': 'Writing', 'en': 'Writing', 'ja': 'Writing'},
        'list_desc': {
            'ko': '세레노가 쓰는 글. 자전거와 기계, 건축과 여행, 그리고 일에 대하여.',
            'en': 'Essays by Sereno on bicycles and machines, architecture, travel and work.',
            'ja': 'セレノが書く文章。自転車と機械、建築と旅、そして仕事について。',
        },
        'intro': {'ko': '', 'en': '', 'ja': ''},
        'empty': {'ko': '', 'en': '', 'ja': ''},
    },
    'diary': {
        'dir': 'diary',
        'label': 'Moto Diary',
        'home_anchor': 'garage/',
        'list_title': {'ko': 'Moto Diary', 'en': 'Moto Diary', 'ja': 'Moto Diary'},
        'list_desc': {
            'ko': '타고 다닌 날의 기록. 골프 GTI, S 1000 RR, T-MAX 560, 몽키 125, 츠바사 크로우로 간 길과 그날의 날씨.',
            'en': 'A riding diary: the roads and the weather, on a Golf GTI, S 1000 RR, T-MAX 560, Monkey 125 and Tsubasa Crow.',
            'ja': '乗った日の記録。ゴルフGTI、S 1000 RR、T-MAX 560、モンキー125、ツバサ・クロウで走った道とその日の天気。',
        },
        'intro': {
            'ko': '타고 다닌 날의 기록입니다.',
            'en': 'A record of the days I rode.',
            'ja': '乗った日の記録です。',
        },
        'empty': {
            'ko': '아직 적어둔 날이 없습니다.',
            'en': 'No entries yet.',
            'ja': 'まだ記録がありません。',
        },
    },
}


def parse(f):
    text = f.read_text(encoding='utf-8')
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', text, re.S)
    meta = dict(re.findall(r'^(\w+):[ \t]*(.*)$', m.group(1), re.M)) if m else {}
    return meta, (m.group(2) if m else text)


def first_sentence(body, limit=155):
    """A description for pages whose author left the summary blank."""
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', body)
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'^[#>\-*\s]+', '', text, flags=re.M)
    text = ' '.join(text.split())
    return text[:limit].rstrip() + ('…' if len(text) > limit else '')


def build(key):
    cfg = SECTIONS[key]
    out = ROOT / cfg['dir']
    src = out / 'src'
    tpl = (ROOT / 'scripts' / 'post_template.html').read_text(encoding='utf-8')
    ltpl = (ROOT / 'scripts' / 'list_template.html').read_text(encoding='utf-8')
    out.mkdir(exist_ok=True); src.mkdir(exist_ok=True); (out / 'img').mkdir(exist_ok=True)

    def resolve_images(body, slug, prefix):
        imgs = {int(m.group(1)): p.name for p in (out / 'img').glob(f'{slug}-*.jpg')
                if (m := re.fullmatch(rf'{re.escape(slug)}-(\d+)', p.stem))}
        used = set()

        def _ph(m):
            alt, n = m.group(1), int(m.group(2))
            if n in imgs:
                used.add(n)
                return f'![{alt}]({prefix}img/{imgs[n]})'
            return ''
        body = re.sub(rf'!\[([^\]]*)\]\((?:\.\./)?img/{re.escape(slug)}-(\d+)[^)]*\)', _ph, body)
        extra = [imgs[n] for n in sorted(imgs) if n not in used]
        if extra:
            body = body.rstrip() + '\n\n' + '\n\n'.join(f'![]({prefix}img/{n})' for n in extra) + '\n'
        return body, (imgs[min(imgs)] if imgs else '')

    posts = {}
    for f in src.glob('*.md'):
        meta, body = parse(f)
        slug = meta.get('slug') or re.sub(r'[^a-z0-9-]+', '-', f.stem.lower()).strip('-')
        posts[slug] = {'slug': slug, 'date': meta.get('date', ''),
                       'ko': {'title': meta.get('title', f.stem), 'summary': meta.get('summary', ''), 'body': body}}
    for lang in ('en', 'ja'):
        d = src / lang
        if not d.exists():
            continue
        for f in d.glob('*.md'):
            meta, body = parse(f)
            slug = meta.get('slug') or f.stem
            if slug not in posts:
                continue
            posts[slug][lang] = {'title': meta.get('title', posts[slug]['ko']['title']),
                                 'summary': meta.get('summary', ''), 'body': body,
                                 'translated': meta.get('translated', 'auto')}

    ordered = sorted(posts.values(), key=lambda p: p['date'], reverse=True)

    def page_url(lang, name):
        return f'{SITE}/{cfg["dir"]}/' + ('' if lang == 'ko' else f'{lang}/') + ('' if name == 'index' else f'{name}.html')

    def render(p, lang, prev_, next_):
        v = p.get(lang) or p['ko']
        prefix = '' if lang == 'ko' else '../'
        body_md, cover = resolve_images(v['body'], p['slug'], prefix)
        auto = (lang != 'ko' and lang in p and p[lang].get('translated') == 'auto')
        note = f'<p class="auto-note">{AUTO_NOTE[lang]}</p>' if auto else ''

        def link(q, arrow_left):
            if not q:
                return ''
            t = (q.get(lang) or q['ko'])['title']
            tag = '' if lang == 'ko' or lang in q else ' (KO)'
            return (f'<a href="{q["slug"]}.html">{"← " if arrow_left else ""}'
                    f'{html.escape(t)}{tag}{"" if arrow_left else " →"}</a>')
        switcher = '<span class="sep">/</span>'.join(
            f'<a href="{("../" if lang != "ko" else "") + ("" if L == "ko" else L + "/")}{p["slug"]}.html" '
            f'class="{"active" if L == lang else ""}{"" if L == "ko" or L in p else " missing"}">{L.upper()}</a>'
            for L in LANGS)
        desc = v.get('summary') or first_sentence(v['body'])
        canonical = page_url(lang, p['slug'])
        img_url = f'{SITE}/{cfg["dir"]}/img/{cover}' if cover else ''
        jsonld = {
            '@context': 'https://schema.org', '@type': 'BlogPosting',
            'headline': v['title'], 'description': desc, 'inLanguage': lang,
            'datePublished': p['date'], 'url': canonical,
            'author': {'@type': 'Person', 'name': 'Sereno', 'url': SITE},
            'publisher': {'@type': 'Person', 'name': 'Sereno', 'url': SITE},
            'mainEntityOfPage': canonical, 'isPartOf': {'@type': 'Blog', 'name': cfg['label'],
                                                        'url': page_url(lang, 'index')},
        }
        if img_url:
            jsonld['image'] = img_url
        fields = {
            'title': html.escape(v['title']),
            'date_label': p['date'].replace('-', '.') if p['date'] else '',
            'summary_html': f'<p class="summary">{html.escape(v["summary"])}</p>' if v.get('summary') else '',
            'body': note + markdown.markdown(body_md, extensions=['extra']),
            'prev_html': link(prev_, True), 'next_html': link(next_, False),
            'home': prefix + '../index.html', 'lang': lang, 'lang_switch': switcher,
            'section_label': cfg['label'], 'section_href': prefix + 'index.html',
            'canonical': canonical, 'description': html.escape(desc, quote=True),
            'og_title': html.escape(v['title'], quote=True), 'og_type': 'article',
            'og_locale': OG_LOCALE[lang],
            'og_image': f'\n<meta property="og:image" content="{img_url}">' if img_url else '',
            'twitter_card': 'summary_large_image' if img_url else 'summary',
            'jsonld': '<script type="application/ld+json">'
                      + json.dumps(jsonld, ensure_ascii=False) + '</script>\n',
        }
        page = tpl
        for k, val in fields.items():
            page = page.replace('[[' + k + ']]', val)
        return page

    for lang in LANGS:
        d = out if lang == 'ko' else out / lang
        d.mkdir(exist_ok=True)
        for old in d.glob('*.html'):
            if old.stem != 'index' and old.stem not in posts:
                old.unlink()
        for i, p in enumerate(ordered):
            prev_ = ordered[i + 1] if i + 1 < len(ordered) else None
            next_ = ordered[i - 1] if i > 0 else None
            (d / f'{p["slug"]}.html').write_text(render(p, lang, prev_, next_), encoding='utf-8')

        items = '\n'.join(
            f'      <li><a href="{p["slug"]}.html">'
            f'{html.escape((p.get(lang) or p["ko"])["title"])}'
            f'{"" if lang == "ko" or lang in p else " (KO)"}</a>'
            f'<time datetime="{p["date"]}">{p["date"][:7].replace("-", ".")}</time></li>'
            for p in ordered)
        prefix = '' if lang == 'ko' else '../'
        switcher = '<span class="sep">/</span>'.join(
            f'<a href="{prefix}{"" if L == "ko" else L + "/"}index.html" '
            f'class="{"active" if L == lang else ""}">{L.upper()}</a>' for L in LANGS)
        intro = cfg['intro'][lang] if ordered else (cfg['empty'][lang] or cfg['intro'][lang])
        canonical = page_url(lang, 'index')
        jsonld = {
            '@context': 'https://schema.org', '@type': 'Blog',
            'name': cfg['list_title'][lang], 'description': cfg['list_desc'][lang],
            'inLanguage': lang, 'url': canonical,
            'author': {'@type': 'Person', 'name': 'Sereno', 'url': SITE},
            'blogPost': [{'@type': 'BlogPosting', 'headline': (p.get(lang) or p['ko'])['title'],
                          'datePublished': p['date'], 'url': page_url(lang, p['slug'])}
                         for p in ordered[:20]],
        }
        fields = {
            'items': items, 'home': prefix + '../index.html', 'lang': lang, 'lang_switch': switcher,
            'section_label': cfg['list_title'][lang],
            'intro_html': f'    <p class="summary">{html.escape(intro)}</p>\n' if intro else '',
            'canonical': canonical, 'description': html.escape(cfg['list_desc'][lang], quote=True),
            'og_title': html.escape(cfg['list_title'][lang] + ' · SERENO', quote=True),
            'og_type': 'website', 'og_locale': OG_LOCALE[lang], 'og_image': '',
            'twitter_card': 'summary',
            'jsonld': '<script type="application/ld+json">'
                      + json.dumps(jsonld, ensure_ascii=False) + '</script>\n',
        }
        page = ltpl
        for k, val in fields.items():
            page = page.replace('[[' + k + ']]', val)
        (d / 'index.html').write_text(page, encoding='utf-8')

    index = []
    for p in ordered:
        e = {'slug': p['slug'], 'date': p['date'],
             'ko': {'title': p['ko']['title'], 'summary': p['ko']['summary']}}
        for lang in ('en', 'ja'):
            if lang in p:
                e[lang] = {'title': p[lang]['title'], 'summary': p[lang]['summary'],
                           'translated': p[lang]['translated']}
        index.append(e)
    (out / 'index.json').write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{cfg["label"]}: {len(ordered)} posts; '
          f'en {sum("en" in p for p in ordered)}, ja {sum("ja" in p for p in ordered)}')
    return ordered
