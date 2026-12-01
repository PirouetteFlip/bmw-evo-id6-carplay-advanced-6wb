# bmw-evo-id6-carplay-advanced-6wb

**아이폰 CarPlay 길 안내(네이버지도 등)를 BMW 계기판과 HUD에 띄우는 프로그램**인 CarPlay Advanced(ghackt 배포본)를, BMW 6WB 디지털 계기판 + HUD 차에 맞게 고친 개인 수정판입니다.

[설치](#설치) · [메뉴](#메뉴) · [문제가 생겼을 때](#문제가-생겼을-때) · [변경 기록](CHANGELOG.md) · [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) · **[English](#english)**

## 개선점과 특장점

원본(ghackt)과 비교해 운전할 때 달라지는 점입니다. 누르면 그림과 설명으로 갑니다.

- [**휴대폰도 노트북도 필요 없어요.**](#usb로-설치로그-복사재시작) 업데이트 설치, 로그 꺼내기, 헤드유닛 재시작을 모두 차 메뉴와 USB 메모리로 해요. (v1.5)
- [**단속카메라 경고가 가려지지 않아요.**](#단속카메라-경고) HUD는 경고가 끝날 때까지 경고만 보여 줘요.
- [**경고 중에도 계기판에는 길 안내가 계속 나와요.**](#단속카메라-경고) HUD만 경고에 양보해요.
- [**길안내 화살표가 더 보기 좋아졌어요.**](#길-안내-화살표) 네이버지도와 비슷한 모양이고, 회전교차로도 제대로 그려요.
- [**차선 안내가 화살표 바로 밑에 칸으로 나와요.**](#차선-안내) 추천 차선은 다른 색으로, 8차선까지 모두 보여 줘요.

### USB로 설치·로그 복사·재시작

![CarPlay Advanced Settings 메뉴 예시. 파란 세 줄이 USB 메모리와 헤드유닛만으로 되는 기능](docs/design/menu-v1.5.png)

v1.5부터는 **휴대폰 앱이나 노트북을 연결할 일이 없습니다.** USB 메모리 하나와 차 메뉴(Media/Radio → CarPlay Advanced Settings)로 끝납니다. (그림은 예시이고 실제 화면은 글꼴과 색이 다릅니다.)

- **Install update from USB**: [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)의 zip을 풀어 나온 `CPA_own_v…` 폴더를 USB 맨 위에 넣고 누르면, 그중 가장 높은 버전을 설치합니다.
- **Restart head unit**: 설치가 끝나면 이 버튼으로 헤드유닛을 다시 시작합니다. 볼륨 버튼을 길게 누르거나 시동을 껐다 켤 필요가 없습니다. (CarPlay가 연결되어 있을 때 동작합니다.)
- **Copy logs to USB**: 문제가 생겼을 때 누르면 로그를 USB 맨 위에 복사합니다. 재시작 뒤에도 이전 시동 4번 분량의 로그가 남아 있어서, 문제가 생긴 뒤 바로 꺼내지 못해도 됩니다. 그 파일을 이슈에 올려 주시면 됩니다.
- **완료 표시**: 누른 줄 옆 네모 상자에 **체크 표시가 떠야 완료**된 것입니다. 체크 표시는 5초 뒤 사라집니다.
- **로그 복사**는 체크 표시가 뜬 뒤에도 USB에 파일을 다 쓰기까지 몇 초 걸립니다. 체크 표시를 보고 몇 초 더 기다렸다가 USB를 빼 주세요.
- **설치**도 체크 표시가 뜬 뒤에 Restart head unit을 눌러 주세요.

처음 설치하거나 v1.4 이하 버전을 쓰고 있다면 케이블로 한 번 설치해야 합니다([설치](#설치)).\
v1.4의 업데이트 버튼은 실제 차에서 동작하지 않았기 때문입니다.\
v1.5부터는 다음 버전을 USB만으로 설치할 수 있습니다.

### 단속카메라 경고

![단속카메라 경고 때 원본과 이 수정판의 HUD·계기판 비교](docs/design/camera-warning-timeline.png)

한국에서는 순정 내비가 단속카메라 경고(남은 거리 막대와 제한 속도)를 HUD에 띄웁니다. 원본은 이 경고와 CarPlay 길 안내가 같은 화면에 번갈아 그려서, HUD의 남은 거리 숫자가 카메라까지 거리와 다음 회전까지 거리로 번갈아 바뀌었습니다.

이 수정판은 경고가 뜨면 **HUD에서는 CarPlay를 잠시 멈추고 경고만** 보여 줍니다. 그동안 **계기판은 다음 회전과 남은 거리를 계속** 보여 줍니다. 경고가 끝나면(순정 내비가 그리기를 멈추거나 차가 100 m쯤 지나가면) HUD도 길 안내로 돌아옵니다.

CarPlay는 차에 단속카메라 정보를 보내지 않으므로, 경고 자체는 순정 내비가 띄우는 것입니다. HUD 없는 차(6WA, MINI, HUD 없는 6WB)는 경고 동안 CarPlay 그림 전체가 멈춥니다.

### 길 안내 화살표

![원본 그림(왼쪽)과 이 수정판 그림(오른쪽) 비교](docs/design/compare-turn-by-turn-v1.0-v1.1.png)

길 안내 그림 54가지를 네이버지도 비율로 새로 그렸습니다. 테두리 없이 면만 채우고, 계기판 화면의 실제 픽셀에 맞춰 그려서 가장자리가 깔끔합니다. v1.5에서는 시인성을 개선하기 위해 일부 비율과 위치를 수정했습니다. 6WB 계기판이면 설정 없이 자동으로 쓰이고, 좌측통행 나라에서는 좌우를 뒤집어 그립니다.

**회전교차로**: 네이버지도는 회전교차로를 "회전교차로에서 직진"처럼 직진 종류로 보낼 때가 있어서, 원본은 그냥 직진 화살표를 띄웠습니다. v1.4부터는 안내 문구에 "회전교차로"가 있으면 회전교차로 그림으로 바꾸고, 문구(직진, 우회전, 좌회전, 유턴, N시 방향)에 맞는 출구를 그립니다.

![직진 화살표와 이 수정판의 회전교차로 그림](docs/design/roundabout-straight-v1.5.png)

### 차선 안내

![v1.5 계기판과 HUD의 길 안내와 차선 (낮 색)](docs/design/v1.5-lanes.png)

계기판과 HUD 모두 **화살표 바로 밑, 가운데에** 차선을 그립니다.

- **색** (그림은 낮 색): 내비가 추천하는 차선은 낮에 주황·밤에 빨강, 갈 수 있는 차선은 낮에 흰색·밤에 주황, 가지 않는 차선과 가지 않는 갈래는 어두운 색(낮 진회색, 밤 진빨강)입니다. 번호별 색은 [색 번호표](docs/design/colours.md)에 있습니다.
- **차선 수**: 8차선까지 묶지 않고 모두 그립니다. 차선이 많을수록 작아집니다.
- **모양**: 차선 화살표가 꺾이는 곳 바깥쪽에 보이던 가는 홈을 없앴습니다.
- 네이버지도처럼 차선을 한 번만 보내는 앱에서도 회전할 때까지 차선이 남아 있습니다. **(ghackt 버전 반영)**

**계기판 아래 차선 줄 방식은 v1.5에서 없앴습니다.** v1.4는 계기판 맨 아래 차선 정보 줄에 차선을 그렸는데, 버전이 올라갈수록 화살표 쪽과 따로 손볼 곳이 늘었고, 실제 주행에서도 화살표 밑이 더 잘 보였습니다. 이 방식이 꼭 필요하신 분은 [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)로 남겨 주시면 다시 넣는 것을 검토하겠습니다.

<details><summary>원본 차선 화살표와 비교</summary>

![원본 차선 화살표(왼쪽)와 이 수정판(오른쪽) 비교](docs/design/compare-lanes-v1.0-v1.1.png)

</details>

## 원본과 차이

**이 수정판 최신: v1.5** / **비교 기준: ghackt 1.5.6** (원본 최신). 6WB 계기판 + HUD 차에서 보이는 차이입니다.

| 보이는 곳 | 원본 | 이 수정판 |
| --- | --- | --- |
| 업데이트 | 휴대폰 설치 앱, 노트북이나 SSH | USB 메모리를 꽂고 메뉴 버튼 (v1.5부터) |
| 헤드유닛 재시작 | 설치 앱이나 SSH, 또는 시동을 껐다 켜기 | 메뉴 버튼 (CarPlay 연결 중) |
| 문제가 생겼을 때 | 노트북이나 SSH로 로그 꺼내기 | 메뉴 버튼으로 로그를 USB에 복사. 이전 시동 4번 분량까지 남음 |
| 단속카메라 경고 때 HUD | 경고와 길 안내가 번갈아 깜빡임 | 경고만 깔끔하게, 끝나면 길 안내로 돌아옴 |
| 단속카메라 경고 때 계기판 | 경고와 길 안내가 섞임 | 길 안내가 계속 나옴 |
| 길 안내 화살표 | 테두리가 있는 예전 그림 | 네이버지도와 비슷한 새 그림 |
| 차선 안내 | 화살표 밑 작은 줄 | 화살표 밑 가운데에 크게, 8차선까지. 추천 차선은 다른 색(낮 주황, 밤 빨강) |
| 회전교차로 | 네이버지도가 직진으로 보내면 직진 화살표 | 회전교차로 그림 |

<details><summary>자세한 비교 (설정·개발용)</summary>

| 항목 | ghackt 1.5.6 | 이 수정판 v1.5 |
| --- | --- | --- |
| 단속카메라 경고 (6WB + HUD) | 순정 경고와 CarPlay 그림·글자가 HUD에서 번갈아 덮어씀 (거리 숫자가 카메라 거리와 번갈아 보임) | 경고 중 HUD는 순정 경고를 그대로 두고, 계기판은 CarPlay 안내를 계속 갱신 |
| 단속카메라 경고 (6WA·MINI, HUD 없는 6WB) | 순정이 그리는 동안 잠깐 멈추고, 4초 조용하면 다시 그림 | 경고 중 CarPlay 그림 전체를 멈춤 (6WA 미확인) |
| 경고가 끝난 뒤 | - | 막대 0 뒤 순정 글자가 3초 조용하거나 100 m를 가면 다시 그림. 막대 신호 없이 150 m를 가거나 경로가 끝나도 끝. 5초 뒤 한 번 더 전체를 그림 |
| 길 안내 그림 | Mapbox 그림 (테두리 있음) | 네이버지도 비율로 새로 그린 54종, 테두리 없이 채우기만 |
| 차선 정보 | 화살표 아래 줄 (Mapbox 그림). 원본의 "큰 차선 화살표"(1.5.4)는 넣지 않음 | 새로 그린 35종을 화살표 밑 가운데에 (최대 8칸, 계기판 그림판 221×158과 HUD 120×72 안) |
| 차선 색 | 갈 차선 흰색, 나머지 회색 | 추천 차선 5번(낮 주황, 밤 빨강), 갈 수 있는 차선 4번(낮 흰색, 밤 주황), 못 가는 차선과 안 가는 갈래 3번(낮 진회색, 밤 진빨강) |
| 회전교차로 | 아이폰이 보낸 종류대로 | 직진 종류로 오면서 안내 문구에 "회전교차로"가 있으면 회전교차로 그림 (문구의 직진·우회전·좌회전·유턴·N시 방향으로 출구) |
| 새 그림이 나오는 차 | - | 모든 6WB (설정 없이). 좌측통행은 좌우 반전. 6WA·MINI는 [예전 그림](#내-차에-맞을까) |
| 새 그림을 거부하는 계기판 | - | 그 세션은 예전 그림으로 바꿈 |
| 로그 | 새 연결마다 덮어씀, 자세한 줄은 debug_log를 켤 때만 | 시각·화면·보낸 값 전부. HUD 로그는 CarPlay 연결 5번 분량(한 번에 최대 20 MB, 남은 공간의 절반까지), 메뉴·USB·설치 로그는 시동 5번 분량(한 번에 최대 8 MB)을 헤드유닛에 보관 |
| 메뉴 | Restart CarPlay, HUD effects 등 | 첫 화면: CarPlay directions in HUD, > Setup, Copy logs to USB, Install update from USB, Restart head unit. Restart CarPlay(원본에 있던 기능)는 이 차에서 CarPlay가 다시 연결되지 않아 뺌 |
| 설치 백업 | 설치할 때마다 쌓임 | 마지막 설치 백업 1개만 남김 (원본 시스템 파일은 그대로) |

</details>

## 내 차에 맞을까

| 차 | 이 수정판에서 |
| --- | --- |
| 6WB 디지털 계기판 + HUD | 위 차이가 모두 적용됩니다 (만든 사람의 차, BMW F33 LCI) |
| 6WB 디지털 계기판, HUD 없음 | 계기판 쪽은 모두 적용. 카메라 경고 중에는 CarPlay 그림이 잠시 멈춥니다 |
| 6WA 계기판, MINI 계기판 | 카메라 경고 우선과 USB 메뉴만 적용, 화살표와 차선 그림은 원본 그대로 (확인 안 함) |
| Ethernet KOMBI (G 시리즈 등) | 길 안내 그림은 원본과 같습니다 |

시험한 것은 **BMW F33 LCI, NBT EVO iDrive 6, 6WB + HUD, 한국, 네이버지도, 무선 CarPlay** 한 대뿐입니다. 다른 6WB 차에서도 설정 없이 동작하도록 만들었지만 확인한 적은 없습니다.

<details><summary>새 그림이 나오지 않는 계기판 (자세히)</summary>

- **6WA 계기판, MINI 계기판.** 6WB는 221×158 그림판(31, 32번)에 계기판 화소 그대로 그리는 방식이라, 새 그림을 그 화소에 맞춰 1/16 단위로 보낼 수 있습니다. 6WA와 MINI는 이보다 작은 그림 칸(5, 6번, 예: 120×72, 126×77)에 원본의 그림 좌표를 줄여서 그리는 다른 경로를 씁니다. 이 경로에는 새 그림을 연결하지 않았습니다. 시험할 차가 없어서, 잘못 그려져도 확인할 방법이 없기 때문입니다. 이 계기판에서는 원본과 같은 예전 그림이 나옵니다.
- **6WB인데 6WA 방식으로 그리는 계기판.** F30 일부 6WB처럼 221×158 그림판이 없는 계기판은 원본이 6WA 방식으로 바꿔 그립니다 (ghackt 이슈 #13). 이 경우도 위와 같이 예전 그림입니다. 로그에 `cluster layout 6WA after all`이 찍힙니다.
- **9차선 이상.** 아이폰이 보내는 차선 정보는 8개까지라서 8칸까지 그립니다.

로그에서 어느 쪽인지 확인하는 명령 (헤드유닛 SSH, CarPlay로 길 안내를 한 번 시작한 뒤):

```sh
grep -e "personal build" -e "v1.3:" -e "v1.5:" -e "cluster layout" /var/iap/rghook.log
```

</details>

> **주의.** 개인이 자기 차 한 대에서 쓰려고 만든 것입니다. 본인 소유 차량에서, 본인 책임으로만 쓰십시오. 헤드유닛·차량·보증에 생기는 일은 전부 설치한 사람의 책임이며, 어떤 보증도 없습니다 ([LICENSE](LICENSE)). 운전 중에는 조작하지 마십시오.

## 설치

[릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)에서 최신 zip을 받아 풉니다. 자세한 순서는 [설치 안내서](docs/install/INSTALL.md)에 있습니다.

- **v1.5 이상이 설치된 차:** 압축 푼 `CPA_own_v…` 폴더를 USB 맨 위에 넣고 메뉴의 **Install update from USB** → 체크 표시가 뜨면 **Restart head unit**. SSH도 컴퓨터도 필요 없습니다.
- **처음 설치하거나 v1.4 이하에서 올라올 때:** SSH로 한 번 설치합니다. 필요한 것은 **ENET 케이블**(OBD ↔ 이더넷), 시동 ON, 그리고 **헤드유닛 SSH가 열려 있어야** 합니다. SSH는 [Bavarian SSH 클라이언트](https://ssh.bavarian-aa.uk/)(Windows·Android·macOS·Linux, 무료)로 엽니다. 이 SSH는 헤드유닛을 다시 켜면 닫히므로 설치할 때마다 엽니다.
  - **컴퓨터(Mac, Linux)에서 설치 스크립트로:** 컴퓨터를 ENET 케이블로 차에 연결하고 스크립트를 실행합니다.
  - **USB + SSH로 (휴대폰 SSH 앱 또는 Windows):** 압축 푼 폴더를 USB에 넣어 차에 꽂고, SSH로 접속해 헤드유닛에서 직접 설치합니다. Windows는 기본으로 들어 있는 SSH(PowerShell)로 됩니다.

설치 앱(ghackt의 CarPlay Advanced Installer)으로 설치하면 이 수정판이 아니라 ghackt 버전이 설치됩니다. 되돌리려면 원본이나 이전 버전을 같은 방법으로 다시 설치하면 됩니다. 설치 중에 실패하면 설치 프로그램이 이전 파일을 자동으로 되돌려 놓습니다.

## 메뉴

Media/Radio → **CarPlay Advanced Settings**. (iDrive 6은 차에 앱 기능(A4A)이 코딩되어 있어야 메뉴가 보입니다.)

| 메뉴 | 하는 일 |
| --- | --- |
| CarPlay directions in HUD | CarPlay 길 안내를 계기판과 HUD에 띄우기 (켜고 끄기) |
| > Setup | 아래 설정 모음 |
| &nbsp;&nbsp;> Car and HUD type | 계기판·HUD 종류. 보통 Automatic 그대로 둡니다 |
| &nbsp;&nbsp;> Debug logs | 문제를 찾을 때 켜는 자세한 로그 두 가지 |
| &nbsp;&nbsp;Show the next turn | 도로 이름 줄에 그다음 회전과 거리를 붙여 보여 줌 (기본 꺼짐) **(ghackt 버전 반영)** |
| &nbsp;&nbsp;Shorten long street names | 긴 도로 이름을 칸에 맞게 줄임 (기본 꺼짐) **(ghackt 버전 반영)** |
| Copy logs to USB | 로그를 꽂아 둔 USB 맨 위에 복사 |
| Install update from USB | USB 맨 위의 `CPA_own_v…` 폴더 중 가장 높은 버전 설치 |
| Restart head unit | 헤드유닛 재시작 (CarPlay 연결 중에만) |

Setup의 설정은 다음 CarPlay 연결부터 적용됩니다. 아래 세 버튼은 줄 옆 네모 상자에 체크 표시가 떠야 완료된 것이고, 체크 표시는 5초 뒤 사라집니다. 로그 복사는 체크 표시가 뜬 뒤 몇 초 더 기다렸다가 USB를 빼 주세요.

<details><summary>USB 버튼 자세히</summary>

- **Copy logs to USB**: 파일 이름은 `cpa_월일_시분_파일이름`입니다. `rghook.log`(HUD 로그)와 그 이전 4개, `carplaymenu.log`, USB·설치 로그, 그리고 헤드유닛에 보관된 이전 시동의 로그(`kept_`가 붙은 파일)를 복사합니다. 폴더는 만들지 않습니다.
- **Install update from USB**: 폴더 이름은 `CPA_own_v1.5`처럼 버전이 붙어 있으면 되고, zip을 풀면 생기는 같은 이름 이중 폴더(`CPA_own_v1.5/CPA_own_v1.5`)도 찾습니다. 그 안에 `plugin/`, `VERSION.txt`, `carplay-advanced.sh`가 있어야 합니다. 헤드유닛 안(`/fs/sda1/opt/cpa-own`)으로 복사한 뒤 SSH 설치와 같은 명령(`install --mode hud --yes`)으로 설치하고, 설치 로그를 USB에 `cpa_…_update.log`로 남깁니다. HUD 전용 설치에서만 됩니다 (전체 설치는 HMI 확인에 컴퓨터가 필요해서 거절합니다).
- **Restart head unit**: 다른 USB 작업(설치)이 끝나기를 최대 2분 기다린 뒤 헤드유닛을 다시 시작합니다(`OnOffDSICommander appreset`, 안 되면 20초 뒤 `sysmgr_reboot`). CarPlay가 연결되어 있지 않으면 하지 않고 로그에 이유를 남깁니다.
- 세 버튼 모두 CarPlay가 연결되어 있으면 mm-ipod 쪽(`librghook`)이 일을 맡습니다. 연결이 없으면 메뉴(HMI)가 직접 해 보지만 헤드유닛 권한 때문에 안 될 수 있으니, CarPlay를 연결한 채로 누르십시오. 로그: `/dev/shmem/carplaymenu-usb.log`.
- 보관 로그: `/var/opt/hmi/data/rw/carplaymenu/logs/`. 시동을 걸 때마다 `.1`…`.4`로 밀려나고 가장 오래된 것은 지워집니다. 업데이트를 설치해도 그대로 이어집니다.

</details>

## 문제가 생겼을 때

1. 메뉴의 **Copy logs to USB**로 로그를 USB에 받습니다. 이전 시동 4번 분량까지 함께 들어 있으니, 문제가 생긴 뒤 재시작했어도 괜찮습니다.
2. [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)에 차종, 계기판(6WA / 6WB / MINI), HUD 여부, 내비 앱, 무엇이 어떻게 보였는지(사진이 있으면 좋습니다)와 로그를 올려 주세요.

## 아직 안 되는 것

- **HUD 자체의 차선 안내 칸에는 그릴 수 없습니다.** 그래서 HUD에서는 차선 정보를 화살표 밑에 그립니다. v1.5 시험으로 확인한 결과, 그 자리는 헤드유닛이 그리는 곳이 아니라 계기판이 직접 그리는 곳으로 보입니다 ([아래](#hud-차선-안내-칸-확인한-것-개발용)). 다른 방법을 아시는 분은 이슈나 PR로 알려 주십시오. 지금까지 해 본 시험과 분석 전체: [docs/hud-lane-band.md](docs/hud-lane-band.md)
- **CarPlay는 단속카메라 정보를 차로 보내지 않습니다.** 카메라 경고는 순정 내비의 것을 그대로 씁니다.

### HUD 차선 안내 칸: 확인한 것 (개발용)

**목표였던 것**: 순정 내비는 HUD 그림 칸 바로 아래의 차선 안내 칸에 차선 정보를 띄웁니다 (첫 사진, 노란 테두리). 이 자리에 CarPlay 차선 정보를 그리는 것이 목표였습니다 (두 번째, 합성 이미지).

![순정 내비가 HUD에 띄운 차선 정보](docs/design/hud-lanes-stock.jpg)

![목표: 같은 자리에 CarPlay 차선 정보 (합성 이미지)](docs/design/hud-lanes-goal.jpg)

**확인한 것** (칸 번호는 10진수, 82/00 = 계기판, 82/02 = HUD)

- HUD(82/02)의 차선 안내 칸 35, 36번(184×17)에 지우기(220), 색(21b), 다각형(21d) 32개, 보이기(204)를 보내면 HUD가 모두 "받았음"으로 답합니다. 그런데 화면에는 아무것도 나오지 않습니다 (v0.9–v1.1, v1.5 시험: 색 0–31번을 모두 칠해 봄).
- 순정 내비가 차선을 보여 주는 중에 35, 36번을 지우면 순정 차선이 사라집니다. 그러니 이 칸이 순정 차선 자리인 것은 맞습니다.
- 그런데 순정 내비가 길 안내 중 HUD(82/02)로 보낸 것은 글자(도로·거리·단위), 거리 막대, C07 한 가지뿐이었습니다 (2026-11-30, 12-01 로그 전체). 차선을 그리는 다각형 호출은 한 번도 없었습니다.
- 그래서 순정 차선 안내 칸의 차선은 헤드유닛이 MOST로 그리는 것이 아니라, 계기판이 다른 경로로 차선 정보를 받아 그 칸에 직접 그리는 것으로 보입니다. 같은 칸에 우리가 보낸 다각형은 받아들여지지만 그려지지 않습니다.
- C07(순정이 보내는 `00 26 00 17 02`)을 흉내 내는 것도 해 보았지만 차선은 나오지 않았습니다.
- 시험 목록, 칸 구성, 아직 안 해 본 방법은 [HUD 차선 안내 칸 분석](docs/hud-lane-band.md)에 정리해 두었습니다.
- HUD는 크기 질문(C04)에 42칸이 답합니다. 42칸 전부에 테두리를 그리고 보이게 켜 보았을 때 보인 것은 그림 칸(31–34번, 120×72)과 세로 막대(14×54)뿐이었습니다.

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
| `hud_log_mb` | 20 | CarPlay 연결 한 번의 HUD 로그 최대 크기(MB). 남은 공간의 절반을 넘지 않음 |
| `hud_next` | 없음 | 메뉴 *Show the next turn*. 안에 `unicode`라고 쓰면 꺾인 화살표(↰ ↱ ↶), `ascii`면 `< > ^ U`. 그냥 두면 ← → ↖ ↗ ↑ U |
| `hud_street_fit` | 없음 | 메뉴 *Shorten long street names*. `hud_street_max`(6–64)에 칸 폭을 넣으면 그 값, 없으면 반각 24자 |
| `hud_art_big` | 0 | 1이면 차선 정보가 없을 때 화살표를 그림 칸 가득 그림 |
| `hud_art` | 1 | 0이면 예전 그림 (새 그림이 이상할 때 비교용, v1.3) |
| `hud_box_1` | 자동 | 계기판 그림 상자 "x0 y0 x1 y1". 없으면 그림판 안의 가장 큰 정사각형, 그림판보다 크면 안으로 줄임 (v1.3) |
| `hud_box_2` | 자동 | HUD 그림 상자 "x0 y0 x1 y1". 없으면 HUD가 답한 크기에 맞춤. `full`이면 계기판과 같은 좌표 |
| `hud_linewidth` | 3 | 예전 그림의 테두리 두께. 6WB의 새 그림은 테두리가 없어서 효과 없음 |
| `hud_log_other` | 1 | 82번 외 기록. 0 안 함, 2 전부 |
| `debug_log` | 없음 | 파일이 있으면 아이폰 신호를 전부 기록 |

**없앤 스위치** (파일이 남아 있어도 읽지 않거나 무시합니다. 지우지 않아도 됩니다)

| 파일 | 없앤 버전 | 이유 |
| --- | --- | --- |
| `hud_lane_row`, `hud_lane_h` | v1.5 | 계기판 아래 차선 줄 방식을 없앰 (차선은 화살표 밑에만). `hud_lane_row`는 메뉴가 지움 |
| `hud_fill` | v1.3 (메뉴는 v1.1) | 진행 채우기 효과. 켜져 있으면 새 그림이 꺼졌음. 메뉴에서 뺀 기능이라 무시 |
| `hud_blink` | v1.3 (메뉴는 v1.1) | 깜빡임 효과. 이유는 `hud_fill`과 같음 |
| `hud_colour` | v1.3 (메뉴는 v1.1) | 위 두 효과의 색. 효과가 없어서 쓰이지 않음 |
| `hud_convex` | v1.3 | 그림을 볼록한 조각으로 나눠 보냄. 새 그림은 오목한 모양이 있어서, 켜져 있으면 새 그림이 꺼졌음 |
| `hud_lane_swap` | v1.2 | 차선 정보를 그림 칸 안에 그리면서 필요 없어짐 |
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
| 1.5.1 | 2026-11-29 | v1.3부터 | 테두리 두께 기본값 6 → 3, 예전 그림의 차선 화살표 최대 폭 26 → 30. 6WB의 새 그림에는 영향 없음 |
| 1.5.2 | 2026-11-29 | v1.5부터 | 계기판이 거절 코드 41을 보내면 전송 방식 4로 바꿈 (MINI F56). 6WB에는 영향 없음 |
| 1.5.3 | 2026-11-30 | v1.5부터 | MINI + HUD 차 지원, 응답 없는 계기판에 전송 방식 4 시도, 설치 때 파일을 확실히 저장 |
| 1.5.4 | 2026-11-30 | v1.5부터 | 긴 한글 도로 이름에 CarPlay가 죽을 수 있던 문제 수정, 다음 회전 미리 보기, 도로 이름 줄이기. "큰 차선 화살표"는 이 수정판의 차선 방식과 겹쳐서 넣지 않음 |
| 1.5.5 | 2026-11-30 | v1.5부터 | 네이버지도처럼 차선을 한 번만 보내는 앱에서 차선이 회전할 때까지 남음 |
| 1.5.6 | 2026-11-30 | v1.5부터 | 이더넷 계기판(G 시리즈 등)의 출구 이름 줄이기. F 시리즈에는 영향 없음 |

</details>

<details><summary>저장소 구성</summary>

- `src/`, `tools/`, `tests/`, `build.sh`, `carplay-advanced.sh`: 원본 소스에 이 수정판의 변경을 더한 것. 주로 바뀐 파일은 `src/hud.h`, `src/hudshapes.h`, `src/rghook.c`, `src/cpm.cpp`, `src/texts.py`, `plugin/CarPlayMenu.xml`, `plugin/usb.sh`, `build.sh`, `carplay-advanced.sh`이고, 새 그림은 `src/hudart.h`(`tools/hud_art.py`와 `tools/hud_art_fit.py`가 `tools/art`의 그림 코드로 만듦)입니다.
- `plugin/`: 빌드한 설치 파일.
- `docs/upstream/`: 원본 1.5.0의 README와 변경 기록, 그대로.
- 커밋은 원본 1.5.0에서 시작하고, 버전마다 태그(`v0.4` … `v1.5`)가 있습니다. v0.3은 `release-v0.3` 가지에 있습니다.
- `docs/install/`: 설치 안내서. `docs/design/`: 그림과 [색 번호표](docs/design/colours.md).

</details>

## 라이선스

원본과 같은 **PolyForm Noncommercial License 1.0.0**입니다. 비상업 목적으로만 쓸 수 있습니다. [LICENSE](LICENSE)와 [NOTICE](NOTICE)를 함께 보십시오. BMW, Apple, 네이버와는 관계가 없습니다.

---

<a id="english"></a>

## English

A personal build of **CarPlay Advanced** (ghackt's release of nbtevo-carplay-advanced), which shows the iPhone's CarPlay directions (Naver Map, Apple Maps, ...) on a BMW's instrument cluster and HUD, adapted for BMWs with the **6WB digital cluster + HUD**.

**What's better than upstream (ghackt).** Click for pictures and details.
- [**No phone and no laptop needed.**](#usb-install-logs-and-restart) Install updates, copy the logs and restart the head unit from the car's menu with a USB stick (v1.5).
- [**Speed-camera warnings stay readable.**](#speed-camera-warnings) The HUD shows the warning alone until it is over.
- [**The cluster keeps the directions during a warning.**](#speed-camera-warnings) Only the HUD gives way.
- [**Clearer turn arrows**](#turn-arrows), redrawn in Naver Map's style; roundabouts drawn as roundabouts.
- [**Lanes right under the arrow**](#lanes), the recommended lane in its own colour, up to 8 lanes.

### USB: install, logs and restart

![The CarPlay Advanced Settings menu, an illustration: the three blue rows need only a USB stick and the head unit](docs/design/menu-v1.5.png)

From v1.5 you **never need to connect a phone app or a laptop**: a USB stick and the car's menu (Media/Radio -> CarPlay Advanced Settings) do it all (the picture is an illustration, the car looks different).
- **Install update from USB**: unzip a [release](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases), put its `CPA_own_v…` folder at the top of the stick and press the row: the highest version there is installed.
- **Restart head unit**: restarts the head unit when the install is done, no ignition cycle needed (works while CarPlay is connected).
- **Copy logs to USB**: copies the logs to the top of the stick, including those of the four previous starts, for an issue report.
- **Done** when the row's box shows a **tick**; the tick goes off after 5 s.
- **Copy logs**: the files are still being written for a few seconds after the tick. Wait a few seconds more before pulling the stick.
- **Install**: press *Restart head unit* only after the tick.

For a first install, or if you are on v1.4 or earlier, install once with a cable ([Install](docs/install/INSTALL.md#english)).\
v1.4's update row did not work in the car.\
From v1.5 on, later versions install from a USB stick alone.

### Speed-camera warnings

![HUD and cluster during a speed-camera warning, upstream and this build](docs/design/camera-warning-timeline.png)

In Korea the built-in navigation shows speed-camera warnings on the HUD (a distance bar and the speed limit). Upstream drew the warning and the CarPlay directions on the same screen in turn, so the HUD's distance kept switching between the camera's distance and the next turn's. This build **holds CarPlay back on the HUD while the warning is up**, and **the cluster keeps showing the next turn and distance**. When the warning is over (the built-in navigation stops drawing, or the car has gone about 100 m), the HUD shows the directions again. CarPlay sends no speed-camera data, so the warning itself is the built-in navigation's. Cars without a HUD (6WA, MINI, a 6WB without HUD) pause the whole CarPlay picture during a warning.

### Turn arrows

![Upstream's pictures (left) and this build's (right)](docs/design/compare-turn-by-turn-v1.0-v1.1.png)

All 54 turn pictures are redrawn after Naver Map's proportions: filled without outlines and drawn at the cluster's own pixels, so the edges are clean. v1.5 adjusts some proportions and positions for readability. Used on every 6WB without a setting; mirrored for left-hand traffic.

**Roundabouts.** Naver Map sometimes sends a roundabout as a straight maneuver ("회전교차로에서 직진", straight on at the roundabout), so upstream showed a plain straight arrow. From v1.4, when the description names a roundabout, the roundabout is drawn with the exit the text names (straight, right, left, U-turn, N o'clock).

![A straight arrow and this build's roundabout](docs/design/roundabout-straight-v1.5.png)

### Lanes

![v1.5 cluster and HUD with lanes (day colours)](docs/design/v1.5-lanes.png)

On the cluster and the HUD the lanes are drawn **right under the arrow, centred**.
- **Colours** (the picture is by day): the recommended lane orange by day and red at night, lanes you can take white by day and orange at night, lanes and ways not to take dark (grey by day, dark red at night). The colour numbers: [docs/design/colours.md](docs/design/colours.md).
- **Lane count**: up to 8 lanes, all drawn (smaller the more there are).
- **Shape**: the thin notch on the outside of each bend is gone.
- With apps that send the lanes only once (Naver Map) they stay until the turn. **(from ghackt's release)**

**The cluster's bottom lane row (v1.4) is gone in v1.5.** It drifted from the arrow's lanes with every version, and in the car the lanes under the arrow read better. If you need it, please open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues) and bringing it back will be considered.

<details><summary>Upstream's lane arrows compared</summary>

![Upstream's lane arrows (left) and this build's (right)](docs/design/compare-lanes-v1.0-v1.1.png)

</details>

**What you see differently** (this build v1.5 against ghackt 1.5.6, on a 6WB cluster + HUD):

| Where | Upstream | This build |
| --- | --- | --- |
| Updates | The phone installer app, a laptop or SSH | A USB stick and a menu row (from v1.5) |
| Restarting the head unit | The app or SSH, or an ignition cycle | A menu row (CarPlay connected) |
| When something goes wrong | Logs taken off over a laptop or SSH | A menu row copies the logs to USB, the four previous starts' too |
| HUD during a speed-camera warning | The warning and the directions flicker in turn | The warning alone, then the directions again |
| Cluster during a speed-camera warning | The warning and the directions mixed | The directions go on |
| Turn arrows | The old drawings with outlines | New drawings in Naver Map's style |
| Lanes | A small strip under the arrow | Larger, centred under the arrow, up to 8; the recommended lane in its own colour (orange by day, red at night) |
| Roundabouts | A straight arrow when Naver Map sends a straight maneuver | The roundabout picture |

**Which cars.** 6WB cluster + HUD: everything above. 6WB without a HUD: the cluster part; CarPlay pauses during a camera warning. 6WA and MINI clusters: the camera-warning part and the USB rows only, upstream's arrows and lanes (untried). Ethernet KOMBI (G series): the directions as upstream. Tested on one car only: BMW F33 LCI, NBT EVO iDrive 6, 6WB + HUD, Korea, Naver Map, wireless CarPlay. Use it on your own car, at your own risk, with no warranty.

**Install.** With v1.5 or later on the car: the unzipped `CPA_own_v…` folder at the top of a USB stick, menu row *Install update from USB*, then *Restart head unit*. The first time (or from v1.4 and older) once over SSH: an ENET cable, the ignition on and the head unit's SSH open ([Bavarian SSH client](https://ssh.bavarian-aa.uk/), free; SSH closes again when the head unit restarts); then from a computer (Mac, Linux) with the installer script, or from a USB stick over SSH (an SSH app on a phone, or Windows' built-in SSH in PowerShell): [docs/install/INSTALL.md](docs/install/INSTALL.md#english). A failed install puts the previous files back by itself. ghackt's installer app installs ghackt's build, not this one.

**Menu** (Media/Radio -> CarPlay Advanced Settings; on iDrive 6 the car must be coded for apps, A4A): CarPlay directions in HUD; > Setup (> Car and HUD type, > Debug logs, *Show the next turn* and *Shorten long street names*, both off by default and **from ghackt's release**); Copy logs to USB; Install update from USB; Restart head unit (CarPlay connected). Upstream's *Restart CarPlay* is left out: in this car CarPlay did not come back after it.

**When something goes wrong.** Copy the logs to USB with the menu row (the four previous starts are kept too) and open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues) with the car, the cluster (6WA / 6WB / MINI), HUD or not, the navigation app, what you saw (a photo helps) and the logs.

**Not working.** The HUD's own lane guidance cell cannot be drawn on, so on the HUD the lanes are under the arrow. The v1.5 tests point to the cluster drawing that cell itself (details below). CarPlay sends no speed-camera data to the car, so the warnings are still the built-in navigation's.

### HUD lane guidance cell: what was found (development)

![The built-in navigation's lanes in the HUD's lane guidance cell](docs/design/hud-lanes-stock.jpg)

![The goal: CarPlay's lanes in the same place (composite)](docs/design/hud-lanes-goal.jpg)

The HUD (82/02) takes RemoveAll, SetFillColor, AddPolygon (32 rectangles, colours 0..31) and SetVisibility on its lane guidance cell 35/36 (184 x 17) and answers every call with ResultAck, yet nothing shows (v0.9 to v1.1, and the v1.5 tests). Emptying those cells while the built-in navigation shows its lanes takes them away, so that is the lane guidance cell. But in every log of 2026-11-30 and 12-01 the built-in navigation sent the HUD only texts (street, distance, unit), the distance bar and one C07 during guidance, never a polygon: the cluster seems to fill that cell itself from lane data that reaches it another way. Imitating its C07 (`00 26 00 17 02`) did not bring the lanes either. If you know a way, please open an issue or a PR. All tests, the cell layout and what is not tried yet: [docs/hud-lane-band.md](docs/hud-lane-band.md).

<details><summary>Details (settings and development)</summary>

**Differences from upstream 1.5.6** (this build: v1.5). The camera-warning hold (the HUD copies wait, the cluster goes on); 54 turn pictures and 35 lane arrows after Naver Map's proportions at the cluster's own pixels on every 6WB (v1.1 to v1.3; v1.5: the basic arrows scaled to fill the box by `tools/hud_art_fit.py`, the lane arrows with round joints); the lanes under the arrow, centred, up to 8 (v1.5; v1.4's lane row and its `hud_lane_row` / `hud_lane_h` are gone); a straight maneuver whose description names a roundabout drawn as one (v1.4); the menu's USB rows run by mm-ipod during a CarPlay session (v1.4, fixed for the car in v1.5) and *Restart head unit* (v1.5, `usb.sh reboot`); the logs kept on the head unit across restarts (v1.5: the menu's, USB and install logs 8 MB a start for five starts, `rghook.log` 20 MB a session for five sessions); the installer keeps only its last backup (v1.5). Upstream 1.5.2 to 1.5.6 merged; upstream's *Large lane arrows* (1.5.4) and *Restart CarPlay* left out.

**Removed switches** (ignored when the file is still there): `hud_lane_row`, `hud_lane_h` (v1.5), `hud_fill`, `hud_blink`, `hud_colour`, `hud_convex` (v1.3), `hud_lane_swap`, `hud_lane_box_1/2`, `hud_outline`, `hud_log_all`, `hud_log_after`, `hud_log_lines`, `hud_panel_fix`, `hud_hide_marker` (v1.2).

**Clusters without the new pictures.** A 6WB draws on its 221 x 158 plane (cells 31/32) at the cluster's own pixels, so the new pictures go there in 1/16 units. The 6WA and the MINI draw on a smaller picture (cells 5/6, e.g. 120 x 72, 126 x 77) by scaling the old drawings' points, another path, which the new pictures are not wired into: there is no car to test it on. They keep the old pictures; so does a 6WB without the plane that upstream draws in the 6WA way (ghackt issue #13, `cluster layout 6WA after all` in the log). To see which pictures a car uses: `grep -e "personal build" -e "v1.3:" -e "v1.5:" -e "cluster layout" /var/iap/rghook.log`.

</details>

**Upstream versions in this build.** ghackt 1.5.0 (the base), 1.5.1 (since v1.3), 1.5.2 to 1.5.6 (since v1.5: the transmission type 4 for clusters refusing with code 41, MINI + HUD, a crash on long Hangul text fixed, the next turn and street shortening, lanes kept until the turn with Naver Map, exit names on Ethernet KOMBIs). A ghackt version not listed is not in yet.

**History.** One tag per version (`v0.4` … `v1.5`; v0.3 on the branch `release-v0.3`), starting from unchanged upstream 1.5.0. Details: [CHANGELOG.en.md](CHANGELOG.en.md) (Korean: [CHANGELOG.md](CHANGELOG.md)).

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
