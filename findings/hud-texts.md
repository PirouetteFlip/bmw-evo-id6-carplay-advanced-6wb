# HUD 글자 (SetText 0x210)

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD, 한국 · 정리: 2026-12-08, 칸별 규칙 추가 2026-12-09 · [모음으로](README.md)

글자 칸: 26(0x1a) 길 이름, 27(0x1b) 거리 숫자, 28(0x1c) 단위. 계기판과 HUD 모두 같은 번호입니다. [cells-6wb.md](cells-6wb.md)

## 한눈에 보기 — 칸마다 쓸 수 있는 것 (확인)

2026-12-09, 주차한 차에서 시험 글자를 칸마다 써 보고 계기판·HUD를 영상으로 찍어 확인했습니다. 길이는 HUD 크기·밝기 설정 기본값에서 본 것입니다.

| 칸 | | 계기판 | HUD |
| --- | --- | --- | --- |
| **길 이름** 26 | 글자 | 한글·영어·숫자·기호 | 한글·영어·숫자·기호 |
| | 보이는 길이 | 한글 약 **10자**, 영어 대문자 약 17자 | 한글 약 **12자**, 영어 대문자 약 20자 |
| | 정렬과 넘칠 때 | 가운데 정렬. 넘치면 **오른쪽이 잘림** | 같음 |
| **거리** 27 | 글자 | 한글·영어·숫자 | **영어·숫자만**. 한글은 글자 수만큼 `?` |
| | 보이는 길이 | 한글 2자 + 숫자 1개쯤 | 숫자 몇 자(평소 거리 글자) |
| | 정렬과 넘칠 때 | **오른쪽 맞춤**. 넘치면 **왼쪽이 잘림** (`가나다` → `나다`) | - |
| **단위** 28 | 글자 | 한글·영어 (작은 글씨) | **영어만**. 한글은 `?` |
| | 보이는 길이 | 한글 **2자** | `km`, `m` 정도 |
| | 정렬과 넘칠 때 | 왼쪽부터. 넘치면 **오른쪽이 잘림** (`가나다` → `가나`) | - |

- 계기판에서는 거리 칸과 단위 칸을 이어서 짧은 한글을 나눠 쓸 수 있습니다. 거리 `가나`, 단위 `동` → `가나 동`. HUD에서는 `?? ?`로 나와서 쓸 수 없습니다.
- 시간은 `:`로 그대로 됩니다. 길 이름 칸·거리 칸 모두 `0:14`, `13:05`가 계기판·HUD에 정상으로 나옵니다. `0'14`, `0h14`, `0.14`, `0-14`, `14분`(계기판)도 나옵니다.

## 길이는 글자 수가 아니라 화면 폭으로 잘림 (확인)

- 같은 칸에 보인 글자 수가 한글만 10자, 영어만 17자, 섞으면 12–13자로 제각각입니다. 보낸 바이트 수로도 맞지 않습니다. 글꼴이 글자마다 폭이 달라서(`I`는 좁고 `M`은 넓음) **화면 폭에서** 잘립니다.
- **넘치는 글자는 통째로 빠집니다.** 반쪽 글자, 글자 줄이기, `…`는 없습니다.
- 빈칸도 폭을 차지합니다. `가나다동 · 가나로`가 넘치면 `가나다동`에서 끊기고 뒤의 빈칸·점도 안 나옵니다.
- 잘린 사례(계기판 12개, HUD 9개)에서 거꾸로 계산한 폭 (한글 한 자 = 1):

| 글자 | 폭 (가운데값) |
| --- | --- |
| 빈칸 | 0.18–0.49 (0.36) |
| 가운데 점 `·` | 0.15–0.49 (0.33) |
| 숫자 | 0.40–0.69 (0.53) |
| 영어 대문자 | 평균 약 0.59 |
| 칸 한계 | 계기판 길 이름 **10.0–10.6**, HUD **12.0–13.0** |

- **미리 세어 보는 안전한 셈**(넘치는 쪽으로 크게 잡은 값): 한글 1, 숫자 0.6, 빈칸 0.4, 가운데 점 0.4, 영어 대문자 0.65, 소문자 0.55, 그 밖 1. 합이 **계기판 10 이하, HUD 12 이하**면 다 보입니다.
  - 예: `가나다동 · 가나로` = 4 + 0.4 + 0.4 + 0.4 + 3 = 8.2 → 둘 다 보임. `가나다동 · 가나로12번길` = 4 + 1.2 + 3 + 1.2 + 2 = 11.4 → 계기판에서 잘림, HUD는 보임.

## 기호 (확인)

계기판과 HUD가 같았습니다.

