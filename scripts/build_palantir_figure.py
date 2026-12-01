"""Generate map/figures/palantir.<lang>.html with a desktop SVG and a mobile SVG.

Usage: python3 scripts/build_palantir_figure.py .   (then run scripts/build_map.py)
"""
import re
import sys
from pathlib import Path
from html import escape

T, S, A = 't', 's', 'a'  # title, sub, accent sub

TEXT = {
 'ko': {
  'gov': [("정부 (국방·정보·공공)", T), ("Q3 매출 $1.15B, +81%", S)],
  'gov_m': [("정부", T), ("국방·정보·공공", S), ("Q3 $1.15B, +81%", S)],
  'com': [("기업 (제조·금융·헬스케어)", T), ("Q3 매출 $1.17B, +113%", S)],
  'com_m': [("기업", T), ("제조·금융·헬스케어", S), ("Q3 $1.17B, +113%", S)],
  'mission_h': "플랫폼 위에 만든 고객별 시스템",
  'mss': [("Maven Smart System", T), ("미 국방부 전장 데이터 통합·표적 지원", S), ("위성·드론·레이더·첩보를 한 화면에", S), ("2026.3 정식 프로그램 지정 · 사용자 10만+", A)],
  'mss_m': [("Maven Smart System", T), ("미 국방부 전장 데이터", S), ("통합·표적 지원", S), ("2026.3 정식 프로그램", A), ("사용자 10만+", A)],
  'app': [("고객별 업무 앱", T), ("AIP 부트캠프에서 만든 워크플로", S), ("예: 생산·공급망·금융 운영", S)],
  'app_m': [("고객별 업무 앱", T), ("AIP 부트캠프에서", S), ("만든 워크플로", S), ("예: 생산·공급망·금융", S)],
  'platform_h': "소프트웨어 플랫폼",
  'gotham': [("Gotham", T), ("정부·국방 분석", S)],
  'foundry': [("Foundry", T), ("기업 데이터 운영", S)],
  'aip': [("AIP", T), ("AI를 업무에 연결 (두 플랫폼 공통)", S)],
  'onto': [("온톨로지 (공통 데이터 계층)", T), ("흩어진 데이터를 현실의 객체·관계로 연결", S)],
  'apollo': [("Apollo", T), ("배포 자동화 (클라우드·기밀망·현장 장비)", S)],
  'rev_h': "영업과 수익 구조",
  'boot': [("부트캠프 진입", T), ("수일간 실데이터 시연", S)],
  'expand': [("사용 확대", T), ("순매출유지율 165%", S)],
  'subs': [("장기 구독 매출", T), ("Q3 $2.31B, +96%", S)],
  'loop': ["↻ 한 부서의 성공 사례가 다른 부서, 다른 고객으로 이어짐"],
  'loop_m': ["↻ 한 부서의 성공 사례가", "다른 부서, 다른 고객으로 이어짐"],
  'aria': "정부는 Maven Smart System, 기업은 고객별 업무 앱을 통해 Gotham, Foundry, AIP, 온톨로지, Apollo로 이루어진 팔란티어 플랫폼을 쓰고, 부트캠프 진입, 사용 확대, 장기 구독 매출로 이어지는 구조",
  'caption': "팔란티어 비즈니스 모델. 수치는 2026년 3분기 실적 기준, 전년 동기 대비. Maven Smart System은 팔란티어 플랫폼 기반이며 세부 구성은 비공개.",
 },
 'en': {
  'gov': [("Government (defense, intel, public)", T), ("Q3 revenue $1.15B, +81%", S)],
  'gov_m': [("Government", T), ("Defense, intel, public", S), ("Q3 $1.15B, +81%", S)],
  'com': [("Enterprise (mfg, finance, health)", T), ("Q3 revenue $1.17B, +113%", S)],
  'com_m': [("Enterprise", T), ("Mfg, finance, health", S), ("Q3 $1.17B, +113%", S)],
  'mission_h': "Customer systems built on the platform",
  'mission_h_m': "Systems built on the platform",
  'mss': [("Maven Smart System", T), ("US DoD battlefield data fusion and targeting", S), ("Satellite, drone, radar, intel in one view", S), ("Program of record Mar 2026 · 100K+ users", A)],
  'mss_m': [("Maven Smart System", T), ("US DoD battlefield", S), ("data fusion, targeting", S), ("Program of record", A), ("Mar 2026 · 100K+ users", A)],
  'app': [("Custom workflow apps", T), ("Built with AIP in bootcamps", S), ("e.g. production, supply chain, finance", S)],
  'app_m': [("Workflow apps", T), ("Built with AIP", S), ("in bootcamps", S), ("e.g. production, finance", S)],
  'platform_h': "Software platforms",
  'gotham': [("Gotham", T), ("Gov & defense analysis", S)],
  'foundry': [("Foundry", T), ("Enterprise data ops", S)],
  'aip': [("AIP", T), ("AI into workflows (shared by both platforms)", S)],
  'onto': [("Ontology (shared data layer)", T), ("Scattered data mapped to real-world objects and relations", S)],
  'onto_m': [("Ontology (shared data layer)", T), ("Data mapped to real-world objects", S)],
  'apollo': [("Apollo", T), ("Deployment (cloud, classified networks, edge)", S)],
  'apollo_m': [("Apollo", T), ("Deployment (cloud, classified, edge)", S)],
  'rev_h': "Go-to-market and revenue",
  'boot': [("Bootcamp entry", T), ("Days-long demo on real data", S)],
  'expand': [("Expansion", T), ("Net dollar retention 165%", S)],
  'subs': [("Subscription revenue", T), ("Q3 $2.31B, +96%", S)],
  'loop': ["↻ One team's win spreads to other teams and other customers"],
  'loop_m': ["↻ One team's win spreads", "to other teams and other customers"],
  'aria': "Government reaches the Palantir platform through Maven Smart System and enterprises through custom workflow apps; the platform is Gotham, Foundry, AIP, the ontology and Apollo; bootcamp entry leads to expansion and long-term subscription revenue",
  'caption': "Palantir business model. Figures are Q3 2026 results, year over year. Maven Smart System runs on the Palantir platform; its exact composition is not public.",
 },
 'ja': {
  'gov': [("政府（国防・情報・公共）", T), ("Q3 売上 $1.15B、+81%", S)],
  'gov_m': [("政府", T), ("国防・情報・公共", S), ("Q3 $1.15B、+81%", S)],
  'com': [("企業（製造・金融・医療）", T), ("Q3 売上 $1.17B、+113%", S)],
  'com_m': [("企業", T), ("製造・金融・医療", S), ("Q3 $1.17B、+113%", S)],
  'mission_h': "プラットフォーム上の顧客別システム",
  'mss': [("Maven Smart System", T), ("米国防総省の戦場データ統合・標的支援", S), ("衛星・ドローン・レーダー・情報を一画面に", S), ("2026.3 正式プログラム指定・利用者10万+", A)],
  'mss_m': [("Maven Smart System", T), ("米国防総省の戦場", S), ("データ統合・標的支援", S), ("2026.3 正式プログラム", A), ("利用者10万+", A)],
  'app': [("顧客別業務アプリ", T), ("AIPブートキャンプで作るワークフロー", S), ("例：生産・サプライチェーン・金融", S)],
  'app_m': [("顧客別業務アプリ", T), ("AIPブートキャンプで", S), ("作るワークフロー", S), ("例：生産・物流・金融", S)],
  'platform_h': "ソフトウェアプラットフォーム",
  'platform_h_m': "プラットフォーム",
  'gotham': [("Gotham", T), ("政府・国防分析", S)],
  'foundry': [("Foundry", T), ("企業データ運用", S)],
  'aip': [("AIP", T), ("AIを業務に接続（両プラットフォーム共通）", S)],
  'onto': [("オントロジー（共通データ層）", T), ("散在するデータを現実の対象と関係に結びつける", S)],
  'apollo': [("Apollo", T), ("配備自動化（クラウド・機密網・現場機器）", S)],
  'rev_h': "営業と収益構造",
  'boot': [("ブートキャンプ導入", T), ("数日間の実データ実演", S)],
  'expand': [("利用拡大", T), ("純売上維持率 165%", S)],
  'subs': [("長期サブスク収益", T), ("Q3 $2.31B、+96%", S)],
  'loop': ["↻ 一部門の成功が他部門、他の顧客へ広がる"],
  'aria': "政府はMaven Smart System、企業は顧客別業務アプリを通じて、Gotham、Foundry、AIP、オントロジー、Apolloからなるパランティアのプラットフォームを使い、ブートキャンプ導入、利用拡大、長期サブスク収益へとつながる構造",
  'caption': "パランティアのビジネスモデル。数値は2026年第3四半期実績、前年同期比。Maven Smart Systemはパランティアのプラットフォーム上に構築され、詳細構成は非公開。",
 },
}

