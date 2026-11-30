# bmw-evo-id6-carplay-advanced-6wb

**아이폰 CarPlay 길 안내(네이버지도 등)를 BMW 계기판과 HUD에 띄우는 프로그램**인 CarPlay Advanced(ghackt 배포본)를, BMW 6WB 디지털 계기판 + HUD 차에 맞게 고친 개인 수정판입니다.

[설치](#설치) · [메뉴](#메뉴) · [문제가 생겼을 때](#문제가-생겼을-때) · [변경 기록](CHANGELOG.md) · [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) · **[English](#english)**

## 원본에서 개선한 점

원본(ghackt 1.5.0, 1.5.1)과 비교해 운전할 때 달라지는 점입니다. 누르면 그림과 설명으로 갑니다.

- [**단속카메라 경고가 가려지지 않아요.**](#단속카메라-경고) HUD는 경고가 끝날 때까지 경고만 보여 줘요.
- [**경고 중에도 계기판에는 길 안내가 계속 나와요.**](#단속카메라-경고) HUD만 경고에 양보해요.
- [**길안내 화살표가 더 보기 좋아졌어요.**](#길-안내-화살표) 네이버지도와 비슷한 모양이고, 회전교차로도 제대로 그려요.
- [**차선 안내가 칸으로 나뉘어요.**](#차선-안내) 추천 차선은 빨간색이에요.
- [**노트북, 휴대폰 없이 USB로 설치해요.**](#usb로-업데이트와-로그-복사) 로그도 USB로 꺼내요. (v1.4 이상)

### 단속카메라 경고

![단속카메라 경고 때 원본과 이 수정판의 HUD·계기판 비교](docs/design/camera-warning-timeline.png)

한국에서는 순정 내비가 단속카메라 경고(남은 거리 막대와 제한 속도)를 HUD에 띄웁니다. 원본은 이 경고와 CarPlay 길 안내가 같은 화면에 번갈아 그려서, HUD의 남은 거리 숫자가 카메라까지 거리와 다음 회전까지 거리로 번갈아 바뀌었습니다.

이 수정판은 경고가 뜨면 **HUD에서는 CarPlay를 잠시 멈추고 경고만** 보여 줍니다. 그동안 **계기판은 다음 회전과 남은 거리를 계속** 보여 줍니다. 경고가 끝나면(순정 내비가 그리기를 멈추거나 차가 100 m쯤 지나가면) HUD도 길 안내로 돌아옵니다.

CarPlay는 차에 단속카메라 정보를 보내지 않으므로, 경고 자체는 순정 내비가 띄우는 것입니다. HUD 없는 차(6WA, MINI, HUD 없는 6WB)는 경고 동안 CarPlay 그림 전체가 멈춥니다.

### 길 안내 화살표

![원본 그림(왼쪽)과 이 수정판 그림(오른쪽) 비교](docs/design/compare-turn-by-turn-v1.0-v1.1.png)

길 안내 그림 54가지를 네이버지도 비율로 새로 그렸습니다. 테두리 없이 면만 채우고, 계기판 화면의 실제 픽셀에 맞춰 그려서 가장자리가 깔끔합니다. 계기판에서는 그림 칸을 가득 채워 더 크게 나옵니다. 6WB 계기판이면 설정 없이 자동으로 쓰이고, 좌측통행 나라에서는 좌우를 뒤집어 그립니다.

**회전교차로**: 네이버지도는 회전교차로를 "회전교차로에서 직진"처럼 직진 종류로 보낼 때가 있어서, 원본은 그냥 직진 화살표를 띄웠습니다. v1.4부터는 안내 문구에 "회전교차로"가 있으면 회전교차로 그림으로 바꾸고, 문구(직진, 우회전, 좌회전, 유턴, N시 방향)에 맞는 출구를 그립니다.

![원본의 직진 화살표와 이 수정판의 회전교차로 그림](docs/design/roundabout-straight-v1.4.png)

### 차선 안내

![v1.4 계기판과 HUD의 길 안내와 차선 칸 (밤 색)](docs/design/v1.4-lanes.png)

원본은 화살표 밑에 차선 화살표를 작은 줄로 붙여 그렸습니다. 이 수정판은 **차선마다 칸으로 나누고 세로선으로 구분**해서 몇 번째 차선인지 세기 쉽습니다.

- **계기판**: 화면 맨 아래 차선 정보 줄에 또렷하게 그리고, 위쪽 화살표는 그림 칸을 가득 채웁니다.
- **HUD**: 화살표 밑에 작은 칸으로 그립니다. (HUD 자체의 차선 줄은 아직 쓸 수 없습니다. [목표와 지금 상태](#hud-차선-정보-목표-지금-상태-확인한-것-개발용))
- **색**: 내비가 추천하는 차선은 빨강, 갈 수 있는 차선은 주황(낮에는 흰색), 가지 않는 차선과 가지 않는 갈래는 어두운 색입니다.
- **차선이 많을 때**: 최대 6칸입니다. 7차선부터는 가운데에 같은 차선이 이어지는 부분을 "…" 한 칸으로 줄입니다.

<details><summary>차선 화살표 전체 보기 (35가지, 상태별 색)</summary>

![계기판 차선 화살표 전체 (v1.4, 밤 색)](docs/design/lanes-all-v1.4-night.png)

U = 유턴, L = 좌회전, S = 직진, R = 우회전. "→"는 그 차선에서 갈 쪽(밝게 표시)입니다.

![원본 차선 화살표(왼쪽)와 이 수정판(오른쪽) 비교](docs/design/compare-lanes-v1.0-v1.1.png)

</details>

### USB로 업데이트와 로그 복사

![CarPlay Advanced Settings 메뉴 예시. 아래 두 줄이 USB 버튼](docs/design/menu-usb-v1.4.png)

v1.4부터 메뉴에 USB 버튼 두 개가 생겼습니다. 노트북이나 휴대폰 없이 USB 메모리만 있으면 됩니다. (그림은 예시이고 실제 화면은 글꼴과 색이 다릅니다.)

- **Install update from USB**: [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)의 zip을 풀어 나온 `CPA_own_v…` 폴더를 USB 맨 위에 넣고 누르면, 그중 가장 높은 버전을 설치합니다. 끝나면 헤드유닛을 다시 시작하세요. HUD 전용 설치에서만 됩니다.
- **Copy logs to USB**: 문제가 생겼을 때 누르면 로그 파일을 USB 맨 위에 복사합니다. 그 파일을 이슈에 올려 주시면 됩니다.
- 성공하면 체크 표시가 5초 동안 켜집니다.

처음 v1.4를 설치할 때는 아직 SSH가 필요합니다([설치](#설치)). 그다음 버전부터 USB만으로 됩니다. 자세한 동작은 [USB 버튼 자세히](#메뉴)에 있습니다.

## 원본과 차이

**이 수정판 최신: v1.5** / **비교 기준: ghackt 1.5.1** (원본 최신). 6WB 계기판 + HUD 차에서 보이는 차이입니다.

| 보이는 곳 | 원본 | 이 수정판 |
| --- | --- | --- |
| 단속카메라 경고 때 HUD | 경고와 길 안내가 번갈아 깜빡임 | 경고만 깔끔하게, 끝나면 길 안내로 돌아옴 |
| 단속카메라 경고 때 계기판 | 경고와 길 안내가 섞임 | 길 안내가 계속 나옴 |
| 길 안내 화살표 | 테두리가 있는 예전 그림 | 네이버지도와 비슷한 새 그림. 계기판에서는 더 크게 |
| 차선 안내 | 화살표 밑 작은 줄, 차선 구분 없음 | 차선마다 칸으로 나뉨. 계기판은 맨 아래 줄에 또렷하게, HUD는 화살표 밑. 추천 차선은 빨강 |
| 회전교차로 | 네이버지도가 직진으로 보내면 직진 화살표 | 회전교차로 그림 |
| 문제가 생겼을 때 | 노트북이나 SSH로 로그 꺼내기 | 메뉴 버튼으로 로그를 USB에 복사 |
| 업데이트 | 노트북이나 SSH 필요 | 다음 버전부터 USB만으로 (메뉴 버튼) |

<details><summary>자세한 비교 (설정·개발용)</summary>

| 항목 | ghackt 1.5.1 | 이 수정판 v1.4 |
| --- | --- | --- |
| 단속카메라 경고 (6WB + HUD) | 순정 경고와 CarPlay 그림·글자가 HUD에서 번갈아 덮어씀 (거리 숫자가 카메라 거리와 번갈아 보임) | 경고 중 HUD는 순정 경고를 그대로 두고, 계기판은 CarPlay 안내를 계속 갱신 |
| 단속카메라 경고 (6WA·MINI, HUD 없는 6WB) | 순정이 그리는 동안 잠깐 멈추고, 4초 조용하면 다시 그림 | 경고 중 CarPlay 그림 전체를 멈춤 (6WA 미확인) |
| 경고가 끝난 뒤 | - | 막대 0 뒤 순정 글자가 3초 조용하거나 100 m를 가면 다시 그림. 막대 신호 없이 150 m를 가거나 경로가 끝나도 끝. 5초 뒤 한 번 더 전체를 그림 |
| 길 안내 그림 | Mapbox 그림 (테두리 있음) | 네이버지도 비율로 새로 그린 54종, 테두리 없이 채우기만 |
| 차선 정보 | 화살표 아래 줄 (Mapbox 그림) | 새로 그린 35종을 차선마다 칸으로 나눠 그림 (세로선 구분, 최대 6칸, 7차선부터 같은 차선이 이어지는 가운데를 "…" 한 칸으로). 계기판은 차선 정보 줄(바닥 28 높이 칸, 화살표 높이 `hud_lane_h`), HUD는 그림 칸 아래(한 칸 20×20) |
| 차선 색 | 갈 차선 흰색, 나머지 회색 | 추천 차선 빨강(5), 갈 수 있는 차선 주황/흰(4), 못 가는 차선과 안 가는 갈래 진빨/진회색(3), 구분선 2 |
| 회전교차로 | 아이폰이 보낸 종류대로 | 직진 종류로 오면서 안내 문구에 "회전교차로"가 있으면 회전교차로 그림 (문구의 직진·우회전·좌회전·유턴·N시 방향으로 출구) |
| 새 그림이 나오는 차 | - | 모든 6WB (설정 없이). 좌측통행은 좌우 반전. 6WA·MINI는 [예전 그림](#새-그림이-나오지-않는-계기판) |
| 그림 상자 | `hud_box_1` 없으면 원본 위치 | `hud_box_1` 없으면 그림판 안 가장 큰 정사각형, 너무 크면 그림판 안으로 줄임 |
| 새 그림을 거부하는 계기판 | - | 그 세션은 예전 그림으로 바꿈 |
| 로그 | 새 연결마다 덮어씀, 자세한 줄은 debug_log를 켤 때만 | 시각·화면·보낸 값 전부, 직전 2개 보관 (`rghook.log.1`, `.2`), 세션당 최대 20 MB이며 남은 공간의 절반까지, 새 그림인지와 그 이유 |
| 메뉴 | HUD effects: 채우기, 깜빡임, 효과 색, 디버그 로그 | Debug logs: CarPlay debug log, HUD debug log만 (v1.3에서 이름 바꿈). Restart CarPlay 아래에 Copy logs to USB, Install update from USB ([USB 버튼](#usb로-업데이트와-로그-복사), v1.4) |
| 스위치 | `hud_fill`, `hud_blink`, `hud_convex` 등 | 없앰 ([없앤 스위치](#없앤-스위치)). `hud_lane_row`, `hud_art_big`, `hud_art` 등 추가 ([스위치](#스위치)) |

</details>

## 내 차에 맞을까

| 차 | 이 수정판에서 |
| --- | --- |
| 6WB 디지털 계기판 + HUD | 위 차이가 모두 적용됩니다 (만든 사람의 차, BMW F33 LCI) |
| 6WB 디지털 계기판, HUD 없음 | 계기판 쪽은 모두 적용. 카메라 경고 중에는 CarPlay 그림이 잠시 멈춥니다 |
| 6WA 계기판, MINI 계기판 | 카메라 경고 우선만 적용, 화살표와 차선 그림은 원본 그대로 (확인 안 함) |
| Ethernet KOMBI (G 시리즈 등) | 원본과 같습니다 (이 수정판에서 바꾼 것 없음) |

시험한 것은 **BMW F33 LCI, NBT EVO iDrive 6, 6WB + HUD, 한국, 네이버지도** 한 대뿐입니다. 다른 6WB 차에서도 설정 없이 동작하도록 만들었지만 확인한 적은 없습니다.

<details><summary>새 그림이 나오지 않는 계기판 (자세히)</summary>

- **6WA 계기판, MINI 계기판.** 6WB는 221×158 그림판(31, 32번)에 계기판 화소 그대로 그리는 방식이라, 새 그림을 그 화소에 맞춰 1/16 단위로 보낼 수 있습니다. 6WA와 MINI는 이보다 작은 그림 칸(5, 6번, 예: 120×72, 126×77)에 원본의 그림 좌표를 줄여서 그리는 다른 경로를 씁니다. 이 경로에는 새 그림을 연결하지 않았습니다. 시험할 차가 없어서, 잘못 그려져도 확인할 방법이 없기 때문입니다. 이 계기판에서는 원본 1.5.1과 같은 예전 그림이 나옵니다.
- **6WB인데 6WA 방식으로 그리는 계기판.** F30 일부 6WB처럼 221×158 그림판이 없는 계기판은 원본이 6WA 방식으로 바꿔 그립니다 (ghackt 이슈 #13). 이 경우도 위와 같이 예전 그림입니다. 로그에 `cluster layout 6WA after all`이 찍힙니다.
- **9차선 이상.** 차선 정보는 8개까지 받아서 최대 6칸으로 그립니다.

로그에서 어느 쪽인지 확인하는 명령 (헤드유닛 SSH, CarPlay로 길 안내를 한 번 시작한 뒤):

```sh
grep -e "personal build" -e "v1.3:" -e "v1.4:" -e "cluster layout" /var/iap/rghook.log
```

</details>

> **주의.** 개인이 자기 차 한 대에서 쓰려고 만든 것입니다. 본인 소유 차량에서, 본인 책임으로만 쓰십시오. 헤드유닛·차량·보증에 생기는 일은 전부 설치한 사람의 책임이며, 어떤 보증도 없습니다 ([LICENSE](LICENSE)). 운전 중에는 조작하지 마십시오.

## 설치

필요한 것: **ENET 케이블**(OBD ↔ 이더넷), 시동 ON, 그리고 **헤드유닛 SSH가 열려 있어야** 합니다. SSH는 [Bavarian SSH 클라이언트](https://ssh.bavarian-aa.uk/)(Windows·Android·macOS·Linux, 무료)로 엽니다. 이 SSH는 헤드유닛을 다시 켜면 닫히므로 설치할 때마다 엽니다.

[릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)에서 최신 zip을 받아 풀고, 아래 중 하나로 설치합니다. 자세한 순서는 [설치 안내서](docs/install/INSTALL.md)에 있습니다.

- **컴퓨터(Mac, Linux)에서 설치 스크립트로:** 컴퓨터를 ENET 케이블로 차에 연결하고 스크립트를 실행합니다.
- **USB + SSH로 (휴대폰 SSH 앱 또는 Windows):** 압축 푼 폴더를 USB에 넣어 차에 꽂고, SSH로 접속해 헤드유닛에서 직접 설치합니다. Windows는 기본으로 들어 있는 SSH(PowerShell)로 됩니다.
- **v1.4가 설치된 뒤에는:** 다음 버전부터 메뉴의 **Install update from USB** 버튼으로 USB만 꽂아 설치합니다 (SSH 필요 없음).

설치 앱(ghackt의 CarPlay Advanced Installer)으로 설치하면 이 수정판이 아니라 ghackt 버전이 설치됩니다. 되돌리려면 원본이나 이전 버전을 같은 방법으로 다시 설치하면 됩니다. 설치할 때마다 이전 파일은 헤드유닛에 백업됩니다.

## 메뉴

Media/Radio → **CarPlay Advanced Settings**. (iDrive 6은 차에 앱 기능(A4A)이 코딩되어 있어야 메뉴가 보입니다.)

| 메뉴 | 하는 일 |
| --- | --- |
| CarPlay directions in HUD | CarPlay 길 안내를 계기판과 HUD에 띄우기 (켜고 끄기) |
| Debug logs | 문제를 찾을 때 켜는 자세한 로그 두 가지 |
| Car and HUD type | 계기판·HUD 종류. 보통 Automatic 그대로 둡니다 |
| Restart CarPlay | 설정을 바꾼 뒤 CarPlay만 다시 시작 |
| Copy logs to USB | 로그를 꽂아 둔 USB 맨 위에 복사 (v1.4) |
| Install update from USB | USB 맨 위의 `CPA_own_v…` 폴더 중 가장 높은 버전 설치, 끝나면 헤드유닛 재시작 (v1.4) |

USB 버튼은 성공하면 체크 표시가 5초 동안 켜집니다.

<details><summary>USB 버튼 자세히</summary>

- **Copy logs to USB**: 파일 이름은 `cpa_월일_시분_파일이름`입니다 (`rghook.log`과 그 이전 2개, `carplaymenu.log`, 업데이트 로그). 폴더는 만들지 않습니다.
- **Install update from USB**: 폴더 이름은 `CPA_own_v1.5`처럼 버전이 붙어 있으면 되고, zip을 풀면 생기는 같은 이름 이중 폴더(`CPA_own_v1.5/CPA_own_v1.5`)도 찾습니다. 그 안에 `plugin/`, `VERSION.txt`, `carplay-advanced.sh`가 있어야 합니다. 헤드유닛 안(`/fs/sda1/opt/cpa-own`)으로 복사한 뒤 SSH 설치와 같은 명령(`install --mode hud --yes`)으로 설치하고, 설치 로그를 USB에 `cpa_…_update.log`로 남깁니다. HUD 전용 설치에서만 됩니다 (전체 설치는 HMI 확인에 컴퓨터가 필요해서 거절합니다).
- CarPlay가 연결되어 있으면 mm-ipod 쪽(`librghook`)이 일을 맡고, 연결이 없으면 메뉴(HMI)가 직접 합니다. 로그: `/dev/shmem/carplaymenu-usb.log`.

</details>

## 문제가 생겼을 때

1. 메뉴의 **Copy logs to USB**로 로그를 USB에 받습니다 (v1.4 이상). 그 전 버전은 SSH로 `/var/iap/rghook.log`를 꺼냅니다.
2. [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)에 차종, 계기판(6WA / 6WB / MINI), HUD 여부, 내비 앱, 무엇이 어떻게 보였는지(사진이 있으면 좋습니다)와 로그를 올려 주세요.

## 아직 안 되는 것

- **HUD 자체의 차선 정보 줄은 화면에 나오지 않습니다.** 그래서 HUD에서는 차선 정보를 화살표 밑에 작게 그립니다. 순정 내비가 카메라 경고 때 HUD에 띄우는 차선 띠 자리를 아직 찾지 못했습니다 ([아래](#hud-차선-정보-목표-지금-상태-확인한-것-개발용)). 아시는 분은 이슈나 PR로 알려 주십시오.
- **CarPlay는 단속카메라 정보를 차로 보내지 않습니다.** 카메라 경고는 순정 내비의 것을 그대로 씁니다.

### HUD 차선 정보: 목표, 지금 상태, 확인한 것 (개발용)

**목표**: 순정 내비는 카메라 경고 때 HUD 그림 칸 바로 아래에 차선 정보 띠를 띄웁니다 (첫 사진, 노란 테두리). 이 자리에 CarPlay 차선 정보를 그리는 것이 목표입니다 (두 번째, 합성 이미지).

![순정 내비가 HUD에 띄운 차선 정보](docs/design/hud-lanes-stock.jpg)

![목표: 같은 자리에 CarPlay 차선 정보 (합성 이미지)](docs/design/hud-lanes-goal.jpg)

**지금 상태**

- 계기판: 차선 정보를 6WB의 차선 정보 줄 칸(35, 36번, 283×40)에 그리면 화면 맨 아래에 나옵니다. 다만 이 줄의 위쪽이 계기판 배경의 그라데이션으로 흐려져, 화살표 머리와 회색(가지 않는 차선) 화살표가 잘 보이지 않습니다 (Comfort 야간에서 특히).
- HUD: 같은 차선 정보 칸(35, 36번)에 그려도 아무것도 보이지 않습니다.
- 그래서 v1.2부터 계기판과 HUD 모두 차선 정보를 길 안내 그림 칸(31, 32번) 안에 길 안내 화살표와 함께 그립니다. 화살표는 위쪽, 차선 정보는 아래쪽입니다. HUD 그림 칸이 120×72로 작아서 차선 정보가 작게 나옵니다(5차선까지 한 칸 22, 8차선이면 15).
- v1.4: 계기판은 다시 차선 정보 줄에 그립니다. 칸을 배경의 맨 아래 가로선 밑(높이 28)으로 낮추고 세로선으로 나눠, 그라데이션에 걸리지 않게 했습니다 (순정 계기판의 차선 표시 방식). HUD는 그대로 그림 칸 아래입니다.

**확인한 것** (칸 번호는 10진수, 82/00 = 계기판, 82/02 = HUD)

- HUD(82/02)는 크기 질문(C04)에 42칸이 답합니다. 차선 정보 칸 35, 36번은 184×17이고, 가로 띠 모양 칸도 있습니다 (9, 10: 184×17 / 2, 24, 25: 250×27 / 39, 40: 250×31).
- v0.9–v1.1은 HUD의 35, 36번에 차선 정보를 그렸습니다. 거절 응답은 없었지만 화면에는 나오지 않았습니다.
- 크기를 답한 HUD 42칸 전부에 테두리와 네모를 그리고 보이게(204) 켜 보았습니다. 보인 것은 그림 칸(31–34번, 120×72)과 세로 막대(14×54)뿐이었습니다.
- 순정 내비는 카메라 경고 때 HUD 그림 칸 바로 아래에 원근감 있는 차선 정보 띠를 띄웁니다. 그러니 HUD에 차선 정보 자리 자체는 있습니다.
- 우리 로그에는 순정 내비가 보낸 호출에 대한 HUD의 답장만 잡힙니다. 순정이 35, 36번에 그린 흔적은 없었습니다. 순정이 경고 시작 때 HUD로 보내는 것은 C07 `00 26 00 17 02`(38번 판, 23번 패널, 값 2) 정도입니다.
- 순정이 계기판에 그릴 때도 답장으로 잡힌 것은 글자(26–28, 41–43번)와 거리 막대(53번)뿐이었습니다. 순정의 화살표와 차선 정보 그림이 어떤 호출로 그려지는지는 모릅니다.

**아직 해 보지 않은 것**

- HUD에서 큰 판(1, 16, 19, 20, 38, 44, 45번)을 보이게 켠 뒤 차선 정보 칸이 나타나는지
- C07로 38번 판 위의 다른 패널을 앞으로 꺼내 보기
- 순정 내비가 쓰는 칸을 지워 보아 순정 차선 정보 띠가 어느 칸인지 가리기

## 자세한 내용 (설정·개발용)

<details><summary>스위치 (설정 파일)</summary>

대부분은 바꿀 필요가 없습니다. `/var/opt/hmi/data/rw/carplaymenu/` 아래의 파일로 바꾸고, 바꾼 뒤 아이폰을 다시 연결하면 적용됩니다.

| 파일 | 기본 | 뜻 |
| --- | --- | --- |
| `hud_bar_hold` | 300 | 경고 유지 안전장치 시간(초) |
| `hud_bar_turn` | 60 | 경고 중 새 CarPlay 안내가 왔을 때 막대 신호를 기다리는 시간(초) |
| `hud_bar_quiet` | 3 | 막대 0 뒤, 순정 내비 글자가 이만큼 조용하면 다시 그림(초) |
| `hud_bar_quiet_max` | 20 | 막대 0 뒤 다시 그리기까지 최대 대기(초) |
| `hud_bar_move` | 150 | 막대 신호 없이 이만큼 가면 경고 끝(m). 0이면 끔 |
| `hud_tail_move` | 100 | 막대 0 뒤 이만큼 가면 바로 다시 그림(m). 0이면 끔 |
| `hud_bar_again` | 5 | 복귀 뒤 한 번 더 전체를 그리기까지(초). 0이면 끔 |
| `hud_log_mb` | 20 | 세션당 로그 최대 크기(MB). v1.3부터 남은 공간의 절반을 넘지 않음 |
| `hud_lane_row` | 1 | 계기판 차선 정보를 차선 정보 줄 칸에 그리고 계기판 화살표는 그림 칸 가득 (v1.4부터 기본 1). 0이면 계기판도 HUD처럼 그림 칸 아래에 (HUD는 늘 그림 칸) |
| `hud_lane_h` | 26 | 계기판 차선 정보 줄의 화살표 높이 (16–32 px, v1.4). 칸은 28 높이로 고정, 화살표는 칸 바닥에 붙음 |
| `hud_art_big` | 0 | 1이면 차선 정보가 없을 때 화살표를 그림 칸 가득 그림 (HUD, `hud_lane_row` 0의 계기판) |
| `hud_art` | 1 | 0이면 예전 그림 (새 그림이 이상할 때 비교용, v1.3) |
| `hud_box_1` | 자동 | 계기판 그림 상자 "x0 y0 x1 y1". 없으면 그림판 안의 가장 큰 정사각형, 그림판보다 크면 안으로 줄임 (v1.3) |
| `hud_box_2` | 자동 | HUD 그림 상자 "x0 y0 x1 y1". 없으면 HUD가 답한 크기에 맞춤. `full`이면 계기판과 같은 좌표 |
| `hud_linewidth` | 3 | 예전 그림의 테두리 두께 (1.5.1부터 3). 6WB의 새 그림은 테두리가 없어서 효과 없음 |
| `hud_log_other` | 1 | 82번 외 기록. 0 안 함, 2 전부 |
| `debug_log` | 없음 | 파일이 있으면 아이폰 신호를 전부 기록 |

**없앤 스위치** (파일이 남아 있어도 읽지 않거나 무시합니다. 지우지 않아도 됩니다)

| 파일 | 없앤 버전 | 이유 |
| --- | --- | --- |
| `hud_fill` | v1.3 (메뉴는 v1.1) | 진행 채우기 효과. 켜져 있으면 새 그림이 꺼졌음. 메뉴에서 뺀 기능이라 무시 |
| `hud_blink` | v1.3 (메뉴는 v1.1) | 깜빡임 효과. 이유는 `hud_fill`과 같음 |
| `hud_colour` | v1.3 (메뉴는 v1.1) | 위 두 효과의 색. 효과가 없어서 쓰이지 않음 |
| `hud_convex` | v1.3 | 그림을 볼록한 조각으로 나눠 보냄. 새 그림은 오목한 모양이 있어서, 켜져 있으면 새 그림이 꺼졌음 |
| `hud_lane_swap` | v1.2 | `hud_lane_row`가 대신함 |
| `hud_lane_box_1`, `hud_lane_box_2` | v1.2 | 차선 정보를 그림 칸 안에 그리면서 필요 없어짐 |
| `hud_outline` | v1.2 | 테두리 없이 채우기만으로 확정 |
| `hud_log_all` | v1.2 | 로그를 항상 자세히 남김 |
| `hud_log_after`, `hud_log_lines` | v1.2 | `hud_log_mb`가 대신함 |
| `hud_panel_fix` | v1.2 | 동작은 항상 켜짐으로 고정 (경고 뒤 HUD 패널 되살리기) |
| `hud_hide_marker` | v1.2 | 동작은 항상 켜짐으로 고정 (순정 차 위치 표시 숨김) |

</details>

<details><summary>원본 반영 버전</summary>

ghackt가 새 버전을 낼 때마다 이 수정판에 들어갔는지 여기에 적습니다. 표에 없는 버전은 아직 들어오지 않은 것입니다.

| ghackt 버전 | 날짜 | 이 수정판 | 내용 |
| --- | --- | --- | --- |
| 1.5.0 | 2026-11-25 | 처음부터 | 출발점 |
| 1.5.1 | 2026-11-29 | v1.3부터 | 테두리 두께 기본값 6 → 3, 예전 그림의 차선 화살표 최대 폭 26 → 30. 6WB의 새 그림은 테두리가 없고 차선 정보 크기를 따로 정하므로, 예전 그림을 쓸 때만 달라집니다 |

</details>

<details><summary>저장소 구성</summary>

- `src/`, `tools/`, `tests/`, `build.sh`, `carplay-advanced.sh`: 원본 1.5.0의 소스에 이 수정판의 변경을 더한 것. 바뀐 파일은 `src/hud.h`, `src/hudshapes.h`, `src/rghook.c`, `src/cpm.cpp`, `src/texts.py`, `plugin/CarPlayMenu.xml`, `build.sh`, `carplay-advanced.sh`(버전 표시만)이고, 새 그림은 `src/hudart.h`(`tools/hud_art.py`가 `tools/art`의 그림 코드로 만듦)입니다.
- `plugin/`: 빌드한 설치 파일.
- `docs/upstream/`: 원본 1.5.0의 README와 변경 기록, 그대로.
- 커밋은 원본 1.5.0에서 시작해 버전마다 하나씩이고, 버전마다 태그(`v0.4` … `v1.4`)가 있습니다. v0.3은 `release-v0.3` 가지에 있습니다.
- `docs/install/`: 설치 안내서. `docs/design/`: 그림과 색 기록.

</details>

## 라이선스

원본과 같은 **PolyForm Noncommercial License 1.0.0**입니다. 비상업 목적으로만 쓸 수 있습니다. [LICENSE](LICENSE)와 [NOTICE](NOTICE)를 함께 보십시오. BMW, Apple, 네이버와는 관계가 없습니다.

---

<a id="english"></a>

## English

A personal build of **CarPlay Advanced** (ghackt's release of nbtevo-carplay-advanced), which shows the iPhone's CarPlay directions (Naver Map, Apple Maps, ...) on a BMW's instrument cluster and HUD, adapted for BMWs with the **6WB digital cluster + HUD**.

**What's better than upstream (ghackt 1.5.0 / 1.5.1).** Click for pictures and details.
- [**Speed-camera warnings stay readable.**](#speed-camera-warnings) The HUD shows the warning alone until it is over.
- [**The cluster keeps the directions during a warning.**](#speed-camera-warnings) Only the HUD gives way.
- [**Clearer turn arrows**](#turn-arrows), redrawn in Naver Map's style; roundabouts drawn as roundabouts.
- [**Lanes in boxes**](#lanes), with the navigation's recommended lane in red.
- [**Install from USB, no laptop or phone**](#usb-updates-and-logs), and copy the logs to it (v1.4 and later).

### Speed-camera warnings

![HUD and cluster during a speed-camera warning, upstream and this build](docs/design/camera-warning-timeline.png)

In Korea the built-in navigation shows speed-camera warnings on the HUD (a distance bar and the speed limit). Upstream drew the warning and the CarPlay directions on the same screen in turn, so the HUD's distance kept switching between the camera's distance and the next turn's. This build **holds CarPlay back on the HUD while the warning is up**, and **the cluster keeps showing the next turn and distance**. When the warning is over (the built-in navigation stops drawing, or the car has gone about 100 m), the HUD shows the directions again. CarPlay sends no speed-camera data, so the warning itself is the built-in navigation's. Cars without a HUD (6WA, MINI, a 6WB without HUD) pause the whole CarPlay picture during a warning.

### Turn arrows

![Upstream's pictures (left) and this build's (right)](docs/design/compare-turn-by-turn-v1.0-v1.1.png)

All 54 turn pictures are redrawn after Naver Map's proportions: filled without outlines and drawn at the cluster's own pixels, so the edges are clean; on the cluster they fill the picture box. Used on every 6WB without a setting; mirrored for left-hand traffic.

**Roundabouts.** Naver Map sometimes sends a roundabout as a straight maneuver ("회전교차로에서 직진", straight on at the roundabout), so upstream showed a plain straight arrow. From v1.4, when the description names a roundabout, the roundabout is drawn with the exit the text names (straight, right, left, U-turn, N o'clock).

![Upstream's straight arrow and this build's roundabout](docs/design/roundabout-straight-v1.4.png)

### Lanes

![v1.4 cluster and HUD with lane boxes (night colours)](docs/design/v1.4-lanes.png)

Upstream drew a small strip of lane arrows under the turn arrow. This build gives **each lane its own box, with separators**, so the lanes are easy to count.
- **Cluster**: in the lane row at the bottom of the screen; the turn arrow above fills the picture box.
- **HUD**: small boxes under the arrow (the HUD's own lane row is not usable yet: [the goal and where it stands](#hud-lanes-the-goal-where-it-stands-what-was-tried-development)).
- **Colours**: the recommended lane red, lanes you can take orange (white by day), lanes and ways not to take dark.
- **Many lanes**: at most 6 boxes; from 7 lanes the run of like lanes in the middle becomes one "…" box.

<details><summary>All 35 lane arrows and the colours by state</summary>

![All cluster lane arrows (v1.4, night colours)](docs/design/lanes-all-v1.4-night.png)

U = U-turn, L = left, S = straight, R = right; "→" is the way to take in that lane (highlighted).

![Upstream's lane arrows (left) and this build's (right)](docs/design/compare-lanes-v1.0-v1.1.png)

</details>

### USB updates and logs

![The CarPlay Advanced Settings menu, an illustration: the bottom two rows are the USB buttons](docs/design/menu-usb-v1.4.png)

Two menu rows since v1.4; a USB stick is all you need (the picture is an illustration, the car looks different).
- **Install update from USB**: unzip a [release](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases), put its `CPA_own_v…` folder at the top of the stick and press the row: the highest version there is installed. Restart the head unit afterwards. HUD-only installs only.
- **Copy logs to USB**: copies the log files to the top of the stick, for an issue report.
- The tick lights for 5 s on success.

Installing v1.4 itself still needs SSH (see *Install* below); later versions install from USB.

**What you see differently** (this build v1.5 against ghackt 1.5.1, on a 6WB cluster + HUD):

| Where | Upstream | This build |
| --- | --- | --- |
| HUD during a speed-camera warning | The warning and the directions flicker in turn | The warning alone, then the directions again |
| Cluster during a speed-camera warning | The warning and the directions mixed | The directions go on |
| Turn arrows | The old drawings with outlines | New drawings in Naver Map's style, bigger on the cluster |
| Lanes | A small strip under the arrow, no boxes | One box per lane: the cluster's bottom row, under the arrow on the HUD; the recommended lane in red |
| Roundabouts | A straight arrow when Naver Map sends a straight maneuver | The roundabout picture |
| When something goes wrong | Logs taken off over a laptop or SSH | A menu button copies the logs to USB |
| Updates | A laptop or SSH | From the next version, USB only (menu button) |

**Which cars.** 6WB cluster + HUD: everything above. 6WB without a HUD: the cluster part; CarPlay pauses during a camera warning. 6WA and MINI clusters: the camera-warning part only, upstream's arrows and lanes (untried). Ethernet KOMBI (G series): as upstream. Tested on one car only: BMW F33 LCI, NBT EVO iDrive 6, 6WB + HUD, Korea, Naver Map. Use it on your own car, at your own risk, with no warranty.

**Install.** You need an ENET cable, the ignition on and the head unit's SSH open ([Bavarian SSH client](https://ssh.bavarian-aa.uk/), free; SSH closes again when the head unit restarts). Unzip a [release](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) and install from a computer (Mac, Linux) with the installer script, or from a USB stick over SSH (an SSH app on a phone, or Windows' built-in SSH in PowerShell): [docs/install/INSTALL.md](docs/install/INSTALL.md#english). From v1.4 on, later versions install from a USB stick with the menu row *Install update from USB*. ghackt's installer app installs ghackt's build, not this one.

**Menu** (Media/Radio -> CarPlay Advanced Settings; on iDrive 6 the car must be coded for apps, A4A): CarPlay directions in HUD, Debug logs, Car and HUD type, Restart CarPlay, Copy logs to USB and Install update from USB (v1.4; the tick lights for 5 s on success).

**When something goes wrong.** Copy the logs to USB with the menu row (v1.4; before that `/var/iap/rghook.log` over SSH) and open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues) with the car, the cluster (6WA / 6WB / MINI), HUD or not, the navigation app, what you saw (a photo helps) and the logs.

**Not working yet.** The HUD's own lane row never shows, so on the HUD the lanes are drawn small under the arrow; where the built-in navigation puts its lane band on the HUD is still being looked for (help welcome: an issue or a PR, details below). CarPlay sends no speed-camera data to the car, so the warnings are still the built-in navigation's.

### HUD lanes: the goal, where it stands, what was tried (development)

**The goal.** During a camera warning the built-in navigation shows a lane band right under the HUD picture (first photo, yellow frame). The goal is CarPlay's lanes in that place (second picture, a composite).

![The built-in navigation's lane band on the HUD](docs/design/hud-lanes-stock.jpg)

![The goal: CarPlay's lanes in the same place (composite)](docs/design/hud-lanes-goal.jpg)

**Where it stands.** On the cluster the lanes go in the 6WB's lane row (cells 35/36, 283 x 40); since v1.4 in boxes at the row's foot, below the background's gradient. On the HUD the same cells show nothing, so since v1.2 the HUD's lanes are drawn inside its picture box (cells 31/32, 120 x 72) under the arrow, which makes them small.

**What was tried.** On the HUD (82/02): it answers C04 for 42 cells, the lane cells 35/36 are 184 x 17; drawing lanes there (v0.9 to v1.1) is accepted but nothing shows; framing all 42 cells and showing them (204) shows only the picture cells 31-34 (120 x 72) and the vertical bar (14 x 54). The built-in navigation does show a perspective lane band under the HUD picture, so the place exists; in our logs (answers only) it never draws into 35/36, and it sends C07 `00 26 00 17 02` to the HUD when a warning starts. Not tried yet: showing the HUD's large cells (1, 16, 19, 20, 38, 44, 45), C07 with other panels, clearing the built-in navigation's cells to find which one holds its band. If you know how to put lanes there, please open an issue or a PR.

<details><summary>Details (settings and development)</summary>

**Differences from upstream 1.5.1** (this build: v1.4). v1.4: the lanes in boxes with separators (at most 6; from 7 lanes the inside of the longest run of like lanes becomes one "..." box), coloured by the iPhone's state (recommended 5 red, goes 4, does not and the way not taken 3, separators 2); the cluster's lanes in its lane row by default (`hud_lane_row` 1: boxes 40 x 28 at the row's foot, arrows `hud_lane_h` 26 high, the turn arrow filling the cluster's picture box), the HUD's under its arrow (20 x 20 boxes, the arrow 51); a straight maneuver whose description names a roundabout (Naver: "회전교차로에서 직진") drawn as a roundabout with the exit the text names; two menu rows under Restart CarPlay, Copy logs to USB and Install update from USB (the newest CPA_own_v folder on the stick, HUD-only installs; run by mm-ipod during a CarPlay session, else by the HMI). Since v1.2 the lane guidance goes into the picture box under the turn arrow, on the cluster and the HUD alike (the arrow keeps its size and place; `hud_lane_row` 1 puts the cluster's lanes in its lane row as before); shapes are filled without outlines; v1.1 redraws the 54 turn pictures and 35 lane arrows after Naver Map's proportions, sent at the cluster's own pixels (since v1.3 on every 6WB by default: the box is found by itself without `hud_box_1` and kept inside the plane, `hud_box_2` "full" and left-hand traffic (mirrored U-turns, roundabouts and ramps; exit numbers and lane order not mirrored) get them too, the removed `hud_fill`, `hud_blink` and `hud_convex` files are ignored, a cluster or HUD refusing them gets the old pictures for the session, an unknown lane kind is drawn as a plain grey lane, and the log says which pictures are used and why; the log keeps to half the free space); the log has timestamps, the screen each call went to, every byte and the reason a warning ended, and the two previous logs are kept; the HUD effects menu holds the two debug logs only (renamed Debug logs in v1.3), and Restart CarPlay is back in the menu (v1.2).

**Removed switches** (ignored when the file is still there): `hud_fill`, `hud_blink`, `hud_colour`, `hud_convex` (v1.3: they kept the new pictures off), `hud_lane_swap`, `hud_lane_box_1/2`, `hud_outline`, `hud_log_all`, `hud_log_after`, `hud_log_lines`, `hud_panel_fix`, `hud_hide_marker` (v1.2). New: `hud_art` 0 (the old pictures, for comparing).

**Clusters without the new pictures.** A 6WB draws on its 221 x 158 plane (cells 31/32) at the cluster's own pixels, so the new pictures go there in 1/16 units. The 6WA and the MINI draw on a smaller picture (cells 5/6, e.g. 120 x 72, 126 x 77) by scaling the old drawings' points, another path, which the new pictures are not wired into: there is no car to test it on, and a wrong picture could not be checked. They keep the old pictures, as upstream 1.5.1; so does a 6WB without the plane that upstream draws in the 6WA way (ghackt issue #13, `cluster layout 6WA after all` in the log). Up to 8 lanes are received and drawn in at most 6 boxes. On a car with one terminal only (a 6WA, a MINI, a 6WB without its HUD) the camera warning holds the whole CarPlay drawing until it is over (as up to v1.0), since there are no HUD copies to hold; untried on a 6WA, and only where its navigation answers the distance bar (227) as the 6WB's does (the MINI F54 has no bar). To see which pictures a car uses: `grep -e "personal build" -e "v1.3:" -e "v1.4:" -e "cluster layout" /var/iap/rghook.log`; please send that and the log with a report.

</details>

**Upstream versions in this build.** ghackt 1.5.0 (the base, since v0.1) and 1.5.1 (since v1.3: outline width 6 -> 3 and the old lane strip's arrows 26 -> 30 wide; on a 6WB the new pictures have no outlines and size their lanes themselves, so this only changes the old pictures). A ghackt version not listed is not in yet. ghackt's installer app installs ghackt's build, not this one.

**History.** One commit and one tag per version (`v0.4` … `v1.4`; v0.3 on the branch `release-v0.3`), starting from unchanged upstream 1.5.0. Details: [CHANGELOG.en.md](CHANGELOG.en.md) (Korean: [CHANGELOG.md](CHANGELOG.md)).

**License.** PolyForm Noncommercial License 1.0.0, the same as upstream. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Not affiliated with BMW, Apple or NAVER.

---

## 감사 (Thanks)

이 수정판은 아래 분들의 작업 위에 몇 줄을 더한 것입니다. 감사합니다.

- **[st1ng](https://github.com/st1ng/nbtevo-carplay-advanced)**: nbtevo-carplay-advanced 원작자. CarPlay 길 안내를 계기판과 HUD에 띄우는 일 전체가 이 프로젝트입니다.
- **[ghackt](https://github.com/ghackt)**: 1.4.x-1.5.0 배포와 설치 앱([Carplay-advanced-installer](https://github.com/ghackt/Carplay-advanced-installer)). 이 차(6WB + HUD)에서 올린 이슈(화살표 해상도, 차선 아이콘)에 답하고 고쳐 주었습니다. 이 수정판의 출발점이 그 1.5.0입니다.
- **[NBT-AAD](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto)** (nanaisu): 원본이 딛고 선 NBT EVO 분석.
- **[nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)** (JayJay3071): 6WB 계기판의 HUDTerminal 배치와 호출 형식.
- **[Mapbox Navigation SDK for iOS](https://github.com/mapbox/mapbox-navigation-ios)**: 원본의 길 안내·차선 그림.
- 원본 README의 [Credits](docs/upstream/README-1.5.0.md#credits)에 적힌 모든 분.

This build adds a few lines on top of their work. Thank you to **st1ng** (the original author of nbtevo-carplay-advanced), **ghackt** (the 1.4.x to 1.5.0 releases and the installer app, and the fixes for the issues reported from this 6WB + HUD car), **nanaisu** (NBT-AAD), **JayJay3071** (nbt-android-auto), **Mapbox**, and everyone listed in the upstream [Credits](docs/upstream/README-1.5.0.md#credits).

— PirouetteFlip
