#!/usr/bin/env python3
"""Build index/index.html (the stock monitor at /index/) from index/stocks.json.

Names and groups are written as static HTML; prices are filled in by the page from
the `quotes` branch. Usage: python3 scripts/build_index.py
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / 'index/stocks.json').read_text(encoding='utf-8'))
e = html.escape

DESC = '코스피, 나스닥 등 주요 지수와 삼성전자, SK하이닉스, 엔비디아, 팔란티어, TSMC 등 국내외 주요 주식의 시세와 흐름을 한 화면에서 봅니다.'


def market(symbol):
    return 'KR' if symbol.endswith(('.KS', '.KQ')) else 'US'


def row(s):
    sym, m = s['symbol'], market(s['symbol'])
    return (f'      <li data-symbol="{e(sym)}" data-market="{m}" data-name="{e(s["name"])}">'
            f'<button type="button" class="row" aria-expanded="false"><span class="nm"><b>{e(s["name"])}</b>'
            f'<small>{e(sym.split(".")[0])}</small></span><span></span><span class="r num price">-</span>'
            '<span class="r num">-</span><span class="r num">-</span><span class="r num">-</span><span></span></button>'
            '<div class="detail" hidden></div></li>')


indices = '\n'.join(
    f'    <li data-symbol="{e(s["symbol"])}"><h2>{e(s["name"])}</h2><span class="price num">-</span><span class="chg num">-</span></li>'
    for s in cfg['indices'])
groups = '\n'.join(
    f'    <section class="group"><h2>{e(g["name"])}</h2><ul class="rows">\n' + '\n'.join(map(row, g['stocks'])) + '\n    </ul></section>'
    for g in cfg['groups'])
stocks = [s for g in cfg['groups'] for s in g['stocks']]
ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Index, 주요 주식 모니터 · SERENO',
      'description': DESC, 'inLanguage': 'ko', 'url': 'https://sereno.cc/index/',
      'author': {'@type': 'Person', 'name': 'Sereno', 'url': 'https://sereno.cc'},
      'about': [{'@type': 'Corporation', 'name': s['name'], 'tickerSymbol': s['symbol'].split('.')[0]} for s in stocks]}
page = (ROOT / 'scripts/index_template.html').read_text(encoding='utf-8')
for k, v in {'DESC': e(DESC), 'LD': json.dumps(ld, ensure_ascii=False), 'INDICES': indices, 'GROUPS': groups}.items():
    page = page.replace(f'%%{k}%%', v)
(ROOT / 'index/index.html').write_text(page, encoding='utf-8')
print(f'index/index.html: {len(stocks)} stocks')