STYLE = ('<style>.t{font-family:inherit;font-size:13px;font-weight:400;fill:var(--fg)}'
         '.s{font-family:inherit;font-size:11px;font-weight:300;fill:var(--muted)}'
         '.a{font-family:inherit;font-size:11px;font-weight:400;fill:var(--accent)}'
         '.h{font-family:inherit;font-size:11px;font-weight:300;fill:var(--muted);letter-spacing:.1em}</style>')

STEP = {T: 20, S: 16, A: 16}


def marker(mid, color):
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
            f'<path d="M2 1L8 5L2 9" fill="none" stroke="var({color})" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></marker>')


class Fig:
    def __init__(self, sfx):
        self.sfx = sfx
        self.out = []

    def box(self, x, y, w, h, lines, kind='n', fid=None):
        if kind == 'a':
            attr = 'fill="var(--accent)" fill-opacity=".06" stroke="var(--accent)"'
        elif kind == 'o':
            attr = 'fill="none" stroke="var(--accent)"'
        else:
            attr = 'fill="none" stroke="var(--line)"'
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" {attr} stroke-width="1"/>')
        total = sum(STEP[c] for _, c in lines)
        cy = y + (h - total) / 2
        cx = x + w / 2
        for text, c in lines:
            cy += STEP[c] / 2
            self.out.append(f'<text x="{cx:g}" y="{cy:g}" text-anchor="middle" dominant-baseline="central" class="{c}" data-w="{w}">{escape(text)}</text>')
            cy += STEP[c] / 2

    def frame(self, x, y, w, h):
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="none" stroke="var(--line)" stroke-width="1" stroke-dasharray="3 3"/>')

    def label(self, x, y, text, cls='h', w=None):
        dw = f' data-w="{w}"' if w else ''
        self.out.append(f'<text x="{x:g}" y="{y:g}" text-anchor="middle" dominant-baseline="central" class="{cls}"{dw}>{escape(text)}</text>')

    def arrow(self, x1, y1, x2, y2, accent=False):
        color, mid = ('--accent', 'aa') if accent else ('--muted', 'ar')
        self.out.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="var({color})" stroke-width="1" marker-end="url(#{mid}-{self.sfx})"/>')

    def svg(self, cls, W, H, aria):
        defs = f'<defs>{marker("ar-" + self.sfx, "--muted")}{marker("aa-" + self.sfx, "--accent")}</defs>'
        return (f'<svg class="{cls}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(aria)}">\n'
                + STYLE + '\n' + defs + '\n' + '\n'.join(self.out) + '\n</svg>')


