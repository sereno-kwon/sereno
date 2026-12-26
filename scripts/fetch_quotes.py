#!/usr/bin/env python3
"""Fetch about 13 months of daily closes for every symbol in index/stocks.json.

Source: Yahoo Finance chart endpoint (unofficial, delayed). Runs in GitHub Actions,
see .github/workflows/quotes.yml. A symbol that fails keeps its previous values.

Usage: python3 scripts/fetch_quotes.py OUT.json [PREVIOUS.json]
"""
import datetime as dt, json, pathlib, sys, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'


def parse(result):
    """Turn one chart result into the compact record the page reads."""
    m = result['meta']
    off = m.get('gmtoffset', 0)
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    by_day = {}
    for t, c in zip(result.get('timestamp') or [], result['indicators']['quote'][0]['close']):
        if c is not None:
            by_day[day(t)] = c
    price, at = m['regularMarketPrice'], m['regularMarketTime']
    by_day[day(at)] = price  # today's bar always equals the latest price
    days = sorted(by_day)
    if len(days) < 2:
        raise ValueError('not enough history')
    digits = 0 if m.get('currency') == 'KRW' and '=' not in m['symbol'] and not m['symbol'].startswith('^') else 2
    rec = {'price': round(price, digits), 'time': at,
           'd': [d.replace('-', '')[2:] for d in days],
           'c': [round(by_day[d], digits) for d in days]}
    reg = (m.get('currentTradingPeriod') or {}).get('regular')
    if reg:
        rec['session'] = [reg['start'], reg['end']]
    return rec


def fetch(symbol):
    now = int(time.time())
    q = urllib.parse.urlencode({'period1': now - 400 * 86400, 'period2': now + 86400, 'interval': '1d'})
    err = None
    for i in range(4):
        host = 'query1' if i % 2 == 0 else 'query2'
        url = f'https://{host}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?{q}'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=20) as r:
                return parse(json.load(r)['chart']['result'][0])
        except Exception as e:
            err = e
            time.sleep(2 * (i + 1))
    raise err


def main():
    cfg = json.loads((ROOT / 'index/stocks.json').read_text(encoding='utf-8'))
    symbols = [s['symbol'] for s in cfg['indices']] + [s['symbol'] for g in cfg['groups'] for s in g['stocks']]
    prev = {}
    if len(sys.argv) > 2 and pathlib.Path(sys.argv[2]).exists():
        try:
            prev = json.loads(pathlib.Path(sys.argv[2]).read_text())['quotes']
        except (ValueError, KeyError):
            pass
    quotes, failed = {}, []
    for s in symbols:
        try:
            quotes[s] = fetch(s)
        except Exception as e:
            failed.append(s)
            print(f'{s}: {type(e).__name__} {e}', file=sys.stderr)
            if s in prev:
                quotes[s] = prev[s]
        time.sleep(.3)
    if len(failed) == len(symbols):
        sys.exit('every symbol failed, nothing written')
    pathlib.Path(sys.argv[1]).write_text(json.dumps(
        {'updated': int(time.time()), 'failed': failed, 'quotes': quotes}, separators=(',', ':')))
    print(f'{len(symbols) - len(failed)}/{len(symbols)} symbols')


if __name__ == '__main__':
    main()
