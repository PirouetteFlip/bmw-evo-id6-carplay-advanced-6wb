# 칸 번호표 (6WB 계기판 + HUD)

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD · 정리: 2026-12-08 · [모음으로](README.md)

## 읽는 법

- **82/00** = 계기판 화면, **82/02** = HUD 화면. 둘 다 계기판(MOST 장치 0101) 안에 있는 HUDTerminal(기능 블록 0x82)입니다.
- 칸 번호는 10진수(16진수)로 적었습니다. 예: 31(0x1f).
- **판(frame)** = 칸 여러 개를 담는 묶음. 판을 숨기면 안의 칸이 모두 안 보입니다.
- 종류는 순정 내비가 시동 때 칸을 판에 넣을 때 계기판이 돌려준 답(`22b` FrameAddItem)의 마지막 값입니다: 03 길 이름 글자, 05 거리 글자, 02 단위 글자, 04 그림, 10 움직이는 표시, 06 막대.
- 크기는 `c04`(ImageGetSize) 답입니다. 글자 칸은 크기를 답하지 않습니다.
- 확인 정도: **확인** = 그려서 화면에서 봄, **로그** = 답이나 알림으로만 봄, **추측**.

## 판 23 (0x17): 길 안내 판 (순정 내비와 이 수정판이 함께 씀)

판 크기: 계기판 309×330, HUD 250×116. 길 안내 중에는 순정 내비가 켜고, 안내가 끝나면 숨깁니다.

| 칸 | 종류 | 계기판 82/00 | HUD 82/02 | 쓰임 | 확인 |
| --- | --- | --- | --- | --- | --- |
| 24, 25 (0x18, 0x19) | 그림 | 305×44 | 250×27 | 모름. HUD는 그림 칸 위 표지 줄 크기(추측) | 로그 |
| 26 (0x1a) | 글자 03 | – | – | 길 이름 | 확인 |
| 27 (0x1b) | 글자 05 | – | – | 거리 숫자 | 확인 |
| 28 (0x1c) | 글자 02 | – | – | 거리 단위 | 확인 |
| 29, 30 (0x1d, 0x1e) | 그림 | 145×44 | 120×77 | 모름. 계기판에서는 그림 칸 위 작은 상자로 보임, HUD에서는 안 보임 | 확인 |
| **31, 32 (0x1f, 0x20)** | 그림 | **221×158** | **120×72** | **길 안내 그림**. 두 장을 번갈아 씀(`20e`) | 확인 |
| 33, 34 (0x21, 0x22) | 그림 | 221×158 | 120×72 | 계기판에서 켜면 그림 칸 양옆을 사다리꼴로 어둡게 가림. 켜지 말 것 | 확인 |
| **35, 36 (0x23, 0x24)** | 그림 | **283×40** | **184×17** | **차선 칸**. 계기판은 그림 아래 차선 줄, HUD는 그림 바로 아래([lane-cells.md](lane-cells.md)) | 확인 |
| 37 (0x25) | 표시 10 | 221×158 | 120×72 | 순정 내비의 차 위치 표시(`c06`으로 옮김). 이 수정판은 숨김 | 로그 |
| **53 (0x35)** | 막대 06 | **28×113** | **14×54** | **거리 막대**. 계기판은 그림 오른쪽, HUD는 속도 옆([distance-bar.md](distance-bar.md)) | 확인 |

## 판 38 (0x26)

판 크기: HUD 256×116(HUD 전체로 보임). 계기판은 이 번호들에 크기를 답하지 않았습니다.

| 칸 | 종류 | 계기판 | HUD | 쓰임 | 확인 |
| --- | --- | --- | --- | --- | --- |
| 39, 40 (0x27, 0x28) | 그림 | – | 250×31 | 모름 | 로그 |
| 41, 42, 43 (0x29, 0x2a, 0x2b) | 글자 | – | – | 순정 내비가 단속카메라 경고 때 HUD에 씀(내용은 안 보임) | 로그 |
| 44, 45 (0x2c, 0x2d) | 그림 | – | 184×89 | 모름 | 로그 |
| 46 (0x2e) | 표시 10 | – | 120×72 | 모름 | 로그 |
| 54 (0x36) | 막대 06 | – | 14×54 | 모름 | 로그 |

- 순정 경고 때 오는 `c07 00 26 00 17 02`는 판 38과 판 23 사이를 바꾸는 신호로 보입니다(추측). [camera-warning.md](camera-warning.md)

## 판 47 (0x2f)

