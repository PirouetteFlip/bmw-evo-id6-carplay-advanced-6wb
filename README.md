# bmw-evo-id6-carplay-advanced-6wb

BMW EVO iDrive 6 (6WB 계기판 + 앞유리 HUD)용 **CarPlay Advanced 개인 수정판**입니다.
[nbtevo-carplay-advanced](https://github.com/st1ng/nbtevo-carplay-advanced) 1.5.0 (ghackt 배포본)을 바탕으로, 한국에서 순정 내비의 단속카메라 경고와 CarPlay 길 안내가 HUD·계기판에서 서로 덮어쓰지 않도록 고친 것입니다.

**English summary is [below](#english).**

## 원본 반영 버전

ghackt가 새 버전을 낼 때마다 이 수정판에 들어갔는지 여기에 적습니다. 표에 없는 버전은 아직 들어오지 않은 것입니다.

| ghackt 버전 | 날짜 | 이 수정판 | 내용 |
| --- | --- | --- | --- |
| 1.5.0 | 2026-11-25 | 처음부터 | 출발점 |
| 1.5.1 | 2026-11-29 | v1.3부터 | 테두리 두께 기본값 6 → 3, 예전 그림의 차선 화살표 최대 폭 26 → 30. 6WB의 새 그림은 테두리가 없고 차선 정보 크기를 따로 정하므로, 예전 그림을 쓸 때만 달라집니다 |

ghackt의 설치 앱(CarPlay Advanced Installer)으로 설치하면 이 수정판이 아니라 ghackt 버전이 설치됩니다. 이 수정판은 아래 [설치](#설치) 방법으로만 설치됩니다.

> **주의.** 개인이 자기 차 한 대에서 쓰려고 만든 것입니다. 본인 소유 차량에서, 본인 책임으로만 쓰십시오. 헤드유닛·차량·보증에 생기는 일은 전부 설치한 사람의 책임이며, 어떤 보증도 없습니다 ([LICENSE](LICENSE)). 운전 중에는 조작하지 마십시오.

## 시험한 환경

| 항목 | 내용 |
| --- | --- |
| 차량 | BMW F33 LCI |
| 헤드유닛 | NBT EVO iDrive 6 |
| 계기판 / HUD | 6WB + 앞유리 HUD |
| 지역 / 내비 앱 | 한국 / 네이버지도 (CarPlay) |

이 조합 한 대에서만 확인했습니다. 다른 차, 다른 계기판, 다른 나라에서는 확인한 적이 없습니다. v1.3부터는 다른 6WB 차에서도 설정 없이 새 그림이 나오도록 만들었지만, 실제로 확인한 것은 이 차뿐입니다.

## 원본 1.5.0과 다른 점

- **단속카메라 경고 우선.** 순정 내비가 HUD에 카메라 경고(거리 막대, "○○ km/h 과속주의")를 띄우는 동안 HUD에는 CarPlay 쪽 글자와 그림을 쓰지 않습니다. 계기판은 경고 중에도 CarPlay 안내를 계속 갱신합니다 (v1.1).
- **경고가 풀리는 조건.** 막대가 0이 된 뒤 순정 내비 글자가 3초 조용하거나 CarPlay 거리로 100 m를 감(v1.1), 경로가 끝남, 또는 막대 신호 없이 150 m를 더 감(카메라 도로에서 벗어난 경우). 복귀 5초 뒤 한 번 더 전체를 그립니다.
- **새 그림 (v1.1).** 길 안내 54종과 차선 화살표 35종을 네이버지도 비율에 맞춰 새로 그렸고, 계기판 그림 상자에 픽셀 단위로 맞춰 보냅니다. v1.3부터 모든 6WB 계기판에서 기본으로 새 그림이 나옵니다 (6WA·MINI는 [새 그림이 나오지 않는 계기판](#새-그림이-나오지-않는-계기판)).
- **다른 차에서도 기본으로 새 그림 (v1.3).**
  - 그림 상자를 자동으로 정합니다. `hud_box_1`이 없으면 계기판 그림판 안의 가장 큰 정사각형을 가운데에 씁니다 (221×158이면 (31,0)-(189,158)). 그림판보다 큰 `hud_box_1`은 그림판 안으로 줄입니다.
  - `hud_box_2`가 `full`이어도 새 그림이 나옵니다.
  - 좌측통행(일본·영국·호주 등): 유턴, 회전교차로, 진입로, 출구 방향 진출로를 좌우로 뒤집어 그립니다. 회전교차로 출구 번호는 뒤집지 않고, 차선 순서는 실제 도로 그대로입니다.
  - 1.5.0의 효과 스위치(`hud_fill`, `hud_blink`, `hud_convex`) 파일이 남아 있어도 무시합니다 ([없앤 스위치](#없앤-스위치)).
  - 계기판이나 HUD가 새 그림을 거부하면(한 세션에 3번 넘게, 받은 것보다 많이) 그 세션은 예전 그림으로 바꿉니다. 빈 화면보다 예전 그림이 낫기 때문입니다.
  - 그림이 없는 차선 조합이 오면 그 차선만 회색 직진으로 그립니다 (전에는 차선 정보 전체를 안 그렸음).
  - 로그에 새 그림인지, 예전 그림이면 그 이유가 한 줄로 남습니다 ("v1.3: new pictures" / "v1.3: old pictures: ...").
  - 로그는 남은 공간의 절반을 넘지 않습니다 (저장 공간이 작은 차를 위해).
- **HUD 복사본이 없는 차의 카메라 경고 (v1.3).** 6WB + HUD는 경고 중에 HUD로 가는 복사본만 멈추고 계기판은 계속 갱신합니다. 그림을 한 곳에만 그리는 차(6WA, MINI, HUD 없는 6WB)는 멈출 복사본이 없으므로, 경고 중에는 CarPlay 그림 전체를 멈추고 경고가 끝나면 다시 그립니다 (v1.0 방식). 6WA에서는 확인하지 않았습니다. 그 차의 순정 내비가 6WB처럼 거리 막대 신호(227)를 보낼 때만 동작합니다 (MINI F54에는 거리 막대가 없음).
- **차선 정보 (v1.2).** 계기판과 HUD 모두 길 안내 그림 칸 안에 화살표(위)와 차선 정보(아래)를 함께 그립니다. 화살표는 차선 정보가 있든 없든 같은 크기, 같은 자리입니다. `hud_lane_row` 1이면 계기판만 예전처럼 차선 정보 줄 칸에 그립니다.

  ![v1.2 차선 수별 계기판과 HUD](docs/design/v1.2-lanes-in-picture.png)
- **테두리 없이 채우기만.** 화살표와 차선을 선 없이 면으로만 그립니다.
- **로그.** 줄마다 시각, 어느 화면(계기판/HUD)으로 갔는지, 경고가 끝난 이유, 보낸 값 전부를 남기고, 직전 로그 2개를 `rghook.log.1`, `.2`로 보관합니다 (세션당 최대 20 MB).
- **메뉴.** HUD effects에는 CarPlay debug log와 HUD debug log만 남겼습니다 (v1.1). Restart CarPlay는 v1.2에서 다시 넣었습니다.

버전별 내용은 [CHANGELOG.md](CHANGELOG.md) (영어: [CHANGELOG.en.md](CHANGELOG.en.md))에 있습니다.

## 예전 그림과 새 그림

왼쪽 묶음이 v1.0, 오른쪽 묶음이 v1.1입니다. 계기판과 HUD에 같은 그림을 씁니다.

### 길 안내 그림

![길 안내 그림 비교](docs/design/compare-turn-by-turn-v1.0-v1.1.png)

### 차선 정보 화살표

![차선 정보 화살표 비교](docs/design/compare-lanes-v1.0-v1.1.png)

## 새 그림이 나오지 않는 계기판

- **6WA 계기판, MINI 계기판.** 6WB는 221×158 그림판(31, 32번)에 계기판 화소 그대로 그리는 방식이라, 새 그림을 그 화소에 맞춰 1/16 단위로 보낼 수 있습니다. 6WA와 MINI는 이보다 작은 그림 칸(5, 6번, 예: 120×72, 126×77)에 원본의 그림 좌표를 줄여서 그리는 다른 경로를 씁니다. 이 경로에는 새 그림을 연결하지 않았습니다. 시험할 차가 없어서, 잘못 그려져도 확인할 방법이 없기 때문입니다. 이 계기판에서는 원본 1.5.1과 같은 예전 그림이 나옵니다.
- **6WB인데 6WA 방식으로 그리는 계기판.** F30 일부 6WB처럼 221×158 그림판이 없는 계기판은 원본이 6WA 방식으로 바꿔 그립니다 (ghackt 이슈 #13). 이 경우도 위와 같이 예전 그림입니다. 로그에 `cluster layout 6WA after all`이 찍힙니다.
- **9차선 이상.** 차선 정보는 8개까지만 그립니다.

6WA·MINI에서도 단속카메라 경고 우선은 위의 v1.3 방식으로 적용됩니다 (확인하지 않음).

로그에서 어느 쪽인지 확인하는 명령 (헤드유닛 SSH, CarPlay로 길 안내를 한 번 시작한 뒤):

```sh
grep -e "personal build" -e "v1.3:" -e "cluster layout" /var/iap/rghook.log
```

문제를 알려 주실 때는 이 결과와 `/var/iap/rghook.log` 파일을 함께 보내 주십시오.

## 아직 안 되는 것

- HUD의 차선 정보 줄 칸은 화면에 나오지 않습니다. v1.2부터 차선 정보를 그림 칸 안에 함께 그립니다 (아래 [HUD 차선 정보](#hud-차선-정보-확인한-것과-남은-것)).
- CarPlay는 단속카메라 정보를 차로 보내지 않습니다. 카메라 경고는 순정 내비의 것을 그대로 씁니다.

## HUD 차선 정보: 확인한 것과 남은 것

해결 방법을 아시는 분은 이슈나 PR로 알려 주십시오.

**목표**

순정 내비는 카메라 경고 때 HUD 그림 칸 바로 아래에 차선 정보 띠를 띄웁니다 (위 사진, 노란 테두리). 이 자리에 CarPlay 차선 정보를 그리는 것이 목표입니다 (아래, 합성 이미지).

![순정 내비가 HUD에 띄운 차선 정보](docs/design/hud-lanes-stock.jpg)

![목표: 같은 자리에 CarPlay 차선 정보 (합성 이미지)](docs/design/hud-lanes-goal.jpg)

**지금 상태**

- 계기판: 차선 정보를 6WB의 차선 정보 줄 칸(35, 36번, 283×40)에 그리면 화면 맨 아래에 나옵니다. 다만 이 줄의 위쪽이 계기판 배경의 그라데이션으로 흐려져, 화살표 머리와 회색(가지 않는 차선) 화살표가 잘 보이지 않습니다 (Comfort 야간에서 특히).
- HUD: 같은 차선 정보 칸(35, 36번)에 그려도 아무것도 보이지 않습니다.
- 그래서 v1.2부터 계기판과 HUD 모두 차선 정보를 길 안내 그림 칸(31, 32번) 안에 길 안내 화살표와 함께 그립니다. 화살표는 위쪽, 차선 정보는 아래쪽입니다. HUD 그림 칸이 120×72로 작아서 차선 정보가 작게 나옵니다(5차선까지 한 칸 22, 8차선이면 15).

**확인한 것** (칸 번호는 10진수, 82/00 = 계기판, 82/02 = HUD)

- HUD(82/02)는 크기 질문(C04)에 42칸이 답합니다. 차선 정보 칸 35, 36번은 184×17이고, 가로 띠 모양 칸도 있습니다 (9, 10: 184×17 / 2, 24, 25: 250×27 / 39, 40: 250×31).
- v0.9–v1.1은 HUD의 35, 36번에 차선 정보를 그렸습니다. 거절 응답은 없었지만 화면에는 나오지 않았습니다.
- 크기를 답한 HUD 42칸 전부에 테두리와 네모를 그리고 보이게(204) 켜 보았습니다. 보인 것은 그림 칸(31–34번, 120×72)과 세로 막대(14×54)뿐이었습니다.
- 순정 내비는 카메라 경고 때 HUD 그림 칸 바로 아래에 원근감 있는 차선 정보 띠를 띄웁니다. 그러니 HUD에 차선 정보 자리 자체는 있습니다.
- 우리 로그에는 순정 내비가 보낸 호출에 대한 HUD의 답장만 잡힙니다. 순정이 35, 36번에 그린 흔적은 없었습니다. 순정이 경고 시작 때 HUD로 보내는 것은 C07 `00 26 00 17 02`(38번 판, 23번 패널, 값 2) 정도입니다.
- 순정이 계기판에 그릴 때도 답장으로 잡힌 것은 글자(26–28, 41–43번)와 거리 막대(53번)뿐이었습니다. 순정의 화살표와 차선 정보 그림이 어떤 호출로 그려지는지는 모릅니다.

**아직 해 보지 않은 것**

- HUD에서 큰 판(1, 16, 19, 20, 38, 44, 45번)을 보이게 켠 뒤 차선 정보 칸이 나타나는지
- C07로 38번 판 위의 다른 패널을 앞으로 꺼내 보기
- 순정 내비가 쓰는 칸을 지워 보아 순정 차선 정보 띠가 어느 칸인지 가리기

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
| `hud_log_mb` | 20 | 세션당 로그 최대 크기(MB). v1.3부터 남은 공간의 절반을 넘지 않음 |
| `hud_lane_row` | 0 | 1이면 계기판 차선 정보를 그림 칸이 아니라 차선 정보 줄 칸에 그림 (HUD는 그대로 그림 칸) |
| `hud_art_big` | 0 | 1이면 차선 정보가 없을 때 화살표를 그림 칸 가득 그림 |
| `hud_art` | 1 | 0이면 예전 그림 (새 그림이 이상할 때 비교용, v1.3) |
| `hud_box_1` | 자동 | 계기판 그림 상자 "x0 y0 x1 y1". 없으면 그림판 안의 가장 큰 정사각형, 그림판보다 크면 안으로 줄임 (v1.3) |
| `hud_box_2` | 자동 | HUD 그림 상자 "x0 y0 x1 y1". 없으면 HUD가 답한 크기에 맞춤. `full`이면 계기판과 같은 좌표 |
| `hud_linewidth` | 3 | 예전 그림의 테두리 두께 (1.5.1부터 3). 6WB의 새 그림은 테두리가 없어서 효과 없음 |
| `hud_log_other` | 1 | 82번 외 기록. 0 안 함, 2 전부 |
| `debug_log` | 없음 | 파일이 있으면 아이폰 신호를 전부 기록 |

### 없앤 스위치

파일이 남아 있어도 읽지 않거나, 읽어도 무시합니다. 지우지 않아도 됩니다.

| 파일 | 없앤 버전 | 이유 |
| --- | --- | --- |
| `hud_fill` | v1.3 (메뉴는 v1.1) | 진행 채우기 효과. 켜져 있으면 새 그림이 꺼졌음. 메뉴에서 뺀 기능이라 무시 |
| `hud_blink` | v1.3 (메뉴는 v1.1) | 깜빡임 효과. 이유는 `hud_fill`과 같음 |
| `hud_colour` | v1.3 (메뉴는 v1.1) | 위 두 효과의 색. 효과가 없어서 쓰이지 않음 |
| `hud_convex` | v1.3 | 그림을 볼록한 조각으로 나눠 보냄. 새 그림은 오목한 모양이 있어서, 켜져 있으면 새 그림이 꺼졌음 |
| `hud_lane_swap` | v1.2 | `hud_lane_row`가 대신함 |
| `hud_lane_box_1`, `hud_lane_box_2` | v1.2 | 차선 정보를 그림 칸 안에 그리면서 필요 없어짐 |
| `hud_outline` | v1.2 | 테두리 없이 채우기만으로 확정 |
| `hud_log_all` | v1.2 | 로그를 항상 자세히 남김 |
| `hud_log_after`, `hud_log_lines` | v1.2 | `hud_log_mb`가 대신함 |
| `hud_panel_fix` | v1.2 | 동작은 항상 켜짐으로 고정 (경고 뒤 HUD 패널 되살리기) |
| `hud_hide_marker` | v1.2 | 동작은 항상 켜짐으로 고정 (순정 차 위치 표시 숨김) |


## 저장소 구성

- `src/`, `tools/`, `tests/`, `build.sh`, `carplay-advanced.sh`: 원본 1.5.0의 소스에 이 수정판의 변경을 더한 것. 바뀐 파일은 `src/hud.h`, `src/hudshapes.h`, `src/rghook.c`, `src/cpm.cpp`, `src/texts.py`, `plugin/CarPlayMenu.xml`, `build.sh`, `carplay-advanced.sh`(버전 표시만)이고, 새 그림은 `src/hudart.h`(`tools/hud_art.py`가 `tools/art`의 그림 코드로 만듦)입니다.
- `plugin/`: 빌드한 설치 파일.
- `docs/upstream/`: 원본 1.5.0의 README와 변경 기록, 그대로.
- 커밋은 원본 1.5.0에서 시작해 버전마다 하나씩이고, 버전마다 태그(`v0.4` … `v1.3`)가 있습니다. v0.3은 `release-v0.3` 가지에 있습니다.

## 라이선스

원본과 같은 **PolyForm Noncommercial License 1.0.0**입니다. 비상업 목적으로만 쓸 수 있습니다. [LICENSE](LICENSE)와 [NOTICE](NOTICE)를 함께 보십시오. BMW, Apple, 네이버와는 관계가 없습니다.

---

<a id="english"></a>

## English

A personal build of **CarPlay Advanced** for the BMW NBT EVO iDrive 6 with the **6WB cluster and the windscreen HUD**, based on [nbtevo-carplay-advanced](https://github.com/st1ng/nbtevo-carplay-advanced) 1.5.0 as released by ghackt.

**Upstream versions in this build.** ghackt 1.5.0 (the base, since v0.1) and 1.5.1 (since v1.3: outline width 6 -> 3 and the old lane strip's arrows 26 -> 30 wide; on a 6WB the new pictures have no outlines and size their lanes themselves, so this only changes the old pictures). A ghackt version not listed is not in yet. ghackt's installer app installs ghackt's build, not this one.

**Why.** In Korea the built-in navigation shows speed-camera warnings on the HUD (a distance bar and a speed-limit text). With CarPlay directions on the HUD at the same time, the two kept overwriting each other. This build lets the camera warning win on the HUD: while the warning is up, the CarPlay texts and pictures are held back there (the cluster keeps showing CarPlay since v1.1), and they are drawn again once the warning is over and the built-in navigation has stopped writing or the car has gone 100 m.

**Also changed.** Since v1.2 the lane guidance goes into the picture box under the turn arrow, on the cluster and the HUD alike (the arrow keeps its size and place; `hud_lane_row` 1 puts the cluster's lanes in its lane row as before); shapes are filled without outlines; v1.1 redraws the 54 turn pictures and 35 lane arrows after Naver Map's proportions, sent at the cluster's own pixels (since v1.3 on every 6WB by default: the box is found by itself without `hud_box_1` and kept inside the plane, `hud_box_2` "full" and left-hand traffic (mirrored U-turns, roundabouts and ramps; exit numbers and lane order not mirrored) get them too, the removed `hud_fill`, `hud_blink` and `hud_convex` files are ignored, a cluster or HUD refusing them gets the old pictures for the session, an unknown lane kind is drawn as a plain grey lane, and the log says which pictures are used and why; the log keeps to half the free space); the log has timestamps, the screen each call went to, every byte and the reason a warning ended, and the two previous logs are kept; the HUD effects menu holds the two debug logs only, and Restart CarPlay is back in the menu (v1.2).

**Tested on one car only**: BMW F33 LCI, iDrive 6, 6WB + HUD, Korea, Naver Map over CarPlay. Nothing else has been tried. Use it on your own car, at your own risk, with no warranty.

**Clusters without the new pictures.** A 6WB draws on its 221 x 158 plane (cells 31/32) at the cluster's own pixels, so the new pictures go there in 1/16 units. The 6WA and the MINI draw on a smaller picture (cells 5/6, e.g. 120 x 72, 126 x 77) by scaling the old drawings' points, another path, which the new pictures are not wired into: there is no car to test it on, and a wrong picture could not be checked. They keep the old pictures, as upstream 1.5.1; so does a 6WB without the plane that upstream draws in the 6WA way (ghackt issue #13, `cluster layout 6WA after all` in the log). Up to 8 lanes are drawn. On a car with one terminal only (a 6WA, a MINI, a 6WB without its HUD) the camera warning holds the whole CarPlay drawing until it is over (as up to v1.0), since there are no HUD copies to hold; untried on a 6WA, and only where its navigation answers the distance bar (227) as the 6WB's does (the MINI F54 has no bar). To see which pictures a car uses: `grep -e "personal build" -e "v1.3:" -e "cluster layout" /var/iap/rghook.log`; please send that and the log with a report.

**Removed switches** (ignored when the file is still there): `hud_fill`, `hud_blink`, `hud_colour`, `hud_convex` (v1.3: they kept the new pictures off), `hud_lane_swap`, `hud_lane_box_1/2`, `hud_outline`, `hud_log_all`, `hud_log_after`, `hud_log_lines`, `hud_panel_fix`, `hud_hide_marker` (v1.2). New: `hud_art` 0 (the old pictures, for comparing).

**Pictures.** Old (v1.0, left) and new (v1.1, right), the same on the cluster and the HUD: [turn pictures](docs/design/compare-turn-by-turn-v1.0-v1.1.png), [lane arrows](docs/design/compare-lanes-v1.0-v1.1.png).

**Not working yet.** The HUD's own lane row never shows. In the cluster the lanes show in the 6WB lane row (cells 35/36, 283 x 40), but the row's top fades into the cluster's background gradient, so arrow heads and the grey lanes are hard to see; v1.2 therefore draws the lanes inside the picture box (cells 31/32) under the turn arrow, on the cluster and the HUD alike (small on the HUD's 120 x 72). What was tried on the HUD (82/02): it answers C04 for 42 cells, the lane cells 35/36 are 184 x 17; drawing lanes there (v0.9 to v1.1) is accepted but nothing shows; framing all 42 cells and showing them (204) shows only the picture cells 31-34 (120 x 72) and the vertical bar (14 x 54). The built-in navigation does show a perspective lane band under the HUD picture during a camera warning, so the place exists; in our logs (answers only) it never draws into 35/36, and it sends C07 `00 26 00 17 02` to the HUD when a warning starts. Not tried yet: showing the HUD's large cells (1, 16, 19, 20, 38, 44, 45), C07 with other panels. The goal: CarPlay's lanes where the built-in navigation puts its own lane band on the HUD ([the built-in band](docs/design/hud-lanes-stock.jpg), [the goal, a composite](docs/design/hud-lanes-goal.jpg)). If you know how to put lanes there, please open an issue or a PR. CarPlay sends no speed-camera data to the car, so the warning itself is still the built-in navigation's.

**Install.** Unzip a release and run the installer, either from a computer (Mac, Linux) connected to the car or from a USB stick with an SSH app on a phone; both ways are in [docs/install/INSTALL.md](docs/install/INSTALL.md#english). The installer itself is described in the [upstream README](docs/upstream/README-1.5.0.md). To go back, install upstream 1.5.0 or an earlier release the same way.

**History.** One commit and one tag per version (`v0.4` … `v1.3`; v0.3 on the branch `release-v0.3`), starting from unchanged upstream 1.5.0. Details: [CHANGELOG.en.md](CHANGELOG.en.md) (Korean: [CHANGELOG.md](CHANGELOG.md)).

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
