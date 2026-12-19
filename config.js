/**
 * 시작 기본값 (메모장으로 수정 가능). 화면에서 바꾼 값은 자동 저장되어 이 값보다 우선합니다.
 */
window.PIGEON_CONFIG = {
  // 기본 스타일: "base"(기본) | "white"(흰둥이) | "sparrow"(참새) | "crow"(까마귀)
  defaultStyle: "base",

  // 기본 계절: "spring" | "summer" | "autumn" | "winter"
  defaultSeason: "spring",

  // 계절 옷 입히기 (false 면 맨몸)
  outfit: true,

  // 배경 모드: "season" | "transparent" | "chroma"
  backgroundMode: "season",

  // OBS 방송용 UI 숨김 시작 여부
  startInObsMode: false,

  // 커스텀 색상 ("original" 또는 "#ff9ec4" 같은 HEX 코드)
  featherColor: "original",
  eyeColor: "original",

  // 기본 착용 소품 배열: ["glasses", "cat", "ribbon", "mic"]
  accessories: [],

  // 책상 모드 (true / false)
  deskMode: false,

  // 아무도 안 움직일 때 혼자 두리번거리기
  autoMove: true,

  // UI 언어: ""(브라우저 자동) | "ko" | "en" | "ja"  /  UI language
  language: "",

  // 확대 배율 (1.0 = 100%), 좌우 반전  /  zoom & mirror
  zoom: 1.0,
  flip: false,

  // 물리 / 바람 설정
  windStrength: 0.35,
  physicsScale: 1.0,

  // 마이크 립싱크 설정
  micSensitivity: 1.8,
  micThreshold: 0.03,
};
