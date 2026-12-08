# 네이버지도가 CarPlay로 보내는 길 안내 (iAP2)

English: [below](#english)

차: BMW F33 LCI, iPhone, 네이버지도 · 정리: 2026-12-08 (2026-12-03–2026-12-08 운행 로그) · [모음으로](README.md)

CarPlay 앱은 iAP2 메시지 세 가지로 차에 길 안내를 보냅니다: `RouteGuidanceUpdate`(0x5201, 약 1초마다), `RouteGuidanceManeuverUpdate`(0x5202, 회전 하나씩), `LaneGuidanceInformation`(0x5204, 차선). 헤드유닛의 iAP2 프로그램(mm-ipod)에서 읽은 네이버지도의 특징입니다. **로그**

## 경로 상태 (0x5201의 1번)

- 규격 값은 0 없음, 1 안내 중, 2 도착, 3 불러오는 중, 4 위치 찾는 중, 5 재탐색, 6 경로로 가는 중입니다.
- **네이버지도는 0, 1, 3만 보냅니다. 2(도착)와 4는 오지 않습니다.**
- 목적지에 닿으면 1에서 바로 0이 됩니다. 도착을 알려면 목적지까지 남은 거리(7번, 미터)를 봐야 합니다. 이 수정판은 200 m 안에서 경로가 끝나면 "목적지 도착"을 띄웁니다.
- 안내 중에도 0과 3이 잠깐씩 섞여 옵니다. 0이 오자마자 화면을 지우면 깜빡입니다(이 수정판은 8초 기다림).
- 목적지를 정한 뒤 1이 되고도 회전 정보가 한참(한 번은 1분 44초) 오지 않을 때가 있습니다. 출발이 지하주차장이었고, 위치를 못 잡아서일 가능성이 높습니다(추측).

## 차선 (0x5204)

- 차선 상태 규격 값은 0 못 감, 1 갈 수 있음, 2 추천입니다. **네이버지도는 0과 2만 보냅니다.** 갈 수 있는 차선은 모두 2(추천)로 옵니다. 그래서 "추천 차선"을 따로 강조하는 그림은 네이버에서는 의미가 없습니다.
- 차선은 경로 시작 때 전부 한 번씩만 옵니다. 그 뒤 1초마다 오는 0x5201에는 차선 표시(18번)가 꺼져 오기도 합니다. 회전할 때까지 마지막 차선을 붙들고 있어야 합니다(ghackt 1.5.5와 같은 방식).
- **차선 번호(16번)가 회전 번호보다 먼저(약 0.2초) 바뀝니다.** 그래서 다음 회전의 차선이 잠깐 지금 화살표 밑에 나옵니다. "차선을 처음 같이 온 회전에만 붙이는" 규칙을 쓰면 다음 회전의 차선이 사라질 수 있습니다.

## 회전 (0x5202)

- **회전교차로를 직진 종류(회전 종류 0·3 등)로 보내고, 안내 문구에 "회전교차로", "N시 방향"을 적어 보낼 때가 있습니다.** 나가는 각도(11번)와 교차로 길 각도(10번)는 보내지 않습니다. 그래서 문구를 읽어 출구를 정해야 합니다.
- 지금 달리는 길 이름(0x5201의 3번)은 보내지 않습니다. 길 이름은 회전 뒤 길 이름(0x5202의 4번)을 씁니다.

## 차에서 볼 수 없는 것

- 지도 그림과 소리는 iAP2가 아니라 CarPlay 화면(AirPlay)으로 갑니다.
- **단속카메라 정보는 보내지 않습니다.** HUD의 카메라 경고는 순정 내비 것입니다. [camera-warning.md](camera-warning.md)

---

<a id="english"></a>

## English

# Route guidance Naver Map sends over CarPlay (iAP2)

Car: BMW F33 LCI, iPhone, Naver Map · compiled 2026-12-08 (driving logs 2026-12-03 to 2026-12-08) · [index](README.md#english)

A CarPlay app sends the car its guidance in three iAP2 messages: `RouteGuidanceUpdate` (0x5201, about once a second), `RouteGuidanceManeuverUpdate` (0x5202, one per maneuver) and `LaneGuidanceInformation` (0x5204, lanes). What Naver Map does, read in the head unit's iAP2 process (mm-ipod). **log**

### Route state (0x5201 field 1)

- The values: 0 none, 1 active, 2 arrived, 3 loading, 4 locating, 5 rerouting, 6 proceeding to route.
- **Naver Map sends only 0, 1 and 3; never 2 (arrived) or 4.**
- At the destination it goes from 1 straight to 0; to know it arrived, watch the distance remaining to the destination (field 7, metres). This build shows "목적지 도착" (destination reached) when the route ends within 200 m.
- During a route 0 and 3 come in now and then; clearing the screen at the first 0 flickers (this build waits 8 s).
- After the destination is set, the maneuvers sometimes take a long time to come after 1 (once 1 min 44 s); the start was in an underground car park, so probably no position fix yet (guess).

### Lanes (0x5204)

- Lane status: 0 not good, 1 good, 2 preferred. **Naver Map sends only 0 and 2**: every lane you can take comes as 2 (preferred), so a separate "recommended lane" look means nothing with Naver Map.
- The lanes come once each at the route's start; the 0x5201 updates every second may then have lanes showing (field 18) off. Hold the last lanes until the turn (as ghackt 1.5.5 does).
- **The lane index (field 16) changes before the maneuver index (by about 0.2 s)**, so the next turn's lanes show under the current arrow for a moment. A rule "lanes only with the maneuver they first came with" can lose the next turn's lanes.

### Maneuvers (0x5202)

- **It sometimes sends a roundabout as a straight-on type (0, 3 and so on) with "회전교차로" (roundabout) and "N시 방향" (N o'clock) in the description**, and no exit angle (field 11) or junction road angles (field 10); the exit has to be read from the text.
- It does not send the current road (0x5201 field 3); the street comes from the maneuver's road after the turn (0x5202 field 4).

### Not visible to the car

- Map pictures and sound go through the CarPlay screen (AirPlay), not iAP2.
- **No speed-camera data is sent.** The HUD's camera warning is the built-in navigation's. [camera-warning.md](camera-warning.md#english)