| 나옴 | `?`로 나옴 |
| --- | --- |
| `·`(U+00B7) `ㆍ`(U+318D, 앞뒤 간격이 넓음) `∙`(U+2219) `•`(U+2022) `\|` `/` `-` `:` | `♫`(U+266B) `►`(U+25BA) |
| `♪`(U+266A) `♬`(U+266C) `♩`(U+2669) `▶`(U+25B6) `▷`(U+25B7) | 꺾인 화살표 `↰ ↱ ↶`(U+21B0, 21B1, 21B6) |
| 곧은 화살표 `← → ↑ ↖ ↗`(U+2190–2197) | U+FFFF 밖 글자(이모지 `🎵` 등). UTF-16 짝(서로게이트)으로 보내도 `??` |

- 계기판 글꼴에 없는 글자는 `?`로 나옵니다. 나오는 기호는 대부분 한국 표준 글자 모음(KS X 1001)에 있는 것이라, 그 모음을 기준으로 글꼴을 만든 것으로 봅니다(추측).
- 쉼표 `,`: 이 수정판은 원본(ghackt) 규칙대로 거리 칸 밖의 쉼표를 빈칸으로 바꿔 보냅니다. 계기판이 쉼표를 그대로 보여 주는지는 **시험하지 않았습니다.**

## 거리 글자가 오른쪽으로 밀림 — 확인

- **증상**: 시동을 건 뒤 HUD의 거리 숫자와 단위가 오른쪽으로 밀려 길 안내 화살표에 붙어 나옵니다. 계기판은 정상입니다. 2026-12-07부터 시동마다 보였습니다(원인 모름).
- **고치는 법**: HUD(82/02)에 **`c07` `00 26 00 17 02`** 를 보내면 거리와 단위가 잠깐 사라지고, **글자를 다시 쓰면 제자리에** 나옵니다.
  - UTF-16으로 다시 쓸 필요는 없습니다(평소 코드로 충분).
  - 한 번 바로잡히면 그 시동 동안 유지됩니다.
  - 순정 단속카메라 경고 때도 같은 `c07`이 와서 저절로 바로잡혔습니다.
- 이 수정판은 v1.7.14부터 **경로마다 첫 그림을 그릴 때** `c07`을 보내고 글자 셋을 다시 씁니다. v1.8.02부터는 CarPlay 연결 뒤 HUD에 **첫 글자를 쓰기 전에도** 보냅니다. 경고 중에는 보내지 않습니다. 2026-12-08·09 운행에서 정상 확인.
- 추측: `c07`의 값 `00 26 00 17 02`는 판 38(0x26)과 판 23(0x17) 사이를 바꾸는 신호로 보이고, HUD가 시동 때 다른 배치 상태로 시작하는 것을 이 전환이 바로잡는 것으로 봅니다.

## 순정 내비가 글자 칸에 쓰는 때 (로그)

다른 프로그램이 같은 칸에 글자를 쓰면 마지막에 쓴 것이 보입니다. 순정 내비(장치 200d)가 쓰는 때를 알아야 우리 글자를 다시 쓸 수 있습니다. 우리 MOST 클라이언트는 계기판의 **답**만 보므로, 무엇을 썼는지(글자 내용)는 모릅니다.

- **헤드유닛 부팅 38–45초 뒤**: 82/00에 0x200·0x22B·0x226 준비가 약 36초까지 이어지고, 82/02(HUD)에 1a·1c·1b(약 39초), 이어서 0x29·0x2b·0x2a(약 40초) SetText를 씁니다. 2026-12-08·09 부팅 로그 모두 같았습니다. 그보다 먼저 쓴 우리 길 이름·시간이 HUD에서 사라졌습니다(빈 글자를 쓴 것으로 추측). 그림 칸을 건드리는지는 로그로 알 수 없습니다.
  - v1.8.04: 부팅 뒤 2분 안에 이 답을 보면 마지막 것 1.5초 뒤 우리 화면 전체(글자·그림·패널)를 다시 씁니다.
- **단속카메라 경고 중**: 거리·단위(1b·1c), 거리 막대(0x35), `c07`을 씁니다. 길 이름(1a)은 경고 시작 때 쓸 때도 있고 안 쓸 때도 있습니다. 그림 칸·차선 칸은 쓰지 않습니다. → 경고 중에 우리 길 이름이 HUD에 남아 있을 수 있습니다.
- **Check Control 알림**(안전벨트 등, 계기판 글)은 HUDTerminal(82)이 아니라 e0/00 fkt 204/200으로 옵니다. 결빙 알림도 같은 길로 보이지만 확인하지 않았습니다.
- **조심할 것**: 우리가 쓴 글자의 답이 순정 내비(200d)에게도 갑니다. 답만 보고 누가 썼는지 가르면 우리 글자를 순정 것으로 잘못 봅니다. 이 수정판은 **2초 안에 우리가 쓴 글자가 없을 때만** 순정의 글자로 봅니다.

