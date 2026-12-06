# HUD 차선 안내 칸 분석: 왜 CarPlay 차선을 그 자리에 그릴 수 없는가

English: [below](#english)

대상 차량: BMW F33 LCI (iDrive 6, 6WB 디지털 계기판 + HUD)
작성: PirouetteFlip · 최종 정리: 2026-12-01
상태: **보류**. 지금 쓰는 방법으로는 할 수 없다는 결론이고, 다른 방법은 아직 찾는 중입니다.

> **2026-12-06 고침: HUD 차선 안내 칸에 그릴 수 있습니다.** 예전 시험은 칸 자기 좌표(y 0–16)에 그려서 안 보였던 것입니다. 이 칸은 그림 칸(120×72) 아래로 이어지는 좌표를 씁니다. 아래 [2026-12-06 시험](#2026-12-06-시험-v1702)을 보십시오. 아래 본문의 "그릴 수 없다"는 결론은 이 시험 전의 기록입니다.

## 한눈에 보기

- **하고 싶었던 것**: 순정 내비는 HUD의 길 안내 그림 바로 아래, 가로로 긴 **차선 안내 칸**에 차선 정보를 띄웁니다. 그 자리에 CarPlay(네이버지도 등)의 차선 정보를 띄우고 싶었습니다.
- **알아낸 것**: 그 자리는 찾았습니다. 하지만 이 수정판이 그 자리에 그림을 보내면, HUD는 "받았다"고 답만 하고 화면에는 아무것도 나오지 않습니다.
- **이유(추정)**: 순정 내비도 그 칸에 직접 그리지 않습니다. 계기판이 다른 경로로 차선 정보를 받아 스스로 그리는 것으로 보입니다. 그래서 바깥에서 그림을 보내는 방식으로는 그 자리에 그릴 수 없습니다.
- **그래서 지금은**: HUD에서는 차선을 길 안내 화살표 바로 밑에 함께 그립니다 (v1.5).

![순정 내비가 HUD의 차선 안내 칸에 띄운 차선 정보 (노란 테두리)](design/hud-lanes-stock.jpg)

![하고 싶었던 것: 같은 자리에 CarPlay 차선 정보 (합성 이미지)](design/hud-lanes-goal.jpg)

## 배경: 계기판과 HUD 화면은 이렇게 그려집니다

- 헤드유닛(가운데 화면 쪽 컴퓨터)은 계기판에 "이 칸에 이런 그림을 그려라", "이 칸에 이 글자를 써라" 하는 명령을 차량 통신(MOST)으로 보냅니다.
- 계기판과 HUD 화면은 번호가 붙은 여러 **칸**으로 나뉘어 있습니다. 길 안내 그림 칸, 도로 이름 칸, 거리 칸, 차선 안내 칸 같은 식입니다.
- HUD 화면도 계기판이 만들어서 앞유리에 비춥니다. 그래서 명령은 모두 계기판으로 갑니다. 다만 계기판 화면용과 HUD 화면용 명령 창구는 따로 있습니다.
- 이 수정판(CarPlay Advanced 수정판)도 같은 방식으로 CarPlay 길 안내를 그립니다. 길 안내 화살표와 글자는 이 방식으로 계기판과 HUD 모두에 잘 나옵니다.

## 알아낸 것

**1. HUD의 차선 안내 칸은 35번·36번 칸입니다.**
순정 내비가 차선 안내 칸에 차선을 보여 줄 때 이 두 칸을 비우는 명령을 보냈더니 순정 차선이 사라졌습니다.

**2. 그 칸에 그림을 보내면 HUD는 받기만 하고 보여 주지 않습니다.**
차선 그림, 꽉 찬 네모, 32가지 색을 모두 보내 봤습니다. 순정 차선이 떠 있는 순간에 그려 보기도 했습니다. HUD는 매번 "받았다"고 답했지만, 화면에는 한 번도 나오지 않았습니다.

**3. 순정 내비도 그 칸에 그리는 명령을 보내지 않습니다.**
순정 내비로 길 안내를 받는 동안의 기록(로그)을 보면, 순정 내비가 HUD로 보낸 것은 글자(도로 이름·거리), 거리 막대, 차 위치 표시, 화면 전환 신호뿐이었습니다. 그림을 그리는 명령은 한 번도 없었습니다. 그런데도 화면에는 차선 안내 칸의 차선과 교차로 그림이 나왔습니다.

**4. 계기판 화면 쪽의 같은 칸에는 그림이 잘 나옵니다.**
계기판 아래쪽의 차선 안내 칸(계기판의 35·36번 칸)에는 이 수정판이 그린 차선이 그대로 나왔습니다 (v0.9–v1.4). HUD만 다릅니다.

**결론**: HUD 차선 안내 칸은 계기판이 다른 경로로 받은 차선 정보로 직접 그리는 자리로 보입니다. 바깥에서 비울 수는 있지만 그릴 수는 없습니다.

참고로 G 시리즈 BMW(이더넷으로 연결된 계기판)에서는 헤드유닛이 그림이 아니라 "다음 회전, 차선" 같은 **안내 정보**를 보내고, 그림은 계기판이 직접 그린다는 것이 알려져 있습니다 ([andytrofimov/bmw-idrive6-carplay-hud](https://github.com/andytrofimov/bmw-idrive6-carplay-hud)). F 시리즈 HUD의 차선 안내 칸도 같은 구조일 가능성이 큽니다.

## 지금 이 수정판이 하는 것

HUD에서는 차선을 **길 안내 화살표 바로 밑, 같은 그림 칸 안**에 그립니다. 이 칸은 화면에 확실히 나오는 칸입니다. 계기판도 같은 방식입니다 (v1.5).

## 해 본 시험 전체

| # | 시험 | 버전 | 결과 |
| --- | --- | --- | --- |
| 1 | HUD 차선 안내 칸(35·36번)에 CarPlay 차선 그리기 | v0.9–v1.1 | HUD는 받았다고 답함. 화면에 안 나옴 |
| 2 | HUD 차선 안내 칸에 꽉 찬 네모 그리기 | v0.9–v1.0 | 안 나옴 |
| 3 | HUD 차선 안내 칸에 32가지 색을 모두 칠하기 | v1.5 시험 버전 | 안 나옴 |
| 4 | HUD의 모든 칸(42개)에 테두리를 그리고 보이게 켜기 | v1.1 | 길 안내 그림 칸과 거리 막대만 보임. 차선 안내 칸은 안 보임 |
| 5 | 숨어 있는 큰 판(여러 칸을 담는 묶음)을 보이게 켜기 | v1.4 | 변화 없음 |
| 6 | 화면 전환 신호 보내기 (순정 내비가 쓰는 것과 비슷한 값) | v1.4 | 변화 없음 |
| 7 | 화면 전환 신호 보내기 (순정 내비가 쓰는 값 그대로) | v1.5 시험 버전 | 변화 없음 |
| 8 | 순정 차선이 떠 있을 때 HUD 차선 안내 칸 비우기 | v1.5 시험 버전 | **순정 차선이 사라짐** → 이 칸이 차선 안내 칸 (v1.4 때 한 같은 시험은 비우기 기능이 고장 나 있어 무효) |
| 9 | 순정 내비 길 안내·단속카메라 경고 중 기록 살펴보기 | v0.7–v1.5 | 순정 내비가 HUD로 보낸 것은 글자, 거리 막대, 차 위치 표시, 화면 전환 신호뿐. **그림 명령 없음** |
| 10 | 계기판 차선 안내 칸(계기판 35·36번)에 CarPlay 차선 그리기 | v0.9–v1.4 | **잘 나옴**. 다만 위쪽이 계기판 효과로 흐려져서 v1.5에서는 화살표 밑으로 옮김 |
| 11 | 순정 차선이 떠 있을 때 HUD 차선 안내 칸을 비우고 바로 CarPlay 차선 그리기 | v1.5 시험 버전 | 순정 차선은 사라짐. **CarPlay 차선은 안 나옴** |

## 2026-12-06 시험 (v1.7.02)

차선 표시에 성공한 다른 사용자의 자료(y 74–89에 그리고 35·36번과 판 23을 켬)를 보고, 주차 중·길 안내 없이 시험했습니다.

- **HUD 35·36번 칸은 y 74–89에 그리면 보입니다.** 보이는 범위는 대략 y 73–89(17줄)와 x 0–183으로, 칸 크기 답 184×17과 맞습니다. y 0–16은 안 보입니다.
- 35·36번은 같은 자리이고 둘 다 켜면 둘 다 보입니다. 36번에 그린 뒤 `20e`로 바꾸기도 됩니다. 30초 두어도 그대로이고, 끄면(`204` 0) 사라집니다.
- 흐려지는 부분은 없습니다. HUD 칸도, 계기판 차선 줄(283×40)도 위아래 고르게 보입니다.
- 폭 1 px(넓이 0)의 선은 안 보이고, 3 px는 보입니다.
- 색은 [design/colours-6wb.png](design/colours-6wb.png)의 표와 같습니다.
- 다음 시험(v1.7.04): 차선 칸과 그림 칸의 가로 위치 맞추기.

## 아직 남은 방법

1. **계기판이 차선 정보를 받는 경로 찾기.** 순정 내비가 계기판에 차선 정보를 보내는 통로를 찾는 것입니다. 순정 내비로 안내를 받으면서 차선이 나오는 교차로를 지난 기록이 있어야 확인할 수 있습니다. 후보는 아래 "개발자용 자세한 내용"에 적어 두었습니다.
2. **경로를 찾으면 그 정보를 직접 보내 보기.** 순정 내비인 척하는 방식이라 계기판이 받아 줄지 모르고, 순정 내비와 부딪칠 위험이 있습니다.
3. **아시는 분의 도움.** F 시리즈 계기판이나 순정 내비 통신을 아시는 분은 [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)로 알려 주십시오.

<details><summary>개발자용 자세한 내용</summary>

### 용어와 표기

- **82/00** = 계기판 화면용 HUDTerminal, **82/02** = HUD 화면용 HUDTerminal (MOST 기능 블록 0x82의 두 인스턴스).
- 칸 번호는 10진수, 기능 번호는 16진수입니다. 예: 칸 35 = 0x23.
- 기능 번호: `220` 칸 비우기(RemoveAll), `21b` 색 고르기(SetFillColor), `21d` 다각형(AddPolygon), `204` 보이기/숨기기(SetVisibility), `20e` 두 장 바꾸기, `210` 글자, `227` 거리 막대 값, `c04` 칸 크기 묻기, `c06` 차 위치 표시 옮기기, `c07` 화면 전환 신호(안내 애니메이션 단계로 추정).
- 로그의 `HUD seen 0101>200d …` 줄은 칸이 바뀔 때 계기판(장치 0101)이 순정 내비(장치 200d)에게 보내는 알림입니다. 이 수정판의 명령이든 순정 내비의 명령이든 똑같이 알림이 갑니다. 순정 내비의 명령은 이 알림으로만 보이고, 명령 자체는 보이지 않습니다.

### 시험별 명령

| # | 보낸 것 |
| --- | --- |
| 1 | 82/02 칸 35·36에 `220`, `21b`, `21d`, `204` |
| 2 | 82/02 칸 35, 36에 꽉 찬 사각형 + `20e` |
| 3 | 82/02 칸 35·36에 색 0–31로 사각형 32개 |
| 4 | 82/02의 `c04` 답이 온 42칸 전부에 테두리 + `204` |
| 5 | 82/02 칸 1, 16, 19, 20, 38, 44, 45에 `204 … 01` |
| 6 | `c07 00 26 00 23 02` |
| 7 | `c07 00 26 00 17 02` (순정 내비가 카메라 경고 때 보내는 값) |
| 8 | 82/02 칸 35·36에 `220` |
| 11 | 82/02 칸 35·36에 `220` 뒤 바로 `21b`, `21d`, `204` |

### 순정 내비가 만드는 칸 구성 (계기판 82/00, 2026-12-01 로그)

순정 내비는 HMI가 시작될 때 판(frame) 3개를 만들고 그 안에 칸을 넣습니다. 칸 종류는 `22b` 알림의 마지막 값입니다 (03·05·02 글자, 04 그림, 10 움직이는 표시, 06 막대).

| 판 | 칸 |
| --- | --- |
| 23 (이 수정판이 쓰는 판) | 26 도로명, 27 거리, 28 단위 (글자) · 24, 25, 29–36 (그림) · 37 (차 위치 표시) · 53 (거리 막대) |
| 38 | 41, 42, 43 (글자) · 39, 40, 44, 45 (그림) · 46 (표시) · 54 (막대) |
| 47 | 48–51 (그림) · 52 (표시) · 55 (막대) |

- HUD(82/02)에서 순정 내비가 칸을 만드는 과정은 로그에 한 번도 잡히지 않았습니다. 같은 번호를 쓰는 것은 크기 답과 그리기 결과로 확인했습니다.
- 단속카메라 경고 때 순정 내비는 HUD 판 38의 글자 칸(41–43)에도 씁니다.
- 순정 내비가 주행 중에 이 구성을 지우고 다시 만드는 일이 있습니다 (2026-12-01, 순정 내비 업데이트 중).

### 칸 크기 (`c04` 답, 이 차)

| 칸 | 계기판 82/00 | HUD 82/02 |
| --- | --- | --- |
| 31–34 (길 안내 그림, 두 장씩) | 221×158 | 120×72 |
| 35, 36 (차선 안내 칸) | 283×40 | 184×17 |
| 29, 30 | 145×44 | 화면에 안 나옴 |
| 47–52 | 412×329 | – |
| 거리 막대 | 28×113 (53번 유력) | 14×54 |

- HUD는 `c04`에 42칸이 답합니다.
- 다른 F31에서 잰 HUD 전체 틀은 250×116입니다. 표지 줄 27 + 그림 72 + 차선 안내 칸 17 = 116이어서 위에서부터 빈틈없이 쌓인 배치로 보입니다. 이 차에서 직접 잰 값은 아닙니다.
- 다른 6WA 차의 기록(NBT-AAD)에서도 차선 안내 칸은 184×17이었습니다.

### 차선 정보 경로 후보 (순정 내비 기능 블록 0x52)

이 수정판의 MOST 클라이언트에 보이는 52번 메시지입니다.

- 확인한 것: `243` 차 위치(GPS), `c18` 위성 목록으로 보이는 값(12칸 × 3바이트, 1초마다 바뀜, 차선 모양 아님), `c53`·`cf9`·`ca6`·`27b` 장소·도로 글자, `467`·`d10` 목적지까지 남은 거리 요약으로 보이는 값(장치 204f 앞).
- 후보 (모양만 보고 고름, 확인 안 됨): `ce6`·`ce7`(20바이트), `d85`(36바이트). 안내가 없을 때는 `ff`(없음)가 줄지어 있습니다.
- 한계: 이 클라이언트는 계기판(장치 0101) 앞으로 가는 메시지를 볼 수 없습니다. 경로가 그쪽이면 로그로는 잡히지 않습니다.

### 관련 기록

- ghackt 설치 프로그램: 칸 이름(`Guiding_Arrow_11_1` 등)으로 번호를 찾는 방법은 계기판에 그런 기능이 없어 빠졌습니다 (PR #17). F30에서는 계기판이 14×54 거리 막대를 스스로 그려서 `hud_hide` 스위치가 생겼습니다 (PR #13).
- ghackt 설치 프로그램의 `kombi.h`: G 시리즈 이더넷 계기판에 안내 정보를 보내는 방식.
- HUD 없는 다른 차(F35)에서는 순정 내비가 계기판 35번 칸을 직접 쓴 기록이 있습니다. HUD가 있는 차와 구성이 다를 수 있습니다.
- 색 번호: [design/colours.md](design/colours.md). HUD는 검정(7, 9번)을 표시하지 못합니다.

</details>

---

## English

# HUD lane guidance cell: why CarPlay's lanes cannot be drawn there

Car: BMW F33 LCI (iDrive 6, 6WB digital cluster + HUD)
By PirouetteFlip · last compiled 2026-12-01
Status: **on hold**. Not possible with the method this build uses; other ways are still open.

## At a glance

- **The goal**: the built-in navigation shows lanes in a long horizontal **lane guidance cell** right under its turn picture on the HUD. We wanted CarPlay's lanes (Naver Map and others) in that place.
- **What we found**: the place was found, but when this build draws there, the HUD only answers "received" and shows nothing.
- **Why (likely)**: the built-in navigation does not draw into that cell either. The cluster seems to draw it itself from lane data that reaches it another way, so it cannot be drawn on from outside.
- **So for now**: on the HUD the lanes are drawn right under the turn arrow (v1.5).

## Background: how the cluster and HUD pictures are drawn

- The head unit sends the cluster commands such as "draw this picture in this cell" or "write this text in this cell" over the car's network (MOST).
- The cluster and HUD screens are split into numbered **cells**: the turn picture, the street name, the distance, the lanes and so on.
- The cluster also makes the HUD picture and projects it onto the windscreen, so every command goes to the cluster, through separate entry points for the cluster screen and the HUD screen.
- This build draws CarPlay guidance the same way, and its arrows and texts show fine on both.

## What we found

**1. The HUD's lane guidance cell is cells 35 and 36.** Emptying those two cells while the built-in navigation showed its lanes there made them vanish.

**2. What we draw there is accepted but not shown.** Lane drawings, a filled rectangle, all 32 colours, even drawing while the built-in lanes were showing: the HUD answered "received" every time and never showed any of it.

**3. The built-in navigation sends no drawing commands there either.** In logs of built-in guidance it sent the HUD only texts (street, distance), the distance bar, the car marker and a screen-change signal, never a drawing command, yet lanes in the lane guidance cell and junction pictures appeared.

**4. The same cells on the cluster screen do show our drawing.** The cluster's own lane guidance cell (its cells 35/36) showed this build's lanes (v0.9 to v1.4). Only the HUD differs.

**Conclusion**: the HUD lane guidance cell looks like a place the cluster draws itself from lane data it gets another way. It can be emptied from outside but not drawn on.

On G-series cars (Ethernet cluster) the head unit is known to send **guidance data** ("next turn, lanes") rather than pictures, and the cluster draws ([andytrofimov/bmw-idrive6-carplay-hud](https://github.com/andytrofimov/bmw-idrive6-carplay-hud)). The F-series HUD lane guidance cell is likely filled the same way.

## What this build does now

On the HUD the lanes go **right under the turn arrow, in the same picture cell**, which certainly shows. The cluster works the same way (v1.5).

## All tests

| # | Test | Version | Result |
| --- | --- | --- | --- |
| 1 | CarPlay lanes into the HUD lane guidance cell (35/36) | v0.9–v1.1 | the HUD answers "received"; nothing shows |
| 2 | A filled rectangle in the HUD lane guidance cell | v0.9–v1.0 | nothing shows |
| 3 | All 32 colours painted into the HUD lane guidance cell | v1.5 test build | nothing shows |
| 4 | A frame drawn and switched on in every HUD cell (42) | v1.1 | only the turn picture and the distance bar show; the lane guidance cell does not |
| 5 | Hidden large frames (groups of cells) switched on | v1.4 | no change |
| 6 | A screen-change signal (close to the navigation's) | v1.4 | no change |
| 7 | The screen-change signal exactly as the navigation sends it | v1.5 test build | no change |
| 8 | Emptying the HUD lane guidance cell while the built-in lanes show | v1.5 test build | **the built-in lanes vanish**: that is the lane guidance cell (the same test in v1.4 was void: emptying was broken) |
| 9 | Reading the logs during built-in guidance and camera warnings | v0.7–v1.5 | the navigation sent the HUD texts, the distance bar, the car marker and the screen-change signal only; **no drawing commands** |
| 10 | CarPlay lanes into the cluster's lane guidance cell (cluster cells 35/36) | v0.9–v1.4 | **shown**; the top fades under the cluster's effect, so v1.5 moved the lanes under the arrow |
| 11 | Emptying the HUD lane guidance cell while the built-in lanes show, then drawing CarPlay lanes at once | v1.5 test build | the built-in lanes vanish; **the CarPlay lanes do not show** |

## 2026-12-06 test (v1.7.02)

**Correction: the HUD's lane guidance cell can be drawn in.** The earlier tests drew at the cell's own y 0–16 and saw nothing; the cell takes the coordinates continuing below the picture cell (120 x 72). Following the material of another user who got lanes to show there (drawn at y 74–89, cells 35, 36 and frame 23 shown), parked and without a route:

- HUD cells 35 / 36 show what is drawn at y 74–89; seen roughly y 73–89 (17 rows) and x 0–183, as the size answer 184 x 17. y 0–16 is not seen.
- 35 and 36 share one place, both show when both are shown, `20e` swaps them; a drawing stays (30 s) and goes when hidden (`204` 0).
- No fade, on the HUD cell nor on the cluster's lane row (283 x 40).
- Lines 1 px wide (no area) are not seen, 3 px are.
- The colours are as in [design/colours-6wb.png](design/colours-6wb.png).
- Next (v1.7.04): the lane cell's position across against the picture cell.

## Ways still open

1. **Find how the lane data reaches the cluster**: needs a log of built-in guidance through a junction with lanes. Candidates are in the developer details.
2. **Once found, send that data ourselves**: this means acting as the navigation; the cluster may refuse it and it may clash with the built-in navigation.
3. **Help**: if you know the F-series cluster or the navigation's messages, please open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues).

<details><summary>Developer details</summary>

### Terms

- **82/00** = the cluster screen's HUDTerminal, **82/02** = the HUD screen's HUDTerminal (two instances of MOST function block 0x82).
- Cell numbers decimal, function numbers hex: cell 35 = 0x23.
- Functions: `220` RemoveAll, `21b` SetFillColor, `21d` AddPolygon, `204` SetVisibility, `20e` swap two buffers, `210` text, `227` distance bar value, `c04` cell size, `c06` move the car marker, `c07` screen-change signal (probably a guidance animation step).
- `HUD seen 0101>200d …` lines are notifications the cluster (device 0101) sends the built-in navigation (device 200d) whenever a cell changes, whoever changed it. The navigation's own commands are only visible through them.

### Commands per test

| # | Sent |
| --- | --- |
| 1 | `220`, `21b`, `21d`, `204` to 82/02 cells 35/36 |
| 2 | a filled rectangle in 82/02 cell 35, then 36, with `20e` |
| 3 | 32 rectangles in colours 0–31 in 82/02 cells 35/36 |
| 4 | a frame and `204` on all 42 cells answering `c04` on 82/02 |
| 5 | `204 … 01` on 82/02 cells 1, 16, 19, 20, 38, 44, 45 |
| 6 | `c07 00 26 00 23 02` |
| 7 | `c07 00 26 00 17 02` (what the navigation sends at a camera warning) |
| 8 | `220` on 82/02 cells 35/36 |
| 11 | `220` on 82/02 cells 35/36, then at once `21b`, `21d`, `204` |

### The navigation's cells (cluster 82/00, 2026-12-01 log)

Built when the HMI starts; the type is the last byte of the `22b` notification (03/05/02 text, 04 picture, 10 movable marker, 06 bar).

| Frame | Cells |
| --- | --- |
| 23 (used by this build) | 26 street, 27 distance, 28 unit (text) · 24, 25, 29–36 (picture) · 37 (car marker) · 53 (distance bar) |
| 38 | 41, 42, 43 (text) · 39, 40, 44, 45 (picture) · 46 (marker) · 54 (bar) |
| 47 | 48–51 (picture) · 52 (marker) · 55 (bar) |

Its set-up on the HUD (82/02) never showed in a log; the same numbers are confirmed there by size answers and drawing. During camera warnings it also writes frame 38's texts (41–43) on the HUD. It can delete and rebuild this layout while driving (2026-12-01, during a navigation update).

### Cell sizes (`c04` answers, this car)

| Cells | Cluster 82/00 | HUD 82/02 |
| --- | --- | --- |
| 31–34 (turn picture, two buffers each) | 221 x 158 | 120 x 72 |
| 35, 36 (lane guidance cell) | 283 x 40 | 184 x 17 |
| 29, 30 | 145 x 44 | never shown |
| 47–52 | 412 x 329 | – |
| distance bar | 28 x 113 (probably 53) | 14 x 54 |

The HUD answers `c04` for 42 cells. Another F31's HUD frame was 250 x 116 = 27 (sign row) + 72 (picture) + 17 (lane guidance cell), stacked without gaps (not measured on this car). A 6WA record (NBT-AAD) also had a 184 x 17 lane guidance cell.

### Lane data path candidates (navigation function block 0x52)

- Ruled out: `243` car position, `c18` what looks like a satellite list (12 x 3 bytes, changes every second, not lane-shaped), `c53`/`cf9`/`ca6`/`27b` place and street texts, `467`/`d10` what looks like a remaining-distance summary (to device 204f).
- Candidates by shape only, unconfirmed: `ce6`/`ce7` (20 bytes) and `d85` (36 bytes), rows of `ff` (none) without guidance.
- Limit: this build's MOST client cannot see messages addressed to the cluster (device 0101).

### Related

- ghackt's installer: looking cells up by name (`Guiding_Arrow_11_1` …) was dropped, the cluster has no such function (PR #17); on an F30 the cluster draws a 14 x 54 bar itself, hence `hud_hide` (PR #13); `kombi.h` sends guidance data to G-series Ethernet clusters.
- On another car without HUD (F35) the built-in navigation was recorded drawing into the cluster's cell 35 itself; cars with a HUD may differ.
- Colour numbers: [design/colours.md](design/colours.md). The HUD cannot show black (7, 9).

</details>
