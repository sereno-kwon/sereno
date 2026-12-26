# SERENO

개인 홈페이지. 정적 사이트(index.html 하나)이며 Vercel 또는 GitHub Pages로 배포합니다.

- `index.html` 페이지 본문
- `photos/` 갤러리 이미지와 `photos.json` (자동 생성, 직접 편집하지 않음)
- `scripts/sync_photos.py` 구글 드라이브 "SERENO Photography" 폴더에서 받은 원본을 리사이즈하고 목록을 만듭니다

사진 추가: 구글 드라이브의 SERENO Photography 폴더에 파일을 넣으면 예약 작업이 주기적으로 반영합니다.
파일 이름이 캡션이 됩니다. 예: `2026-09 남양성모성지.jpg` → 캡션 "남양성모성지", 날짜순 정렬.

## Writing

원고는 노션 데이터베이스 **Writing**에서 씁니다. 속성 "상태"를 **발행**으로 바꾸면 예약 작업이 가져옵니다.
가져온 글은 `writing/src/<슬러그>.md`로 저장되고, `scripts/build_writing.py`가 `writing/index.json`과 글 페이지(`writing/<슬러그>.html`)를 만듭니다.
본문 이미지는 구글 드라이브 **SERENO Writing** 폴더에 `<슬러그>-<번호>.jpg` 이름으로 넣습니다 (예: `north-europe-1.jpg`). 동기화 때 `scripts/sync_writing_images.py`가 `writing/img/`로 옮기고, 글 본문의 같은 이름 자리에 들어가거나(노션에서 가져온 이미지 자리) 자리가 없으면 글 끝에 순서대로 붙습니다. `writing/src/`와 `writing/img/` 외의 `writing/` 파일은 자동 생성됩니다.

## Moto Diary

타고 다닌 날의 기록. `/diary/`에 있고, 상단 메뉴에는 두지 않고 **`/garage/` 아래 링크로만** 들어갑니다.

원고는 노션 데이터베이스 **Moto Diary**(Machine 페이지)에서 씁니다. Writing과 속성이 같고(제목·날짜·상태·슬러그·요약·언어·원문 슬러그), "탄 것" 릴레이션으로 그날 탄 이동수단을 Mobility에 겁니다. 상태를 **발행**으로 바꾸면 동기화가 `diary/src/<슬러그>.md`로 가져오고, `scripts/build_diary.py`가 페이지를 만듭니다.
본문 이미지는 `diary/img/<슬러그>-<번호>.jpg`, 자리 표시는 Writing과 같은 `![](img/<슬러그>-<번호>.jpg)`입니다.

Writing과 Moto Diary는 **같은 빌더**(`scripts/build_section.py`)를 씁니다. 섹션마다 다른 것은 그 파일 위쪽 `SECTIONS` 항목(폴더 이름, 라벨, 설명문, 머리말)뿐이고, `build_writing.py`와 `build_diary.py`는 이름만 넘기는 껍데기입니다. 섹션을 하나 더 만들려면 `SECTIONS`에 한 줄 더하면 됩니다.

## 언어

홈은 KO / EN / JA 전환이 되며, Writing과 Moto Diary 글도 세 언어로 제공됩니다.
- 한국어 원문: `writing/src/<슬러그>.md`
- 영어 / 일본어: `writing/src/en/<슬러그>.md`, `writing/src/ja/<슬러그>.md`. 앞머리 `translated: auto`는 동기화 때 자동 번역된 것, `manual`은 노션에서 직접 쓴 번역입니다.
- 직접 번역을 올리려면 노션 Writing에 페이지를 만들고 "언어"를 EN 또는 JA로, "원문 슬러그"에 원문 글의 슬러그를 적고 상태를 발행으로 바꿉니다. 자동 번역을 대체합니다.
- 생성 결과: `writing/<슬러그>.html`, `writing/en/…`, `writing/ja/…`, 언어별 목록 `writing/index.html`, `writing/en/index.html`, `writing/ja/index.html`. Moto Diary도 `diary/` 아래에 같은 모양으로 나옵니다.

## 검색 최적화

글·목록 페이지마다 대표 주소(canonical), 설명, Open Graph·트위터 카드, JSON-LD(BlogPosting / Blog)가 들어갑니다. 본문은 정적 HTML이라 자바스크립트 없이도 한국어 본문이 그대로 보입니다.
`scripts/build_sitemap.py`가 디스크에 실제로 있는 페이지로 `sitemap.xml`을 쓰고, 세 언어 사이에 hreflang을 걸어줍니다. `robots.txt`도 여기서 나오며 `/sehee/`는 색인에서 뺍니다. `/map/`은 noindex입니다.

## 전체 빌드

`python3 scripts/build_all.py` 하나로 Writing, Moto Diary, Garage, Map, Index, sitemap을 차례로 만듭니다.

