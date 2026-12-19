# 새지 비둘기 버튜버 키트

치지직 새지 채널 프로필의 비둘기를 파츠별로 다시 그려 만든 캔버스 리그. 팬메이드이고 캐릭터의 권리는 새지 님에게 있다.

- 페이지: https://herbclipse.github.io/saeji-pigeon/ (소개 + 데모 + ZIP 다운로드), 본체만: `live.html`
- OBS: ZIP을 풀고 브라우저 소스의 로컬 파일로 `index.html`(조작창 있음) 또는 `obs.html`(투명 배경, 조작창 숨김, 마이크 켜짐)을 고른다.
- 기능: 스타일 4종, 계절 옷 4벌 + 계절 배경, 웹캠 추적, 마이크 립싱크, 깃털색·눈동자색, 소품 5종, 표정 8종, 날개 흔들기·폴짝, 한/영/일 UI, 자동 저장, OBS URL 복사.
- 다시 만들기: `python3 src/gen.py`, `python3 src/gen2.py` (Codex 이미지 도구로 파츠별 그림) → `python assemble.py` (그린 키, rig/ 레이어, rig.js, psd/, reference/) → `python build_zip.py`.
- 확인: `node test/shots.mjs` + `python test/sheet.py` (포즈), `node test/ui.mjs` (조작·저장·마이크), `node test/cam.mjs` (얼굴 영상으로 웹캠 추적).
- `psd/`, `reference/`는 저장소에 올리지 않고 ZIP에만 들어 있다.
