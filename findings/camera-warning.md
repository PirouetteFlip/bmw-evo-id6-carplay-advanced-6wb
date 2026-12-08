# 단속카메라 경고 (순정 내비)

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD, 한국 · 정리: 2026-12-08 (운행 로그·사진·영상 2026-12-01–2026-12-08) · [모음으로](README.md)

CarPlay 길 안내 중에도 순정 내비는 뒤에서 돌면서 단속카메라 경고를 HUD에 띄웁니다. CarPlay는 차에 카메라 정보를 보내지 않으므로 경고는 순정 내비 것입니다.

## HUD에 보이는 것 — 확인 (사진)

- 길 이름 자리에 **제한 속도**, 거리 자리에 **카메라까지 거리**
- 길 안내 화살표 자리에 **카메라 그림**
- 속도 옆에 **거리 막대**(53번 칸, 14×54), 카메라에 가까워질수록 줄어듦
- 이 수정판이 그린 **HUD 차선 칸(35, 36)은 그대로 보임**
- 계기판은 이 수정판이 그리는 길 안내가 그대로 나옵니다.

## 순정 내비가 보내는 것 — 로그

다른 클라이언트의 호출은 직접 보이지 않고, 계기판이 순정 내비(장치 200d)에게 보내는 답과 알림으로만 보입니다.

1. HUD 글자 칸 1a(길 이름) · 1c(단위) · 1b(거리) 쓰기
2. 거리 막대 값 `227`, 마지막 바이트 **00**
3. `c07 00 26 00 17 02` 두 번
4. 글자 한 번 더
- 판 38의 글자 칸 29 · 2b · 2a에도 씁니다(내용은 보이지 않음).
- 막대 값은 처음 거리(예: 450 m)에서 50 m 단위로 줄고, 카메라를 지나면 0이 옵니다. 멈춰 있으면 1분 넘게 그대로일 때도 있습니다.
- 카메라 그림을 그리는 호출은 보이지 않습니다. 같은 호출(1–4)을 이 수정판이 똑같이 보내 보았지만 글자만 바뀌고 카메라 그림·막대는 나오지 않았습니다(2026-12-08 시험). 경고 화면의 나머지는 답이 우리에게 오지 않는 경로로 그려지는 것으로 보입니다(추측).

## 경고를 지우는 호출 — 확인

- 경고가 떠 있는 동안 **HUD 차선 칸을 켜거나 끄면(`204`) 카메라 그림이 사라지고** 우리 그림이 다시 보였습니다(운행 중 2번, 2026-12-07·08).
- 경고 중에 칸을 켜고 끄지 않은 경고는 모두 끝까지 남았습니다.
- **경고 중에는 지금 보이는 차선 칸을 비우고(`220`) 같은 칸에 다시 그리기만** 하면 경고가 남고 차선도 바뀝니다(v1.7.14, 운행 4번, 2026-12-08).
- 원본처럼 경고 중에 HUD 그림·글자를 계속 그리면 서로 덮어써서 거리 숫자가 카메라 거리와 회전 거리로 번갈아 바뀝니다.

## 경고 시작과 끝 알아내기 (이 수정판의 방법)

- 시작: 순정 막대 답(마지막 바이트 00) 또는 순정 `c07 00 26 00 17 02`.
- 이 수정판이 보내는 막대 값은 마지막 바이트를 **02**로 보내서 순정 것(00)과 구분합니다. [distance-bar.md](distance-bar.md)
- 끝: 막대 0이 온 뒤 순정 글자 쓰기가 3초 없음, 또는 순정 막대 없이 약 150 m 이동(옆길로 빠진 경우), 또는 새 안내 뒤 60초, 최대 300초.
- 끝난 뒤 HUD 길 안내를 다시 그립니다.

## 함께 알게 된 것

- 순정 경고의 `c07` 뒤에는 시동 뒤 오른쪽으로 밀려 있던 HUD 거리 글자가 제자리로 돌아옵니다. [hud-texts.md](hud-texts.md)
- 경고가 끝난 뒤 HUD가 빈 화면으로 남은 적이 한 번 있습니다(2026-12-07, 경고 중 차선 칸을 켜고 끈 때). 그 뒤로는 다시 생기지 않았습니다. 원인은 확정하지 못했습니다.

---

<a id="english"></a>

## English

# Speed-camera warnings (the built-in navigation)

Car: BMW F33 LCI, 6WB + HUD, Korea · compiled 2026-12-08 (driving logs, photos and videos 2026-12-01 to 2026-12-08) · [index](README.md#english)

Even during CarPlay guidance the built-in navigation runs in the background and puts speed-camera warnings on the HUD. CarPlay sends the car no camera data, so the warning is the built-in navigation's.

### On the HUD (seen, photos)

- The **speed limit** in the street's place, the **distance to the camera** in the distance's place
- A **camera picture** in the turn arrow's place
- A **distance bar** next to the speed (cell 53, 14 x 54), shrinking towards the camera
- The **HUD lane cell (35/36) drawn by this build stays visible**
- The cluster keeps showing this build's directions.

### What the built-in navigation sends (log)

Another client's calls are not visible as such, only through the cluster's answers and notifications to the built-in navigation (device 200d).

1. HUD text cells 1a (street), 1c (unit), 1b (distance)
2. The distance bar's value `227`, last byte **00**
3. `c07 00 26 00 17 02`, twice
4. The texts once more
- It also writes frame 38's text cells 29, 2b, 2a (contents not visible).
- The bar starts at the first distance (e.g. 450 m), goes down in 50 m steps and gets 0 past the camera; stopped, it can stay for over a minute.
- No call drawing the camera picture is seen. This build sent the same calls (1-4): only the texts changed, no camera picture or bar (2026-12-08 test). The rest of the warning seems to be drawn by calls whose answers do not reach us (guess).

### The call that takes the warning away (seen)

- Showing or hiding the **HUD lane cells (`204`) while the warning was up made the camera picture go** and our picture come back (twice while driving, 2026-12-07/08).
- Every warning without such a show or hide stayed to the end.
- **During a warning, empty (`220`) and redraw only the lane cell that is shown**: the warning stays and the lanes still change (v1.7.14, four drives, 2026-12-08).
- Drawing the HUD's picture and texts on during a warning, as upstream does, overwrites each other: the distance keeps switching between the camera's and the turn's.

### Telling start and end (this build's way)

- Start: the built-in bar's answer (last byte 00) or the built-in `c07 00 26 00 17 02`.
- This build sends its own bar values with last byte **02**, to tell them from the built-in ones (00). [distance-bar.md](distance-bar.md#english)
- End: after the bar's 0, the built-in texts quiet for 3 s; or about 150 m driven without a built-in bar (a side road); or 60 s after new guidance; at most 300 s.
- Afterwards the HUD's guidance is drawn again.

### Found along the way

- After the built-in warning's `c07`, the HUD's distance text, shifted right since the start, comes back to its place. [hud-texts.md](hud-texts.md#english)
- Once (2026-12-07, with the lane cells shown and hidden during the warning) the HUD stayed blank after a warning; it has not happened again and the cause was not settled.