def g(L, key, mobile):
    return L.get(key + '_m', L[key]) if mobile else L[key]


def desktop(L):
    f = Fig('d')
    W = 620
    # customers
    f.box(0, 0, 300, 56, L['gov'])
    f.box(320, 0, 300, 56, L['com'])
    f.arrow(150, 58, 150, 94, accent=True)
    f.arrow(470, 58, 470, 94)
    # customer systems
    f.frame(0, 98, W, 144)
    f.label(310, 118, L['mission_h'])
    f.box(10, 134, 280, 92, L['mss'], kind='a')
    f.box(330, 134, 280, 92, L['app'])
    f.arrow(150, 228, 150, 286, accent=True)
    f.arrow(470, 228, 470, 286)
    # platforms
    f.frame(0, 258, W, 296)
    f.label(310, 276, L['platform_h'])
    f.box(10, 290, 280, 56, L['gotham'])
    f.box(330, 290, 280, 56, L['foundry'])
    f.box(10, 358, 600, 52, L['aip'])
    f.box(10, 422, 600, 52, L['onto'], kind='o')
    f.box(10, 486, 600, 52, L['apollo'])
    # go-to-market
    f.label(310, 586, L['rev_h'])
    f.box(0, 604, 190, 56, L['boot'])
    f.arrow(192, 632, 213, 632)
    f.box(215, 604, 190, 56, L['expand'])
    f.arrow(407, 632, 428, 632)
    f.box(430, 604, 190, 56, L['subs'])
    for i, line in enumerate(L['loop']):
        f.label(310, 690 + 16 * i, line, cls='s', w=W)
    return f.svg('fig-d', W, 690 + 16 * (len(L['loop']) - 1) + 14, L['aria'])