## Mobility

이동수단은 `/garage/` 한 페이지에 모읍니다. 셔터를 누르면 열리고 안에 여섯 대(자동차 두 대, 모터사이클 세 대, 자전거 한 대)가 보입니다. 내용은 노션 데이터베이스에서 오고, 월요일 동기화가 반영합니다.
- **Mobility**: 이동수단 하나가 한 줄. 차고 그림의 이름표는 여기 이름을 씁니다(슬러그 `gti`, `xc60`, `s1000rr`, `tmax`, `monkey`, `tsubasa`).
- **차계부**: 주유·정비·지출 기록. 사이트(Logbook)에는 누적 주행거리, 평균 연비(가득 주유 기준), 정비·소모품 이력(날짜, 구분, 내용, km)만 나갑니다. **금액·장소·메모는 저장소에 절대 들어오지 않습니다**: 동기화가 원본을 저장소 밖 임시 파일로 받아 `scripts/summarize_logbook.py`로 공개 요약(`mobility/logbook.json`)만 만듭니다.

차고 그림은 `scripts/garage_svg.py`가 그립니다. 차량 비율은 제조사 공표 제원(전장·축거·시트고·타이어 외경)을 1 단위 = 1/18 m로 환산한 것이고, 치수는 그 파일 머리말에 적어두었습니다.

생성: `mobility/data.json`(이동수단 이름), `mobility/logbook.json` → `python3 scripts/build_mobility.py` → `garage/index.html`. 이 파일들은 동기화가 만드므로 직접 편집하지 않습니다.

## Map

관심 산업을 마인드맵으로 그리고, 가지 끝의 회사를 Writing 글과 잇는 섹션입니다. 데이터는 노션의 세 데이터베이스에서 옵니다.
- **Industries**: 산업 트리. "상위 산업"을 비우면 최상위 가지, 채우면 그 아래 가지가 됩니다. "표시" 체크를 풀면 홈페이지에 나오지 않습니다.
- **Companies**: 회사. "산업" 릴레이션으로 어느 가지 끝에 매달릴지 정합니다. 상태가 "졸업"이면 홈페이지에 나오지 않습니다.
  "산업"에 여러 산업을 걸면 그 가지마다 회사가 나옵니다. 이때 `map/data.json`의 `industry`는 릴레이션 순서대로 슬러그 목록(예: `["automotive", "humanoids"]`)으로 쓰고, 첫 번째가 회사 페이지 상단 경로에 쓰이는 대표 가지입니다. 숨긴 산업은 목록에서 뺍니다.
- **Writing**의 "관련 회사" 릴레이션: 글에 회사를 걸어두면 그 회사 페이지에 글이 모입니다.

동기화 예약 작업이 세 DB를 읽어 `map/data.json`을 만들고(산업 `industries[]`, 회사 `companies[]`, 회사의 `posts[]`에 글 슬러그), `scripts/build_map.py`가 다음을 생성합니다.
- `map/index.html`, `map/en/index.html`, `map/ja/index.html`: 마인드맵(SVG)과 목록
- `map/<슬러그>.html`, `map/en/…`, `map/ja/…`: 회사 페이지 (한 줄 소개, 관심 이유, 티커, 홈페이지, 관련 글)

회사 페이지 위의 도식은 `map/figures/<슬러그>.<언어>.html`에 손으로 둡니다(동기화가 건드리지 않음). 팔란티어는 `scripts/build_palantir_figure.py`, 테슬라·현대자동차는 `scripts/build_auto_figures.py`로 만듭니다.

페이지 스타일은 `scripts/post_template.html`의 머리 부분을 그대로 가져다 쓰므로 Writing과 같이 움직입니다. 이름·설명·소개·이유의 EN/JA는 노션에 적은 값을 쓰고, 비우면 동기화 때 자동 번역합니다. `map/data.json` 외의 `map/` 파일은 자동 생성됩니다.

## Index

`/index/`는 주요 주식 모니터입니다. 홈 메뉴에는 두지 않습니다.
- 종목 추가·삭제: `index/stocks.json`을 고치고 `python3 scripts/build_index.py`를 실행합니다. 심볼은 Yahoo Finance 기준입니다(코스피 `.KS`, 코스닥 `.KQ`, 미국은 티커 그대로).
- 시세: `.github/workflows/quotes.yml`이 장중 약 15분마다 `scripts/fetch_quotes.py`를 돌려 **`quotes` 브랜치**의 `quotes.json`을 덮어씁니다. main에는 커밋이 쌓이지 않습니다.
- 화면 수정: `scripts/index_template.html`. `index/index.html`은 자동 생성됩니다.
- GitHub Pages는 `/index`에 홈(`index.html`)을 내주므로, 홈 맨 위의 짧은 스크립트가 `/index`를 `/index/`로 보냅니다.
