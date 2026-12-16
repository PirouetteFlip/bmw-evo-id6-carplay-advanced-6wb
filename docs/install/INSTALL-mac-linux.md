# 설치 방법: Mac·Linux

**English is [below](#english).**

> Windows는 [기본 설치 방법](INSTALL.md)을 보세요. 주차한 상태에서 하세요.

**준비물:** Mac 또는 Linux 컴퓨터, **ENET 케이블** (OBD ↔ 랜선)

USB는 필요 없습니다. 컴퓨터가 케이블로 바로 설치합니다.

## 1. 파일 준비

1. [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)에서 최신 zip을 받아 압축을 풉니다.
2. [Bavarian SSH 클라이언트](https://ssh.bavarian-aa.uk/)의 Mac 또는 Linux 판을 받아 압축을 풉니다.
   - Mac에서 열리지 않으면: 앱을 오른쪽 클릭 → **열기**.

## 2. 차 연결

1. 시동 ON (헤드유닛이 켜진 상태).
2. ENET 케이블로 컴퓨터와 차(OBD)를 연결합니다.
3. 와이파이를 끕니다.
4. Linux만: 그 유선 연결의 IPv4 설정을 **Link-Local Only**로 바꿉니다. (Mac은 할 것 없음)

## 3. SSH 열기

1. Bavarian SSH 클라이언트를 실행합니다.
2. **Enable SSH**를 누릅니다.

## 4. 설치

1. **터미널**을 엽니다.
2. `cd ` (cd와 빈칸)를 입력하고, 압축 푼 `CPA_own_v…` 폴더를 터미널 창에 끌어다 놓은 뒤 Enter.
3. 아래를 붙여 넣고 Enter.

   ```
   sh carplay-advanced.sh install --hud
   ```

4. `Proceed?`가 나오면 `y` 입력 후 Enter.
5. 재시작할지 물으면 `y`. 끝나면 시동을 껐다 켭니다.

## 5. 차종 고르기

[기본 설치 방법의 6단계](INSTALL.md#6-차종-고르기)와 같습니다.

## 지우기 (순정으로)

2~3단계처럼 연결하고, 4단계의 폴더에서:

```
sh carplay-advanced.sh uninstall
```

`y` 입력 후 Enter. 시동을 껐다 켜면 순정으로 돌아갑니다.

---

<a id="english"></a>

# How to install: Mac or Linux

> On Windows see the [main install guide](INSTALL.md#english). Do this parked.

**You need:** a Mac or Linux computer, an **ENET cable** (OBD ↔ Ethernet)

No USB stick needed: the computer installs over the cable.

## 1. Get the files

1. Download the latest zip from [Releases](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) and unzip it.
2. Download the Mac or Linux version of the [Bavarian SSH client](https://ssh.bavarian-aa.uk/) and unzip it.
   - If a Mac will not open it: right-click the app → **Open**.

## 2. Connect to the car

1. Ignition on (head unit running).
2. Connect the computer to the car (OBD) with the ENET cable.
3. Turn Wi-Fi off.
4. Linux only: set that wired connection's IPv4 method to **Link-Local Only**. (Nothing to do on a Mac.)

## 3. Open SSH

1. Start the Bavarian SSH client.
2. Press **Enable SSH**.

## 4. Install

1. Open **Terminal**.
2. Type `cd ` (cd and a space), drag the unzipped `CPA_own_v…` folder into the window, press Enter.
3. Paste this and press Enter:

   ```
   sh carplay-advanced.sh install --hud
   ```

4. At `Proceed?` type `y` and press Enter.
5. If it asks to restart, type `y`. When done, switch the car off and on.

## 5. Choose your car type

Same as [step 6 of the main guide](INSTALL.md#6-choose-your-car-type).

## Uninstall (back to stock)

Connect as in steps 2–3, then in the folder of step 4:

```
sh carplay-advanced.sh uninstall
```

Type `y` and press Enter. Switch the car off and on: it is stock again.
