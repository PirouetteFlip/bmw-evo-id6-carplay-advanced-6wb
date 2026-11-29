# bmw-evo-id6-carplay-advanced-6wb

BMW EVO iDrive 6 (6WB 계기판 + 앞유리 HUD)용 **CarPlay Advanced 개인 수정판**입니다.
[nbtevo-carplay-advanced](https://github.com/st1ng/nbtevo-carplay-advanced) 1.5.0 (ghackt 배포본)을 바탕으로, 한국에서 순정 내비의 단속카메라 경고와 CarPlay 길 안내가 HUD·계기판에서 서로 덮어쓰지 않도록 고친 것입니다.

**English summary is [below](#english).**

> **주의.** 개인이 자기 차 한 대에서 쓰려고 만든 것입니다. 본인 소유 차량에서, 본인 책임으로만 쓰십시오. 헤드유닛·차량·보증에 생기는 일은 전부 설치한 사람의 책임이며, 어떤 보증도 없습니다 ([LICENSE](LICENSE)). 운전 중에는 조작하지 마십시오.

## 시험한 환경

| 항목 | 내용 |
| --- | --- |
| 차량 | BMW F33 LCI |
| 헤드유닛 | NBT EVO iDrive 6 |
| 계기판 / HUD | 6WB + 앞유리 HUD |
| 지역 / 내비 앱 | 한국 / 네이버지도 (CarPlay) |

이 조합 한 대에서만 확인했습니다. 다른 차, 다른 계기판, 다른 나라에서는 확인한 적이 없습니다.

## 원본 1.5.0과 다른 점

- **단속카메라 경고 우선.** 순정 내비가 HUD에 카메라 경고(거리 막대, "○○ km/h 과속주의")를 띄우는 동안 HUD에는 CarPlay 쪽 글자와 그림을 쓰지 않습니다. 계기판은 경고 중에도 CarPlay 안내를 계속 갱신합니다 (v1.1).
- **경고가 풀리는 조건.** 막대가 0이 된 뒤 순정 내비 글자가 3초 조용하거나 CarPlay 거리로 100 m를 감(v1.1), 경로가 끝남, 또는 막대 신호 없이 150 m를 더 감(카메라 도로에서 벗어난 경우). 복귀 5초 뒤 한 번 더 전체를 그립니다.
- **새 그림 (v1.1).** 길 안내 54종과 차선 화살표 35종을 네이버지도 비율에 맞춰 새로 그렸고, 계기판 158 px 상자에 픽셀 단위로 맞춰 보냅니다. 새 그림은 6WB 계기판, 오른쪽 통행, 테두리 꺼짐(`hud_outline` 0)일 때만 쓰고, 테두리를 켜거나 좌측 통행이거나 6WB가 아닌 계기판에서는 길 안내와 차선 모양이 예전 그림으로 나옵니다.
- **차선 표시.** 화살표 밑이 아니라 6WB의 차선 줄 칸에 그려서, 화살표를 줄이지 않습니다.
- **테두리 없이 채우기만.** 화살표와 차선을 선 없이 면으로만 그립니다.
- **로그.** 줄마다 시각, 어느 화면(계기판/HUD)으로 갔는지, 경고가 끝난 이유, 보낸 값 전부를 남기고, 직전 로그 2개를 `rghook.log.1`, `.2`로 보관합니다 (세션당 최대 20 MB).
- **메뉴 (v1.1).** HUD effects에는 CarPlay debug log와 HUD debug log만 남겼습니다.

버전별 내용은 [CHANGELOG.md](CHANGELOG.md) (영어: [CHANGELOG.en.md](CHANGELOG.en.md))에 있습니다.

## 아직 안 되는 것

- HUD에는 차선이 나오지 않습니다 (계기판에는 나옵니다).
- 네이버지도가 회전교차로·터널·톨게이트를 어떤 신호로 보내는지 아직 확인하지 못했습니다.
- CarPlay는 단속카메라 정보를 차로 보내지 않습니다. 카메라 경고는 순정 내비의 것을 그대로 씁니다.

## 설치

릴리즈의 zip을 받아 풀고 설치 스크립트를 실행합니다. 컴퓨터(Mac, Linux)를 차에 연결해서 하는 방법과, USB와 휴대폰 SSH 앱으로 하는 방법 두 가지가 [docs/install/INSTALL.md](docs/install/INSTALL.md)에 있습니다. 설치 스크립트 자체의 설명(백업, 제거, 점검)은 [원본 README](docs/upstream/README-1.5.0.md)를 보십시오.

이상하면 원본 1.5.0이나 이전 버전을 같은 방법으로 다시 설치하면 됩니다.

## 스위치

`/var/opt/hmi/data/rw/carplaymenu/` 아래의 파일로 바꿉니다. 바꾼 뒤 아이폰을 다시 연결해야 적용됩니다.

| 파일 | 기본 | 뜻 |
| --- | --- | --- |
| `hud_bar_hold` | 300 | 경고 유지 안전장치 시간(초) |
| `hud_bar_turn` | 60 | 경고 중 새 CarPlay 안내가 왔을 때 막대 신호를 기다리는 시간(초) |
| `hud_bar_quiet` | 3 | 막대 0 뒤, 순정 내비 글자가 이만큼 조용하면 다시 그림(초) |
| `hud_bar_quiet_max` | 20 | 막대 0 뒤 다시 그리기까지 최대 대기(초) |
| `hud_bar_move` | 150 | 막대 신호 없이 이만큼 가면 경고 끝(m). 0이면 끔 |
| `hud_tail_move` | 100 | 막대 0 뒤 이만큼 가면 바로 다시 그림(m). 0이면 끔 |
| `hud_bar_again` | 5 | 복귀 뒤 한 번 더 전체를 그리기까지(초). 0이면 끔 |
| `hud_log_mb` | 20 | 세션당 로그 최대 크기(MB) |
| `hud_panel_fix` | 1 | 경고 뒤 HUD 패널 되살리기. 0이면 안 함 |
| `hud_outline` | 0 | 1이면 예전처럼 테두리 선 |
| `hud_hide_marker` | 1 | 순정 내비의 차 위치 표시 숨김. 0이면 안 함 |
| `hud_lane_row` | 1 | 차선을 6WB 차선 줄에 그림. 0이면 예전처럼 화살표 밑 |
| `hud_lane_swap` | 0 | HUD 차선 시험용 |
| `hud_log_all` | 1 | 로그 항상 자세히. 0이면 카메라 구간만 |
| `hud_log_lines` | 100000 | 자세한 로그 줄 수 한도 |
| `hud_log_other` | 1 | 82번 외 기록. 0 안 함, 2 전부 |
| `debug_log` | 없음 | 파일이 있으면 아이폰 신호를 전부 기록 |


## 저장소 구성

- `src/`, `tools/`, `tests/`, `build.sh`, `carplay-advanced.sh`: 원본 1.5.0의 소스에 이 수정판의 변경을 더한 것. 바뀐 파일은 `src/hud.h`, `src/hudshapes.h`, `src/rghook.c`, `src/cpm.cpp`, `src/texts.py`, `plugin/CarPlayMenu.xml`, `build.sh`이고, 새 그림은 `src/hudart.h`(`tools/hud_art.py`가 `tools/art`의 그림 코드로 만듦)입니다.
- `plugin/`: 빌드한 설치 파일.
- `docs/upstream/`: 원본 1.5.0의 README와 변경 기록, 그대로.
- 커밋은 원본 1.5.0에서 시작해 버전마다 하나씩이고, 버전마다 태그(`v0.4` … `v1.1`)가 있습니다. v0.3은 `release-v0.3` 가지에 있습니다.

## 라이선스

원본과 같은 **PolyForm Noncommercial License 1.0.0**입니다. 비상업 목적으로만 쓸 수 있습니다. [LICENSE](LICENSE)와 [NOTICE](NOTICE)를 함께 보십시오. BMW, Apple, 네이버와는 관계가 없습니다.

---

<a id="english"></a>

## English

A personal build of **CarPlay Advanced** for the BMW NBT EVO iDrive 6 with the **6WB cluster and the windscreen HUD**, based on [nbtevo-carplay-advanced](https://github.com/st1ng/nbtevo-carplay-advanced) 1.5.0 as released by ghackt.

**Why.** In Korea the built-in navigation shows speed-camera warnings on the HUD (a distance bar and a speed-limit text). With CarPlay directions on the HUD at the same time, the two kept overwriting each other. This build lets the camera warning win on the HUD: while the warning is up, the CarPlay texts and pictures are held back there (the cluster keeps showing CarPlay since v1.1), and they are drawn again once the warning is over and the built-in navigation has stopped writing or the car has gone 100 m.

**Also changed.** Lanes go to the 6WB's own lane row instead of under the arrow; shapes are filled without outlines; v1.1 redraws the 54 turn pictures and 35 lane arrows after Naver Map's proportions, sent at the cluster's own pixels (only on a 6WB, right-hand traffic, outlines off: with outlines on, left-hand traffic or another cluster the turn pictures and lane arrows are the old ones); the log has timestamps, the screen each call went to, every byte and the reason a warning ended, and the two previous logs are kept; the HUD effects menu holds the two debug logs only.

**Tested on one car only**: BMW F33 LCI, iDrive 6, 6WB + HUD, Korea, Naver Map over CarPlay. Nothing else has been tried. Use it on your own car, at your own risk, with no warranty.

**Not working yet.** Lanes do not show on the HUD (they do in the cluster). CarPlay sends no speed-camera data to the car, so the warning itself is still the built-in navigation's.

**Install.** Unzip a release and run the installer, either from a computer (Mac, Linux) connected to the car or from a USB stick with an SSH app on a phone; both ways are in [docs/install/INSTALL.md](docs/install/INSTALL.md#english). The installer itself is described in the [upstream README](docs/upstream/README-1.5.0.md). To go back, install upstream 1.5.0 or an earlier release the same way.

**History.** One commit and one tag per version (`v0.4` … `v1.1`; v0.3 on the branch `release-v0.3`), starting from unchanged upstream 1.5.0. Details: [CHANGELOG.en.md](CHANGELOG.en.md) (Korean: [CHANGELOG.md](CHANGELOG.md)).

**License.** PolyForm Noncommercial License 1.0.0, the same as upstream. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Not affiliated with BMW, Apple or NAVER.

---

## 감사 (Thanks)

이 수정판은 아래 분들의 작업 위에 몇 줄을 더한 것입니다. 감사합니다.

- **[st1ng](https://github.com/st1ng/nbtevo-carplay-advanced)**: nbtevo-carplay-advanced 원작자. CarPlay 길 안내를 계기판과 HUD에 띄우는 일 전체가 이 프로젝트입니다.
- **[ghackt](https://github.com/ghackt)**: 1.4.x-1.5.0 배포와 설치 앱([Carplay-advanced-installer](https://github.com/ghackt/Carplay-advanced-installer)). 이 차(6WB + HUD)에서 올린 이슈(화살표 해상도, 차선 아이콘)에 답하고 고쳐 주었습니다. 이 수정판의 출발점이 그 1.5.0입니다.
- **[NBT-AAD](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto)** (nanaisu): 원본이 딛고 선 NBT EVO 분석.
- **[nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)** (JayJay3071): 6WB 계기판의 HUDTerminal 배치와 호출 형식.
- **[Mapbox Navigation SDK for iOS](https://github.com/mapbox/mapbox-navigation-ios)**: 원본의 길 안내·차선 그림.
- 원본 README의 [Credits](docs/upstream/README-1.5.0.md#credits)에 적힌 모든 분.

This build adds a few lines on top of their work. Thank you to **st1ng** (the original author of nbtevo-carplay-advanced), **ghackt** (the 1.4.x to 1.5.0 releases and the installer app, and the fixes for the issues reported from this 6WB + HUD car), **nanaisu** (NBT-AAD), **JayJay3071** (nbt-android-auto), **Mapbox**, and everyone listed in the upstream [Credits](docs/upstream/README-1.5.0.md#credits).

— PirouetteFlip