판 크기: 계기판 412×329(가운데 화면 전체 테두리). HUD에는 없습니다.

| 칸 | 종류 | 계기판 | HUD | 쓰임 | 확인 |
| --- | --- | --- | --- | --- | --- |
| 48–51 (0x30–0x33) | 그림 | 412×329 | – | 순정 내비만 씀. 계기판 큰 화면(교차로 그림 등, 추측) | 확인(테두리가 보임) |
| 52 (0x34) | 표시 10 | 412×329 | – | 모름 | 로그 |
| 55 (0x37) | 막대 06 | 28×113 | – | 모름 | 로그 |

## 판에 없는 칸 (1–22)

순정 내비가 시동 때 만드는 판에는 없지만 `c04`에 크기를 답한 칸입니다. 다른 계기판 구성(6WA·MINI 쪽, 추측)의 칸으로 보이고, 테두리를 그려 봤을 때 화면에 나온 것은 없었습니다(2026-11-30).

| 칸 | 계기판 | HUD |
| --- | --- | --- |
| 1 | 326×326 | 252×116 |
| 2 | 303×41 | 250×27 |
| 3 | 146×39 | 65×23 |
| 4 | 60×34 | 33×24 |
| 5, 6 | 126×126 | 126×77 |
| 7, 8 | 126×126 | 120×77 |
| 9, 10 | 226×34 | 184×17 |
| 11 | 160×117 | 146×77 |
| 12 | 73×25 | 62×20 |
| 13 | 37×23 | 33×24 |
| 14, 15 | 116×116 | 126×77 |
| 16 | – | 252×116 |
| 17 | – | 65×23 |
| 18 | – | 33×24 |
| 19, 20 | – | 250×116 |
| 21 | – | 14×54 |
| 22 | 14×82 | 14×54 |

- 크기를 답한 칸 수: 계기판 36개, HUD 42개.

## 어떻게 알아냈나

- 판과 종류: 순정 내비가 시동 때 보내는 칸 만들기(`200` CreateInstance)와 판에 넣기(`22b`)의 답이 다른 MOST 클라이언트에게도 보입니다(2026-12-01 로그, 계기판 82/00). HUD 쪽 만들기는 로그에 한 번도 잡히지 않았고, 같은 번호인 것은 크기 답과 그리기로 확인했습니다.
- 크기: 1–64번에 `c04`를 두 형식(`[칸]`, `[칸][01]`)으로 물음(6WB는 `[칸][01]`에 답). 전송 형식 4.
- 쓰임: 칸마다 테두리와 네모를 그려 사진으로 확인(2026-11-30), 칸을 하나씩 켜고 끄는 시험(2026-12-06–07).
- 순정 내비는 주행 중에 이 구성을 지우고(`203`) 다시 만들 때가 있습니다(2026-12-01). 번호는 같았습니다.

---

<a id="english"></a>

## English

# Cell numbers (6WB cluster + HUD)

