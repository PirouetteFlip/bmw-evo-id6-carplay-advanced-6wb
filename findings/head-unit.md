# 헤드유닛 (NBT Evo, QNX)에서 걸린 것

English: [below](#english)

차: BMW F33 LCI (iDrive 6, NBT Evo) · 정리: 2026-12-08 · [모음으로](README.md)

헤드유닛에서 도는 프로그램을 만들며 걸렸던 것입니다. 자세한 구조는 [AGENTS.md](../AGENTS.md)에 있습니다.

## USB

- **USB 메모리는 FAT32로.** NTFS 메모리에서는 설치(읽기)는 되었지만 로그 복사(쓰기)가 되지 않았습니다. FAT32로 바꾸니 됐습니다. 추측: QNX가 NTFS를 읽기 전용으로 붙입니다.
- USB를 꽂은 뒤(특히 재시작 직후) 인식까지 수십 초 걸립니다. 그 전에 USB를 찾으면 "폴더 없음"이 됩니다. 미디어 화면에 USB가 뜬 뒤 쓰는 것이 안전합니다.
- 헤드유닛에서는 zip을 풀 수 없습니다. 휴대폰에서 풀면 폴더가 이중으로 생길 때가 있습니다.

## 권한

- 메뉴 플러그인이 도는 HMI 프로세스는 USB에 쓰지도, 헤드유닛을 직접 재시작하지도 못했습니다. root로 도는 mm-ipod(CarPlay의 iAP2 프로세스)에게 파일로 부탁해서 했습니다.
- mm-ipod가 띄우는 자식 프로세스는 `LD_PRELOAD`를 물려받습니다. 스크립트를 띄울 때는 빼고 띄웁니다.
- Connectivity(CarPlay 서비스)는 죽어도 스스로 다시 뜨지 않습니다. 재시작해야 합니다. 그 런처(`CONN_MOCCA`)를 멈추면 약 1분 뒤 헤드유닛이 리셋됩니다.

## 시계와 로그

- 헤드유닛 시계는 UTC입니다. 차 시각은 계기판의 시각 메시지(MOST `fkt 515`)로 알아서 로그 이름과 시각을 맞춥니다.
- `/dev/shmem`(메모리)는 재시작하면 지워지고, `rename()`이 없으며, `O_TRUNC`로 열면 잠깐 빈 파일이 보입니다. 같은 크기로 제자리에 덮어씁니다.

## 도구

- `head`, `awk`, `printf`, `tar`, `sed`, `date` 등이 없거나 노드마다 다릅니다. 스크립트는 `ksh`와 기본 명령만으로 씁니다.
- C 라이브러리에 소수점 연산 함수가 없고, `%`(나머지)도 라이브러리 함수가 없어 플러그인이 거부됐습니다. 정수 연산만 씁니다.

---

<a id="english"></a>

## English

# The head unit (NBT Evo, QNX): what got in the way

Car: BMW F33 LCI (iDrive 6, NBT Evo) · compiled 2026-12-08 · [index](README.md#english)

What got in the way while building programs that run on the head unit. The full picture: [AGENTS.md](../AGENTS.md).

### USB

- **Format the stick FAT32.** From an NTFS stick installing (reading) worked but copying the logs (writing) did not; FAT32 fixed it. Guess: QNX mounts NTFS read-only.
- After plugging in (above all right after a restart) the stick takes tens of seconds to appear; looking for it before that finds "no folder". Wait until the media screen shows it.
- The head unit cannot unzip; unzipping on a phone sometimes nests the folder twice.

### Permissions

- The HMI process the menu plugin runs in could neither write to USB nor restart the head unit; mm-ipod (CarPlay's iAP2 process, root) does it on a request through a file.
- mm-ipod's children inherit its `LD_PRELOAD`; start scripts without it.
- Connectivity (the CarPlay service) does not come back by itself when it dies: restart. Stopping its launcher (`CONN_MOCCA`) resets the head unit about a minute later.

### Clock and logs

- The head unit's clock is UTC; the car's time comes from the cluster's time message (MOST `fkt 515`) for log names and times.
- `/dev/shmem` (RAM) is gone after a restart, has no `rename()`, and `O_TRUNC` shows an empty file for a moment: write in place at a fixed size.

### Tools

- `head`, `awk`, `printf`, `tar`, `sed`, `date` and others are missing or differ between the two nodes: scripts use `ksh` and the basic commands.
- No soft-float helpers, and no library function for `%` by a variable (the HMI refused the plugin): integers only, divisions by hand.