## 글자 코드

- 6WB는 **ISO-8859-15**(코드 01)로 라틴 글자를 받습니다(JayJay3071/nbt-android-auto의 확인값). 가운데 점 `·`(0xB7)도 이 코드로 됩니다.
- **한글은 UTF-16BE**(코드 00)로 보내면 나옵니다. 길 이름, "목적지 도착" 모두 보입니다. **확인**
- 이 수정판은 한 칸에 **32글자까지** 보냅니다. 화면에 보이는 길이는 위 폭 규칙이 정합니다.

## 이 수정판이 칸에 쓰는 모양 (v1.8.04)

| 때 | 길 이름 칸 | 거리·단위 칸 |
| --- | --- | --- |
| 길 안내 중 | `0:12 · 가나로` (남은 시간 시:분, 버림. Setup에서 끌 수 있음) | 회전까지 거리 |
| 출발 안내 10초 | `0:12 · 3.2km 남음 · 목적지` (계기판에서는 목적지가 거의 잘림) | GPS 전: 비움 |
| 곡이 바뀜 5초 | `♬ 제목 - 가수` (괄호 부분은 뺌) | 그대로 |
| 목적지 근처에서 끝 | `목적지 도착` | 비움 |
| 경로 없을 때 | `가나다동 · 가나로` (동 · 도로) | 주행 시간 `0:05` |

- 가운데 글자는 모두 작은 점 `·`에 앞뒤 빈칸 한 칸입니다. 시간은 모두 시:분 모양입니다.

---

<a id="english"></a>

## English

# HUD texts (SetText 0x210)

