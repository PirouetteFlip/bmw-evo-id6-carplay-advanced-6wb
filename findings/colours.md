# 색 번호표 (SetFillColor 0x21B)

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD · 시험: 2026-11-29, 2026-12-01, 2026-12-06 · [모음으로](README.md)

![색 번호표](colours-6wb-ko.png)

0–31번 색으로 네모를 칠해(`colors` 시험) 계기판과 HUD를 낮·밤에 사진으로 찍어 확인했습니다. **확인**

- **낮과 밤은 색이 다릅니다.** 같은 번호도 헤드라이트를 켠 화면(야간)과 끈 화면(낮)에서 다르게 나옵니다.
- **주행 모드(Comfort, Sport, Eco Pro)로는 바뀌지 않습니다.**
- 그래서 번호는 고정된 색이 아니라 계기판 테마를 따르는 번호입니다.

| 번호 | 계기판 야간 | 계기판 낮 | HUD 야간 | HUD 낮 | 이 수정판 v1.8 |
| --- | --- | --- | --- | --- | --- |
| 0, 1 | 투명 | 투명 | 투명 | 투명 | |
| 2 | 주황 | 연회색 | 주황 | 연회색 | |
| 3 | 진빨 | 진회색 | 진빨 | 진회색 | 가지 않는 차선과 갈래 |
| 4 | 주황 | 흰색 | 주황 | 흰색 | 길 안내 화살표, 갈 방향 |
| 5 | 빨강 | 주황 | 빨강 | 주황 | 안 씀 (v1.5–v1.7.06 추천 차선) |
| 6 | 흰색 | 흰색 | 흰색 | 흰색 | |
| 7 | 검정 | 검정 | 안 보임 | 안 보임 | |
| 8 | 빨강 | 빨강 | 주황 | 주황 | |
| 9 | 검정 | 검정 | 안 보임 | 안 보임 | |
| 10 | 투명 | 투명 | 투명 | 투명 | |
| 11 | 주황 | 주황 | 주황 | 주황 | |
| 12–31 | 투명 | 투명 | 투명 | 투명 | |

- **투명**: 아무것도 그려지지 않고 바탕이 그대로 보입니다(밝은 바탕 화면에서 확인).
- **검정**(7, 9): 계기판에서는 바탕을 가리는 진짜 검정입니다. HUD는 빛으로 그리므로 검정은 보이지 않습니다.
- 20–31은 다른 6WB 차의 기록으로는 그림 자체가 버려지는 번호입니다. 결과는 투명과 같습니다.
- 같은 번호라도 칸에 따라 다르게 보인 적이 있습니다: 초기 시험에서 HUD 그림 칸 31, 32번은 4번이 주황, 33, 34번은 흰색으로 보였습니다(2026-11-30, 원인 모름).
- 순정 내비(주행 사진): Comfort 야간에 먼 거리의 작은 화살표는 주황, 교차로 그림의 갈 길은 흰색, 나머지 길은 주황빛 빨강.

표 그림의 색은 사진에 맞춘 대표 색입니다(RGB): 주황 251,116,59 (HUD 야간 2번) · 진빨 149,39,27 (계기판 야간 3번) · 흰색 248,248,245 · 연회색 205,205,200 (계기판 낮 2번) · 진회색 110,106,100 · 빨강 225,45,40 (계기판 야간 5번) · 검정 0,0,0.

그림은 `python3 tools/pics/make_readme_pics.py colours`로 만듭니다.

---

<a id="english"></a>

## English

# Colour numbers (SetFillColor 0x21B)

Car: BMW F33 LCI, 6WB + HUD · tests 2026-11-29, 2026-12-01, 2026-12-06 · [index](README.md#english)

![Colour numbers](colours-6wb.png)

Squares in colours 0-31 (the `colors` test), photographed on the cluster and the HUD by day and at night. **seen**

- **Day and night differ**: the same number shows another colour with the headlights on (night) and off (day).
- **The driving mode (Comfort, Sport, Eco Pro) changes nothing.**
- So a number is not a fixed colour but follows the cluster's theme.

| Number | Cluster night | Cluster day | HUD night | HUD day | This build v1.8 |
| --- | --- | --- | --- | --- | --- |
| 0, 1 | clear | clear | clear | clear | |
| 2 | orange | light grey | orange | light grey | |
| 3 | dark red | dark grey | dark red | dark grey | lanes and ways not to take |
| 4 | orange | white | orange | white | the turn arrow, the way to go |
| 5 | red | orange | red | orange | not used (v1.5 to v1.7.06: the recommended lane) |
| 6 | white | white | white | white | |
| 7 | black | black | not shown | not shown | |
| 8 | red | red | orange | orange | |
| 9 | black | black | not shown | not shown | |
| 10 | clear | clear | clear | clear | |
| 11 | orange | orange | orange | orange | |
| 12-31 | clear | clear | clear | clear | |

- **Clear**: nothing is drawn, the background shows through (checked on a bright background).
- **Black** (7, 9): real black on the cluster, covering the background. The HUD draws with light, so black does not show.
- 20-31: another 6WB car's records say the picture is dropped altogether; the result looks the same as clear.
- The same number once looked different by cell: in an early test 4 was orange in the HUD's cells 31/32 and white in 33/34 (2026-11-30, cause unknown).
- The built-in navigation (photos while driving): at night in Comfort the small far-away arrow orange, the way to go in junction pictures white, the other roads orange-red.

The chart's colours are representative ones matched to the photos (RGB): orange 251,116,59 (HUD night 2) · dark red 149,39,27 (cluster night 3) · white 248,248,245 · light grey 205,205,200 (cluster day 2) · dark grey 110,106,100 · red 225,45,40 (cluster night 5) · black 0,0,0.

Made with `python3 tools/pics/make_readme_pics.py colours`.