def mobile(L):
    f = Fig('m')
    W = 340
    f.box(0, 0, 165, 68, L['gov_m'])
    f.box(175, 0, 165, 68, L['com_m'])
    f.arrow(82.5, 70, 82.5, 102, accent=True)
    f.arrow(257.5, 70, 257.5, 102)
    f.frame(0, 106, W, 158)
    f.label(170, 124, g(L, 'mission_h', True))
    f.box(6, 140, 153, 110, L['mss_m'], kind='a')
    f.box(181, 140, 153, 110, L['app_m'])
    f.arrow(82.5, 252, 82.5, 306, accent=True)
    f.arrow(257.5, 252, 257.5, 306)
    f.frame(0, 280, W, 280)
    f.label(170, 296, g(L, 'platform_h', True))
    f.box(6, 310, 153, 52, L['gotham'])
    f.box(181, 310, 153, 52, L['foundry'])
    f.box(6, 372, 328, 52, g(L, 'aip', True))
    f.box(6, 434, 328, 52, g(L, 'onto', True), kind='o')
    f.box(6, 496, 328, 52, g(L, 'apollo', True))
    f.label(170, 592, L['rev_h'])
    y = 608
    for i, k in enumerate(['boot', 'expand', 'subs']):
        f.box(0, y, W, 52, L[k])
        if i < 2:
            f.arrow(170, y + 54, 170, y + 72)
        y += 76
    loop = g(L, 'loop', True)
    y += 8
    for i, line in enumerate(loop):
        f.label(170, y + 16 * i, line, cls='s', w=W)
    return f.svg('fig-m', W, y + 16 * (len(loop) - 1) + 14, L['aria'])


CSS = ('<style>.figure svg.fig-m{display:none}'
       '@media (max-width:560px){.figure svg.fig-d{display:none}.figure svg.fig-m{display:block}}</style>')


def fragment(lang):
    L = TEXT[lang]
    return (f'<figure class="figure">{CSS}\n{desktop(L)}\n{mobile(L)}'
            f'<figcaption>{escape(L["caption"])}</figcaption></figure>\n')


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for lang in TEXT:
        html = fragment(lang)
        if '--check' not in sys.argv:
            html = re.sub(r' data-w="[^"]*"', '', html)
        (root / 'map' / 'figures' / f'palantir.{lang}.html').write_text(html, encoding='utf-8')
        print(lang, len(html))