Car: BMW F33 LCI, 6WB + HUD, Korea · compiled 2026-12-08, the per-cell rules added 2026-12-09 · [index](README.md#english)

Text cells: 26 (0x1a) street, 27 (0x1b) distance, 28 (0x1c) unit, the same numbers on the cluster and the HUD. [cells-6wb.md](cells-6wb.md#english)

### At a glance: what each cell takes (seen)

Seen on 2026-12-09 in the parked car: test texts written to each cell, the cluster and the HUD filmed. The lengths are at the HUD's default size and brightness.

| Cell | | Cluster | HUD |
| --- | --- | --- | --- |
| **Street** 26 | Characters | Hangul, Latin, digits, symbols | Hangul, Latin, digits, symbols |
| | Length shown | about **10 Hangul**, about 17 Latin capitals | about **12 Hangul**, about 20 Latin capitals |
| | Alignment, overflow | centred; **the right end is cut** | the same |
| **Distance** 27 | Characters | Hangul, Latin, digits | **Latin and digits only**; Hangul shows as one `?` per character |
| | Length shown | 2 Hangul + 1 digit or so | a few digits (the usual distance) |
| | Alignment, overflow | **right-aligned**; **the left end is cut** (`가나다` → `나다`) | - |
| **Unit** 28 | Characters | Hangul, Latin (small type) | **Latin only**; Hangul `?` |
| | Length shown | **2 Hangul** | `km`, `m` or so |
| | Alignment, overflow | from the left; **the right end is cut** (`가나다` → `가나`) | - |

- On the cluster the distance and unit cells together can carry a short Hangul word split in two: distance `가나`, unit `동` → `가나 동`. On the HUD that shows `?? ?`.
- `:` works for times: `0:14` and `13:05` show right in the street and distance cells on both screens. `0'14`, `0h14`, `0.14`, `0-14` and `14분` (cluster) show too.

### Cut by width, not by count (seen)

- The same cell showed 10 Hangul, 17 Latin, or 12-13 mixed; byte counts do not fit either. The font is proportional (`I` narrow, `M` wide): texts are cut at the **screen width**.
- **A character that does not fit is left out whole**: no half characters, no shrinking, no `…`.
- Spaces take width too: when `가나다동 · 가나로` overflows it stops after `가나다동`, without the space and dot.
- Widths worked back from the cut cases (12 on the cluster, 9 on the HUD), one Hangul = 1:

| Character | Width (median) |
| --- | --- |
| space | 0.18-0.49 (0.36) |
| middle dot `·` | 0.15-0.49 (0.33) |
| digit | 0.40-0.69 (0.53) |
| Latin capital | about 0.59 on average |
| Cell limit | cluster street **10.0-10.6**, HUD **12.0-13.0** |

- **A safe count beforehand** (rounded towards overflow): Hangul 1, digit 0.6, space 0.4, middle dot 0.4, Latin capital 0.65, small letter 0.55, anything else 1. A sum of **10 or less on the cluster, 12 or less on the HUD** shows whole.
  - E.g. `가나다동 · 가나로` = 4 + 0.4 + 0.4 + 0.4 + 3 = 8.2: whole on both. `가나다동 · 가나로12번길` = 4 + 1.2 + 3 + 1.2 + 2 = 11.4: cut on the cluster, whole on the HUD.

### Symbols (seen)

The same on the cluster and the HUD.

| Shown | Shown as `?` |
| --- | --- |
| `·` (U+00B7) `ㆍ` (U+318D, wide spacing) `∙` (U+2219) `•` (U+2022) `\|` `/` `-` `:` | `♫` (U+266B) `►` (U+25BA) |
| `♪` (U+266A) `♬` (U+266C) `♩` (U+2669) `▶` (U+25B6) `▷` (U+25B7) | the bent arrows `↰ ↱ ↶` (U+21B0, 21B1, 21B6) |
| the plain arrows `← → ↑ ↖ ↗` (U+2190-2197) | anything beyond U+FFFF (emoji such as `🎵`): `??` even as a UTF-16 surrogate pair |

- A character missing from the cluster's font shows as `?`. Most symbols that show are in the Korean standard set (KS X 1001), probably what the font was made from (guess).
- Comma `,`: this build, as upstream (ghackt), sends a comma outside the distance as a space. Whether the cluster shows a comma was **not tested**.

### The distance text shifted right (seen)

- **Symptom**: after the ignition the HUD's distance and unit are shifted right, against the turn arrow. The cluster is fine. Seen at every start from 2026-12-07 (cause unknown).
- **Fix**: send **`c07` `00 26 00 17 02`** to the HUD (82/02): distance and unit vanish for a moment, and **writing the texts again puts them in place**.
  - No need to write them as UTF-16 (the usual coding does).
  - Once right, it stays right until the ignition is off.
  - The built-in speed-camera warning sends the same `c07`, which put them right by itself.
- This build sends the `c07` and writes the three texts again **at each route's first picture** (from v1.7.14) and **before the first text after CarPlay connects** (from v1.8.02), never during a warning. Confirmed on the 2026-12-08 and 12-09 drives.
- Guess: `00 26 00 17 02` looks like a switch between frame 38 (0x26) and frame 23 (0x17), and the switch puts right a HUD that started in another layout state.

### When the built-in navigation writes the text cells (log)

When two programs write the same cell, the last one shows. Knowing when the built-in navigation (device 200d) writes tells when to write ours again. Our MOST client sees the cluster's **answers** only, not what was written.

- **38-45 s after the head unit boots**: set-up on 82/00 (0x200, 0x22B, 0x226) until about 36 s, then SetText on 82/02 (the HUD) to 1a, 1c, 1b (about 39 s) and 0x29, 0x2b, 0x2a (about 40 s). The same in every boot log of 2026-12-08/09. Our street and time written before were gone from the HUD (empty texts, guess). Whether it touches the picture cells is not in the log.
  - v1.8.04: these answers within 2 min of the boot make this build draw its whole screen again (texts, pictures, panel) 1.5 s after the last of them.
- **During a speed-camera warning**: distance and unit (1b, 1c), the distance bar (0x35) and `c07`. The street (1a) at a warning's start sometimes, not always. Never the picture or lane cells, so our street can stay on the HUD through a warning.
- **Check Control messages** (seatbelt and the like, text on the cluster) come on e0/00 fkt 204/200, not on the HUDTerminal (82). The ice warning probably too; not checked.
- **Careful**: the answers to our texts go to the built-in navigation (200d) too. Telling the writer by the answer alone takes ours for the navigation's. This build counts a text answer as the navigation's only **when none of ours was written in the last 2 s**.

### Text codings

- The 6WB takes Latin text as **ISO-8859-15** (coding 01; JayJay3071/nbt-android-auto's verified value). The middle dot `·` (0xB7) goes in it too.
- **Hangul shows when sent as UTF-16BE** (coding 00): street names and "목적지 도착" both show. **seen**
- This build sends **at most 32 characters** a cell; how many show is the width rule above.

### What this build writes (v1.8.04)

| When | Street cell | Distance and unit |
| --- | --- | --- |
| Guiding | `0:12 · 가나로` (time left h:mm, rounded down; can be off in Setup) | the distance to the turn |
| Departure, 10 s | `0:12 · 3.2km 남음 · destination` (the destination mostly cut on the cluster) | before the GPS: empty |
| A new song, 5 s | `♬ title - artist` (parts in brackets left out) | unchanged |
| Route ended near the destination | `목적지 도착` | empty |
| No route | `가나다동 · 가나로` (district · road) | driving time `0:05` |

- Every separator is the small middle dot `·` with a space on each side; every time is h:mm.
