# bmw-evo-id6-carplay-advanced-6wb

![v2.0 길 안내: 계기판(왼쪽)과 HUD(오른쪽)](docs/design/v2.0-cluster-hud.jpg)

*v2.0, 실제 차: 400 m 앞 우회전을 계기판(왼쪽)과 HUD(오른쪽)에. HUD는 그림 한 장에 화살표, 그다음 회전(300 m 뒤 좌회전), 차선을 보여 줍니다. 시험 메뉴의 샘플 화면으로 찍었습니다(길 이름은 지어낸 것).*

**아이폰 CarPlay 길 안내(네이버지도 등)를 BMW 계기판과 HUD에 띄우는 프로그램**인 CarPlay Advanced(ghackt 배포본)를, BMW 6WB 디지털 계기판 + HUD 차에 맞게 고친 개인 수정판입니다.

[설치](#설치) · [메뉴](#메뉴) · **[찾은 것 모음 (findings)](findings/README.md)** · [문제가 생겼을 때](#문제가-생겼을-때) · [변경 기록](CHANGELOG.md) · [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) · **[English](#english)**

> **최신 버전은 v3.0입니다.** 메뉴를 정리했고, HUD에 기어를 표시할 수 있고(beta), 6WA 차의 화살표 잘림 등을 고쳤습니다. v3.0은 만든 사람의 차에서 시험하기 전에 공개한 판이라, 문제가 있으면 v2.9를 그대로 쓰셔도 됩니다. 버전마다 바뀐 것은 [변경 기록](CHANGELOG.md)에 있습니다.
>
> **MINI와 G 시리즈(G바디) 안내:** v3.0 이후로 MINI와 G 시리즈는 더 이상 개발하거나 지원하지 않을 예정입니다.
> - **MINI**는 훨씬 나은 **서울ll뭐햅 님의 [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer)** 사용을 추천합니다.
> - **G 시리즈**도 더 나은 버전들이 많으니 그쪽을 추천합니다. 제가 추천하는 저장소는 아직 없고, 정해지면 공지하겠습니다.

## 개선점과 특장점

원본(ghackt)과 비교해 운전할 때 달라지는 점입니다. 누르면 그림과 설명으로 갑니다.

- [**HUD 길 안내가 큰 풀컬러 그림으로 나와요.**](#hud-비트맵-길-안내) 회전 화살표 옆에 남은 거리와 거리 막대, 그다음 회전 또는 남은 시간·거리, 차선까지. 150 m 전부터 화살표가 초록이 돼요. 그림은 셋 중에서 고를 수 있어요. (v2.4, 6WB + HUD)
- [**6WA 계기판 차도 HUD에 컬러 그림이 나와요.**](#6wa-계기판--hud-컬러-비트맵) (beta) 회전, 남은 거리와 막대, 그다음 회전, 차선, 나침반까지 한 장으로 보여 줘요. (v2.6, 6WA + HUD)
- [**CarPlay 홈을 버튼 한 번에 열어요.**](#carplay-홈) 미디어 목록에 "CarPlay 홈" 줄이 생겼어요. BMW 차량 숫자 버튼에 즐겨찾기로 등록해서 쓰면 아주 편리해요. (v2.4)
- [**경로가 없어도 계기판과 HUD가 쉬지 않아요.**](#경로가-없을-때-동도로주행-시간나침반) 지금 달리는 동·도로, 주행 시간, 북쪽을 가리키는 화살표와 방위띠를 보여 줘요. 방위띠는 22.5°마다 딱 맞춰 돌아요. (v1.9, v2.0, v2.1)
- [**출발할 때 목적지와 남은 시간·거리를 알려 줘요.**](#길-이름-줄-출발-안내노래-제목) 경로를 새로 시작하면 10초 보여 줘요. (v1.9, v2.0)
- [**곡이 바뀌면 노래 제목이 잠깐 떠요.**](#길-이름-줄-출발-안내노래-제목) "♬ 제목 - 가수"를 5초 보여 줘요. (v1.9)
- [**이런 것은 Setup에서 하나씩 켜고 끌 수 있어요.**](#setup에서-켜고-끄기) 바꾸면 5초 안에 적용돼요. (v1.9)
- [**G 시리즈(이더넷 계기판)도 차선과 화살표가 더 잘 나와요.**](#내-차에-맞을까) 대구ll오사방 님이 G30에서 만들고 확인한 내용이에요. (v2.0)
- [**메뉴가 한국어로 나오고, 줄마다 설명이 떠요.**](#메뉴) 헤드유닛 언어가 한국어일 때. 간체 중국어 메뉴도 있어요. (v2.0)
- [**휴대폰도 노트북도 필요 없어요.**](#usb로-설치로그-복사재시작) 업데이트 설치, 로그 꺼내기, 헤드유닛 재시작을 모두 차 메뉴와 USB 메모리로 해요. (v1.5)
- [**단속카메라 경고가 가려지지 않아요.**](#단속카메라-경고) HUD는 경고가 끝날 때까지 경고만 보여 주고, 끝나면 길 안내로 돌아와요. (v1.8)
- [**경고 중에도 계기판에는 길 안내가 계속 나와요.**](#단속카메라-경고) HUD만 경고에 양보해요.
- [**길안내 화살표가 더 보기 좋아졌어요.**](#길-안내-화살표) 네이버지도와 비슷한 모양을 계기판·HUD 화소에 맞춰 그려요.
- [**차선 안내가 순정 내비와 같은 자리에 나와요.**](#차선-안내) 계기판 아래 차선 줄과 HUD 차선 칸에 8차선까지 모두 보여 줘요. 한 차선에 방향이 여럿이면 그것도 다 그려요. (v1.8, HUD는 v2.0부터)
- [**길 안내가 끝나면 "목적지 도착"을 보여 주고 화면을 비워요.**](#원본과-차이) 마지막 화살표가 남아 있지 않아요. 길 안내를 멈추면 1초 뒤 비워요. (v1.8, v1.9)
- [**다음 회전까지 남은 거리를 막대로 보여 줘요.**](#거리-막대) 500 m부터 계기판과 HUD의 거리 막대가 줄어들어요. (v1.7)
- [**헤드유닛이 계속 켜지지 못하면 스스로 멈춰요.**](#문제가-생겼을-때) 세 번 이어서 실패하면 이 프로그램은 쉬고 순정 상태로 켜져요. (v2.5)
- [**순정 내비가 계기판 그림을 다시 만들어도 화살표가 사라지지 않아요.**](#원본과-차이) 이 차에서 확인한 칸에만 그리고, 다시 만드는 동안 기다렸다가 전체를 새로 그려요. (v1.7)

### HUD 비트맵 길 안내

6WB 계기판 + HUD 차에서 HUD 길 안내를 순정 내비처럼 풀컬러 그림으로 보여 줍니다. 계기판은 그대로입니다. Setup > **6WB 계기판 + HUD**에서 둘 중 하나를 고릅니다.

| 고르는 줄 | 모양 |
| --- | --- |
| **비트맵** (처음 설정) | HUD의 빈자리까지 쓰는 큰 그림. 남은 거리와 거리 막대도 그림 안에 |
| **폴리곤** | 계기판과 같은 그림. 남은 시간·거리와 그다음 회전은 없음 |

> **이상하게 보이면 "폴리곤"을 골라 주세요.** 바꾸면 5초 안에 적용됩니다. 차가 큰 그림을 받지 못하면 저절로 작은 그림으로, 그것도 안 되면 폴리곤으로 바뀝니다.

![비트맵의 여러 화면](docs/design/v2.4-hud-screens-ko.png)

비트맵에 나오는 것:

- **왼쪽**: 회전 화살표와 남은 거리. 500 m부터는 거리 막대. **150 m부터 화살표와 막대가 초록**입니다.
- **오른쪽**: 회전이 멀면 **남은 시간 / 남은 거리**(Setup에서 **남은 시간 대신 도착 시각**도 고를 수 있음), 가까우면(약 600 m) **그다음 회전과 그 거리**, 회전교차로는 **출구 번호**. 10 km부터는 소수점 없이 보여 줍니다.
- **아래**: 차선. 앱이 보낸 그대로 추천 차선 초록, 갈 수 있는 차선 흰색, 못 가는 차선 회색. 한 차선의 여러 방향도, 8차선까지 모두 그립니다.
- **출발 화면**: 길 안내를 시작하면 10초 동안(GPS를 잡기 전이면 첫 회전이 올 때까지) 남은 시간과 거리.
- **도착 화면**: 목적지에 닿으면 30초 동안 걸린 시간과 달린 거리.
- **경로가 없을 때**: 차가 가는 방향의 화살표, 운행 시간과 운행 거리, 방위띠(아래 "경로가 없을 때").
- 밤(전조등 켜짐)에는 주황 + 초록입니다. 단속카메라 경고나 순정 내비 안내 때는 숨겼다가 끝나면 다시 그립니다.

**그림 칸이 큰 차**: 일부 차량(주로 2012~2014년식 F01·F06·F10)은 HUD 그림 칸이 더 큽니다(286×115). HUD에 칸 크기를 물어서, 큰 그림은 큰 칸을 끝까지 쓰는 배치로 그리고, 작은 그림은 그림을 칸에 맞게 키웁니다. 칸이 큰 차에서 그리는 방법은 Dragonhaptic 님이 F10 LCI에서 찾아 알려 주셨습니다([이슈 #13](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/13)).

### 6WA 계기판 + HUD: 컬러 비트맵

![6WA HUD 컬러 비트맵의 여러 화면](docs/design/v2.6-6wa-screens-ko.png)

바늘 계기판 가운데에 컬러 화면이 있는 **6WA 계기판에 HUD가 달린 차**(F20·F30 계열 등)에서도 HUD에 풀컬러 그림이 나옵니다(v2.6). 나오는 내용은 위의 6WB 비트맵 확장과 같습니다. 길 이름과 속도는 순정 글자 그대로입니다.

- 메뉴의 **Setup > Car and HUD type**에서 **BMW 6WA**를 골라야 나옵니다.
- 처음부터 켜져 있습니다. Setup > **6WA 계기판 + HUD**에서 **(beta) 컬러 비트맵**과 **기존 화살표** 중에 고릅니다.
- **기존 화살표**는 HUD에 큰 화살표를 그리고 차선은 그 아래에 따로 보여 줍니다(v2.7).
- HUD가 없거나 HUD를 꺼서 안내가 계기판에 나올 때는 저절로 기존 화살표로 보여 줍니다.
- 단속카메라 경고나 순정 내비 안내 때는 숨겼다가 끝나면 다시 그립니다. "기존 화살표"일 때는 카메라 경고 중에도 차선이 계속 바뀝니다.

> 아직 **(beta)**입니다. 같은 그림 형식과 화살표는 sgh430 님이 F30에서 확인해 주셨지만, 만든 사람의 차는 6WB라 이 화면을 차에서 직접 보지는 못했습니다. 이상하게 보이면 **기존 화살표**를 골라 주세요. 5초 안에 바뀝니다. 어떻게 보이는지 사진과 함께 [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)로 알려 주시면 큰 도움이 됩니다.

6WA에서 쓰는 그림 형식은 서울ll뭐햅 님(shinjy0720)이 MINI에서 확인해 공개하신 것을 참고했고, 6WA에서 다른 점은 sgh430 님이 F30에서 확인해 알려 주셨습니다([이슈 #18](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/18)). 두 분께 감사드립니다.

### CarPlay 홈

Media/Radio 목록에 집 그림이 있는 **CarPlay 홈** 줄이 있습니다(v2.4). 누르면 CarPlay의 홈 화면이 바로 열립니다. 돌아오려면 BACK을 누르세요.

**이 줄을 BMW 차량 숫자 버튼에 즐겨찾기로 등록해서 쓰면 아주 편리합니다.** 목록에서 "CarPlay 홈"에 커서를 두고 숫자 버튼을 길게 눌러 저장하면, 다음부터는 어느 화면에서든 그 버튼 한 번으로 CarPlay 홈이 열립니다.

메뉴의 **CarPlay directions in HUD**가 켜져 있고 아이폰이 CarPlay로 연결되어 있을 때 동작합니다. v2.9부터 지도가 늦게 떠도 기다렸다가 홈으로 가고, 홈이 열리면 커서를 왼쪽으로 한 칸 옮겨 지도 테두리가 하얗게 남지 않게 합니다.

### 경로가 없을 때: 동·도로·주행 시간·나침반

![실제 차: 경로가 없을 때 계기판(왼쪽)과 HUD(오른쪽)](docs/design/v2.0-no-route-cluster-hud.jpg)

*v2.0, 실제 차, 경로 없이 곡이 바뀐 때: 맨 위 노래 제목, 그 아래 주행 시간, 계기판은 나침반판과 방위띠, HUD는 북쪽 화살표·운행 시간·거리·방위띠. GPS가 잡히지 않은 곳에서 찍어 회색입니다(GPS가 잡히면 흰색·빨간 N).*

CarPlay 길 안내가 없을 때(안심주행 등)도 계기판과 HUD의 길 안내 자리를 씁니다.

- **길 이름 칸**: 지금 달리는 곳의 "동 · 도로". 순정 내비가 동이나 도로가 바뀔 때 보내는 위치를 씁니다. 도로가 없으면 동만 보여 줍니다.
- **거리 칸**: 주행 시간("0:05"). 헤드유닛이 켜진 채 시동만 껐다 켜면 0:00부터 다시 셉니다.
- **그림 칸과 차선 칸**: 화살표와 방위띠. v2.9부터 화살표는 나침반 바늘처럼 **북쪽**을 가리키고, 방위띠는 차가 가는 방향을 보여 줍니다. Setup > **경로 없을 때 나침반**에서 "차 진행 방향"을 고르면 v2.1~v2.7처럼 북쪽을 위로 둔 채 화살표가 차가 가는 방향을 가리킵니다(계기판 약 95 px, 폴리곤 HUD도 같게). 순정 GPS의 진행 방향으로 16방위(22.5°마다)를 그리고, 칸 경계를 3° 넘어야 바뀌며 시속 5 km 미만에서는 방향을 바꾸지 않습니다. 계기판과 HUD가 같은 순간에 바뀝니다. GPS가 끊기면 회색으로 멈춥니다.
- **HUD 그림이 비트맵이면**(6WA의 컬러 비트맵도) HUD는 한 장 그림입니다: 왼쪽에 화살표, 오른쪽에 운행 시간과 운행 거리, 아래에 방위띠(N E S W 글자와 45°·22.5° 막대, N은 빨강).
- 길 안내가 시작되면 길 안내 화면으로 바뀌고, 끝나면 다시 돌아옵니다. 단속카메라 경고 때는 HUD가 경고에 양보합니다.

![경로 없을 때 나침반: 낮, 밤(v1.8.03까지), 밤(v1.9)](docs/design/v1.9-compass-ko.png)

밤에는 계기판 눈금이 주황이라 빨강 N이 잘 안 보였습니다. v1.9부터 밤에는 계기판의 N을 흰색으로 그립니다. HUD 비트맵의 방위띠는 낮·밤 모두 선명한 빨강 N입니다(v2.0).

### 길 이름 줄: 출발 안내·노래 제목

곡이 바뀌었을 때의 사진은 위 "경로가 없을 때"에 있습니다.

- **길 안내 중**: 길 이름. 도착까지 남은 시간은 v2.0부터 HUD 그림에 있어 길 이름 앞에 붙이지 않습니다(v1.9는 "0:12 · 길 이름").
- **출발 안내**: 경로를 새로 불러오면 길 이름 줄에 목적지를 10초 보여 줍니다. GPS를 잡기 전이면 출발 그림과 함께 첫 회전이 올 때까지 보여 줍니다. 남은 시간과 거리는 HUD 그림에 나옵니다.
- **노래 제목**: 곡이 바뀌면 "♬ 제목 - 가수"를 5초 보여 줍니다(글꼴에 ♬가 없는 차는 "» 제목 - 가수"). 괄호 부분(Feat. 등)은 뺍니다. 경로가 없을 때도 뜨고, 단속카메라 경고 중에는 계기판에만 띄웁니다. CarPlay를 연결할 때 이미 나오던 곡은 띄우지 않습니다. v2.9부터 Setup > **노래 제목**에서 안 뜨기 / 제목만 / 제목 - 가수 중에 고릅니다.
- **길 안내 끝**: 목적지 근처면 "목적지 도착"을 5초 보여 주고 비웁니다(v2.0: 아이폰이 보내는 길 이름이 한자면 中文, 한글도 한자도 아니면 영어). 길 안내를 직접 멈추면 1초 뒤 비웁니다.
- v2.4부터 일부 차에서 긴 길 이름의 앞 글자가 잘리던 것을 고쳤습니다.
- 긴 줄은 화면 폭에서 잘립니다(계기판 한글 약 10자, HUD 약 12자). 칸마다 쓸 수 있는 글자와 길이는 [findings/hud-texts.md](findings/hud-texts.md)에 정리했습니다.

### Setup에서 켜고 끄기

![Setup 메뉴 예시](docs/design/menu-setup-v2.9-ko.png)

Media/Radio → CarPlay Advanced Settings → Setup의 줄입니다. 처음 설치하면 아래 줄이 켜져 있습니다. 바꾸면 5초 안에 적용됩니다.

| 옵션 | 켜면 | 끄면 |
| --- | --- | --- |
| Street name and drive time (off navi) | 경로 없을 때 "동 · 도로"와 주행 시간 | 글자 칸을 비움 |

나머지는 쪽을 열어 고릅니다. **고른 차종에 맞는 줄만 보입니다**(v2.9). 안 보이는 줄이 있으면 [차종](#차종-고르기)부터 확인해 주세요. "Other (automatic)"을 고르면 모두 보입니다.

| 폴더 | 고르는 것 | 해당하는 차 |
| --- | --- | --- |
| > 6WB cluster + HUD (6WB 계기판 + HUD) | 비트맵(기본) / 폴리곤, HUD에 표시, 계기판에 표시 | 차종이 "BMW 6WB"인 차 |
| > 6WA cluster + HUD (6WA 계기판 + HUD) | (beta) 컬러 비트맵(기본) / 기존 화살표, HUD에 표시, 계기판에 표시 | 차종이 "BMW 6WA"인 차 |
| > Touchpad (터치패드) | [터치패드](#터치패드) 켜기, 톡 치면 선택, 감도 (v2.9) | iDrive 6 |
| > Song title (노래 제목) | 안 뜨기 / 제목만 / 제목 - 가수(기본) (v2.9) | G 시리즈가 아닌 차 |
| > Compass (off navi) (경로 없을 때 나침반) | 안 뜨기 / 북쪽(기본) / 차 진행 방향 (v2.9). 안 뜨기면 그림 칸·차선 칸을 비움 | MINI + HUD, G 시리즈가 아닌 차 |

**표시** 아래에는 **남은 시간 대신 도착 시각**, **HUD에 기어 표시 (beta)**(끔 / 기어·주행 모드 / 기어·S/M·주행 모드, 기본 끔), **HUD 밤 색**(6WA만, 흰색/주황)이 있습니다. 쓸 수 있을 때만 줄이 보입니다.

경로 없을 때 길 이름과 나침반은 따로 켜고 끌 수 있습니다. 둘 다 끄면 경로가 없을 때 v1.8처럼 화면을 비웁니다.

### 터치패드

iDrive 6 차에서 컨트롤러 위의 터치패드로 CarPlay를 움직입니다(v2.9). 처음에는 꺼져 있습니다.

- **켜기**: Setup > **Touchpad (터치패드)** > Enable touchpad를 켜고 **Restart head unit**을 누릅니다.
- **밀면 움직이고, 톡 치면 선택합니다.** 노브도 그대로 쓸 수 있습니다. 톡 쳐서 선택하는 것이 불편하면 "Tap touchpad as click"을 끄세요.
- **감도**는 낮음(기본) / 중간 / 높음입니다. 바꾼 뒤에는 헤드유닛을 다시 시작해야 적용됩니다.
- 빠르게 민 것이 가끔 두 칸 움직일 수 있습니다.
- 되지 않거나 이상하면 끄고 다시 시작하면 원래대로 돌아갑니다.

### USB로 설치·로그 복사·재시작

![CarPlay Advanced Settings 메뉴 예시. 파란 세 줄이 USB 메모리와 헤드유닛만으로 되는 기능](docs/design/menu-v1.8-ko.png)

v1.5부터는 **휴대폰 앱이나 노트북을 연결할 일이 없습니다.** USB 메모리 하나와 차 메뉴(Media/Radio → CarPlay Advanced Settings)로 끝납니다. (그림은 예시이고 실제 화면은 글꼴과 색이 다릅니다.)

- **Install update from USB**: [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)의 zip을 풀어 나온 `CPA_own_v…` 폴더를 USB 맨 위에 넣고 누르면, 그중 가장 높은 버전을 설치합니다.
- **Restart head unit**: 헤드유닛을 다시 시작합니다. 볼륨 버튼을 길게 누르거나 시동을 껐다 켤 필요가 없습니다. (CarPlay가 연결되어 있을 때 동작합니다.) v1.9.09부터 Install update from USB는 성공하면 스스로 다시 시작합니다.
- **Copy logs to USB**: 문제가 생겼을 때 누르면 로그를 USB 맨 위에 복사합니다. 재시작 뒤에도 이전 시동 4번 분량의 로그가 남아 있어서, 문제가 생긴 뒤 바로 꺼내지 못해도 됩니다. 그 파일을 이슈에 올려 주시면 됩니다.
- **완료 표시**: 누른 줄 옆 네모 상자에 **체크 표시가 떠야 완료**된 것입니다. 설치와 로그 복사는 성공하면 체크가 남고, 재시작은 5초 뒤 사라집니다.
- **로그 복사**는 체크 표시가 뜬 뒤에도 USB에 파일을 다 쓰기까지 몇 초 걸립니다. 체크 표시를 보고 몇 초 더 기다렸다가 USB를 빼 주세요.
- **설치**는 성공하면 헤드유닛이 바로 다시 시작합니다(실패하면 다시 시작하지 않고 USB에 설치 로그를 남김).

처음 설치하거나 v1.4 이하 버전을 쓰고 있다면 케이블로 한 번 설치해야 합니다([설치](#설치)).\
v1.4의 업데이트 버튼은 실제 차에서 동작하지 않았기 때문입니다.\
v1.5부터는 다음 버전을 USB만으로 설치할 수 있습니다.

### 단속카메라 경고

![단속카메라 경고 때 원본과 이 수정판의 HUD·계기판 비교](docs/design/camera-warning-timeline-ko.png)

한국에서는 순정 내비가 단속카메라 경고(남은 거리 막대와 제한 속도)를 HUD에 띄웁니다. 원본은 이 경고와 CarPlay 길 안내가 같은 화면에 번갈아 그려서, HUD의 남은 거리 숫자가 카메라까지 거리와 다음 회전까지 거리로 번갈아 바뀌었습니다.

이 수정판은 경고가 뜨면 **HUD에서는 CarPlay 그림을 숨기고 경고만** 보여 줍니다. 그동안 **계기판은 다음 회전과 남은 거리를 계속** 보여 줍니다. 경고가 끝나면(순정 내비가 그리기를 멈추거나 차가 100 m쯤 지나가면) HUD도 길 안내로 돌아옵니다.

CarPlay는 차에 단속카메라 정보를 보내지 않으므로, 경고 자체는 순정 내비가 띄우는 것입니다. 안내 화면이 하나인 차(6WA, MINI, HUD 없는 6WB)는 경고 동안 CarPlay 그림이 멈춥니다(6WA HUD의 "기존 화살표"는 차선만 계속 바뀝니다).

경고 중에 회전 안내가 바뀌어도 **경고는 카메라를 지날 때까지 남습니다**(v1.8). HUD 그림이 비트맵이면 차선까지 그림째 숨겼다가 경고가 끝나면 다시 그리고, 폴리곤이면 경고 중에도 HUD 차선 칸은 바뀝니다.

v2.5에서 경고 때 **HUD의 거리 막대**가 빠지던 것을 고쳤습니다. 전에는 회전이 500 m보다 멀거나 비트맵을 쓰면 막대 없이 숫자만 나올 수 있었습니다.

### 거리 막대

다음 회전까지 **500 m 이하**가 되면 남은 거리를 막대로도 보여 줍니다(v1.7).

- **계기판**: 그림 오른쪽. 순정 내비가 단속카메라 때 쓰는 막대입니다.
- **HUD, 비트맵**: 그림 안, 남은 거리 숫자 아래. 150 m부터 초록입니다(v2.4).
- **HUD, 작은 비트맵과 폴리곤**: 속도 옆의 순정 막대. 막대가 있는 동안 km/h 자리에 나옵니다.
- 500 m에서 꽉 찬 상태로 시작해 부드럽게 줄어들고, 0 m가 되거나 길 안내가 끝나면 사라집니다.
- 단속카메라 경고 중에는 HUD의 순정 막대가 카메라까지 거리를 보여 주고, 계기판 막대는 CarPlay 거리를 계속 보여 줍니다. 경고가 끝나면 HUD도 CarPlay 거리로 돌아옵니다.
- 메뉴의 차종(Setup > Car and HUD type)이 **BMW 6WB**일 때만 씁니다.

### 길 안내 화살표

![원본 그림(위)과 이 수정판 v1.8 그림(아래) 비교](docs/design/compare-turn-by-turn-v1.8-ko.png)

길 안내 그림 54가지를 네이버지도 비율로 새로 그렸습니다. 테두리 없이 면만 채우고, 계기판 화면의 실제 픽셀에 맞춰 그려서 가장자리가 깔끔합니다. v1.5에서는 시인성을 개선하기 위해 일부 비율과 위치를 수정했습니다. v1.7부터는 계기판과 HUD 크기에 맞춰 화소 단위로 따로 그린 그림을 보내서, 화살촉 좌우가 달라지거나 HUD에 점이 남던 일이 없습니다. 6WB 계기판이면 설정 없이 자동으로 쓰이고, 좌측통행 나라에서는 좌우를 뒤집어 그립니다.

### 차선 안내

![순정 내비가 HUD 차선 칸에 띄운 차선. v1.8부터 CarPlay 차선도 이 자리에 나옵니다](docs/design/hud-lanes-stock.jpg)

v1.8부터 차선을 **순정 내비가 차선을 띄우는 바로 그 자리**에 그립니다. 계기판은 그림 아래 차선 줄, HUD는 그림 바로 아래입니다(사진은 순정 내비의 차선). HUD 그림이 비트맵이면 차선도 [그림 한 장](#hud-비트맵-길-안내)에 들어갑니다.

*아래 그림의 HUD는 폴리곤입니다. 비트맵의 차선은 위 "HUD 비트맵 길 안내"의 그림을 보세요.*

![v1.8이 계기판(위)과 HUD(아래)에 그리는 화살표와 차선 예시](docs/design/v1.8-lanes-ko.png)

- **색** (계기판과 폴리곤 HUD): 갈 방향은 밝은 색(낮 흰색, 밤 주황), 가지 않는 차선과 가지 않는 갈래는 어두운 색(낮 진회색, 밤 진빨강)입니다. 내비가 추천 차선을 보내면 추천 차선의 갈 방향만 밝고, 다른 차선은 갈 수 있어도 어둡게 그립니다. 번호별 색은 [색 번호표](findings/colours.md)에 있습니다.
- **차선 수**: 8차선까지 묶지 않고 모두 그립니다.
- **계기판 모양**: 화살촉을 크게(23 px, 약한 회전 17 px), 휘는 부분은 계단이 고르게, 끝은 뾰족하게 그립니다(v1.8).
- **폴리곤 HUD는 일부러 차선마다 화살표 하나만 그립니다 (버그가 아닙니다).** 비트맵 두 가지는 여러 방향을 다 그립니다. 폴리곤이 쓰는 HUD 차선 칸은 높이가 17줄뿐이라, 직진 + 좌회전 같은 복합 차선을 그대로 그리면 화살표가 뭉개져 알아보기 어렵습니다. 그래서 HUD에는 실제 차선 모양과 다르게, 차선마다 한 방향(직진·좌·우·유턴, 약한 회전은 회전으로)만 그립니다. 실제 차선 모양(복합 차선 포함)은 계기판 차선 줄에 모두 나옵니다.
  - **갈 수 있는 차선**: 내비가 강조한 방향. 강조가 없으면 그 차선의 방향, 방향이 여럿이면 이번 회전 방향.
  - **가지 않는 차선**: 다른 차선과 구별되는 방향. 유턴, 없으면 회전, 없으면 직진.
  - **밝기**: 추천 차선이 있으면 그 차선만 밝게. 없으면 갈 방향 하나만 있는 차선을 밝게 하고, 여러 방향이 섞인 차선은 갈 수 있어도 어둡게 그립니다(그런 차선뿐이면 갈 수 있는 차선을 모두 밝게).
- 차선은 보이지 않는 쪽 칸에 다 그린 뒤 한 번에 바꿔 보여 줍니다.
- 네이버지도처럼 차선을 한 번만 보내는 앱에서도 회전할 때까지 차선이 남아 있습니다. **(ghackt 버전 반영)**
- **출처와 감사**: HUD 차선 칸에 그리는 방법(칸 자기 좌표가 아니라 그림 칸 아래로 이어지는 좌표 y 73–89)은 네이버 카페 "BMW 코딩 배움터"의 **울산ll푸른산** 님이 알려 주셨습니다. 덕분에 순정 차선 자리에 CarPlay 차선을 띄울 수 있게 되었습니다. 감사합니다.

v1.5–v1.7은 차선을 화살표 밑, 그림 칸 안에 그렸습니다. HUD 차선 칸에 그리는 방법을 찾아서(아래 [HUD 차선 안내 칸](#hud-차선-안내-칸-찾은-것-개발용)) 자리를 옮겼습니다.

**차선 화살표 비교**: 원본은 차선을 길 안내 그림 칸 안, 화살표 밑에 작게 그렸습니다. v1.8은 계기판 차선 줄과 HUD 차선 칸에 각 화면 크기에 맞춰 화소 단위로 그립니다.

![차선 화살표 비교: 원본(ghackt)의 그림 칸 안 차선, v1.8 계기판 차선 줄, v1.8 HUD 차선 칸](docs/design/compare-lane-arrows-v1.8-ko.png)

## 원본과 차이

**이 수정판 최신: v3.0** / **비교 기준: bugfinderx 1.6.4**. 6WB 계기판 + HUD 차에서 보이는 차이입니다. 원본의 그 뒤 버전은 아래 "원본 반영 버전"에 적었습니다.

| 보이는 곳 | 원본 | 이 수정판 |
| --- | --- | --- |
| 업데이트 | 휴대폰 설치 앱, 노트북이나 SSH | USB 메모리를 꽂고 메뉴 버튼 (v1.5부터) |
| 헤드유닛 재시작 | 메뉴의 Restart to apply (appreset 5초 뒤 ECU 리셋까지 겹쳐 보냄) | 메뉴 버튼 (CarPlay 연결 중, appreset 한 가지만) |
| 문제가 생겼을 때 | 노트북이나 SSH로 로그 꺼내기 | 메뉴 버튼으로 로그를 USB에 복사. 이전 시동 4번 분량까지 남음 |
| HUD 길 안내 | 계기판과 같은 단색 화살표 | 풀컬러 그림 한 장에 화살표, 남은 거리, 그다음 회전, 남은 시간·거리, 차선. 세 가지 중 고름 (v2.4) |
| CarPlay 홈 | - | 미디어 목록의 줄, 숫자 버튼 즐겨찾기로 바로 열기 (v2.4) |
| 헤드유닛이 계속 켜지지 못할 때 | 길 안내만 설치한 차는 그대로 되풀이 | 세 번 이어서 실패하면 이 프로그램이 쉼 (v2.5) |
| 단속카메라 경고 때 HUD | 경고와 길 안내가 번갈아 깜빡임 | 경고가 끝날 때까지 경고만, 끝나면 길 안내로 돌아옴 |
| 단속카메라 경고 때 계기판 | 경고와 길 안내가 섞임 | 길 안내가 계속 나옴 |
| 길 안내 화살표 | 테두리가 있는 예전 그림 | 네이버지도와 비슷한 새 그림 |
| 차선 안내 | 화살표 밑 작은 줄 | 계기판은 순정 차선 자리, HUD는 그림 아래쪽에 8차선까지 (v1.8, v2.0). 갈 방향을 눈에 띄게 |
| 길 안내 화살표 크기 | 그림 칸의 일부 | 그림 칸 가득 (v1.8) |
| 길 안내가 끝날 때 | 마지막 화살표가 남을 수 있음 | 목적지 근처면 "목적지 도착" 5초 뒤 화면을 비움 (v1.8). 길 안내를 멈추면 1초 뒤 (v1.9) |
| 경로가 없을 때 | 비어 있음 | "동 · 도로", 주행 시간, 북쪽 화살표와 방위띠 (v1.9, v2.9) |
| 길 이름 줄 | 길 이름 | 길 이름, 출발할 때 목적지 10초, 곡이 바뀌면 노래 제목 5초 (v1.9, v2.0) |
| 설정 | 다음 회전 보기, 긴 길 이름 줄이기 | HUD 그림 고르기, 도착 시각/남은 시간, 경로 없을 때 길 이름·주행 시간, 나침반, 노래 제목을 따로 고름 (v1.9~v2.9), iDrive 6 터치패드 (v2.9) |
| HUD 거리 글자 | 시동 뒤 오른쪽으로 밀려 나올 때가 있음 (이 차) | 경로가 시작될 때마다 바로잡음 (v1.8), CarPlay 연결 뒤 첫 글자 전에도 (v1.9) |
| 시동 직후 HUD | - | 순정 내비가 부팅 40초쯤 HUD를 준비하며 지운 화면을 다시 그림 (v1.9) |
| 순정 내비가 계기판 그림을 다시 만들 때 | HUD가 멈추거나 화살표·차선이 사라질 수 있음 | 확인한 칸에만 그리고, 끝날 때까지 기다렸다가 전체를 다시 그림 (v1.7) |
| 다음 회전까지 남은 거리 | 숫자만 | 숫자 + 500 m부터 거리 막대 (v1.7) |

<details><summary>자세한 비교 (설정·개발용)</summary>

폴리곤 HUD와 계기판을 기준으로 적었습니다. HUD 비트맵은 [위](#hud-비트맵-길-안내)에 있습니다.

| 항목 | bugfinderx 1.6.4 | 이 수정판 |
| --- | --- | --- |
| 단속카메라 경고 (6WB + HUD) | 순정 경고와 CarPlay 그림·글자가 HUD에서 번갈아 덮어씀 (거리 숫자가 카메라 거리와 번갈아 보임) | 경고 중 HUD는 순정 경고를 그대로 두고, 계기판은 CarPlay 안내를 계속 갱신. v1.8: HUD 차선은 보이는 칸에 다시 그리기만 함(칸 켜기 204·맞바꾸기 20e 없음. 이것이 경고를 일찍 지웠음) |
| 단속카메라 경고 (6WA·MINI, HUD 없는 6WB) | 순정이 그리는 동안 잠깐 멈추고, 4초 조용하면 다시 그림 | 경고 중 CarPlay 그림을 멈춤 (6WA HUD의 기존 화살표는 차선만 계속 바뀜, v2.7) |
| 경고가 끝난 뒤 | - | 막대 0 뒤 순정 글자가 3초 조용하거나 100 m를 가면 다시 그림. 막대 신호 없이 150 m를 가거나 경로가 끝나도 끝. 5초 뒤 한 번 더 전체를 그림 |
| 길 안내 그림 | Mapbox 그림 (테두리 있음) | 네이버지도 비율로 새로 그린 54종, 테두리 없이 채우기만. 계기판·HUD 크기에 맞춰 화소 단위로 그린 그림 (v1.7: 화살표 105 / 48 px, v1.8: 그림 칸 가득 158 / 72 px, 계기판은 그림 칸 가운데; `hud_px` 0이면 예전처럼 줄여 그림) |
| 차선 정보 | 화살표 아래 줄 (Mapbox 그림). 원본의 "큰 차선 화살표"(1.5.4)는 넣지 않음 | v1.8: 순정 차선 칸 35/36(계기판 283×40, HUD 184×17을 y 73–89로)에 최대 8칸, 숨은 칸에 그린 뒤 켜고 다른 칸 끔. 계기판 35가지(화살촉 23 px, 맨 윗줄 계단 덧그림), HUD는 차선마다 한 방향 |
| 길 안내 끝 | 그대로 둠 | v1.8: 경로 0이 되면 목적지 200 m 안이면 도착 그림 + "목적지 도착" 5초 뒤, 아니면 8초 뒤 모두 비움 |
| HUD 거리 글자 | - | v1.8: 경로의 첫 그림에서 HUD로 c07(`00 26 00 17 02`)을 보내고 글자 셋을 다시 씀 (이 차에서 시동 뒤 거리·단위가 밀려 나옴) |
| 차선 색 | 갈 차선 흰색, 나머지 회색 | 갈 방향 4번(낮 흰색, 밤 주황), 못 가는 차선과 안 가는 갈래 3번(낮 진회색, 밤 진빨강). 추천 차선이 있으면 추천 차선만 4번 |
| 회전교차로 | 아이폰이 보낸 종류대로 | 직진 종류로 오면서 안내 문구에 "회전교차로"가 있으면 회전교차로 그림 (문구의 직진·우회전·좌회전·유턴·N시 방향으로 출구) |
| 새 그림이 나오는 차 | - | 모든 6WB (설정 없이). 좌측통행은 좌우 반전. 6WA의 HUD는 컬러 비트맵(v2.6, beta), 6WA 계기판 화면과 MINI는 [예전 그림](#내-차에-맞을까) |
| 새 그림을 거부하는 계기판 | - | 그 세션은 예전 그림으로 바꿈 |
| 로그 | 새 연결마다 덮어씀, 자세한 줄은 debug_log를 켤 때만 | 시각·화면·보낸 값 전부. HUD 로그는 CarPlay 연결 5번 분량(한 번에 최대 20 MB, 남은 공간의 절반까지), 메뉴·USB·설치 로그는 시동 5번 분량(한 번에 최대 8 MB)을 헤드유닛에 보관 |
| 메뉴 | HUD effects, Car and HUD type, Restart to apply 등 | 첫 화면: CarPlay directions in HUD, > Setup, Copy logs to USB, Install update from USB, Restart head unit, 버전. Restart to apply는 없앰(안전 모드 해제는 Restart head unit이 함) |
| 헤드유닛 재시작 방법 | appreset, 5초 뒤에도 켜져 있으면 ECU 리셋·sysmgr_reboot | appreset, 20초 뒤에도 켜져 있을 때만 sysmgr_reboot (CarPlay 연결 중). 원본 방식에서 설정이 초기화됐다는 보고가 있어 ECU 리셋은 넣지 않음 |
| 순정 내비의 계기판 재구성 | 덮개(cover) 판단이 15초를 넘으면 그 세션은 꺼짐 | 삭제(203)·생성(200/22B)이 6초 조용해질 때까지(최대 2분) 기다린 뒤 전체 다시 그림 |
| 차선 화살표 굵기 | - | v1.6부터 모두 같은 굵기, 색으로만 구분 |
| 거리 막대 | 쓰지 않음 (값을 안 넣은 막대는 숨김) | v1.7: 500 m부터 53번 칸에 CarPlay 거리. 나타날 때 범위(fkt 229, 0–500)를 한 번 정하고 값(227)만 갱신. 카메라 경고 뒤 다시 정함 |
| 칸 번호 (6WB) | 순정 설정을 보고 배워서 저장 | v1.7: 차종이 6WB / 6WB + HUD이면 이 차에서 확인한 고정 칸(23, 26–28, 31/32, 53). 배우거나 저장하지 않음 |
| 설치 백업 | 설치할 때마다 쌓임 | 마지막 설치 백업 1개만 남김 (원본 시스템 파일은 그대로) |
| USB 업데이트 뒤 | - | v1.7: 헤드유닛에 복사해 둔 예전 버전 폴더(하나 약 2.4 MB)를 지움. 설치가 실패하면 지우지 않음 |

</details>

## 내 차에 맞을까

| 차 | 이 수정판에서 |
| --- | --- |
| 6WB 디지털 계기판 + HUD | 위 차이가 모두 적용됩니다 (만든 사람의 차, BMW F33 LCI) |
| 6WB 디지털 계기판, HUD 없음 | 계기판 쪽은 모두 적용. 카메라 경고 중에는 CarPlay 그림이 잠시 멈춥니다 |
| 6WA 계기판 + HUD | 메뉴에서 BMW 6WA를 고르면 HUD에 [컬러 비트맵](#6wa-계기판--hud-컬러-비트맵) (beta) |
| 6WA 계기판, HUD 없음 | 메뉴에서 BMW 6WA를 고르면 출발 안내·경로 없을 때 화면까지. 화살표와 차선 그림은 원본 그대로 (확인 안 함) |
| MINI | 서울ll뭐햅 님(shinjy0720)의 [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer)를 권장합니다 ([차종 고르기](#차종-고르기)). 이 수정판의 "MINI" 줄은 그분 판의 HUD 그리기를 옮긴 것 (확인 안 함) |
| Ethernet KOMBI (G 시리즈 등) | (v3.0 이후 개발·지원 중단 예정) 메뉴에서 BMW G series를 고르면 대구ll오사방 님 G30 수정(복합 차선, 차선 안정, 거절 처리). 화살표 그림은 계기판(KOMBI)이 그립니다 |

만든 사람이 직접 시험한 차는 **BMW F33 LCI, NBT EVO iDrive 6, 6WB + HUD, 한국, 네이버지도, 무선 CarPlay** 한 대입니다. 다른 차는 쓰시는 분들이 [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues?q=is%3Aissue)로 알려 주신 것(F30, F32, F10 등)을 보고 고칩니다.

<details><summary>새 그림이 나오지 않는 계기판 (자세히)</summary>

- **6WA 계기판 화면, MINI 계기판.** (6WA의 HUD는 컬러 비트맵이고, "기존 화살표"를 골라도 v2.7부터 새 그림입니다.) 6WB는 221×158 그림판(31, 32번)에 계기판 화소 그대로 그리는 방식이라, 새 그림을 그 화소에 맞춰 1/16 단위로 보낼 수 있습니다. 6WA와 MINI는 이보다 작은 그림 칸(5, 6번, 예: 120×72, 126×77)에 원본의 그림 좌표를 줄여서 그리는 다른 경로를 씁니다. 이 경로에는 새 그림을 연결하지 않았습니다. 시험할 차가 없어서, 잘못 그려져도 확인할 방법이 없기 때문입니다. 이 계기판에서는 원본과 같은 예전 그림이 나옵니다.
- **6WB인데 6WA 방식으로 그리는 계기판.** F30 일부 6WB처럼 221×158 그림판이 없는 계기판은 원본이 6WA 방식으로 바꿔 그립니다 (ghackt 이슈 #13). 이 경우도 위와 같이 예전 그림입니다. 로그에 `cluster layout 6WA after all`이 찍힙니다.
- **9차선 이상.** 아이폰이 보내는 차선 정보는 8개까지라서 8칸까지 그립니다.

로그에서 어느 쪽인지 확인하는 명령 (헤드유닛 SSH, CarPlay로 길 안내를 한 번 시작한 뒤):

```sh
grep -e "personal build" -e "v1.3:" -e "v1.5:" -e "cluster layout" /var/iap/rghook.log
```

</details>

> **주의.** 개인이 자기 차 한 대에서 쓰려고 만든 것입니다. 본인 소유 차량에서, 본인 책임으로만 쓰십시오. 헤드유닛·차량·보증에 생기는 일은 전부 설치한 사람의 책임이며, 어떤 보증도 없습니다 ([LICENSE](LICENSE)). 운전 중에는 조작하지 마십시오.

## 설치

**[설치 안내서](docs/install/INSTALL.md)** 하나만 따라 하시면 됩니다.

- 이미 설치된 차(v1.5 이상): USB로 업데이트, 컴퓨터 필요 없음
- 처음 설치: Windows 노트북 + ENET 케이블. **서울ll뭐햅** 님이 만들어 주신 [설치 프로그램](docs/install/INSTALL.md#b-처음-설치-설치-프로그램으로)으로 버튼만 눌러 설치합니다 (Mac·Linux는 [따로](docs/install/INSTALL-mac-linux.md))
- **MINI**: 이 수정판 대신 서울ll뭐햅 님의 [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer)로 설치하시길 권장합니다

ghackt의 설치 앱(CarPlay Advanced Installer)으로 설치하면 이 수정판이 아니라 ghackt 버전이 설치됩니다.

### 차종 고르기

설치한 뒤 메뉴의 **Setup > Car and HUD type**에서 내 차에 맞는 줄을 골라 주세요. 다음 CarPlay 연결부터 적용됩니다.

| 내 차 계기판 | 고를 줄 |
| --- | --- |
| 6WB 디지털 계기판 (HUD 있어도, 없어도) | **BMW 6WB** |
| 6WA 아날로그 계기판 (HUD 있어도) | **BMW 6WA** |
| MINI | **MINI**, HUD가 있으면 **MINI + HUD** (아래 MINI 안내) |
| G 시리즈 (이더넷 계기판, 예: G30) | **BMW G series (Ethernet cluster)** |
| 그 밖의 차, 잘 모를 때 | **Other (automatic)** (맨 아래 줄) |

v2.0부터 "Automatic"은 이름이 **Other (automatic)**으로 바뀌어 목록 맨 아래에 있습니다. 이미 Automatic을 쓰던 분은 설정이 그대로입니다. 이 줄에서 계기판이 6WB로 판별되면 "BMW 6WB"를 고른 것과 똑같이 동작합니다. 그래도 6WB 차는 6WB 줄을 직접 고르는 것이 확실합니다. v2.9부터 6WB 줄은 하나이고 HUD는 알아서 찾습니다. 전에 고르신 줄은 그대로 이어집니다.

**6WA 차는 BMW 6WA를 직접 골라야** HUD 컬러 비트맵, 출발 안내, 경로 없을 때 동·도로·주행 시간·나침반이 나옵니다. **G 시리즈는 BMW G series 줄을 골라야** 오사방님 수정(복합 차선, 거절 처리 등)이 적용됩니다.

**MINI 안내.** v3.0 이후 MINI는 개발·지원하지 않을 예정입니다. MINI는 이 수정판에서 시험해 본 적이 없습니다. MINI에는 **서울ll뭐햅 님(shinjy0720)의 [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer)로 설치하시길 권장합니다.** MINI 실차에서 만들고 계속 고치는 판으로, 안드로이드 앱과 Windows 프로그램이 있습니다. 회전, 거리, 차선, 카메라를 HUD에 크게 그리는 [CP Wide View](https://github.com/shinjy0720/Carplay-Hud-Wide-View)도 이 앱으로 설치합니다. 이 수정판의 "MINI" 줄은 그분 판의 실차 수정을 허락받아 옮긴 것입니다.

## 메뉴

Media/Radio → **CarPlay Advanced Settings**. (iDrive 6은 차에 앱 기능(A4A)이 코딩되어 있어야 메뉴가 보입니다.)

| 메뉴 | 하는 일 |
| --- | --- |
| CarPlay directions in HUD | CarPlay 길 안내를 계기판과 HUD에 띄우기 (켜고 끄기) |
| > Setup | 아래 설정 모음 |
| &nbsp;&nbsp;> Car and HUD type | 계기판·HUD 종류. 내 차에 맞는 줄을 직접 고릅니다 ([차종 고르기](#차종-고르기)) |
| &nbsp;&nbsp;> 6WB cluster + HUD (6WB 계기판 + HUD) | 비트맵(기본), 폴리곤 ([설명](#hud-비트맵-길-안내)). HUD에 표시, 계기판에 표시 |
| &nbsp;&nbsp;> 6WA cluster + HUD (6WA 계기판 + HUD) | (beta) 컬러 비트맵(기본), 기존 화살표 ([설명](#6wa-계기판--hud-컬러-비트맵)). HUD에 표시, 계기판에 표시 |
| &nbsp;&nbsp;표시: 남은 시간 대신 도착 시각, HUD에 기어 표시 (beta), HUD 밤 색 | 비트맵일 때. 밤 색은 6WA만 |
| &nbsp;&nbsp;> Touchpad (터치패드) | 컨트롤러 터치패드로 CarPlay 움직이기 (기본 꺼짐, iDrive 6, [설명](#터치패드), v2.9) |
| &nbsp;&nbsp;> Song title (노래 제목) | 곡이 바뀌면 도로 이름 칸에 5초: 안 뜨기, 제목만, "♬ 제목 - 가수"(기본) 중 하나 (v2.9) |
| &nbsp;&nbsp;> Compass (off navi) (경로 없을 때 나침반) | 경로가 없을 때 화살표와 방위띠: 안 뜨기, 북쪽(기본), 차 진행 방향 중 하나 (v2.9). 아래 줄과 따로 동작하고, 이것만 켜면 글자 칸은 비웁니다. 밤에는 N이 흰색 |
| &nbsp;&nbsp;Street name and drive time (off navi) | 경로가 없을 때 "동 · 도로"와 주행 시간 (기본 켜짐) |
| &nbsp;&nbsp;Debug log | 문제를 찾을 때 켜는 자세한 로그 (처음 설치하면 켜짐) |
| Copy logs to USB | 로그를 꽂아 둔 USB 맨 위에 복사 |
| Install update from USB | USB 맨 위의 `CPA_own_v…` 폴더 중 가장 높은 버전 설치 |
| Restart head unit | 헤드유닛 재시작 (CarPlay 연결 중에만) |

Media/Radio 목록에는 이 메뉴와 따로 **CarPlay 홈** 줄도 있습니다([CarPlay 홈](#carplay-홈)).

줄을 고르면 오른쪽에 짧은 설명이 뜹니다. 헤드유닛 언어가 한국어면 메뉴가 한국어로, 간체 중국어면 중국어로 나옵니다(중국어는 v2.0, 차에서 아직 못 봄). 고른 차종에 맞지 않는 Setup 줄은 보이지 않습니다(v2.9). Car and HUD type과 Debug log는 다음 CarPlay 연결부터, 터치패드 켜기와 감도는 헤드유닛을 다시 시작한 뒤부터, 나머지 Setup 줄은 5초 안에 적용됩니다. 아래 세 버튼은 줄 옆 네모 상자에 체크 표시가 떠야 완료된 것입니다. Install update from USB와 Copy logs to USB는 성공하면 체크가 남고(Install은 성공하면 헤드유닛이 바로 다시 시작), Restart head unit은 5초 뒤 사라집니다. 로그 복사는 체크 표시가 뜬 뒤 몇 초 더 기다렸다가 USB를 빼 주세요.

<details><summary>USB 버튼 자세히</summary>

- **Copy logs to USB**: 파일 이름은 `cpa_월일_시분_종류.log`이고, v1.9부터 시간은 각 로그가 시작한 시간입니다(메뉴 로그는 시동, CarPlay 로그는 연결). 같은 로그를 여러 번 복사하면 같은 이름으로 늘어난 내용이 덮어쓰고, USB에 같은 파일이 있으면 건너뜁니다(결과에 "already there"). 이번 CarPlay 연결과 그 전 4번의 HUD 로그(`rghook`), 메뉴·USB·설치 로그(`menu`·`usb`·`update`)의 이번 시동과 헤드유닛에 보관된 이전 시동 4번을 복사합니다. 폴더는 만들지 않습니다.
- **Install update from USB**: 폴더 이름은 `CPA_own_v1.5`처럼 버전이 붙어 있으면 되고, zip을 풀면 생기는 같은 이름 이중 폴더(`CPA_own_v1.5/CPA_own_v1.5`)도 찾습니다. 그 안에 `plugin/`, `VERSION.txt`, `carplay-advanced.sh`가 있어야 합니다. 헤드유닛 안(`/fs/sda1/opt/cpa-own`)으로 복사한 뒤 SSH 설치와 같은 명령(`install --mode hud --yes`)으로 설치하고, 설치 로그를 USB에 `cpa_…_update.log`로 남깁니다. HUD 전용 설치에서만 됩니다 (전체 설치는 HMI 확인에 컴퓨터가 필요해서 거절합니다). 설치에 성공하면 헤드유닛 안에 남아 있던 예전 버전 폴더를 지웁니다(v1.7).
- **Restart head unit**: 다른 USB 작업(설치)이 끝나기를 최대 2분 기다린 뒤 헤드유닛을 다시 시작합니다(`OnOffDSICommander appreset`, 안 되면 20초 뒤 `sysmgr_reboot`). 안전 모드도 풀어 줍니다(v1.6부터, 예전의 Restart to apply 대신). CarPlay가 연결되어 있지 않으면 하지 않고 로그에 이유를 남깁니다.
- 세 버튼 모두 CarPlay가 연결되어 있으면 mm-ipod 쪽(`librghook`)이 일을 맡습니다. 연결이 없으면 메뉴(HMI)가 직접 해 보지만 헤드유닛 권한 때문에 안 될 수 있으니, CarPlay를 연결한 채로 누르십시오. 로그: `/dev/shmem/carplaymenu-usb.log`.
- 보관 로그: `/var/opt/hmi/data/rw/carplaymenu/logs/`. 시동을 걸 때마다 `.1`…`.4`로 밀려나고 가장 오래된 것은 지워집니다. 업데이트를 설치해도 그대로 이어집니다.

</details>

## 문제가 생겼을 때

**한 내비 앱만 안 나올 때**: 그 앱의 설정에서 CarPlay 계기판·HUD 안내가 켜져 있는지 먼저 보십시오. 꺼져 있으면 아이폰이 그 앱의 길 안내를 차에 보내지 않아서 이 프로그램이 띄울 수 없습니다(2026-12 카페 사례: X6 F16, 네이버지도만 안 나옴 → 네이버지도 설정의 CarPlay HUD가 꺼져 있었음).

**방지턱 알림 때 HUD 그림이 겹칠 때**: BMW 내비게이션의 **방지턱 알림**이 HUD에 뜰 때, 이 프로그램의 그림이 그 위에 겹쳐 나올 수 있습니다. **BMW 내비게이션 > 설정 > 경로 안내 설정 > 일반 경고**를 끄고 쓰세요. 끄면 방지턱 알림이 나오지 않아서 겹치지 않습니다.

**길 안내가 갑자기 안 나올 때 (안전 모드)**: 헤드유닛이 켜지다가 세 번 이어서 실패하면, 이 프로그램이 원인일 수 있어서 스스로 쉬고 계기판과 HUD 길 안내를 띄우지 않습니다(v2.5). 메뉴의 **Restart head unit**을 누르면 풀립니다. 바로 다시 시작되지 않으면 시동을 껐다가 헤드유닛이 꺼진 뒤 다시 켜세요. 되풀이되면 로그와 함께 알려 주세요.

1. 메뉴의 **Copy logs to USB**로 로그를 USB에 받습니다. 이전 시동 4번 분량까지 함께 들어 있으니, 문제가 생긴 뒤 재시작했어도 괜찮습니다. USB는 **FAT32**로 포맷해 주세요. NTFS USB에는 설치는 되지만 로그가 복사되지 않았습니다.
2. [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)에 차종, 계기판(6WA / 6WB / MINI), HUD 여부, 내비 앱, 무엇이 어떻게 보였는지(사진이 있으면 좋습니다)와 로그를 올려 주세요.

## 아직 안 되는 것

- **CarPlay는 단속카메라 정보를 차로 보내지 않습니다.** 카메라 경고는 순정 내비의 것을 그대로 씁니다.

### HUD 차선 안내 칸: 찾은 것 (개발용)

v1.7까지는 HUD 차선 안내 칸(35·36번, 184×17)에 그림을 보내도 HUD가 "받았음"으로 답만 하고 보이지 않아서, 그릴 수 없는 자리라고 결론 내렸습니다. 2026-12-06에 **그릴 수 있다는 것**을 알았습니다. 네이버 카페 "BMW 코딩 배움터"의 **울산ll푸른산** 님이 알려 주신 방법입니다.

- **좌표**: 이 칸은 칸 자기 좌표(y 0–16)가 아니라 그림 칸(31·32번, 120×72) 아래로 이어지는 좌표(y 73–89)를 씁니다. 차선 칸은 그림 칸 아래 가운데에 있어서 x는 그림 칸 x + 32입니다(계기판 차선 줄은 + 31).
- **계기판 차선 줄 위쪽이 흐려지는 것**: 36번 칸이 켜져 있으면 그 아래 35번이 흐려집니다(36에 그린 그림은 안 흐려짐). 35를 켠 **뒤에** 36을 끄면 맑습니다. 35만 다시 켜거나 20e(맞바꾸기)만 보내도 다시 흐려집니다.
- **그림 칸 양옆이 어둡게 가려지는 것**: 33·34번 칸을 켜면 그림 칸 양옆을 사다리꼴로 가립니다. 켜지 않으면 됩니다.
- **화살표 끝이 뭉툭해지는 것**: 계기판 차선 줄에서 비스듬한 변이 맨 윗줄(y 0)에 닿으면 위 2~3줄이 칠해지지 않습니다. 위 3줄을 가로·세로 변만 있는 계단 도형으로 덧그리면 뾰족해집니다. HUD 칸과 그림 칸에서는 생기지 않았습니다.
- **칸 크기와 음수 좌표**: 계기판 그림 칸 221×158, 차선 줄 283×40(y 0–39), HUD 그림 칸 120×72, 차선 칸 184×17(y 73–89). 밖으로 넘친 부분은 칸 경계에서 잘리고, 음수 좌표도 받습니다.
- **단속카메라 경고 중**: 순정 경고 화면(카메라 그림, 막대, 화살표 숨김)이 떠 있는 동안 차선 칸을 켜거나 끄면(204) 경고가 사라지고 우리 화살표가 다시 보였습니다. 보이는 칸에 다시 그리기만 하면 경고가 남습니다.

칸 번호, 좌표, 순서는 [findings/lane-cells.md](findings/lane-cells.md)에 정리했습니다. 칸 번호표·색 번호표 등 이 차에서 찾은 것은 [findings](findings/README.md)에 모아 두었습니다. 예전 시험 기록: [docs/hud-lane-band.md](docs/hud-lane-band.md).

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
| `hud_polygon` | 없음 | Setup의 6WB 계기판 + HUD. 있으면 폴리곤, 없으면 비트맵 |
| `hud_side_off`, `cluster_side_off` | 없음 | 차종 페이지의 "HUD에 표시", "계기판에 표시"를 끄면 생김 |
| `hud_night_orange` | 없음 | 6WA의 HUD 밤 색을 주황으로 |
| `hud_6wa_arrows` | 없음 | Setup의 6WA 계기판 + HUD. 있으면 기존 화살표, 없으면 컬러 비트맵 (v2.6) |
| `hud_eta` | 없음 | Setup의 도착 시각. 파일이 있으면 남은 시간 대신 도착 시각 |
| `hud_offnavi_off` | 없음 | Setup의 경로 없을 때 도로와 주행 시간. 파일이 있으면 꺼짐 |
| `hud_compass_off`, `hud_compass_heading` | 없음 | Setup의 경로 없을 때 나침반. 앞의 것은 안 뜨기, 뒤의 것은 차 진행 방향. 둘 다 없으면 북쪽 (v2.9) |
| `hud_song_off`, `hud_song_title` | 없음 | Setup의 노래 제목. 앞의 것은 안 뜨기, 뒤의 것은 제목만. 둘 다 없으면 제목 - 가수 (v2.9) |
| `pad_try`, `pad_tap_off`, `touchpad_mm` | 없음 | Setup의 터치패드. 켜짐, 톡 쳐서 선택 끔, 감도(100 / 175 / 250) (v2.9) |
| `hud_street_max` | 없음 | 6–64: 긴 도로 이름을 반각 그만큼으로 줄임 (v1.8.03까지의 *Show the next turn*, *Shorten long street names*는 뺐음) |
| `hud_art_big` | 0 | 1이면 차선 정보가 없을 때 화살표를 그림 칸 가득 그림 |
| `hud_art` | 1 | 0이면 예전 그림 (새 그림이 이상할 때 비교용, v1.3) |
| `hud_px` | 1 | 0이면 화소 단위 그림 대신 v1.6처럼 줄여 그림 (v1.7) |
| `hud_box_1` | 자동 | 계기판 그림 상자 "x0 y0 x1 y1". 없으면 그림판 안의 가장 큰 정사각형, 그림판보다 크면 안으로 줄임 (v1.3). 차종이 6WB이면 읽지 않음 (v1.8) |
| `hud_box_2` | 자동 | HUD 그림 상자 "x0 y0 x1 y1". 없으면 HUD가 답한 크기에 맞춤. `full`이면 계기판과 같은 좌표. 차종이 6WB이면 읽지 않음 (v1.8) |
| `hud_linewidth` | 3 | 예전 그림의 테두리 두께. 6WB의 새 그림은 테두리가 없어서 효과 없음 |
| `hud_log_other` | 1 | 82번 외 기록. 0 안 함, 2 전부 |
| `debug_log` | 없음 | 파일이 있으면 아이폰 신호를 전부 기록 |

**없앤 스위치** (파일이 남아 있어도 읽지 않거나 무시합니다. 지우지 않아도 됩니다)

| 파일 | 없앤 버전 | 이유 |
| --- | --- | --- |
| `hud_time_off` | v1.9.18 | 길 이름 앞의 남은 시간을 없앰 (남은 시간은 HUD 그림에) |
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

<a id="원본-반영-버전"></a>

<details><summary>원본 반영 버전</summary>

원본(1.5.6까지 ghackt, 1.5.7부터 bugfinderx)이 새 버전을 낼 때마다 이 수정판에 들어갔는지 여기에 적습니다. 표에 없는 버전은 아직 들어오지 않은 것입니다.

| 원본 버전 | 날짜 | 이 수정판 | 내용 |
| --- | --- | --- | --- |
| 1.5.0 | 2026-11-25 | 처음부터 | 출발점 |
| 1.5.1 | 2026-11-29 | v1.3부터 | 테두리 두께 기본값 6 → 3, 예전 그림의 차선 화살표 최대 폭 26 → 30. 6WB의 새 그림에는 영향 없음 |
| 1.5.2 | 2026-11-29 | v1.5부터 | 계기판이 거절 코드 41을 보내면 전송 방식 4로 바꿈 (MINI F56). 6WB에는 영향 없음 |
| 1.5.3 | 2026-11-30 | v1.5부터 | MINI + HUD 차 지원, 응답 없는 계기판에 전송 방식 4 시도, 설치 때 파일을 확실히 저장 |
| 1.5.4 | 2026-11-30 | v1.5부터 | 긴 한글 도로 이름에 CarPlay가 죽을 수 있던 문제 수정, 다음 회전 미리 보기, 도로 이름 줄이기. "큰 차선 화살표"는 이 수정판의 차선 방식과 겹쳐서 넣지 않음 |
| 1.5.5 | 2026-11-30 | v1.5부터 | 네이버지도처럼 차선을 한 번만 보내는 앱에서 차선이 회전할 때까지 남음 |
| 1.5.6 | 2026-11-30 | v1.5부터 | 이더넷 계기판(G 시리즈 등)의 출구 이름 줄이기. F 시리즈에는 영향 없음 |
| 1.5.7 | 2026-12-01 | v1.6부터 (일부) | G 시리즈 KOMBI 부분만. 차선 유지 방식 변경은 넣지 않음 (1.5.5 방식 유지) |
| 1.5.8 | 2026-12-01 | 넣지 않음 | 원작자 1.5.0 기능 합치기 (다른 차의 HMI 빌드, 6WB HUD 전용, 중국어 등). 메뉴 번호가 이 수정판과 겹치고, 6WB + HUD 차에 쓸 기능이 없음 |
| 1.5.9 | 2026-12-01 | v1.6부터 (일부) | 길 이름만 바뀌면 이름만 다시 씀, 그림 기록 로그. 그림 사이 쉬는 시간(①③)은 넣지 않음 |
| 1.5.10 | 2026-12-01 | v1.6부터 (일부) | G 시리즈 KOMBI 부분만 |
| 1.6.0 | 2026-12-01 | v1.6부터 (일부) | Restart CarPlay 감시 제거 (USB 버튼용 감시는 남김). 새 Restart to apply(appreset 5초 뒤 ECU 리셋)는 넣지 않음 |
| 1.6.1 | 2026-12-01 | v1.6부터 (일부) | G 시리즈 KOMBI 차선 줄이기만. 차선 유지 거리 250 m는 넣지 않음 |
| 1.6.2 | 2026-12-01 | v1.6부터 | 다각형 정리 (예전 그림에만 쓰임. 6WB의 새 그림에는 영향 없음) |
| 1.6.3 | 2026-12-01 | v1.6부터 (일부) | 종류 없이 온 회전 정보는 나머지를 유지, G 시리즈 KOMBI 부분. 응답마다 기다리기는 넣지 않음 |
| 1.6.4 | 2026-12-03 | 확인, 넣지 않음 | 차선을 처음 같이 온 회전에만 붙이기: 네이버는 차선을 안내보다 먼저 바꿔 보내서(로그 확인), 이 규칙이면 다음 회전의 차선이 안 나올 수 있음. 나머지는 G 시리즈 KOMBI |
| 1.6.5 | 2026-12-06 | 확인, 넣지 않음 | G30에서 단속카메라 경고 뒤 화살표를 다시 보내기 |
| 1.6.6 | 2026-12-08 | 확인, 넣지 않음 | 차선을 방향으로 거르는 규칙은 네이버지도의 차선이 사라질 수 있음. 메뉴 그림은 이 수정판이 따로 만듦 |
| 1.6.7 | 2026-12-08 | 확인, 넣지 않음 | 마일을 쓰는 G 시리즈의 거리 단위 |
| st1ng 2.0.0-rc.1 | 2026-12-21 | v2.5부터 (일부) | 길 안내만 설치한 차에도 부팅 반복 실패 때 멈추는 장치 (방법을 참고해 새로 작성). HUD 지도 등 나머지는 넣지 않음 |

</details>

<details><summary>저장소 구성</summary>

- `src/`, `tools/`, `tests/`, `build.sh`, `carplay-advanced.sh`: 원본 소스에 이 수정판의 변경을 더한 것. 주로 바뀐 파일은 `src/hud.h`, `src/hudshapes.h`, `src/rghook.c`, `src/cpm.cpp`, `src/texts.py`, `plugin/CarPlayMenu.xml`, `plugin/usb.sh`, `build.sh`, `carplay-advanced.sh`이고, 새 그림은 `src/hudart.h`(`tools/hud_art.py`와 `tools/hud_art_fit.py`가 `tools/art`의 그림 코드로 만듦)와 화면별 화소 그림 `src/hudartpx.h`(`tools/hud_art_px.py`, v1.7)입니다.
- `plugin/`: 빌드한 설치 파일.
- `docs/upstream/`: 원본 1.5.0의 README와 변경 기록, 그대로.
- 커밋은 원본 1.5.0에서 시작하고, 버전마다 태그(`v0.3` … `v2.9`)가 있습니다. v0.3은 main 기록 밖에 있어 태그로만 볼 수 있습니다.
- `docs/install/`: 설치 안내서. `docs/design/`: README 그림(`tools/pics/make_readme_pics.py`로 만듦). `findings/`: 이 차에서 찾은 것 모음(칸 번호, 색 번호, 그리는 규칙).

</details>

## 라이선스

원본과 같은 **PolyForm Noncommercial License 1.0.0**입니다. 비상업 목적으로만 쓸 수 있습니다. [LICENSE](LICENSE)와 [NOTICE](NOTICE)를 함께 보십시오. BMW, Apple, 네이버와는 관계가 없습니다.

---

<a id="english"></a>

## English

![v2.0's directions on the cluster (left) and the HUD (right)](docs/design/v2.0-cluster-hud.jpg)

*v2.0 in the car: a right turn in 400 m on the cluster (left) and the HUD (right). The HUD's one picture has the arrow, the turn after (left in 300 m) and the lanes. Taken with the test menu's sample screens (a made-up street).*

A personal build of **CarPlay Advanced** (ghackt's release of nbtevo-carplay-advanced), which shows the iPhone's CarPlay directions (Naver Map, Apple Maps, ...) on a BMW's instrument cluster and HUD, adapted for BMWs with the **6WB digital cluster + HUD**.

**[What was found in this car (findings)](findings/README.md#english)**: cell numbers, colour numbers, drawing rules, speed-camera warnings, for anyone building something similar.

> **The latest version is v3.0**: a tidier menu, the gear can be shown on the HUD (beta), and fixes for 6WA cars (clipped arrows among them). v3.0 is published before it has been tried in the maker's car; if it gives you trouble, v2.9 is fine to keep. What changed in each version: [CHANGELOG.en.md](CHANGELOG.en.md).
>
> **MINI and G series (G chassis):** after v3.0 there will be no more development or support for MINI and G series cars.
> - **MINI:** the **[MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer) by 서울ll뭐햅** is much better; please use it.
> - **G series:** there are better builds for these cars; please use one of them. I have no repository to recommend yet and will announce it once I have.

**What's better than upstream (ghackt).** Click for pictures and details.
- [**The HUD's guidance as one large full-colour picture.**](#hud-bitmap-guidance) The turn with its distance and a distance bar, the turn after or the time and distance left, and the lanes; the arrow turns green from 150 m. One of three pictures to choose (v2.4; 6WB + HUD).
- [**A colour picture on the HUD of cars with a 6WA cluster too.**](#6wa-cluster--hud-the-colour-bitmap) (beta) The turn, its distance and a bar, the turn after, the lanes and a compass in one picture (v2.6, 6WA + HUD).
- [**CarPlay's home screen with one press.**](#carplay-home) A "CarPlay Home" row in the media list; stored as a favourite on one of the BMW's number buttons it is very convenient (v2.4).
- [**The cluster and the HUD work without a route too.**](#without-a-route-district-road-driving-time-compass) The district and road you are on, the driving time, an arrow to the north and a heading tape that turns in whole 22.5-degree steps (v1.9, v2.0, v2.1).
- [**A departure line**](#the-street-line-departure-song) with the destination for 10 s when a route starts (v1.9, v2.0).
- [**A new song's title for 5 s.**](#the-street-line-departure-song) "♬ title - artist" (v1.9).
- [**These switch in Setup**](#setup-options), applied within 5 s (v1.9).
- [**Better lanes and arrows on G series (Ethernet cluster) cars**](#english), made and checked on a G30 by 대구ll오사방 (v2.0).
- [**A Korean menu with a description for each row**](#english) when the head unit is set to Korean; a Simplified Chinese one too (v2.0).
- [**No phone and no laptop needed.**](#usb-install-logs-and-restart) Install updates, copy the logs and restart the head unit from the car's menu with a USB stick (v1.5).
- [**Speed-camera warnings stay readable.**](#speed-camera-warnings) The HUD shows the warning alone until it is over, then the directions again (v1.8).
- [**The cluster keeps the directions during a warning.**](#speed-camera-warnings) Only the HUD gives way.
- [**Clearer turn arrows**](#turn-arrows), redrawn in Naver Map's style at the cluster's and the HUD's own pixels.
- [**Lanes where the built-in navigation shows its own**](#lanes): the cluster's lane row and the HUD's lane cell, up to 8 lanes, with every way of a combined lane (v1.8; on the HUD from v2.0).
- [**At the end of a route "목적지 도착" (destination reached), then the screen is cleared**](#what-you-see-differently): no last arrow left behind (v1.8); a stopped route is cleared after 1 s (v1.9).
- [**The distance to the next turn on a bar**](#distance-bar): from 500 m the cluster's and the HUD's distance bar shrinks (v1.7).
- [**It steps aside when the head unit keeps failing to start.**](#when-something-goes-wrong) After three failed starts in a row this plugin does nothing and the car starts as stock (v2.5).
- [**The arrows stay when the built-in navigation rebuilds the cluster's screen**](#what-you-see-differently): drawn on the cells checked in this car; while it rebuilds, it waits, then draws everything again (v1.7).

### HUD bitmap guidance

On a 6WB cluster with a HUD, the HUD shows the guidance as a full-colour picture, as the built-in navigation does (the cluster stays as it is). Setup > **6WB cluster + HUD** has two choices:

| Choice | Look |
| --- | --- |
| **Bitmap** (default) | a large picture over all the room the HUD has, with the distance and a distance bar in it |
| **Polygon** | the cluster's pictures; no time and distance left, no turn after |

> **If it does not look right in your car, choose "Polygon".** Applied within 5 s. A car that does not take the large picture goes to a smaller one by itself, and to the polygons if that fails too.

![The bitmap's screens](docs/design/v2.4-hud-screens.png)

What the bitmap shows:

- **Left**: the turn arrow and its distance, from 500 m with a distance bar. **From 150 m the arrow and the bar are green** .
- **Right**: far from the turn the **time left / distance left** (or the **arrival time**, a Setup option), near it (about 600 m) **the turn after and its distance**, at a roundabout the **exit number**. From 10 km without tenths.
- **Bottom**: the lanes as the app sends them: recommended green, possible white, not grey; several ways a lane, up to 8 lanes.
- **Departure screen**: the time and distance left for 10 s after a route starts (before a GPS fix: until its first turn).
- **Arrival screen**: the trip's time and distance for 30 s at the destination.
- **Without a route**: an arrow of your heading, the drive's time and distance, a heading tape (below).
- Orange and green at night (headlights on). Hidden during a speed-camera warning or the built-in navigation's guidance, drawn again after.

**Cars with a larger picture cell**: on some cars (mostly 2012–2014 F01, F06, F10) the HUD's picture cell is larger (286 x 115). The HUD is asked its cell size: the large picture has a layout of its own over the whole large cell, the small picture is scaled to fit. How to draw there was found and shared by Dragonhaptic in an F10 LCI ([issue #13](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/13)).

### 6WA cluster + HUD: the colour bitmap

![The 6WA's colour bitmap, its screens](docs/design/v2.6-6wa-screens.png)

Cars with a **6WA cluster (analogue dials with a colour screen between them) and a HUD** (F20, F30 series and others) get a full-colour picture on the HUD too (v2.6). It shows what the 6WB's extended bitmap above does; the street name and the speed stay the car's own texts.

- It needs **BMW 6WA** in **Setup > Car and HUD type**.
- It is on from the start. Setup > **6WA cluster + HUD** has two choices: **(beta) Colour bitmap** and **Original arrows**.
- **Original arrows** on the HUD: a large arrow, with the lanes in a row of their own under it (v2.7).
- Without a HUD, or with the HUD switched off so that the guidance shows in the cluster, the original arrows show by themselves.
- Hidden during a speed-camera warning or the built-in navigation's guidance, drawn again after. With the original arrows the lanes keep changing during a camera warning.

> Still a **(beta)**. The same picture format and arrows were checked in an F30 by sgh430; the maker's own car has a 6WB, so these screens have not been seen in a car by the maker. If the picture does not look right, choose **Original arrows** (applied within 5 s). An [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues) with a photo helps a lot.

The picture format used on the 6WA follows what 서울ll뭐햅 (shinjy0720) found in a MINI and published; what is different on a 6WA was checked and shared by sgh430 in an F30 ([issue #18](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/18)). Thank you both.

### CarPlay Home

The Media/Radio list has a **CarPlay Home** row with a house in front (v2.4). It opens CarPlay's home screen; BACK comes back.

**Stored as a favourite on one of the BMW's number buttons it is very convenient**: put the cursor on "CarPlay Home" in the list and hold a number button to store it; from then on one press of that button opens CarPlay's home screen from anywhere.

It works with the menu's **CarPlay directions in HUD** on and an iPhone connected with CarPlay. From v2.9 a map that is slow to come is waited for, and once the home screen is open the cursor moves one step to the left, so the map's bright frame does not stay.

### Without a route: district, road, driving time, compass

![In the car: the cluster (left) and the HUD (right) without a route](docs/design/v2.0-no-route-cluster-hud.jpg)

*v2.0 in the car, without a route, a new song: its title on top, the driving time below it; the cluster's compass card and tape, the HUD's north arrow, drive time and distance, and tape. Grey: taken where the GPS had no fix (white with a red N once it has one).*

Without CarPlay directions (just driving) the cluster's and the HUD's guidance places are used too.
- **Street line**: "district · road" where you are, from the position the built-in navigation sends when either changes; the district alone without a road.
- **Distance cell**: the driving time ("0:05"). Switching the engine off and on with the head unit still on starts it again from 0:00.
- **Picture and lane cells**: an arrow and a heading tape. From v2.9 the arrow points to the **north**, as a compass needle, and the tape shows where the car is heading. With "The car's heading" in Setup > **Compass (off navi)** the arrow points the way the car goes with north up, as from v2.1 to v2.7 (about 95 px on the cluster; the polygon HUD the same). 16 points (22.5 degrees) from the built-in GPS's heading, changed 3 degrees past a step's edge and never below 5 km/h, the cluster and the HUD at the same moment; grey when the GPS is lost.
- **With a bitmap** (the 6WA's colour bitmap too) the HUD has one picture: the arrow, the drive's time and distance, the heading tape (N E S W, bars at 45 and 22.5 degrees, N red).
- A route switches to the guidance screen and back at its end. During a speed-camera warning the HUD gives way.

![The compass without a route: day, night up to v1.8.03, night v1.9](docs/design/v1.9-compass.png)

At night the cluster's ticks are orange, so a red N was hard to see. From v1.9 the cluster's N is white at night. The HUD bitmap's tape has a vivid red N by day and night (v2.0).

### The street line: departure, song

A new song's photo is under "Without a route" above.
- **Guiding**: the street. From v2.0 the time left is in the HUD picture, not before the street name (v1.9: "0:12 · street").
- **Departure**: a newly loaded route shows its destination in the street line for 10 s; before a GPS fix with the start picture, until the first turn. The time and distance left are in the HUD picture.
- **Song title**: a new song shows "♬ title - artist" for 5 s ("» title - artist" where the font has no ♬), without the parts in brackets (Feat. and the like); without a route too; on the cluster only during a speed-camera warning; not for the song already playing when CarPlay connects. From v2.9 Setup > **Song title** has Off / Title only / Title - artist.
- **End of a route**: near the destination "목적지 도착" for 5 s, then cleared (v2.0: "到达目的地" when the iPhone's street names are in Han characters, "Arrived" when neither Hangul nor Han); a route you stop is cleared after 1 s.
- From v2.4 a long street name no longer loses its first letters on some cars.
- A long line is cut at the screen's width (about 10 Hangul on the cluster, 12 on the HUD). What each text cell takes: [findings/hud-texts.md](findings/hud-texts.md#english).

### Setup options

![The Setup menu, an illustration](docs/design/menu-setup-v2.9.png)

The rows of Media/Radio -> CarPlay Advanced Settings -> Setup: this one is on after the install, applied within 5 s of a change.

| Option | On | Off |
| --- | --- | --- |
| Street name and drive time (off navi) | "district · road" and the driving time without a route | the text cells empty |

The rest is chosen in folders. **Only the rows for the chosen car type show** (v2.9): if one is missing, check the car type first. With "Other (automatic)" all of them show.

| Folder | Choices | For |
| --- | --- | --- |
| > 6WB cluster + HUD | Bitmap (default) / Polygon, Show on the HUD, Show on the cluster | the car type "BMW 6WB" |
| > 6WA cluster + HUD | (beta) Colour bitmap (default) / Original arrows, Show on the HUD, Show on the cluster | the car type "BMW 6WA" |
| > Touchpad | the [touchpad](#touchpad) on, a tap selects, the sensitivity (v2.9) | iDrive 6 |
| > Song title | Off / Title only / Title - artist (default) (v2.9) | any car but a G series |
| > Compass (off navi) | Off / North (default) / The car's heading (v2.9); off: the picture and lane cells empty | any car but a MINI + HUD or a G series |

Under **Display**: **arrival time instead of time left**, **Gear on the HUD (beta)** (Off / Gear and driving mode / Gear, S/M and driving mode; off by default) and **HUD night colour** (6WA only, White or Orange). A row shows only when it can be used.

The street and the compass without a route switch apart; both off clears the screens without a route, as v1.8 did.

### Touchpad

On a car with iDrive 6 the touchpad on the controller moves around in CarPlay (v2.9). It is off at first.

- **Switch it on**: Setup > **Touchpad** > Enable touchpad, then **Restart head unit**.
- **Swipe to move, tap to select.** The knob works as before. If you do not want the tap, switch "Tap touchpad as click" off.
- **Sensitivity**: Low (default) / Medium / High, applied after a restart of the head unit.
- A quick swipe can sometimes move two steps.
- If it does not work well, switch it off and restart: everything is as it was.

### USB: install, logs and restart

![The CarPlay Advanced Settings menu, an illustration: the three blue rows need only a USB stick and the head unit](docs/design/menu-v1.8.png)

From v1.5 you **never need to connect a phone app or a laptop**: a USB stick and the car's menu (Media/Radio -> CarPlay Advanced Settings) do it all (the picture is an illustration, the car looks different).
- **Install update from USB**: unzip a [release](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases), put its `CPA_own_v…` folder at the top of the stick and press the row: the highest version there is installed.
- **Restart head unit**: restarts the head unit, no ignition cycle needed (works while CarPlay is connected). From v1.9.09 a successful *Install update from USB* restarts by itself.
- **Copy logs to USB**: copies the logs to the top of the stick, including those of the four previous starts, for an issue report.
- **Done** when the row's box shows a **tick**; the install's and the log copy's stay, the restart's goes off after 5 s.
- **Copy logs**: the files are still being written for a few seconds after the tick. Wait a few seconds more before pulling the stick.
- **Install**: the head unit restarts by itself when it succeeded (a failed one does not, and leaves its log on the stick).

For a first install, or if you are on v1.4 or earlier, install once with a cable ([Install](docs/install/INSTALL.md#english)).\
v1.4's update row did not work in the car.\
From v1.5 on, later versions install from a USB stick alone.

### Speed-camera warnings

![HUD and cluster during a speed-camera warning, upstream and this build](docs/design/camera-warning-timeline.png)

In Korea the built-in navigation shows speed-camera warnings on the HUD (a distance bar and the speed limit). Upstream drew the warning and the CarPlay directions on the same screen in turn, so the HUD's distance kept switching between the camera's distance and the next turn's. This build **holds CarPlay back on the HUD while the warning is up**, and **the cluster keeps showing the next turn and distance**. When the warning is over (the built-in navigation stops drawing, or the car has gone about 100 m), the HUD shows the directions again. CarPlay sends no speed-camera data, so the warning itself is the built-in navigation's. Cars without a HUD (6WA, MINI, a 6WB without HUD) pause the whole CarPlay picture during a warning.

The warning **stays until the camera even when the turn changes during it** (v1.8). With one of the two bitmaps the whole HUD picture, lanes included, is hidden meanwhile and drawn again after; with the polygons the HUD's lane cells still change.

v2.5 fixes the **HUD's distance bar** missing in a warning. Before, with the turn further than 500 m or with the bitmap, only the number could show.

### Distance bar

From **500 m** before the next turn the distance shows on a bar too (v1.7).

- **Cluster**: right of the picture, on the bar the built-in navigation uses for speed cameras.
- **HUD, bitmap**: in the picture, under the distance; green from 150 m (v2.4).
- **HUD, small bitmap and polygons**: the HUD's own bar next to the speed (in the km/h place while it shows).
- Full at 500 m, shrinking smoothly, gone at 0 m or at the end of the route.
- During a speed-camera warning the HUD's own bar counts down to the camera and the cluster keeps CarPlay's distance; after the warning the HUD comes back to CarPlay's.
- Only with the menu's car type (Setup > Car and HUD type) **BMW 6WB**.

### Turn arrows

![The original's pictures (ghackt, top) and this build's v1.8 (bottom)](docs/design/compare-turn-by-turn-v1.8.png)

All 54 turn pictures are redrawn after Naver Map's proportions: filled without outlines and drawn at the cluster's own pixels, so the edges are clean. v1.5 adjusts some proportions and positions for readability. From v1.7 the cluster and the HUD get pictures drawn at their own pixels, so no uneven arrow heads or stray dots on the HUD. Used on every 6WB without a setting; mirrored for left-hand traffic.

### Lanes

![The built-in navigation's lanes in the HUD's lane cell. From v1.8 CarPlay's lanes show there too](docs/design/hud-lanes-stock.jpg)

From v1.8 the lanes are drawn **where the built-in navigation shows its own**: the cluster's lane row under the picture, and right under the picture on the HUD (the photo shows the built-in navigation's lanes). With one of the two bitmaps the HUD's lanes are part of [its one picture](#hud-bitmap-guidance).

*The HUD below is the polygon one; the bitmaps' lanes are in the pictures under "HUD bitmap guidance".*

![What v1.8 draws: arrows and lanes on the cluster (top) and the HUD (bottom)](docs/design/v1.8-lanes.png)

- **Colours** (cluster and polygon HUD): the way to go bright (white by day, orange at night), lanes and ways not to take dark (grey by day, dark red at night). When the app sends a recommended lane, only its way is bright and every other lane is dark, even one you could take. The colour numbers: [findings/colours.md](findings/colours.md).
- **Lane count**: up to 8 lanes, all drawn.
- **Cluster shapes**: bigger heads (23 px, slight turns 17 px), even steps on the curves, sharp tips (v1.8).
- **The polygon HUD draws one arrow per lane on purpose (not a bug);** the two bitmaps draw every way. The lane cell the polygons use is only 17 rows high: a combined lane such as straight + left, drawn as it is, blurs into a shape that is hard to read. So the polygon HUD, unlike the real lanes, draws one way per lane (straight, left, right, U-turn; slight turns as turns). The real lanes, combined ones included, are all on the cluster's lane row.
  - **A lane you can take**: the way the app highlights; without one, the lane's way, and with several, the way of this turn.
  - **A lane you cannot take**: the way that tells it apart: a U-turn, else a turn, else straight.
  - **Brightness**: with a recommended lane, that lane alone is bright. Without one, the lanes whose only way is the way to go are bright, and a lane that mixes ways is dark even when you can take it (if all lanes you can take mix ways, they are all bright).
- The lanes are drawn in the hidden cell and then swapped in.
- With apps that send the lanes only once (Naver Map) they stay until the turn. **(from ghackt's release)**
- **Credit and thanks**: how to draw in the HUD's lane cell (coordinates continuing below the picture cell, y 73-89, not the cell's own) was shown by **울산ll푸른산** (Naver cafe "BMW 코딩 배움터"). It is what put CarPlay's lanes in the built-in lane place. Thank you.

v1.5 to v1.7 drew the lanes under the arrow, inside the picture. With a way found to draw in the HUD's lane cell (below, [HUD lane guidance cell](#hud-lane-guidance-cell-what-was-found-development)), they moved.

**Lane arrows compared.** The original drew the lanes small, inside the turn picture under the arrow; v1.8 draws them in the cluster's lane row and the HUD's lane cell, at each screen's own pixels.

![Lane arrows compared: the original's (ghackt) in the picture, v1.8's cluster lane row, v1.8's HUD lane cell](docs/design/compare-lane-arrows-v1.8.png)

<a id="what-you-see-differently"></a>
**What you see differently** (this build v3.0 against bugfinderx 1.6.4, on a 6WB cluster + HUD):

| Where | Upstream | This build |
| --- | --- | --- |
| Updates | The phone installer app, a laptop or SSH | A USB stick and a menu row (from v1.5) |
| Restarting the head unit | The app or SSH, or an ignition cycle | A menu row (CarPlay connected) |
| When something goes wrong | Logs taken off over a laptop or SSH | A menu row copies the logs to USB, the four previous starts' too |
| HUD guidance | One-colour arrows as on the cluster | One full-colour picture: the turn, its distance, the turn after, the time and distance left, the lanes; three kinds to choose (v2.4) |
| CarPlay's home screen | - | A row in the media list, a favourite on a number button (v2.4) |
| The head unit failing to start again and again | Goes on (turn-by-turn-only installs) | After three in a row this plugin does nothing (v2.5) |
| HUD during a speed-camera warning | The warning and the directions flicker in turn | The warning alone until it is over, then the directions again |
| Cluster during a speed-camera warning | The warning and the directions mixed | The directions go on |
| Turn arrows | The old drawings with outlines | New drawings in Naver Map's style |
| Lanes | A small strip under the arrow | On the cluster in the built-in lane row, on the HUD at the bottom of the picture, up to 8 (v1.8, v2.0), the way to go standing out |
| Turn arrow size | Part of the picture | The whole picture (v1.8) |
| End of a route | The last arrow may stay | Near the destination "목적지 도착" for 5 s, then cleared (v1.8); a stopped route after 1 s (v1.9) |
| Without a route | Empty | "district · road", the driving time, an arrow to the north and a heading tape (v1.9, v2.9) |
| Street line | The street | The street, the destination for 10 s at the start, a new song's title for 5 s (v1.9, v2.0) |
| Setup | Show the next turn, shorten long street names | The HUD picture, arrival time or time left, street and driving time without a route, compass, song title, each on its own (v1.9 to v2.9), the touchpad on iDrive 6 (v2.9) |
| HUD distance text | Sometimes too far right after the ignition (this car) | Put right at every route's start (v1.8), and before the first text after CarPlay connects (v1.9) |
| The HUD right after the engine start | - | Drawn again after the built-in navigation's start-up (about 40 s after the boot) wiped it (v1.9) |
| The built-in navigation rebuilding the cluster's screen | The HUD may freeze, arrows and lanes may vanish | Drawn on the checked cells; waits, then draws everything again (v1.7) |
| Distance to the next turn | The number | The number + the distance bar from 500 m (v1.7) |

**Which cars.** 6WB cluster + HUD: everything above. 6WB without a HUD: the cluster part; CarPlay pauses during a camera warning. 6WA with a HUD: with the car type BMW 6WA the [colour bitmap](#6wa-cluster--hud-the-colour-bitmap) on the HUD (beta). 6WA without a HUD: the departure and the screen without a route; upstream's arrows and lanes (untried). MINI: shinjy0720's MINI build is recommended (below). Ethernet KOMBI (G series): with the car type BMW G series, 대구ll오사방's G30 work (composite lanes, steadier lanes, rejections handled); the KOMBI draws the arrows itself. The maker's own test car is one: BMW F33 LCI, NBT EVO iDrive 6, 6WB + HUD, Korea, Naver Map, wireless CarPlay; other cars (F30, F32, F10 and more) are fixed from what their owners report in the [issues](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues?q=is%3Aissue). Use it on your own car, at your own risk, with no warranty.

**Car type.** After installing, pick your car in the menu under *Setup > Car and HUD type* (applied from the next CarPlay connection): a 6WB cluster **BMW 6WB**, with or without a HUD (one row from v2.9, the HUD is found by itself; the row you chose before stays); a 6WA (analogue) cluster **BMW 6WA**, also with a HUD; a MINI **MINI**, or **MINI + HUD**; a G series with the Ethernet cluster (e.g. a G30) **BMW G series (Ethernet cluster)**; any other car, or when unsure, **Other (automatic)** (the last row). From v2.0 "Automatic" is called **Other (automatic)**, at the bottom; an Automatic setting stays as it was, and a cluster it finds to be a 6WB gets all "BMW 6WB" does (still, pick the 6WB row on a 6WB). **A 6WA needs BMW 6WA** for the HUD's colour bitmap, the departure and the screen without a route (untried on a 6WA); **a G series needs BMW G series** for 대구ll오사방's fixes. **MINI and G series:** after v3.0 they are not developed or supported any more. **MINI:** this build was never tried in a MINI; **[MINI-Custom-App-Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer) by 서울ll뭐햅 / shinjy0720**, made and kept up in a MINI, is recommended, with an Android app and a Windows program; it also installs his [CP Wide View](https://github.com/shinjy0720/Carplay-Hud-Wide-View), which draws the turn, distance, lanes and cameras large on the HUD. This build's "MINI" row carries his MINI build's fixes, with his permission.

**Install.** Follow the one **[install guide](docs/install/INSTALL.md#english)**: with v1.5 or later on the car, a USB update with no computer; the first time, a Windows laptop and an ENET cable, with the [installer](docs/install/INSTALL.md#b-first-install-with-the-installer) made by 서울ll뭐햅 (Mac or Linux: [its own guide](docs/install/INSTALL-mac-linux.md#english)). ghackt's installer app installs ghackt's build, not this one.

**Menu** (Media/Radio -> CarPlay Advanced Settings; on iDrive 6 the car must be coded for apps, A4A; v1.9.09: a description on the right of each row, a Korean menu on a head unit set to Korean; v2.0: Simplified Chinese too, not seen in a car yet): CarPlay directions in HUD; > Setup (> Car and HUD type, Debug log (one row since v1.9.09, on from the first install), v2.0: *HUD: arrival time instead of time left* (off), *> 6WB cluster + HUD* (Bitmap, Polygon = `hud_polygon`), v3.0: *Show on the HUD* / *Show on the cluster* on both car type pages, *Gear on the HUD* and *HUD night colour* (6WA) under Display, *> 6WA cluster + HUD* (v2.6: (beta) Colour bitmap, Original arrows = `hud_6wa_arrows`); v1.8.03: *Time left before street name* (out in v1.9.18), *Street name and drive time (off navi)* and the compass, both on by default, applied within 5 s; v2.9: *> Song title* (Off, Title only, Title - artist), *> Compass (off navi)* (Off, North, The car's heading), [*> Touchpad*](#touchpad) (off), the arrival time inside the HUD folders, and only the rows for the chosen car type; v1.8.04: the street and compass options work apart; ghackt's *Show the next turn* and *Shorten long street names* are out); Copy logs to USB; Install update from USB; Restart head unit (CarPlay connected; from v1.6 it also leaves safe mode, as upstream's *Restart to apply* did, which is left out). Upstream's *Restart CarPlay* is left out: in this car CarPlay did not come back after it.

**Only one navigation app shows nothing?** Check that app's own setting for CarPlay cluster / HUD guidance first: switched off, the iPhone sends that app's directions to no car, and there is nothing to show (a 2026-12 case: X6 F16, only Naver Map missing, its CarPlay HUD setting was off).

**If the HUD picture overlaps at a speed bump alert**: when the BMW navigation's own **speed bump alert** shows on the HUD, this plugin's picture can be drawn over it. Turn it off: **BMW navigation > Settings > Route guidance settings > General warnings**. With it off, the bump alert does not appear, so nothing overlaps.

<a id="when-something-goes-wrong"></a>
**The directions are suddenly gone (safe mode)**: when the head unit failed to start three times in a row, this plugin could be the cause, so it steps aside and shows no directions (v2.5). The menu's **Restart head unit** ends that; if it does not restart at once, switch the car off, wait until the head unit is off, and switch it on again. If it happens again, please report it with the logs.

**When something goes wrong.** Copy the logs to USB with the menu row (the four previous starts are kept too; use a **FAT32** stick: an NTFS stick installed but took no logs) and open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues) with the car, the cluster (6WA / 6WB / MINI), HUD or not, the navigation app, what you saw (a photo helps) and the logs.

**Not working.** CarPlay sends no speed-camera data to the car, so the warnings are still the built-in navigation's.

### HUD lane guidance cell: what was found (development)

Up to v1.7 the HUD answered every call to its lane guidance cell (35/36, 184 x 17) and showed nothing, so it was taken for a place that cannot be drawn on. On 2026-12-06 it turned out it **can**: **울산ll푸른산** (Naver cafe "BMW 코딩 배움터") showed how.
- **Coordinates**: the cell uses the coordinates continuing below the picture (cells 31/32, 120 x 72), y 73-89, not its own (y 0-16). It sits centred under the picture: x = picture x + 32 (the cluster's lane row: + 31).
- **The cluster's lane row dimming at the top**: while cell 36 is shown, 35 under it dims (what is drawn in 36 does not). Show 35 **first**, then hide 36. Showing 35 again, or a 20e swap alone, dims it again.
- **Dark wedges beside the picture**: showing cells 33/34 masks both sides of the picture with trapezoids. Leave them hidden.
- **Blunt arrow tips**: in the cluster's lane row a slanted edge touching the top row (y 0) leaves its top 2-3 rows unfilled. Drawing the top 3 rows again as staircases (horizontal and vertical edges only) makes them sharp. Not seen in the HUD's cell or in the picture.
- **Sizes and negative coordinates**: cluster picture 221 x 158, lane row 283 x 40 (y 0-39), HUD picture 120 x 72, lane cell 184 x 17 (y 73-89). What spills over is cut at the cell's edge; negative coordinates are taken.
- **During a speed-camera warning**: showing or hiding a lane cell (204) while the built-in warning (camera symbol, bar, our arrow hidden) is up took the warning away and brought our arrow back. Drawing again in the cell shown keeps the warning.

Cells, coordinates and the order: [findings/lane-cells.md](findings/lane-cells.md#english). Everything found in this car (cell numbers, colour numbers and more) is in [findings](findings/README.md#english). The earlier test record: [docs/hud-lane-band.md](docs/hud-lane-band.md#english).

<details><summary>Details (settings and development)</summary>

**Differences from upstream** (against bugfinderx 1.6.4; the cluster and the polygon HUD). v1.8: the lanes in the built-in lane cells 35/36 (cluster 283 x 40; HUD 184 x 17 at y 73-89), drawn in the hidden cell, then 35 shown before 36 hidden; the cluster's 35 lane pictures with 23 px heads, curves by pixel centres and the top rows drawn again as staircases; the arrows filling the picture (158 / 72 px), the cluster's centred; during a camera warning the HUD's lane cells drawn again in place (no 204, no 20e); at a route's first picture c07 to the HUD and the texts again (this car's HUD distance sat too far right after the ignition); at the end of a route the arrival picture and "목적지 도착" for 5 s within 200 m of the destination, else cleared after 8 s; `hud_box_1` / `hud_box_2` not read on a 6WB. v1.7: pictures drawn at each screen's own pixels (`src/hudartpx.h`, `tools/hud_art_px.py`; the switch `hud_px` 0 scales as before); the distance bar from 500 m (cell 53: PotentiometerSetRange fkt 229, 0..500, once when it shows and again after a camera warning, then PotentiometerSetValue 227 in metres); fixed cells with the car type 6WB / 6WB + HUD (23, 26-28, 31/32, 53; the navigation's cells neither learnt nor kept); the copies of earlier versions removed after a good USB update; log names that say what they are. v1.6: when the built-in navigation deletes and re-creates its cluster instances (203, then 200 / 22B), the drawing waits until 6 s quiet (2 min at most) and then draws the whole picture again; lane arrows in one stroke, told apart by colour only; a street change alone rewrites only the street; *Restart head unit* restarts with appreset only (upstream's appreset followed 5 s later by an ECU reset was reported to reset a head unit's settings) and leaves safe mode; an owner key check in the installer (for owner-only features later). Earlier: The camera-warning hold (the HUD copies wait, the cluster goes on); 54 turn pictures and 35 lane arrows after Naver Map's proportions at the cluster's own pixels on every 6WB (v1.1 to v1.3; v1.5: the basic arrows scaled to fill the box by `tools/hud_art_fit.py`, the lane arrows with round joints); the lanes under the arrow, centred, up to 8 (v1.5; v1.4's lane row and its `hud_lane_row` / `hud_lane_h` are gone); a straight maneuver whose description names a roundabout drawn as one (v1.4); the menu's USB rows run by mm-ipod during a CarPlay session (v1.4, fixed for the car in v1.5) and *Restart head unit* (v1.5, `usb.sh reboot`); the logs kept on the head unit across restarts (v1.5: the menu's, USB and install logs 8 MB a start for five starts, `rghook.log` 20 MB a session for five sessions); the installer keeps only its last backup (v1.5). Upstream 1.5.2 to 1.5.6 merged; upstream's *Large lane arrows* (1.5.4) and *Restart CarPlay* left out.

**Setup's switch files**: `hud_polygon` (Polygon), without it the bitmap; `hud_6wa_arrows` (a 6WA's HUD: Original arrows); `hud_side_off` / `cluster_side_off` (Show on the HUD / cluster unticked, v3.0); `hud_night_orange` (a 6WA's HUD night colour, v3.0); `hud_eta` (arrival time); `hud_offnavi_off` (that row off); `hud_compass_off` (Compass: Off), `hud_compass_heading` (The car's heading), neither: North (v2.9); `hud_song_off` (Song title: Off), `hud_song_title` (Title only), neither: Title - artist (v2.9); `pad_try` (the touchpad on), `pad_tap_off` (a tap does not select), `touchpad_mm` (100 / 175 / 250, the sensitivity) (v2.9).

**Removed switches** (ignored when the file is still there): `hud_time_off` (v1.9.18), `hud_lane_row`, `hud_lane_h` (v1.5), `hud_fill`, `hud_blink`, `hud_colour`, `hud_convex` (v1.3), `hud_lane_swap`, `hud_lane_box_1/2`, `hud_outline`, `hud_log_all`, `hud_log_after`, `hud_log_lines`, `hud_panel_fix`, `hud_hide_marker` (v1.2).

**Clusters without the new pictures** (a 6WA's HUD has the colour bitmap, and since v2.7 the new pictures with "Original arrows" too). A 6WB draws on its 221 x 158 plane (cells 31/32) at the cluster's own pixels, so the new pictures go there in 1/16 units. The 6WA and the MINI draw on a smaller picture (cells 5/6, e.g. 120 x 72, 126 x 77) by scaling the old drawings' points, another path, which the new pictures are not wired into: there is no car to test it on. They keep the old pictures; so does a 6WB without the plane that upstream draws in the 6WA way (ghackt issue #13, `cluster layout 6WA after all` in the log). To see which pictures a car uses: `grep -e "personal build" -e "v1.3:" -e "v1.5:" -e "cluster layout" /var/iap/rghook.log`.

</details>

**Upstream versions in this build.** ghackt 1.5.0 (the base), 1.5.1 (since v1.3), 1.5.2 to 1.5.6 (since v1.5: the transmission type 4 for clusters refusing with code 41, MINI + HUD, a crash on long Hangul text fixed, the next turn and street shortening, lanes kept until the turn with Naver Map, exit names on Ethernet KOMBIs). bugfinderx 1.5.7 to 1.6.4 checked, parts of 1.5.7 to 1.6.3 in (since v1.6; 1.6.4's lane set kept with its own turn is not: Naver Map changes the lanes before the maneuver, so the next turn's lanes could go): the street-only update and the picture log (1.5.9), the Restart CarPlay watcher removed (1.6.0), the polygon clean-up (1.6.2, old pictures only), a maneuver update without its type keeps the rest (1.6.3), the Ethernet KOMBI parts. Left out: 1.5.8 (upstream 1.5.0's features: menu ids clash, nothing for a 6WB + HUD), the pacing of 1.5.9 / 1.6.3, the lane-hold changes of 1.5.7 / 1.6.1, 1.6.0's new Restart to apply. bugfinderx 1.6.5 to 1.6.7 checked, nothing taken (G30 arrows after a warning, a lane rule that could drop Naver Map's lanes, miles on G series). st1ng 2.0.0-rc.1: its guard against a head unit that keeps failing to start, for turn-by-turn-only installs too, is in since v2.5 (written anew after its method); the HUD map and the rest are not. A version not listed is not in yet.

**History.** One tag per version (`v0.3` … `v2.9`; v0.3 is outside main's history, at its tag only), starting from unchanged upstream 1.5.0. Details: [CHANGELOG.en.md](CHANGELOG.en.md) (Korean: [CHANGELOG.md](CHANGELOG.md)).

**License.** PolyForm Noncommercial License 1.0.0, the same as upstream. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Not affiliated with BMW, Apple or NAVER.

---

## 감사 (Thanks)

이 수정판은 아래 분들의 작업 위에 몇 줄을 더한 것입니다. 감사합니다.

- **[st1ng](https://github.com/st1ng/nbtevo-carplay-advanced)**: nbtevo-carplay-advanced 원작자. CarPlay 길 안내를 계기판과 HUD에 띄우는 일 전체가 이 프로젝트입니다.
- **[ghackt](https://github.com/ghackt)**: 1.4.x-1.5.6 배포와 설치 앱([Carplay-advanced-installer](https://github.com/ghackt/Carplay-advanced-installer)). 이 차(6WB + HUD)에서 올린 이슈(화살표 해상도, 차선 아이콘)에 답하고 고쳐 주었습니다. 이 수정판의 출발점이 그 1.5.0입니다.
- **[bugfinderx](https://github.com/bugfinderx)**: 1.5.7-1.6.4 배포와 설치 앱([Carplay-advanced-installer](https://github.com/bugfinderx/Carplay-advanced-installer)). 1.6.4까지 확인하고 필요한 부분(1.6.3까지 일부)을 반영했습니다.
- **[NBT-AAD](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto)** (nanaisu): 원본이 딛고 선 NBT EVO 분석.
- **[nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)** (JayJay3071): 6WB 계기판의 HUDTerminal 배치와 호출 형식.
- **[Mapbox Navigation SDK for iOS](https://github.com/mapbox/mapbox-navigation-ios)**: 원본의 길 안내·차선 그림.
- **울산ll푸른산** 님 (네이버 카페 "BMW 코딩 배움터"): HUD 차선 안내 칸에 그리는 방법(그림 칸 아래로 이어지는 좌표). v1.8의 차선 자리는 이 덕분입니다.
- **대구ll오사방** 님 (같은 카페): G30 540i에서 G 시리즈(이더넷 계기판) 차선·위치 갱신·거절 처리를 만들고 시험해 주셨습니다. v2.0의 G 시리즈 지원은 이 덕분입니다.
- **서울ll뭐햅** 님 ([shinjy0720](https://github.com/shinjy0720/MINI-Custom-App-Installer)): 이 수정판의 [Windows 설치 프로그램](docs/install/INSTALL.md#b-처음-설치-설치-프로그램으로)을 만들어 주시고 여기에 올리도록 허락해 주셨습니다. MINI판의 실차 수정도 쓰도록 허락해 주셨습니다(이 수정판의 "MINI" 줄). MINI용 [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer)와 [CP Wide View](https://github.com/shinjy0720/Carplay-Hud-Wide-View)를 만드십니다.
- 시험과 로그를 보내 주신 카페 분들, GitHub 이슈를 올려 주신 분들(중국어 글자 등).
- 원본 README의 [Credits](docs/upstream/README-1.5.0.md#credits)에 적힌 모든 분.

This build adds a few lines on top of their work. Thank you to **st1ng** (the original author of nbtevo-carplay-advanced), **ghackt** (the 1.4.x to 1.5.6 releases and the installer app, and the fixes for the issues reported from this 6WB + HUD car), **bugfinderx** (the 1.5.7 to 1.6.4 releases), **nanaisu** (NBT-AAD), **JayJay3071** (nbt-android-auto), **Mapbox**, **울산ll푸른산** (Naver cafe "BMW 코딩 배움터", who showed how to draw in the HUD's lane guidance cell: the coordinates continuing below the picture), **대구ll오사방** (the same cafe: the G series' lanes, position feed and rejection handling, made and tested on his G30 540i, behind v2.0's G series support), **서울ll뭐햅 / shinjy0720** (who made this build's [Windows installer](docs/install/INSTALL.md#b-first-install-with-the-installer) and let it be put here; his MINI build's fixes, used with his permission for this build's "MINI" row), the cafe members and GitHub issue authors who tested and sent logs, and everyone listed in the upstream [Credits](docs/upstream/README-1.5.0.md#credits).

— PirouetteFlip
