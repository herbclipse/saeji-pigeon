# 새지 비둘기 리그

치지직 새지 채널 프로필의 비둘기를 파츠별로 다시 그려 만든 캔버스 리그. 팬메이드이고 캐릭터의 권리는 새지 님에게 있다.

바로 보기: https://herbclipse.github.io/saeji-pigeon/

- 실행: 위 주소나 `index.html`을 브라우저로 연다. OBS 브라우저 소스: `https://herbclipse.github.io/saeji-pigeon/?obs=1&mic=1` (투명 배경, UI 숨김). 옵션: `bg=chroma`, `flip=1`, `sens=9`, `gate=0.012`.
- 받아서 쓰기: 페이지의 `키트 받기`로 ZIP을 받아 풀고, OBS 브라우저 소스의 로컬 파일로 `obs.html`을 고른다. ZIP은 `python3 build_zip.py`로 다시 만든다.
- 조작: 마우스 = 시선·고개, 1 기본 / 2 웃음, W 날개, Space 폴짝, H UI 숨김. 마이크 음량 = 입.
- 다시 만들기: `python3 src/gen.py [파츠]` (Codex 이미지 도구로 파츠별 그림) → `python build.py` (그린 키) → `python assemble.py` (rig/ 레이어 + rig.js) → `node test/shots.mjs` + `python test/sheet.py` (포즈 확인).
- 파츠: legs, wing_back, body, wing_front, tuft, head, blush, eyes_white/eye_fill/eye_line, pupils, eyes_closed, eyes_happy, beak, mouth_closed/half/open.