Car: BMW F33 LCI, 6WB + HUD · compiled 2026-12-08 · [index](README.md#english)

### How to read

- **82/00** = the cluster screen, **82/02** = the HUD screen: both HUDTerminals (function block 0x82) in the cluster (MOST device 0101).
- Cells are decimal (hex), e.g. 31 (0x1f).
- A **frame** holds cells; hiding a frame hides everything in it.
- The kind is the last value of the cluster's answer (`22b` FrameAddItem) when the built-in navigation puts the cell into its frame at start: 03 street text, 05 distance text, 02 unit text, 04 picture, 10 movable marker, 06 bar.
- Sizes are `c04` (ImageGetSize) answers; text cells give none.
- **seen** = drawn and seen on the screen, **log** = answers or notifications only, **guess**.

### Frame 23 (0x17): the guidance frame (shared by the built-in navigation and this build)

Frame size: cluster 309 x 330, HUD 250 x 116. The built-in navigation shows it during guidance and hides it at the end.

| Cell | Kind | Cluster 82/00 | HUD 82/02 | Use | Level |
| --- | --- | --- | --- | --- | --- |
| 24, 25 (0x18, 0x19) | picture | 305 x 44 | 250 x 27 | unknown; on the HUD the size of a sign row above the picture (guess) | log |
| 26 (0x1a) | text 03 | - | - | street | seen |
| 27 (0x1b) | text 05 | - | - | distance | seen |
| 28 (0x1c) | text 02 | - | - | unit | seen |
| 29, 30 (0x1d, 0x1e) | picture | 145 x 44 | 120 x 77 | unknown; a small box above the picture on the cluster, nothing on the HUD | seen |
| **31, 32 (0x1f, 0x20)** | picture | **221 x 158** | **120 x 72** | **the turn picture**, two buffers swapped with `20e` | seen |
| 33, 34 (0x21, 0x22) | picture | 221 x 158 | 120 x 72 | shown on the cluster, they darken the picture's sides as trapezoids; keep them hidden | seen |
| **35, 36 (0x23, 0x24)** | picture | **283 x 40** | **184 x 17** | **the lane cells**: the cluster's lane row under the picture, the HUD's right under the picture ([lane-cells.md](lane-cells.md#english)) | seen |
| 37 (0x25) | marker 10 | 221 x 158 | 120 x 72 | the built-in navigation's car marker (moved with `c06`); this build hides it | log |
| **53 (0x35)** | bar 06 | **28 x 113** | **14 x 54** | **the distance bar**: right of the picture on the cluster, next to the speed on the HUD ([distance-bar.md](distance-bar.md#english)) | seen |

### Frame 38 (0x26)

Frame size: HUD 256 x 116 (the whole HUD, it seems). The cluster gave no sizes for these numbers.

| Cell | Kind | Cluster | HUD | Use | Level |
| --- | --- | --- | --- | --- | --- |
| 39, 40 (0x27, 0x28) | picture | - | 250 x 31 | unknown | log |
| 41, 42, 43 (0x29-0x2b) | text | - | - | written by the built-in navigation on the HUD during speed-camera warnings (contents not visible to us) | log |
| 44, 45 (0x2c, 0x2d) | picture | - | 184 x 89 | unknown | log |
| 46 (0x2e) | marker 10 | - | 120 x 72 | unknown | log |
| 54 (0x36) | bar 06 | - | 14 x 54 | unknown | log |

- The `c07 00 26 00 17 02` that comes with a built-in warning looks like a switch between frames 38 and 23 (guess). [camera-warning.md](camera-warning.md#english)

### Frame 47 (0x2f)

Frame size: cluster 412 x 329 (a border round the whole middle screen). Not on the HUD.

| Cell | Kind | Cluster | HUD | Use | Level |
| --- | --- | --- | --- | --- | --- |
| 48-51 (0x30-0x33) | picture | 412 x 329 | - | built-in navigation only; the cluster's big view (junction pictures, guess) | seen (border shows) |
| 52 (0x34) | marker 10 | 412 x 329 | - | unknown | log |
| 55 (0x37) | bar 06 | 28 x 113 | - | unknown | log |

### Cells in no frame (1-22)

Not in the built-in navigation's frames, yet answering `c04`. They look like another cluster layout's cells (6WA / MINI, guess); none showed when outlined (2026-11-30).

| Cell | Cluster | HUD |
| --- | --- | --- |
| 1 | 326 x 326 | 252 x 116 |
| 2 | 303 x 41 | 250 x 27 |
| 3 | 146 x 39 | 65 x 23 |
| 4 | 60 x 34 | 33 x 24 |
| 5, 6 | 126 x 126 | 126 x 77 |
| 7, 8 | 126 x 126 | 120 x 77 |
| 9, 10 | 226 x 34 | 184 x 17 |
| 11 | 160 x 117 | 146 x 77 |
| 12 | 73 x 25 | 62 x 20 |
| 13 | 37 x 23 | 33 x 24 |
| 14, 15 | 116 x 116 | 126 x 77 |
| 16 | - | 252 x 116 |
| 17 | - | 65 x 23 |
| 18 | - | 33 x 24 |
| 19, 20 | - | 250 x 116 |
| 21 | - | 14 x 54 |
| 22 | 14 x 82 | 14 x 54 |

- Cells answering sizes: 36 on the cluster, 42 on the HUD.

### How it was found

- Frames and kinds: the answers to the built-in navigation's start-up calls (`200` CreateInstance, `22b` FrameAddItem) reach other MOST clients too (2026-12-01 log, cluster 82/00). The HUD's set-up was never seen; the same numbers there were confirmed by sizes and drawing.
- Sizes: `c04` for 1-64 in both forms (`[cell]`, `[cell][01]`; the 6WB answers the second), transmission type 4.
- Uses: an outline and a square drawn in every cell and photographed (2026-11-30); cells shown and hidden one at a time (2026-12-06/07).
- The built-in navigation sometimes deletes (`203`) and rebuilds this set-up while driving (2026-12-01); the numbers stayed the same.
