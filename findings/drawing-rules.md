# 그리기 규칙 (AddPolygon 0x21D)

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD · 시험: 2026-12-03–2026-12-07 (화소 시험, 자 시험, 차선 칸 시험) · [모음으로](README.md)

## 채우기

- **다각형 가장자리 화소까지 칠합니다.** 꼭짓점이 x 10과 x 11이면 2 px 폭으로 칠해집니다. **확인**
- 그래서 화소 단위로 그린 그림은 꼭짓점을 화소 가장자리가 아니라 **칠할 화소 위에** 두면 그대로 나옵니다(이 수정판의 `src/hudartpx.h`).
- 오목한 다각형(꺾인 화살표, 고리 반쪽)도 깨끗하게 칠합니다. 이 수정판은 한 도형에 96점까지 보냅니다. **확인**
- 넓이 0 도형(한 줄짜리 선): 그림 칸 화소 시험(v1.6.02)에서는 칠해졌지만, 차선 칸 시험(v1.7.02)에서는 1 px 선이 보이지 않았습니다. 3 px 폭은 보였습니다. 가는 선은 2 px 이상으로 그리는 것이 안전합니다.
- 테두리(선 굵기 `219`)는 6WB에서 효과가 없었습니다. 채우기만 씁니다.
- HUD 화소는 가로세로 1:1입니다(HUD 그림 칸 72×72 정사각형 확인).

## 칸 경계와 좌표

- **알려진 칸 크기 밖에는 아무것도 보이지 않습니다.** 칸보다 크게 그리면 칸 경계에서 잘립니다(칸 너비 +40, 높이를 넘게 그려 본 자 시험). **확인**
- **음수 좌표도 받습니다.** −3…0에서 시작한 막대가 오류 없이 그려지고 경계에서 잘립니다. **확인**
- 예외: HUD 차선 칸(35, 36)은 그림 칸 아래로 이어지는 좌표(y 73–89)를 씁니다. [lane-cells.md](lane-cells.md)
- 자 시험에서 x 0의 긴 눈금(x 0–1)은 그림 칸, 차선 칸 모두 보이지 않았습니다(원인 모름).

## 덮어 그리기

- **같은 항목 번호로 다시 보내면 바꿔치기가 아니라 겹쳐 그려집니다.** 다시 그리려면 먼저 칸을 비웁니다(`220` RemoveAll). **확인**
- 그림 칸 두 장(31, 32)을 번갈아 쓰면(숨은 칸에 그리고 `20e`로 바꾸기) 그리는 과정이 보이지 않습니다.

## 계기판 차선 줄 맨 윗줄에서 끝이 빠짐

- 계기판 차선 줄(283×40)에서 **비스듬한 변이 맨 윗줄(y 0)에 닿으면 위 2–3줄이 칠해지지 않아** 화살표 끝이 뭉툭해집니다. **확인**
- 같은 도형을 3줄 내리면 뾰족하게 나옵니다. y 0에서 시작하는 **가로·세로 변만 있는 계단 도형**은 0줄부터 칠해집니다. 그래서 칸이 가리는 것도, 번짐도 아닙니다(원인은 모름, 추측: 계기판의 채우기 방식).
- 고친 방법: y 0에 닿는 화살촉마다 위 2–3줄을 같은 색 계단 도형으로 덧그립니다(2줄만으로 뾰족해짐 확인).
- HUD 차선 칸(y 73부터)과 그림 칸의 큰 화살표(끝 y 2)는 문제가 없었습니다.

## 칸 켜고 끄기

- 판 23(0x17)이 숨겨져 있으면(길 안내 시작 전) 칸에 그려도 답만 오고 보이지 않습니다. 시험할 때는 판 23을 먼저 켭니다. **확인**
- 계기판 차선 줄은 켜고 끄는 순서에 따라 흐려집니다. [lane-cells.md](lane-cells.md)

---

<a id="english"></a>

## English

# Drawing rules (AddPolygon 0x21D)

Car: BMW F33 LCI, 6WB + HUD · tests 2026-12-03 to 2026-12-07 (pixel tests, ruler tests, lane cell tests) · [index](README.md#english)

### Fill

- **A polygon's edge pixels are filled.** Corners at x 10 and x 11 fill 2 px. **seen**
- So a pixel drawing comes out exact with its corners **on the pixels to fill**, not on pixel edges (this build's `src/hudartpx.h`).
- Concave polygons (bent arrows, half rings) fill cleanly; this build sends up to 96 points a polygon. **seen**
- Zero-area shapes (a one-pixel line): filled in the picture cell's pixel test (v1.6.02), but a 1 px line did not show in the lane cell test (v1.7.02), where 3 px did. Draw thin lines 2 px or wider to be safe.
- Outlines (line width `219`) had no effect on the 6WB; fill only.
- HUD pixels are square (the HUD picture's 72 x 72 square checked).

### Cell edges and coordinates

- **Nothing shows outside a cell's known size**; drawing larger is cut at the cell's edge (ruler tests drawn 40 wider and taller than the cell). **seen**
- **Negative coordinates are taken**: bars starting at -3 to 0 draw without errors and are cut at the edge. **seen**
- The exception: the HUD lane cell (35/36) uses coordinates continuing below the picture cell (y 73-89). [lane-cells.md](lane-cells.md#english)
- In the ruler tests the long tick at x 0 (x 0-1) showed in neither the picture nor the lane cell (cause unknown).

### Drawing over

- **The same item number sent again draws over, it does not replace.** Empty the cell first (`220` RemoveAll) to redraw. **seen**
- With the two picture cells (31, 32) used in turn (draw the hidden one, swap with `20e`), the drawing is never seen half done.

### The cluster's lane row: tips missing at the top row

- In the cluster's lane row (283 x 40) **a slanted edge touching the top row (y 0) leaves its top 2-3 rows unfilled**, so arrow tips come out blunt. **seen**
- The same shape 3 rows lower is sharp, and a **staircase of only horizontal and vertical edges** from y 0 fills from row 0, so it is neither the cell covering it nor blur (cause unknown; guess: the cluster's fill).
- The fix: every head touching y 0 gets its top 2-3 rows drawn over with a staircase of the same colour (2 rows were enough to make it sharp).
- The HUD lane cell (from y 73) and the large arrows in the picture cell (tip at y 2) were fine.

### Showing and hiding

- With frame 23 (0x17) hidden (before guidance starts), cells answer but show nothing: show frame 23 first in tests. **seen**
- The cluster's lane row dims depending on the order of show and hide: [lane-cells.md](lane-cells.md#english)
