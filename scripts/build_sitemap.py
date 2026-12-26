#!/usr/bin/env python3
"""Write sitemap.xml from what is actually on disk, with hreflang between the
three language versions of every Writing and Moto Diary page.

Run it after the section builders, or just run scripts/build_all.py.

Usage: python3 scripts/build_sitemap.py
"""
import json, pathlib, datetime, xml.sax.saxutils as sx

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://sereno.cc'
LANGS = ['ko', 'en', 'ja']
TODAY = datetime.date.today().isoformat()

# Standalone pages: (path, priority, changefreq)
PAGES = [('/', '1.0', 'monthly'), ('/garage/', '0.7', 'monthly'), ('/index/', '0.6', 'daily')]
SECTIONS = ['writing', 'diary']


def url(loc, lastmod, priority, changefreq, alternates=()):
    out = [f'  <url>\n    <loc>{sx.escape(loc)}</loc>']
    for lang, href in alternates:
        out.append(f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{sx.escape(href)}"/>')
    out.append(f'    <lastmod>{lastmod}</lastmod>')
    out.append(f'    <changefreq>{changefreq}</changefreq>')
    out.append(f'    <priority>{priority}</priority>\n  </url>')
    return '\n'.join(out)


def section_urls(name):
    index = ROOT / name / 'index.json'
    posts = json.loads(index.read_text(encoding='utf-8')) if index.exists() else []
    rows = []

    def hrefs(slug):
        alts = [(L, f'{SITE}/{name}/' + ('' if L == 'ko' else f'{L}/')
                 + ('' if slug is None else f'{slug}.html')) for L in LANGS]
        return alts + [('x-default', alts[0][1])]

    for L in LANGS:
        base = f'{SITE}/{name}/' + ('' if L == 'ko' else f'{L}/')
        rows.append(url(base, TODAY, '0.8', 'weekly', hrefs(None)))
    for p in posts:
        for L in LANGS:
            loc = f'{SITE}/{name}/' + ('' if L == 'ko' else f'{L}/') + f'{p["slug"]}.html'
            rows.append(url(loc, p.get('date') or TODAY, '0.6', 'yearly', hrefs(p['slug'])))
    return rows


rows = [url(SITE + path, TODAY, pri, freq) for path, pri, freq in PAGES]
for name in SECTIONS:
    if (ROOT / name).exists():
        rows += section_urls(name)

xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
       '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
       + '\n'.join(rows) + '\n</urlset>\n')
(ROOT / 'sitemap.xml').write_text(xml, encoding='utf-8')

(ROOT / 'robots.txt').write_text(
    'User-agent: *\n'
    'Allow: /\n'
    'Disallow: /sehee/\n'
    '\n'
    f'Sitemap: {SITE}/sitemap.xml\n', encoding='utf-8')

print(f'sitemap.xml: {len(rows)} urls; robots.txt written')
