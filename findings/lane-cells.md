# 차선 칸 (35, 36번): HUD 차선 칸과 계기판 차선 줄

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD · 시험: 2026-12-06–2026-12-08 (주차 중 시험 영상, 운행 로그) · [모음으로](README.md)

![순정 내비가 HUD 차선 칸에 띄운 차선](../docs/design/hud-lanes-stock.jpg)

순정 내비는 HUD의 길 안내 그림 바로 아래, 가로로 긴 칸에 차선을 띄웁니다. 그 칸은 **35, 36번(0x23, 0x24)** 이고, 바깥 프로그램도 그릴 수 있습니다.

## HUD 차선 칸에 그리는 좌표 — 확인

- **칸 자기 좌표(y 0–16)가 아니라 그림 칸(120×72) 아래로 이어지는 좌표(y 73–89)에 그려야 보입니다.** y 0–16에 그리면 HUD는 받았다고 답만 하고 아무것도 보이지 않습니다. (v1.7까지는 이 때문에 "그릴 수 없는 칸"으로 알았습니다. 방법은 **울산ll푸른산** 님이 알려 주셨습니다.)
- 보이는 범위: 세로 y 73–89(17줄), 가로 x 0–183. 크기 답 184×17과 맞습니다. 경계는 ±1줄 정확도입니다.
- 35와 36은 같은 자리입니다. 둘 다 켜면 둘 다 보이고, 한쪽에 그린 뒤 `20e`로 바꾸기도 됩니다. 30초 두어도 그대로이고, 끄면(`204` 0) 사라집니다.
- 흐려지는 부분은 없습니다.

## 계기판 차선 줄 — 확인

- 크기 283×40, 좌표는 칸 자기 좌표 그대로(y 0–39). 그림 칸 바로 아래에 있습니다.

## 그림 칸과의 가로 위치 — 확인

- 차선 칸은 그림 칸 아래 **가운데**에 있습니다: 차선 칸 x = 그림 칸 x + **31**(계기판), + **32**(HUD). 차선을 화살표 아래에 세우려면 이만큼 더해서 그립니다.

![v1.8이 그리는 그림 칸과 차선 칸](../docs/design/v1.8-lanes-ko.png)

## 두 칸을 바꿔 쓰는 순서 — 확인

보이지 않는 쪽 칸에 다 그린 뒤 한 번에 바꾸면 그리는 과정이 보이지 않습니다. 순서가 중요합니다.

1. 숨은 칸을 비우고(`220`) 그립니다.
2. **숨은 칸을 켭니다**(`204` 1).
3. **그다음 보이던 칸을 끕니다**(`204` 0).

- **계기판: 36번이 켜져 있으면 그 아래 35번이 흐려집니다**(위가 더 어두운 그라데이션, 36에 그린 그림은 안 흐려짐). 36을 끈 채 35만 다시 켜도, `20e`만 보내도 다시 흐려집니다. 35에 더 그리기, 비우고 다시 그리기, 판 23 껐다 켜기로는 생기지 않습니다. 위 순서(켠 **뒤에** 끄기)로 하면 흐림이 없습니다. HUD에는 흐림이 없습니다.
- `20e`(두 칸 맞바꾸기)를 쓴 뒤에도 "새 칸 켜기 → 다른 칸 끄기"를 보내면 흐림이 없습니다.
- 추측: 36번에 계기판 자체 그림(붉은 막)이 있어서 36을 끄는 순간에만 잠깐 걷힙니다.

## 33, 34번은 켜지 않기 — 확인

- 33·34번(그림 칸과 같은 크기)을 켜면 계기판에서 그림 칸 양옆이 사다리꼴로 어둡게 가려집니다.

## 단속카메라 경고 중 — 확인

- 순정 경고가 떠 있는 동안 HUD 차선 칸을 켜고 끄면(`204`) **경고가 사라지고** 우리 그림이 다시 보였습니다(2번).
- 경고 중에는 **지금 보이는 칸을 비우고(`220`) 그 칸에 다시 그리기만** 하면 경고가 끝까지 남고 차선도 바뀝니다(운행 4번 확인, v1.7.14). 자세히는 [camera-warning.md](camera-warning.md).

