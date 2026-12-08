# HUD 글자 (SetText 0x210)

English: [below](#english)

차: BMW F33 LCI, 6WB + HUD, 한국 · 정리: 2026-12-08 · [모음으로](README.md)

글자 칸: 26(0x1a) 길 이름, 27(0x1b) 거리 숫자, 28(0x1c) 단위. 계기판과 HUD 모두 같은 번호입니다. [cells-6wb.md](cells-6wb.md)

## 거리 글자가 오른쪽으로 밀림 — 확인

- **증상**: 시동을 건 뒤 HUD의 거리 숫자와 단위가 오른쪽으로 밀려 길 안내 화살표에 붙어 나옵니다. 계기판은 정상입니다. 2026-12-07부터 시동마다 보였습니다(원인 모름).
- **고치는 법**: HUD(82/02)에 **`c07` `00 26 00 17 02`** 를 보내면 거리와 단위가 잠깐 사라지고, **글자를 다시 쓰면 제자리에** 나옵니다.
  - UTF-16으로 다시 쓸 필요는 없습니다(평소 코드로 충분).
  - 한 번 바로잡히면 그 시동 동안 유지됩니다.
  - 순정 단속카메라 경고 때도 같은 `c07`이 와서 저절로 바로잡혔습니다.
- 이 수정판(v1.7.14부터)은 **경로마다 첫 그림을 그릴 때** `c07`을 보내고 글자 셋을 다시 씁니다. 경고 중에는 보내지 않습니다. 2026-12-08 운행에서 정상 확인.
- 추측: `c07`의 값 `00 26 00 17 02`는 판 38(0x26)과 판 23(0x17) 사이를 바꾸는 신호로 보이고, HUD가 시동 때 다른 배치 상태로 시작하는 것을 이 전환이 바로잡는 것으로 봅니다.

## 글자 코드

- 6WB는 **ISO-8859-15**(코드 01)로 라틴 글자를 받습니다(JayJay3071/nbt-android-auto의 확인값).
- **한글은 UTF-16BE**(코드 00)로 보내면 나옵니다. 길 이름, "목적지 도착" 모두 보입니다. **확인**
- 계기판 글꼴에 없는 글자는 `?`로 나옵니다. **확인**
  - 꺾인 화살표 `↰ ↱ ↶`(U+21B0, 21B1, 21B6)는 `?`.
  - 곧은 화살표 `← → ↑ ↖ ↗`(U+2190–2197)는 나옴. 한국 표준(KS X 1001)에 있는 화살표라 그런 것으로 봅니다(추측).
- 한 칸에 32글자까지 보냅니다(이 수정판의 제한). HUD 길 이름 칸은 그보다 좁아서 긴 이름은 잘립니다. 몇 글자까지 보이는지는 HUD 크기 설정에 따라 다를 수 있습니다(추측).

---

<a id="english"></a>

## English

# HUD texts (SetText 0x210)

Car: BMW F33 LCI, 6WB + HUD, Korea · compiled 2026-12-08 · [index](README.md#english)

Text cells: 26 (0x1a) street, 27 (0x1b) distance, 28 (0x1c) unit, the same numbers on the cluster and the HUD. [cells-6wb.md](cells-6wb.md#english)

### The distance text shifted right (seen)

- **Symptom**: after the ignition the HUD's distance and unit are shifted right, against the turn arrow. The cluster is fine. Seen at every start from 2026-12-07 (cause unknown).
- **Fix**: send **`c07` `00 26 00 17 02`** to the HUD (82/02): distance and unit vanish for a moment, and **writing the texts again puts them in place**.
  - No need to write them as UTF-16 (the usual coding does).
  - Once right, it stays right until the ignition is off.
  - The built-in speed-camera warning sends the same `c07`, which put them right by itself.
- This build (from v1.7.14) sends the `c07` and writes the three texts again **at each route's first picture**, never during a warning. Confirmed on the 2026-12-08 drive.
- Guess: `00 26 00 17 02` looks like a switch between frame 38 (0x26) and frame 23 (0x17), and the switch puts right a HUD that started in another layout state.

### Text codings

- The 6WB takes Latin text as **ISO-8859-15** (coding 01; JayJay3071/nbt-android-auto's verified value).
- **Hangul shows when sent as UTF-16BE** (coding 00): street names and "목적지 도착" both show. **seen**
- A character missing from the cluster's font shows as `?`. **seen**
  - The bent arrows `↰ ↱ ↶` (U+21B0, 21B1, 21B6): `?`.
  - The plain arrows `← → ↑ ↖ ↗` (U+2190-2197) show; they are in the Korean standard set (KS X 1001), which is probably why (guess).
- At most 32 characters a cell are sent (this build's limit). The HUD's street field is narrower and cuts long names; how many show may depend on the HUD's size setting (guess).
