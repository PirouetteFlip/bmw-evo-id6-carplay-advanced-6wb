# 찾은 것 모음 (findings)

English: [below](#english)

BMW F 시리즈 **6WB 디지털 계기판 + HUD**에 순정 내비가 아닌 프로그램으로 길 안내를 그리면서 실제 차에서 알아낸 것을 모았습니다. 비슷한 것을 만드는 분들이 처음부터 다시 시험하지 않도록 정리했습니다.

- 차: BMW F33 LCI (iDrive 6, NBT Evo, 6WB 계기판 + 앞유리 HUD), 한국
- 방법: 헤드유닛에서 MOST로 계기판의 HUDTerminal(기능 블록 0x82)에 그리기 명령을 보내고, 화면을 사진·영상으로 찍어 확인
- 표시: **확인** = 차에서 그려 보고 눈으로 본 것. **로그** = 계기판의 답이나 순정 내비의 알림으로만 본 것. **추측** = 아직 확인하지 않은 생각
- 다른 차(6WA, MINI, 다른 계기판 소프트웨어)에서는 다를 수 있습니다

| 문서 | 내용 |
| --- | --- |
| [cells-6wb.md](cells-6wb.md) | **칸 번호표**: 판(frame)별 칸 번호, 종류, 크기(계기판·HUD), 쓰임 |
| [colours.md](colours.md) | **색 번호표**: `SetFillColor` 번호가 계기판·HUD, 낮·밤에 어떤 색인지 |
| [lane-cells.md](lane-cells.md) | **차선 칸**: HUD 차선 칸에 그리는 좌표(y 73–89), 계기판 차선 줄, 두 칸 바꾸는 순서, 흐려짐, 양옆 가림 |
| [drawing-rules.md](drawing-rules.md) | **그리기 규칙**: 채우기, 칸 경계, 음수 좌표, 덮어 그리기, 맨 윗줄 끝 빠짐 |
| [camera-warning.md](camera-warning.md) | **단속카메라 경고**: 순정 경고가 HUD에 무엇을 띄우는지, 경고를 지우는 호출과 지우지 않는 방법 |
| [hud-texts.md](hud-texts.md) | **HUD 글자**: 길 이름·거리·단위 칸에 쓸 수 있는 글자와 보이는 길이(화면 폭 규칙), 기호, 거리 글자 밀림과 고치는 법(`c07`), 순정 내비가 글자 칸에 쓰는 때 |
| [distance-bar.md](distance-bar.md) | **거리 막대**: 53번 칸, 값과 범위, 순정 막대와 구분 |
| [naver-map-iap2.md](naver-map-iap2.md) | **네이버지도가 CarPlay로 보내는 것**: 경로 상태, 차선 상태, 보내지 않는 값 |
| [head-unit.md](head-unit.md) | **헤드유닛(NBT Evo)**: USB, 시계, 권한 등 만들 때 걸린 것 |

## 감사

- HUD 차선 칸에 그리는 방법(그림 칸 아래로 이어지는 좌표)은 네이버 카페 "BMW 코딩 배움터"의 **울산ll푸른산** 님이 알려 주셨습니다.
- 바탕이 된 프로그램: ghackt의 CarPlay Advanced(nbtevo-carplay-advanced), 6WB 칸 정보는 JayJay3071/nbt-android-auto, 6WA 칸 정보는 NBT-AAD의 기록을 참고했습니다.

틀린 것이나 다른 차의 결과는 [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)로 알려 주십시오.

---

<a id="english"></a>

## English

What was found in a real car while drawing route guidance from a program other than the built-in navigation on a BMW F-series **6WB digital cluster + HUD**, collected so that others building something similar do not have to test it all again.

- Car: BMW F33 LCI (iDrive 6, NBT Evo, 6WB cluster + windscreen HUD), Korea
- Method: drawing calls from the head unit over MOST to the cluster's HUDTerminal (function block 0x82), checked on photos and videos of the screens
- Marks: **seen** = drawn in the car and seen. **log** = known only from the cluster's answers or its notifications to the built-in navigation. **guess** = not checked yet
- Other cars (6WA, MINI, other cluster software) may differ

| Page | What |
| --- | --- |
| [cells-6wb.md](cells-6wb.md#english) | **Cell numbers**: per frame, kind, size (cluster and HUD), use |
| [colours.md](colours.md#english) | **Colour numbers**: what each `SetFillColor` number shows on the cluster and the HUD, by day and night |
| [lane-cells.md](lane-cells.md#english) | **Lane cells**: the HUD lane cell's coordinates (y 73-89), the cluster's lane row, the order for swapping, dimming, side masks |
| [drawing-rules.md](drawing-rules.md#english) | **Drawing rules**: fill, cell edges, negative coordinates, drawing over, the missing tip at the top row |
| [camera-warning.md](camera-warning.md#english) | **Speed-camera warnings**: what the built-in warning shows on the HUD, the call that takes it away and how not to |
| [hud-texts.md](hud-texts.md#english) | **HUD texts**: what the street, distance and unit cells take and how much shows (the width rule), symbols, the shifted distance text and its fix (`c07`), when the built-in navigation writes the text cells |
| [distance-bar.md](distance-bar.md#english) | **Distance bar**: cell 53, value and range, telling it apart from the built-in bar |
| [naver-map-iap2.md](naver-map-iap2.md#english) | **What Naver Map sends over CarPlay**: route states, lane states, values it does not send |
| [head-unit.md](head-unit.md#english) | **The head unit (NBT Evo)**: USB, clock, permissions and other things that got in the way |

## Thanks

- How to draw in the HUD's lane cell (coordinates continuing below the picture cell) was shown by **울산ll푸른산** (Naver cafe "BMW 코딩 배움터").
- Built on ghackt's CarPlay Advanced (nbtevo-carplay-advanced); the 6WB cells from JayJay3071/nbt-android-auto, the 6WA cells from NBT-AAD's records.

Corrections and other cars' results are welcome as [issues](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues).