## 그 밖

- 같은 항목 번호로 다시 그리면 바꿔치기가 아니라 겹쳐 그려집니다. 다시 그릴 때는 먼저 비웁니다(`220`).
- 순정 내비는 차선 칸에 그리는 명령을 MOST로 보내지 않습니다(로그). 계기판이 다른 경로로 차선 정보를 받아 그리는 것으로 보입니다(추측).
- 예전 기록(그릴 수 없다고 본 시험들): [docs/hud-lane-band.md](../docs/hud-lane-band.md)

---

<a id="english"></a>

## English

# Lane cells (35, 36): the HUD lane cell and the cluster's lane row

Car: BMW F33 LCI, 6WB + HUD · tests 2026-12-06 to 2026-12-08 (parked test videos, driving logs) · [index](README.md#english)

![The built-in navigation's lanes in the HUD lane cell](../docs/design/hud-lanes-stock.jpg)

The built-in navigation shows lanes in a long cell right under its turn picture on the HUD. That cell is **35/36 (0x23, 0x24)**, and another program can draw in it.

### Coordinates in the HUD lane cell (seen)

- **Not the cell's own coordinates (y 0-16) but those continuing below the picture cell (120 x 72): y 73-89.** At y 0-16 the HUD answers "received" and shows nothing (which is why up to v1.7 it was taken for a cell that cannot be drawn on; the way was shown by **울산ll푸른산**).
- Visible: y 73-89 (17 rows), x 0-183, matching the size answer 184 x 17, edges within one row.
- 35 and 36 are the same place: both shown show both, drawing in one and swapping with `20e` works, it stays after 30 s, and hiding it (`204` 0) takes it away.
- No dimming.

### The cluster's lane row (seen)

- 283 x 40 in its own coordinates (y 0-39), right under the picture cell.

### Across, against the picture cell (seen)

- The lane cell is **centred** under the picture cell: lane cell x = picture cell x + **31** (cluster), + **32** (HUD). Add that to put lanes under the arrow.

![What v1.8 draws in the picture and lane cells](../docs/design/v1.8-lanes.png)

### Swapping the two cells: the order (seen)

Draw the hidden cell completely, then swap, and the drawing is never seen half done. The order matters:

1. Empty the hidden cell (`220`) and draw in it.
2. **Show the hidden cell** (`204` 1).
3. **Then hide the one that was shown** (`204` 0).

- **Cluster: while 36 is shown, 35 under it dims** (a gradient, darker at the top; what is drawn in 36 does not). Showing 35 again with 36 hidden, or a `20e` alone, dims it again; drawing more in 35, emptying and redrawing, or hiding and showing frame 23 does not. In the order above (hide **after** show) there is no dimming. The HUD never dims.
- After a `20e` swap, "show the new cell, then hide the other" also leaves no dimming.
- Guess: 36 holds a picture of the cluster's own (a reddish veil), lifted only for the moment 36 is hidden.

### Keep 33 and 34 hidden (seen)

- Shown, 33/34 (the picture cell's size) darken the picture's sides on the cluster as trapezoids.

### During a speed-camera warning (seen)

- Showing or hiding the HUD's lane cells (`204`) while the built-in warning is up **took the warning away** and brought our picture back (twice).
- During a warning, **only empty (`220`) and redraw the cell that is shown**: the warning stays to the end and the lanes still change (four drives, v1.7.14). More in [camera-warning.md](camera-warning.md#english).

### Also

- Drawing again with the same item numbers draws over, it does not replace: empty first (`220`).
- The built-in navigation sends no drawing calls for the lane cell over MOST (log); the cluster seems to get the lanes another way and draw them itself (guess).
- The earlier record (the tests that took it for impossible): [docs/hud-lane-band.md](../docs/hud-lane-band.md#english)
