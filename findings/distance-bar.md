# 거리 막대 (53번 칸, 0x35)

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD · 시험: 2026-12-04–2026-12-05 (v1.6.05–v1.6.08, 주행 확인) · [모음으로](README.md)

순정 내비가 단속카메라 경고 때 남은 거리를 보여 주는 세로 막대입니다. 바깥 프로그램도 같은 막대에 값을 보낼 수 있습니다.

- 크기: 계기판 28×113(그림 칸 오른쪽), HUD 14×54(속도 옆, 막대가 있는 동안 km/h 자리). **확인**
- 보이기: `204` 칸 53, 1. 판 23 안의 칸이라 판 23이 켜져 있어야 보입니다.
- 값: **`227`** `[00 35] [값 u32] [끝 바이트]`. **확인**
- 범위: **`229`** 로 0–500 같은 범위를 정할 수 있습니다. 계기판과 HUD 모두 답했습니다. 이 수정판은 막대가 나타날 때 한 번 보내고, 그 뒤에는 값만 보냅니다. 범위를 정하지 못하면 0–255로 줄여 보냅니다. **확인**
- 값마다 `229`를 보내거나, 보일 때 0과 500을 먼저 보내는 것은 효과가 없었습니다(v1.6.06, v1.6.07).
- **끝 바이트로 순정 것과 구분**: 순정 내비는 00으로 보냅니다. 이 수정판은 02로 보내서, 다른 클라이언트에게 오는 답 가운데 00인 것만 순정 경고로 봅니다. 02로 보내도 막대는 똑같이 움직입니다. **확인**
- 순정 경고 중에는 HUD 막대가 순정 카메라 막대가 되고, 계기판 막대는 이 수정판 값이 계속 보였습니다(2026-12-05 주행).
- 다른 차(F30): 계기판이 14×54 막대를 스스로 그려서, 숨기는 스위치(`hud_hide`)가 생겼습니다(ghackt PR #13).

---

<a id="english"></a>

## English

# Distance bar (cell 53, 0x35)

Car: BMW F33 LCI, 6WB + HUD · tests 2026-12-04/05 (v1.6.05 to v1.6.08, confirmed driving) · [index](README.md#english)

The vertical bar on which the built-in navigation counts down a speed-camera warning. Another program can send values to the same bar.

- Size: cluster 28 x 113 (right of the picture cell), HUD 14 x 54 (next to the speed, in the km/h place while it shows). **seen**
- Show: `204` cell 53, 1; it is in frame 23, which must be shown.
- Value: **`227`** `[00 35] [value u32] [last byte]`. **seen**
- Range: **`229`** sets a range such as 0-500; both the cluster and the HUD answered. This build sends it once when the bar appears and only values after that; without a range it scales to 0-255. **seen**
- A `229` with every value, or 0 and 500 sent first on showing, did nothing (v1.6.06, v1.6.07).
- **The last byte tells it from the built-in one**: the built-in navigation sends 00. This build sends 02 and takes only answers to other clients ending 00 for a built-in warning; the bar moves the same with 02. **seen**
- During a built-in warning the HUD's bar is the navigation's camera bar, while the cluster's kept this build's value (2026-12-05 drive).
- Another car (F30): its cluster draws a 14 x 54 bar of its own, hence a switch to hide it (`hud_hide`, ghackt PR #13).
