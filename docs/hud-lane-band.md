# HUD 차선 정보 띠 분석 (BMW F33 LCI, 6WB 계기판 + HUD)

English: [below](#english)

작성: PirouetteFlip · 정리: 2026-12-01 · 상태: **보류** (지금 방법으로는 불가, 아래 "안 해 본 것"은 열려 있음)

이 문서는 2026-11 말부터 12-01까지 차에서 한 시험과 로그 분석을 한곳에 모은 것입니다. 같은 시험을 반복하지 않도록, 그리고 다른 분이 이어서 시도할 수 있도록 남깁니다.

## 요약

- **목표**: 순정 내비는 HUD의 길 안내 그림 바로 아래에 차선 정보 띠를 띄웁니다. 이 자리에 CarPlay 차선 정보를 그리고 싶었습니다.
- **결과**: 그 띠 자리(HUD의 35·36번 칸)는 찾았습니다. 하지만 그 칸에 그린 그림은 HUD가 "받았음"이라고만 답하고 화면에는 나오지 않습니다.
- **이유(추정)**: 순정 내비도 그 띠를 그리기 호출로 그리지 않습니다. 계기판이 다른 경로로 받은 차선 정보로 띠를 직접 그리는 것으로 보입니다.
- **지금 쓰는 방법**: HUD에서는 차선을 길 안내 화살표 밑, 그림 칸(120×72) 안에 같이 그립니다 (v1.5).

![순정 내비가 HUD에 띄운 차선 정보 (노란 테두리)](design/hud-lanes-stock.jpg)

![목표였던 것: 같은 자리에 CarPlay 차선 정보 (합성 이미지)](design/hud-lanes-goal.jpg)

## 읽는 법

- **82/00** = 계기판 쪽 HUDTerminal, **82/02** = 앞유리 HUD 쪽 HUDTerminal (MOST).
- 칸(cell) 번호는 **10진수**, 기능(fkt) 번호는 16진수로 씁니다. 예: 칸 35 = 0x23.
- 쓰는 기능: `220` 칸 비우기, `21b` 색 고르기, `21d` 다각형 그리기, `204` 보이기/숨기기, `20e` 두 장 바꾸기, `210` 글자, `227` 거리 막대 값, `c04` 칸 크기 묻기, `c06` 차 위치 표시 옮기기, `c07` 순정 내비가 쓰는 화면 전환 신호(정식 이름은 안내 애니메이션 단계로 추정).
- 로그의 `HUD seen 0101>200d …` 줄은 계기판이 **순정 내비(장치 200d)에게 보내는 알림**입니다. 우리 호출이든 순정 내비 호출이든 칸이 바뀌면 순정 내비에게도 알림이 갑니다. 그래서 순정 내비의 호출은 이 알림으로만 보이고, 호출 자체는 보이지 않습니다.

## 화면 구성

### 순정 내비가 만드는 칸 (계기판 82/00, 2026-12-01 로그)

순정 내비는 HMI가 시작될 때 판(frame) 3개를 만들고 그 안에 칸을 넣습니다. 칸 종류는 `22b` 알림의 마지막 값입니다 (03·05·02 글자, 04 그림, 10 움직이는 표시, 06 막대).

| 판 | 칸 (종류) |
| --- | --- |
| 23 (우리가 쓰는 판) | 26 도로명, 27 거리, 28 단위 (글자) · 24, 25, 29–36 (그림) · 37 (차 위치 표시) · 53 (막대) |
| 38 | 41, 42, 43 (글자) · 39, 40, 44, 45 (그림) · 46 (표시) · 54 (막대) |
| 47 | 48–51 (그림) · 52 (표시) · 55 (막대) |

- 계기판 쪽에서는 35·36번이 판 23 안의 그림 칸입니다.
- HUD(82/02) 쪽에서 순정 내비가 칸을 만드는 과정은 로그에 한 번도 잡히지 않았습니다. 같은 번호를 쓰는 것은 크기 답과 그리기 결과로 확인했습니다.
- 순정 내비는 단속카메라 경고 때 HUD 판 38의 글자 칸(41–43)에도 씁니다.

### 칸 크기 (c04 답, 우리 차)

| 칸 | 계기판 82/00 | HUD 82/02 |
| --- | --- | --- |
| 31–34 (길 안내 그림, 두 장씩) | 221×158 | 120×72 |
| 35, 36 (차선 줄) | 283×40 | 184×17 |
| 29, 30 | 145×44 | (화면에 안 나옴) |
| 47–52 | 412×329 | – |
| 거리 막대 | 28×113 (53번 유력) | 14×54 |

- HUD는 c04에 42칸이 답합니다.
- 다른 F31에서 잰 HUD 전체 틀은 250×116입니다. 표지 줄 27 + 그림 72 + 차선 17 = 116이라서, 위에서부터 빈틈없이 쌓인 배치로 보입니다. 우리 차에서 직접 잰 값은 아닙니다.
- 다른 6WA 차의 기록(NBT-AAD)에서도 차선 칸은 184×17이었습니다.

## 해 본 것과 결과

| # | 시험 | 버전 | 결과 |
| --- | --- | --- | --- |
| 1 | HUD 35·36번에 CarPlay 차선 그리기 (220, 21b, 21d, 204) | v0.9–v1.1 | HUD가 전부 "받았음"(ResultAck). 화면에는 안 나옴 |
| 2 | HUD 35번, 36번에 꽉 찬 네모 (장 바꾸기 20e 포함) | v0.9–v1.0 | 둘 다 안 나옴 |
| 3 | HUD 35·36번에 색 0–31번을 모두 칠하기 | v1.5 시험 버전 | 안 나옴 |
| 4 | 칸 지도: HUD 42칸 전부에 테두리 + 보이기 | v1.1 | 보인 것은 그림 칸 31–34와 세로 막대뿐 |
| 5 | 큰 판 켜기 (칸 1, 16, 19, 20, 38, 44, 45 보이기) | v1.4 | 변화 없음 |
| 6 | 판 38 패널 꺼내기 `c07 00 26 00 23 02` | v1.4 | 변화 없음 |
| 7 | 순정 내비의 C07 흉내 `c07 00 26 00 17 02` | v1.5 시험 버전 | 차선 띠 안 나옴 |
| 8 | 순정 차선이 떠 있을 때 HUD 35·36번 비우기 | v1.5 시험 버전 | **순정 차선이 사라짐** → 이 칸이 순정 띠 자리 (v1.4 때 같은 시험은 비우기 명령 고장으로 무효) |
| 9 | 순정 내비 길 안내·카메라 경고 중 로그 | v0.7–v1.5 | 순정 내비가 HUD로 보낸 것: 글자(26–28, 41–43), 거리 막대(53), c06(37번 차 위치), c07. **다각형·비우기·장 바꾸기는 한 번도 없음** |
| 10 | 계기판 35·36번에 CarPlay 차선 그리기 | v0.9–v1.4 | **잘 나옴** (위쪽이 계기판 효과로 흐려짐). v1.5에서 시인성 때문에 그림 칸 안으로 되돌림 |
| 11 | 순정 차선 띠가 떠 있을 때 HUD 35·36번을 비우고 바로 우리 차선 그리기 | v1.5 시험 버전 | 순정 띠는 사라짐. **우리 그림은 안 나옴** |

## 결론

1. HUD 35·36번은 순정 차선 띠 자리가 맞습니다 (시험 8).
2. 하지만 순정 내비는 그 칸에 그리기 호출을 보내지 않습니다 (시험 9). 순정 HUD의 교차로 그림도 마찬가지입니다.
3. 그래서 계기판이 **MOST HUDTerminal 그리기가 아닌 다른 경로로 차선 정보를 받아** 그 칸을 직접 채우는 것으로 봅니다. 우리가 같은 칸에 보낸 그림은 받아들여지지만 화면에 오르지 않습니다 (시험 1–7). 순정 띠가 보이는 순간에 그려도 마찬가지입니다 (시험 11). 비우기는 먹히지만 그리기는 먹히지 않는 칸입니다.
4. 계기판 쪽 차선 줄(82/00의 35·36번)은 우리 그림이 그대로 나옵니다 (시험 10). HUD만 다릅니다.
5. 참고로 G 시리즈(이더넷 계기판)는 헤드유닛이 회전·차선 같은 **안내 데이터**를 계기판에 보내고 그림은 계기판이 직접 그립니다 ([andytrofimov/bmw-idrive6-carplay-hud](https://github.com/andytrofimov/bmw-idrive6-carplay-hud), ghackt 설치 프로그램의 `kombi.h`). F 시리즈 HUD의 차선 띠도 같은 구조일 가능성이 큽니다.

## 안 해 본 것 (이어서 해 볼 수 있는 것)

1. **계기판이 차선 정보를 받는 경로 찾기.** F 시리즈에서는 순정 내비 기능 블록(52번)이 후보입니다. 우리 MOST 클라이언트에 보이는 52번 메시지 가운데 확인한 것과 남은 것은 아래와 같습니다.
   - 확인: `243` 차 위치(GPS), `c18` 위성 목록으로 보이는 값(12칸 × 3바이트, 1초마다 바뀜, 차선 모양 아님), `c53`·`cf9`·`ca6`·`27b` 장소·도로 글자, `467`·`d10` 목적지까지 남은 거리 요약으로 보이는 값(장치 204f 앞).
   - 후보 (모양만 보고 고름, 확인 안 됨): `ce6`·`ce7`(20바이트), `d85`(36바이트). 안내가 없을 때는 `ff`(없음)가 줄지어 있습니다.
   - 순정 안내로 차선이 나오는 교차로를 지나는 로그에서 이 값들이 차선 수·방향에 맞춰 바뀌는지 보면 됩니다.
   - 한계: 우리 클라이언트는 계기판(장치 0101) **앞으로 가는** 메시지를 볼 수 없습니다. 경로가 그쪽이면 로그로는 안 잡힙니다.
2. **경로를 찾으면 그 메시지를 직접 보내 보기.** 순정 내비인 척하는 방식이라 계기판이 받아 줄지 모르고, 순정 내비와 충돌할 위험이 있습니다.
3. **아시는 분의 정보.** F 시리즈 계기판 펌웨어나 MOST 내비 블록을 아시는 분은 [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)로 알려 주십시오.

## 관련 기록

- ghackt 설치 프로그램의 기록: 칸 이름(`Guiding_Arrow_11_1` 등)으로 번호를 찾는 방법은 계기판에 그런 기능이 없어 빠졌습니다(PR #17). F30에서는 계기판이 14×54 거리 막대를 스스로 그려서 `hud_hide` 스위치가 생겼습니다(PR #13).
- HUD 없는 다른 차(F35)에서는 순정 내비가 계기판 35번 칸을 직접 썼다는 기록이 있습니다. HUD가 있는 차와 구성이 다를 수 있습니다.
- 색 번호: [design/colours.md](design/colours.md). HUD는 검정(7, 9번)을 표시하지 못합니다.

---

## English

# HUD lane band analysis (BMW F33 LCI, 6WB cluster + HUD)

By PirouetteFlip · compiled 2026-12-01 · status: **on hold** (not possible this way; the "not tried yet" list is open)

This collects the car tests and log analysis from late November to 2026-12-01, so the same tests are not repeated and others can carry on.

## Summary

- **Goal**: the built-in navigation shows a lane band right under its turn picture on the HUD. We wanted CarPlay's lanes there.
- **Result**: the band's place was found (HUD cells 35/36), but what we draw there is acknowledged by the HUD and never shown.
- **Why (likely)**: the built-in navigation does not draw that band with drawing calls either. The cluster seems to draw it itself from lane data that reaches it another way.
- **What this build does instead**: on the HUD the lanes are drawn under the turn arrow, inside the 120 x 72 picture (v1.5).

## Reading the notes

- **82/00** = the cluster's HUDTerminal, **82/02** = the windscreen HUD's HUDTerminal (MOST).
- Cell numbers are **decimal**, function (fkt) numbers hex: cell 35 = 0x23.
- Functions: `220` RemoveAll, `21b` SetFillColor, `21d` AddPolygon, `204` SetVisibility, `20e` swap two buffers, `210` text, `227` distance bar value, `c04` cell size, `c06` move the car marker, `c07` a screen-change call the built-in navigation sends (probably a guidance animation step).
- `HUD seen 0101>200d …` lines are **notifications the cluster sends to the built-in navigation (device 200d)** whenever a cell changes, whoever changed it. The navigation's own calls are only visible through these.

## Layout

The built-in navigation builds three frames on 82/00 when the HMI starts (2026-12-01 log; the type is the last byte of the `22b` notification: 03/05/02 text, 04 picture, 10 movable marker, 06 bar):

| Frame | Cells (type) |
| --- | --- |
| 23 (the one we use) | 26 street, 27 distance, 28 unit (text) · 24, 25, 29–36 (picture) · 37 (car marker) · 53 (bar) |
| 38 | 41, 42, 43 (text) · 39, 40, 44, 45 (picture) · 46 (marker) · 54 (bar) |
| 47 | 48–51 (picture) · 52 (marker) · 55 (bar) |

Its set-up on 82/02 was never seen in a log; the same numbers are confirmed there by size answers and drawing. During speed-camera warnings it also writes frame 38's texts (41–43) on the HUD.

Cell sizes (c04 answers, this car): pictures 31–34 are 221 x 158 on the cluster and 120 x 72 on the HUD; lane cells 35/36 are 283 x 40 and 184 x 17; 29/30 are 145 x 44 (never shown on the HUD); 47–52 are 412 x 329 on the cluster; the distance bar is 28 x 113 on the cluster (probably 53) and 14 x 54 on the HUD. The HUD answers c04 for 42 cells. Another F31's HUD frame was 250 x 116 = 27 (sign row) + 72 (picture) + 17 (lanes), stacked without gaps (not measured on this car). A 6WA record (NBT-AAD) also had 184 x 17 lane cells.

## Tests and results

| # | Test | Version | Result |
| --- | --- | --- | --- |
| 1 | CarPlay lanes into HUD cells 35/36 (220, 21b, 21d, 204) | v0.9–v1.1 | every call ResultAck, nothing shown |
| 2 | A filled rectangle in 35, then 36 (with a 20e swap) | v0.9–v1.0 | nothing shown |
| 3 | Colours 0–31 painted into 35/36 | v1.5 test build | nothing shown |
| 4 | Cell map: frame and SetVisibility on all 42 HUD cells | v1.1 | only pictures 31–34 and the vertical bar showed |
| 5 | Large frames on (cells 1, 16, 19, 20, 38, 44, 45 visible) | v1.4 | no change |
| 6 | `c07 00 26 00 23 02` (frame 38's panel forward) | v1.4 | no change |
| 7 | The navigation's own `c07 00 26 00 17 02` | v1.5 test build | no band |
| 8 | Emptying HUD cells 35/36 while the built-in lanes show | v1.5 test build | **the built-in lanes vanish**: that is the band's place (the v1.4 attempt was void: the clear command was broken) |
| 9 | Logs during built-in guidance and camera warnings | v0.7–v1.5 | the navigation sent the HUD texts (26–28, 41–43), the bar (53), c06 (car marker 37) and c07 only; **never a polygon, clear or swap** |
| 10 | CarPlay lanes into the cluster's lane cells 35/36 | v0.9–v1.4 | **shown** (the top fades under the cluster's effect); moved back into the picture in v1.5 for legibility |
| 11 | Emptying HUD cells 35/36 while the built-in band shows, then drawing our lanes there at once | v1.5 test build | the built-in band vanishes; **our drawing does not show** |

## Conclusions

1. HUD cells 35/36 are the built-in band's place (test 8).
2. The built-in navigation sends no drawing calls there (test 9), nor for its junction pictures on the HUD.
3. So the cluster appears to fill that cell itself from lane data reaching it **outside the MOST HUDTerminal drawing calls**; what we draw there is accepted but never put on screen (tests 1–7), even while the built-in band is showing (test 11). The cell can be emptied but not drawn on.
4. The cluster's own lane row shows our drawing (test 10); only the HUD differs.
5. On G-series cars (Ethernet cluster) the head unit sends **guidance data** (turns, lanes) and the cluster draws ([andytrofimov/bmw-idrive6-carplay-hud](https://github.com/andytrofimov/bmw-idrive6-carplay-hud), `kombi.h` in ghackt's installer). The F-series HUD band is likely built the same way.

## Not tried yet

1. **Finding the path the lane data takes.** On F-series cars the navigation function block (0x52) is the candidate. Seen and ruled out on our MOST client: `243` car position, `c18` what looks like a satellite list (12 x 3 bytes, changes every second, not lane-shaped), `c53`/`cf9`/`ca6`/`27b` place and street texts, `467`/`d10` what looks like a remaining-distance summary (to device 204f). Candidates by shape only, unconfirmed: `ce6`/`ce7` (20 bytes) and `d85` (36 bytes), rows of `ff` (none) without guidance. A log of built-in guidance through a junction with lanes would show whether they follow the lanes. Limit: our client cannot see messages addressed **to** the cluster (device 0101).
2. **Sending that data ourselves**, once found: it means acting as the navigation, the cluster may refuse it and it may clash with the built-in navigation.
3. **Help.** If you know the F-series cluster firmware or the MOST navigation block, please open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues).

## Related

- ghackt's installer: looking cells up by name (`Guiding_Arrow_11_1` …) was dropped, the cluster has no such function (PR #17); on an F30 the cluster draws a 14 x 54 bar itself, hence `hud_hide` (PR #13).
- On another car without HUD (F35) the built-in navigation was recorded drawing into the cluster's cell 35 itself; cars with a HUD may differ.
- Colour numbers: [design/colours.md](design/colours.md). The HUD cannot show black (7, 9).
