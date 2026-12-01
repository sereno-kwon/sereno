"""Generate map/figures/<tesla|hyundai-motor>.<lang>.html in the same frame as the Palantir figure.

The layout (two customers, the systems on top of them, a shared platform, then the revenue loop)
is reused from scripts/build_palantir_figure.py; only the words change.

Usage: python3 scripts/build_auto_figures.py .   (then run scripts/build_map.py)
"""
import re
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_palantir_figure import T, S, A, CSS, desktop, mobile  # noqa: E402

FIGURES = {
 'tesla': {
  'ko': {
   'gov': [("차량 (모델 3·Y·사이버트럭)", T), ("Q3 자동차 매출 $20.56B, -3%", S)],
   'gov_m': [("차량", T), ("모델 3·Y·사이버트럭", S), ("Q3 $20.56B, -3%", S)],
   'com': [("에너지 (메가팩·파워월)", T), ("Q3 매출 $2.88B, -16%", S)],
   'com_m': [("에너지", T), ("메가팩·파워월", S), ("Q3 $2.88B, -16%", S)],
   'mission_h': "하드웨어 위에 얹는 소프트웨어",
   'mss': [("FSD → 로보택시", T), ("운전자 감독형 FSD에서 무인 호출로", S), ("오스틴 무인 운행, 사이버캡 합류", S), ("FSD 활성 174만, +67%", A)],
   'mss_m': [("FSD → 로보택시", T), ("감독형 FSD에서", S), ("무인 호출로", S), ("FSD 활성 174만", A), ("+67%", A)],
   'app': [("오토비더", T), ("메가팩 전력 거래·운영 소프트웨어", S), ("Q3 저장장치 배치 13.7GWh", S)],
   'app_m': [("오토비더", T), ("메가팩 전력 거래·", S), ("운영 소프트웨어", S), ("Q3 배치 13.7GWh", S)],
   'platform_h': "공통 기반",
   'gotham': [("기가팩토리", T), ("차·배터리·로봇 제조", S)],
   'foundry': [("AI 칩·학습 컴퓨트", T), ("자체 추론 칩과 학습 클러스터", S)],
   'foundry_m': [("AI 칩·컴퓨트", T), ("자체 칩과 학습", S)],
   'aip': [("플릿 데이터", T), ("도로 위 차들이 모으는 주행 영상이 학습 데이터", S)],
   'aip_m': [("플릿 데이터", T), ("차들이 모은 주행 영상으로 학습", S)],
   'onto': [("옵티머스 (휴머노이드)", T), ("같은 AI와 제조 역량을 로봇으로, 2026.10 프리몬트 초기 생산", S)],
   'onto_m': [("옵티머스 (휴머노이드)", T), ("2026.10 프리몬트 초기 생산", S)],
   'apollo': [("슈퍼차저", T), ("충전 네트워크, 다른 브랜드에도 개방", S)],
   'rev_h': "영업과 수익 구조",
   'boot': [("하드웨어 판매", T), ("차와 메가팩, 매출의 대부분", S)],
   'expand': [("소프트웨어 부착", T), ("FSD 구매·구독", S)],
   'subs': [("서비스·기타 매출", T), ("Q3 $4.61B, +33%", S)],
   'loop': ["↻ 차가 늘수록 데이터가 쌓이고, 모델이 좋아지면 차와 로봇이 다시 팔림"],
   'loop_m': ["↻ 차가 늘수록 데이터가 쌓이고,", "모델이 좋아지면 차와 로봇이 다시 팔림"],
   'aria': "차량과 에너지 위에 FSD·로보택시와 오토비더 소프트웨어가 얹히고, 기가팩토리, AI 칩, 플릿 데이터, 옵티머스, 슈퍼차저가 공통 기반을 이루며, 하드웨어 판매, 소프트웨어 부착, 서비스 매출로 이어지는 테슬라의 구조",
   'caption': "테슬라 비즈니스 모델. 수치는 2026년 3분기 실적, 전년 동기 대비. 총매출 $28.05B로 보합, 연구개발비가 69% 늘어 영업이익률은 2.6%.",
  },
  'en': {
   'gov': [("Vehicles (Model 3, Y, Cybertruck)", T), ("Q3 auto revenue $20.56B, -3%", S)],
   'gov_m': [("Vehicles", T), ("Model 3, Y, Cybertruck", S), ("Q3 $20.56B, -3%", S)],
   'com': [("Energy (Megapack, Powerwall)", T), ("Q3 revenue $2.88B, -16%", S)],
   'com_m': [("Energy", T), ("Megapack, Powerwall", S), ("Q3 $2.88B, -16%", S)],
   'mission_h': "Software on top of the hardware",
   'mission_h_m': "Software on the hardware",
   'mss': [("FSD → Robotaxi", T), ("From supervised FSD to driverless rides", S), ("Driverless in Austin, Cybercab joins", S), ("1.74M active FSD, +67%", A)],
   'mss_m': [("FSD → Robotaxi", T), ("From supervised FSD", S), ("to driverless rides", S), ("1.74M active FSD", A), ("+67%", A)],
   'app': [("Autobidder", T), ("Trading and operating software for Megapacks", S), ("Q3 storage deployed 13.7 GWh", S)],
   'app_m': [("Autobidder", T), ("Trading and ops", S), ("software for Megapacks", S), ("Q3 13.7 GWh deployed", S)],
   'platform_h': "Shared foundations",
   'gotham': [("Gigafactories", T), ("Cars, batteries, robots", S)],
   'foundry': [("AI chips & training compute", T), ("In-house inference chips, training clusters", S)],
   'foundry_m': [("AI chips & compute", T), ("In-house silicon", S)],
   'aip': [("Fleet data", T), ("Video from cars on the road becomes training data", S)],
   'aip_m': [("Fleet data", T), ("Road video becomes training data", S)],
   'onto': [("Optimus (humanoid)", T), ("The same AI and manufacturing turned to a robot, early production in Fremont Oct 2026", S)],
   'onto_m': [("Optimus (humanoid)", T), ("Early production, Fremont, Oct 2026", S)],
   'apollo': [("Supercharger", T), ("Charging network, open to other brands", S)],
   'rev_h': "Go-to-market and revenue",
   'boot': [("Hardware sales", T), ("Cars and Megapacks, the bulk", S)],
   'expand': [("Software attach", T), ("FSD purchase or subscription", S)],
   'subs': [("Services & other", T), ("Q3 $4.61B, +33%", S)],
   'loop': ["↻ More cars mean more data; better models sell more cars and robots"],
   'loop_m': ["↻ More cars mean more data;", "better models sell more cars and robots"],
   'aria': "FSD and robotaxi software and Autobidder sit on top of Tesla's vehicles and energy products; Gigafactories, AI chips, fleet data, Optimus and the Supercharger network are the shared foundations; hardware sales lead to software attach and services revenue",
   'caption': "Tesla business model. Figures are Q3 2026 results, year over year. Total revenue $28.05B, flat; R&D up 69%, operating margin 2.6%.",
  },
  'ja': {
   'gov': [("車両（モデル3・Y・サイバートラック）", T), ("Q3 自動車売上 $20.56B、-3%", S)],
   'gov_m': [("車両", T), ("モデル3・Yなど", S), ("Q3 $20.56B、-3%", S)],
   'com': [("エネルギー（メガパック・パワーウォール）", T), ("Q3 売上 $2.88B、-16%", S)],
   'com_m': [("エネルギー", T), ("メガパック・パワーウォール", S), ("Q3 $2.88B、-16%", S)],
   'mission_h': "ハードウェアに載るソフトウェア",
   'mss': [("FSD → ロボタクシー", T), ("監視付きFSDから無人配車へ", S), ("オースティンで無人運行、サイバーキャブ合流", S), ("FSD利用 174万、+67%", A)],
   'mss_m': [("FSD → ロボタクシー", T), ("監視付きFSDから", S), ("無人配車へ", S), ("FSD利用 174万", A), ("+67%", A)],
   'app': [("オートビダー", T), ("メガパックの電力取引・運用ソフト", S), ("Q3 蓄電池導入 13.7GWh", S)],
   'app_m': [("オートビダー", T), ("メガパックの", S), ("電力取引・運用ソフト", S), ("Q3 導入 13.7GWh", S)],
   'platform_h': "共通の基盤",
   'gotham': [("ギガファクトリー", T), ("車・電池・ロボットの製造", S)],
   'foundry': [("AIチップ・学習計算", T), ("自社推論チップと学習クラスター", S)],
   'foundry_m': [("AIチップ・計算", T), ("自社チップと学習", S)],
   'aip': [("フリートデータ", T), ("路上の車が集める走行映像が学習データになる", S)],
   'aip_m': [("フリートデータ", T), ("車が集めた走行映像で学習", S)],
   'onto': [("オプティマス（ヒューマノイド）", T), ("同じAIと製造力をロボットへ、2026.10 フリーモントで初期生産", S)],
   'onto_m': [("オプティマス", T), ("2026.10 フリーモントで初期生産", S)],
   'apollo': [("スーパーチャージャー", T), ("充電網、他ブランドにも開放", S)],
   'rev_h': "営業と収益構造",
   'boot': [("ハードウェア販売", T), ("車とメガパック、売上の大半", S)],
   'expand': [("ソフトウェアの上乗せ", T), ("FSDの購入・サブスク", S)],
   'subs': [("サービス・その他", T), ("Q3 $4.61B、+33%", S)],
   'loop': ["↻ 車が増えるほどデータが貯まり、モデルが良くなれば車とロボットがまた売れる"],
   'loop_m': ["↻ 車が増えるほどデータが貯まり、", "モデルが良くなれば車とロボットが売れる"],
   'aria': "車両とエネルギーの上にFSD・ロボタクシーとオートビダーが載り、ギガファクトリー、AIチップ、フリートデータ、オプティマス、スーパーチャージャーが共通基盤となり、ハードウェア販売、ソフトウェアの上乗せ、サービス売上へとつながるテスラの構造",
   'caption': "テスラのビジネスモデル。数値は2026年第3四半期実績、前年同期比。総売上 $28.05B で横ばい、研究開発費が69%増え営業利益率は2.6%。",
  },
 },
 'hyundai-motor': {
  'ko': {
   'gov': [("자동차 (현대·제네시스)", T), ("Q3 매출 33.1조 원, 도매 92.1만 대 -11%", S)],
   'gov_m': [("자동차", T), ("현대·제네시스", S), ("Q3 매출 33.1조 원", S)],
   'com': [("금융·기타 (현대캐피탈 등)", T), ("Q3 매출 12.1조 원", S)],
   'com_m': [("금융·기타", T), ("현대캐피탈 등", S), ("Q3 매출 12.1조 원", S)],
   'mission_h': "판매를 지탱한 두 축",
   'mss': [("하이브리드", T), ("판매가 11% 줄어도 이익을 지킨 믹스", S), ("Q3 HEV 16.7만 대, EV 6.9만 대", S), ("영업이익 2.68조 원, +5.5%", A)],
   'mss_m': [("하이브리드", T), ("판매가 줄어도", S), ("이익을 지킨 믹스", S), ("HEV 16.7만 대", A), ("영업이익 +5.5%", A)],
   'app': [("캡티브 금융", T), ("현대캐피탈의 할부·리스", S), ("차 판매를 금융이 받쳐 줌", S)],
   'app_m': [("캡티브 금융", T), ("현대캐피탈의", S), ("할부·리스", S), ("판매를 받쳐 줌", S)],
   'platform_h': "생산과 기술 기반",
   'gotham': [("글로벌 생산", T), ("울산·앨라배마·조지아·인도 등", S)],
   'gotham_m': [("글로벌 생산", T), ("울산·미국·인도 등", S)],
   'foundry': [("그룹 수직계열", T), ("기아·모비스·제철·글로비스", S)],
   'foundry_m': [("그룹 수직계열", T), ("기아·모비스 등", S)],
   'aip': [("SDV (소프트웨어 중심 차량)", T), ("42dot과 Pleos로 차를 업데이트되는 제품으로", S)],
   'aip_m': [("SDV", T), ("42dot·Pleos, 업데이트되는 차", S)],
   'onto': [("보스턴다이나믹스 아틀라스", T), ("2026.9 조지아 HMGMA에 학습센터 개소, 2028년부터 공장 투입", S)],
   'onto_m': [("보스턴다이나믹스 아틀라스", T), ("2028년부터 HMGMA 공장 투입", S)],
   'apollo': [("수소", T), ("넥쏘와 연료전지 시스템", S)],
   'rev_h': "영업과 수익 구조",
   'boot': [("신차 판매", T), ("영업이익률 5.9%, +0.5%p", S)],
   'expand': [("할부·리스", T), ("판매 시점에 금융이 붙음", S)],
   'subs': [("재구매", T), ("계약이 끝나면 다음 차로", S)],
   'loop': ["↻ 금융이 판매를 받쳐 주고, 만기가 다시 신차 수요로 돌아옴"],
   'loop_m': ["↻ 금융이 판매를 받쳐 주고,", "만기가 다시 신차 수요로 돌아옴"],
   'aria': "자동차와 금융 부문 위에 하이브리드 믹스와 캡티브 금융이 판매를 지탱하고, 글로벌 생산, 그룹 수직계열, SDV, 보스턴다이나믹스 아틀라스, 수소가 기반을 이루며, 신차 판매, 할부·리스, 재구매로 이어지는 현대자동차의 구조",
   'caption': "현대자동차 비즈니스 모델. 수치는 2026년 3분기 실적, 전년 동기 대비. 매출 45.1조 원(-3.4%), 파업과 연휴로 판매가 줄었지만 HEV 믹스와 환율(평균 1,423원)로 이익은 늘었음.",
  },
  'en': {
   'gov': [("Automotive (Hyundai, Genesis)", T), ("Q3 revenue ₩33.1T, wholesale 921K, -11%", S)],
   'gov_m': [("Automotive", T), ("Hyundai, Genesis", S), ("Q3 ₩33.1T", S)],
   'com': [("Finance & other (Hyundai Capital)", T), ("Q3 revenue ₩12.1T", S)],
   'com_m': [("Finance & other", T), ("Hyundai Capital", S), ("Q3 ₩12.1T", S)],
   'mission_h': "Two things holding up sales",
   'mss': [("Hybrids", T), ("The mix that held profit as volume fell 11%", S), ("Q3 167K hybrids, 69K EVs", S), ("Operating profit ₩2.68T, +5.5%", A)],
   'mss_m': [("Hybrids", T), ("The mix that held", S), ("profit as volume fell", S), ("167K hybrids", A), ("Op. profit +5.5%", A)],
   'app': [("Captive finance", T), ("Hyundai Capital loans and leases", S), ("Finance underpins car sales", S)],
   'app_m': [("Captive finance", T), ("Hyundai Capital", S), ("loans and leases", S), ("Underpins sales", S)],
   'platform_h': "Production and technology",
   'gotham': [("Global production", T), ("Ulsan, Alabama, Georgia, India and more", S)],
   'gotham_m': [("Global production", T), ("Korea, US, India", S)],
   'foundry': [("Group vertical integration", T), ("Kia, Mobis, Steel, Glovis", S)],
   'foundry_m': [("Group integration", T), ("Kia, Mobis and more", S)],
   'aip': [("SDV (software-defined vehicle)", T), ("42dot and Pleos make the car a product that updates", S)],
   'aip_m': [("SDV", T), ("42dot, Pleos: cars that update", S)],
   'onto': [("Boston Dynamics Atlas", T), ("Training center at HMGMA Georgia Sep 2026, plant deployment from 2028", S)],
   'onto_m': [("Boston Dynamics Atlas", T), ("Into HMGMA plants from 2028", S)],
   'apollo': [("Hydrogen", T), ("Nexo and fuel-cell systems", S)],
   'rev_h': "Go-to-market and revenue",
   'boot': [("New car sales", T), ("Operating margin 5.9%, +0.5pt", S)],
   'expand': [("Loans & leases", T), ("Finance attached at sale", S)],
   'subs': [("Repurchase", T), ("Contract ends, next car", S)],
   'loop': ["↻ Finance supports the sale, and each maturity returns as new-car demand"],
   'loop_m': ["↻ Finance supports the sale, and each", "maturity returns as new-car demand"],
   'aria': "Hybrid mix and captive finance hold up sales across Hyundai's automotive and finance segments; global production, group vertical integration, software-defined vehicles, Boston Dynamics Atlas and hydrogen form the base; new car sales lead to loans and leases and then repurchase",
   'caption': "Hyundai Motor business model. Figures are Q3 2026 results, year over year. Revenue ₩45.1T (-3.4%); sales fell on strikes and holidays, but the hybrid mix and the exchange rate (avg ₩1,423/$) lifted profit.",
  },
  'ja': {
   'gov': [("自動車（ヒョンデ・ジェネシス）", T), ("Q3 売上 33.1兆ウォン、卸売 92.1万台 -11%", S)],
   'gov_m': [("自動車", T), ("ヒョンデ・ジェネシス", S), ("Q3 33.1兆ウォン", S)],
   'com': [("金融・その他（現代キャピタル等）", T), ("Q3 売上 12.1兆ウォン", S)],
   'com_m': [("金融・その他", T), ("現代キャピタル等", S), ("Q3 12.1兆ウォン", S)],
   'mission_h': "販売を支えた二本の柱",
   'mss': [("ハイブリッド", T), ("販売が11%減っても利益を守ったミックス", S), ("Q3 HEV 16.7万台、EV 6.9万台", S), ("営業利益 2.68兆ウォン、+5.5%", A)],
   'mss_m': [("ハイブリッド", T), ("販売が減っても", S), ("利益を守ったミックス", S), ("HEV 16.7万台", A), ("営業利益 +5.5%", A)],
   'app': [("キャプティブ金融", T), ("現代キャピタルの割賦・リース", S), ("車の販売を金融が支える", S)],
   'app_m': [("キャプティブ金融", T), ("現代キャピタルの", S), ("割賦・リース", S), ("販売を支える", S)],
   'platform_h': "生産と技術の基盤",
   'gotham': [("グローバル生産", T), ("蔚山・アラバマ・ジョージア・インドなど", S)],
   'gotham_m': [("グローバル生産", T), ("韓国・米国・インド", S)],
   'foundry': [("グループの垂直統合", T), ("起亜・モービス・製鉄・グロービス", S)],
   'foundry_m': [("グループ垂直統合", T), ("起亜・モービスなど", S)],
   'aip': [("SDV（ソフトウェア定義車両）", T), ("42dotとPleosで、車をアップデートされる製品に", S)],
   'aip_m': [("SDV", T), ("42dot・Pleos、更新される車", S)],
   'onto': [("ボストン・ダイナミクス アトラス", T), ("2026.9 ジョージアHMGMAに学習センター、2028年から工場投入", S)],
   'onto_m': [("ボストン・ダイナミクス アトラス", T), ("2028年からHMGMAの工場へ", S)],
   'apollo': [("水素", T), ("ネッソと燃料電池システム", S)],
   'rev_h': "営業と収益構造",
   'boot': [("新車販売", T), ("営業利益率 5.9%、+0.5pt", S)],
   'expand': [("割賦・リース", T), ("販売時に金融が付く", S)],
   'subs': [("再購入", T), ("契約満了で次の車へ", S)],
   'loop': ["↻ 金融が販売を支え、満期がまた新車需要として戻ってくる"],
   'loop_m': ["↻ 金融が販売を支え、", "満期がまた新車需要として戻ってくる"],
   'aria': "自動車と金融部門の上でハイブリッドのミックスとキャプティブ金融が販売を支え、グローバル生産、グループの垂直統合、SDV、ボストン・ダイナミクスのアトラス、水素が基盤となり、新車販売、割賦・リース、再購入へとつながる現代自動車の構造",
   'caption': "現代自動車のビジネスモデル。数値は2026年第3四半期実績、前年同期比。売上45.1兆ウォン（-3.4%）、ストと連休で販売は減ったが、HEVミックスと為替（平均1,423ウォン）で利益は増えた。",
  },
 },
}


def mobile_view(L):
    """mobile() reads '<key>_m' only for a few keys; feed it the short variants for every key."""
    return {**L, **{k: L[k + '_m'] for k in L if k + '_m' in L}}


def fragment(L):
    return (f'<figure class="figure">{CSS}\n{desktop(L)}\n{mobile(mobile_view(L))}'
            f'<figcaption>{escape(L["caption"])}</figcaption></figure>\n')


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for slug, langs in FIGURES.items():
        for lang, L in langs.items():
            html = fragment(L)
            if '--check' not in sys.argv:
                html = re.sub(r' data-w="[^"]*"', '', html)
            (root / 'map' / 'figures' / f'{slug}.{lang}.html').write_text(html, encoding='utf-8')
            print(slug, lang, len(html))
