# 설치 방법

**English is [below](#english).**

> 주차한 상태에서 하세요. 본인 책임으로 설치합니다.

> **MINI를 타신다면** 이 프로그램 대신 **서울ll뭐햅 님(shinjy0720)의 [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer)** 로 설치하시길 권장합니다. MINI 실차에서 만들고 계속 고치는 프로그램입니다.

## 어떤 경우인가요?

- **이 수정판(v1.5 이상)이 이미 깔려 있다** → [A. USB로 업데이트](#a-usb로-업데이트) (5분, 컴퓨터 필요 없음)
- **처음 설치한다 / v1.4 이하** → [B. 처음 설치: 설치 프로그램으로](#b-처음-설치-설치-프로그램으로) (Windows, 쉬운 방법)
- **B가 안 되거나 직접 하고 싶다** → [C. 처음 설치: 명령을 직접 입력](#c-처음-설치-명령을-직접-입력)
- **Mac·Linux** → [Mac·Linux 설치 방법](INSTALL-mac-linux.md)

---

## A. USB로 업데이트

**준비물:** USB 메모리 (FAT32)

1. [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)에서 최신 zip을 받아 압축을 풉니다.
2. 나온 `CPA_own_v…` 폴더를 USB **맨 위**에 복사합니다.
3. 차에서 **아이폰 CarPlay를 연결**합니다.
4. USB를 차에 꽂습니다.
5. iDrive: **Media/Radio → CarPlay Advanced Settings → Install update from USB**
6. 1~2분 기다립니다. 체크 표시가 뜨면 헤드유닛이 스스로 다시 켜집니다.
7. 끝.

---

## B. 처음 설치: 설치 프로그램으로

**서울ll뭐햅** 님이 만들어 주신 Windows 설치 프로그램입니다. 명령을 입력하지 않고 버튼으로 설치합니다. 허락을 받고 여기에 올립니다. 감사합니다.

**받기:** **[CPA_own_Installer_1.1.zip](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/raw/main/docs/install/CPA_own_Installer_1.1.zip)** (6.4 MB)

**준비물:** Windows 10/11(64비트) 노트북, **ENET 케이블** (OBD ↔ 랜선). USB 메모리는 필요 없습니다.

1. 위 파일을 받아 압축을 풉니다. 차 옆에서 인터넷이 안 될 것 같으면 [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)에서 최신 `CPA_own_v…zip`도 미리 받아 둡니다.
2. 차를 연결하고 SSH를 엽니다: 아래 C의 [2. 차 연결](#2-차-연결)과 [3. SSH 열기](#3-ssh-열기). (USB는 빼고 하면 됩니다)
3. `CPA_own_Installer.exe`를 실행합니다.
   - "Windows의 PC 보호" 창이 뜨면 **추가 정보 → 실행**. 서명이 없는 개인 제작 프로그램이라 뜨는 창입니다.
4. **설치할 버전**을 고릅니다. 맨 위가 최신입니다. 인터넷이 안 되면 **[zip 파일 선택…]** 으로 미리 받은 zip을 고릅니다.
5. **[상태 확인] → [설치 점검 (드라이런)] → [설치 / 업데이트]** 순서로 누릅니다.
6. 끝나면 헤드유닛이 다시 시작합니다. 아이폰 CarPlay를 연결하고 [차종을 고릅니다](#6-차종-고르기).

- 새 버전이 나와도 설치 프로그램은 다시 받지 않아도 됩니다. 실행할 때마다 릴리즈 목록을 새로 불러옵니다.
- 한 번 설치한 뒤에는 [A. USB로 업데이트](#a-usb로-업데이트)가 더 간단합니다.
- **[삭제 (순정으로)]** 버튼으로 지울 수도 있습니다.
- iDrive 6(NBT EVO ID6) 차용입니다.

---

## C. 처음 설치: 명령을 직접 입력

**준비물**

- Windows 노트북 (Mac·Linux는 → [Mac·Linux 설치 방법](INSTALL-mac-linux.md))
- **ENET 케이블** (OBD ↔ 랜선)
- USB 메모리 (FAT32)

### 1. 파일 준비

1. [릴리즈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases)에서 최신 zip을 받아 압축을 풉니다.
2. 나온 `CPA_own_v…` 폴더를 USB **맨 위**에 복사합니다.
3. [Bavarian SSH 클라이언트](https://ssh.bavarian-aa.uk/)의 Windows 판을 받아 압축을 풉니다.

### 2. 차 연결

1. 시동 ON (헤드유닛이 켜진 상태).
2. USB를 차에 꽂습니다.
3. ENET 케이블로 노트북과 차(OBD)를 연결합니다.
4. 노트북 **와이파이를 끕니다.**

### 3. SSH 열기

1. Bavarian SSH 클라이언트를 실행합니다.
   - "Windows의 PC 보호" 창이 뜨면 **추가 정보 → 실행**.
2. **Enable SSH**를 누릅니다.
3. 화면에 나온 **헤드유닛 주소**를 적어 둡니다. (보통 `169.254.199.99`, 차에 따라 `192.168.1.200`)

> 헤드유닛을 다시 켜면 SSH는 닫힙니다. 설치할 때마다 다시 엽니다.

### 4. 헤드유닛에 접속

1. 노트북에서 **PowerShell**을 엽니다. (시작 버튼 → "powershell" 입력)
2. 아래를 그대로 붙여 넣고 Enter. 주소가 다르면 끝의 주소만 바꿉니다.

   ```
   ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa -o MACs=+hmac-sha1 root@169.254.199.99
   ```

3. 처음이면 `yes`를 입력하고 Enter.
4. 비밀번호 `ts&SK412` 를 입력하고 Enter. (입력해도 화면에 안 보이는 것이 정상)
5. 줄 끝이 `#`로 바뀌면 접속된 것입니다.

### 5. 설치

아래 명령을 **한 줄씩** 붙여 넣고 Enter.

1. 들어간 곳을 맞춥니다.

   ```
   on -f /net/hu-omap /bin/sh
   ```

   `No controlling tty` 같은 글이 나와도 정상입니다. 이 창을 닫지 마세요.

2. USB 이름을 확인합니다.

   ```
   ls /mnt
   ```

   `umass`로 시작하는 이름이 USB입니다. (예: `umass01200t12`)

3. 아래 세 줄의 `umass01200t12`를 내 USB 이름으로, `CPA_own_v2.6`을 받은 버전으로 바꿔서 한 줄씩 실행합니다.

   ```
   mkdir -p /fs/sda1/opt/cpa-own
   cp -r /mnt/umass01200t12/CPA_own_v2.6 /fs/sda1/opt/cpa-own/
   cd /fs/sda1/opt/cpa-own/CPA_own_v2.6
   ```

4. 설치합니다.

   ```
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v2.6/plugin --kind id6 --mode hud
   ```

   `Proceed?`가 나오면 `y` 입력 후 Enter.

5. 끝에 성공 문구가 나오면 PowerShell을 닫고, 시동을 껐다 켭니다.

### 6. 차종 고르기

1. 아이폰 CarPlay를 연결합니다.
2. iDrive: **Media/Radio → CarPlay Advanced Settings → Setup → Car and HUD type**
3. 내 차에 맞는 줄을 고릅니다.

| 내 차 | 고를 줄 |
| --- | --- |
| 디지털 계기판 + HUD | BMW 6WB cluster + HUD |
| 디지털 계기판, HUD 없음 | BMW 6WB cluster |
| 아날로그 계기판 | BMW 6WA cluster |
| G 시리즈 (G30 등) | BMW G series (Ethernet cluster) |
| MINI | [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer) 권장. 이 프로그램을 쓴다면 MINI / MINI + HUD |
| 모르겠음 | Other (automatic) |

4. 길 안내를 시작해 봅니다. 끝.

---

## 안 될 때

| 화면에 나온 것 | 할 일 |
| --- | --- |
| 메뉴에 CarPlay Advanced Settings가 없음 | 차에 앱 기능(A4A)이 코딩되어 있어야 보입니다. |
| `no matching MAC found` | 4단계 명령을 빠짐없이 그대로 붙여 넣었는지 확인. |
| `Permission denied` | 비밀번호 `ts&SK412` 를 다시 입력. 한/영, Caps Lock 확인. |
| `Function not implemented`, `ls /mnt`에 USB가 없음 | 5단계 1번(`on -f …`)을 먼저 실행. |
| SSH 클라이언트가 차를 못 찾음 | 와이파이를 끄고 ENET 케이블을 다시 꽂기. |
| 체크 표시가 안 뜸 (업데이트) | CarPlay를 연결한 채로 다시 누르기. USB가 FAT32인지 확인. |

그래도 안 되면 메뉴의 **Copy logs to USB**로 로그를 받아 [이슈](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues)에 올려 주세요.

---

## 지우기 (순정으로)

설치 프로그램이 있으면 **[삭제 (순정으로)]** 버튼을 누르면 됩니다. 직접 하려면:

1. C의 2~4단계처럼 접속합니다.
2. 한 줄씩 실행합니다. (`CPA_own_v2.6`은 깔린 버전으로)

   ```
   on -f /net/hu-omap /bin/sh
   cd /fs/sda1/opt/cpa-own/CPA_own_v2.6
   sh carplay-advanced.sh uninstall
   ```

3. `y` 입력 후 Enter. 시동을 껐다 켜면 순정으로 돌아갑니다.

**이전 버전으로 돌리기:** 그 버전 폴더를 USB에 넣고 A처럼 **Install update from USB**를 누르면 됩니다.

---

<a id="english"></a>

# How to install

> Do this parked. You install at your own risk.

> **For a MINI**, **[MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer) by 서울ll뭐햅 (shinjy0720)** is recommended instead of this build: it is made and kept up in a MINI.

## Which one are you?

- **This build (v1.5 or later) is already installed** → [A. Update by USB](#a-update-by-usb) (5 minutes, no computer)
- **First install / v1.4 or older** → [B. First install with the installer](#b-first-install-with-the-installer) (Windows, the easy way)
- **B does not work, or you want to do it by hand** → [C. First install by typing the commands](#c-first-install-by-typing-the-commands)
- **Mac / Linux** → [Install on Mac or Linux](INSTALL-mac-linux.md#english)

---

## A. Update by USB

**You need:** a USB stick (FAT32)

1. Download the latest zip from [Releases](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) and unzip it.
2. Copy the `CPA_own_v…` folder to the **top** of the USB stick.
3. In the car, **connect the iPhone's CarPlay**.
4. Plug the stick into the car.
5. iDrive: **Media/Radio → CarPlay Advanced Settings → Install update from USB**
6. Wait 1–2 minutes. When the tick shows, the head unit restarts by itself.
7. Done.

---

## B. First install with the installer

A Windows installer made by **서울ll뭐햅** (shinjy0720): buttons instead of commands. Put here with his permission. Thank you.

**Download:** **[CPA_own_Installer_1.1.zip](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/raw/main/docs/install/CPA_own_Installer_1.1.zip)** (6.4 MB). The program's texts are in Korean; the buttons are named below.

**You need:** a Windows 10/11 (64-bit) laptop and an **ENET cable** (OBD ↔ Ethernet). No USB stick.

1. Download and unzip it. If there is no internet at the car, also download the latest `CPA_own_v…zip` from [Releases](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) beforehand.
2. Connect to the car and open SSH: [2. Connect to the car](#2-connect-to-the-car) and [3. Open SSH](#3-open-ssh) of C below (without the USB stick).
3. Start `CPA_own_Installer.exe`.
   - If "Windows protected your PC" shows: **More info → Run anyway**. It shows because this home-made program is not signed.
4. Choose the version (**설치할 버전**); the top one is the latest. Without internet choose your downloaded zip with **[zip 파일 선택…]**.
5. Press **[상태 확인]** (check the state) → **[설치 점검 (드라이런)]** (dry run) → **[설치 / 업데이트]** (install / update).
6. The head unit restarts at the end. Connect the iPhone's CarPlay and [choose your car type](#6-choose-your-car-type).

- The installer itself need not be downloaded again for a new version: it loads the release list each time.
- After the first install, [A. Update by USB](#a-update-by-usb) is simpler.
- **[삭제 (순정으로)]** uninstalls.
- For iDrive 6 (NBT EVO ID6) cars.

---

## C. First install by typing the commands

**You need**

- A Windows laptop (Mac / Linux → [Install on Mac or Linux](INSTALL-mac-linux.md#english))
- An **ENET cable** (OBD ↔ Ethernet)
- A USB stick (FAT32)

### 1. Get the files

1. Download the latest zip from [Releases](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/releases) and unzip it.
2. Copy the `CPA_own_v…` folder to the **top** of the USB stick.
3. Download the Windows version of the [Bavarian SSH client](https://ssh.bavarian-aa.uk/) and unzip it.

### 2. Connect to the car

1. Ignition on (head unit running).
2. Plug the USB stick into the car.
3. Connect the laptop to the car (OBD) with the ENET cable.
4. **Turn the laptop's Wi-Fi off.**

### 3. Open SSH

1. Start the Bavarian SSH client.
   - If "Windows protected your PC" shows: **More info → Run anyway**.
2. Press **Enable SSH**.
3. Note the **head unit address** it shows. (Usually `169.254.199.99`, on some cars `192.168.1.200`)

> SSH closes again when the head unit restarts. Open it again each time you install.

### 4. Log in to the head unit

1. Open **PowerShell** on the laptop. (Start button → type "powershell")
2. Paste this and press Enter. If your address is different, change only the address at the end.

   ```
   ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa -o MACs=+hmac-sha1 root@169.254.199.99
   ```

3. The first time, type `yes` and press Enter.
4. Type the password `ts&SK412` and press Enter. (Nothing shows while you type; that is normal.)
5. When the line ends with `#`, you are in.

### 5. Install

Paste the commands **one line at a time** and press Enter.

1. Go to the right side of the head unit.

   ```
   on -f /net/hu-omap /bin/sh
   ```

   Text like `No controlling tty` is normal. Do not close this window.

2. Find the USB stick's name.

   ```
   ls /mnt
   ```

   The name starting with `umass` is the stick (for example `umass01200t12`).

3. In the three lines below, change `umass01200t12` to your stick's name and `CPA_own_v2.6` to your version, then run them one by one.

   ```
   mkdir -p /fs/sda1/opt/cpa-own
   cp -r /mnt/umass01200t12/CPA_own_v2.6 /fs/sda1/opt/cpa-own/
   cd /fs/sda1/opt/cpa-own/CPA_own_v2.6
   ```

4. Install.

   ```
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v2.6/plugin --kind id6 --mode hud
   ```

   At `Proceed?` type `y` and press Enter.

5. When it ends with a success message, close PowerShell and switch the car off and on.

### 6. Choose your car type

1. Connect the iPhone's CarPlay.
2. iDrive: **Media/Radio → CarPlay Advanced Settings → Setup → Car and HUD type**
3. Choose the row for your car.

| My car | Row |
| --- | --- |
| Digital cluster + HUD | BMW 6WB cluster + HUD |
| Digital cluster, no HUD | BMW 6WB cluster |
| Analogue cluster | BMW 6WA cluster |
| G series (G30 etc.) | BMW G series (Ethernet cluster) |
| MINI | [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer) recommended; with this build MINI / MINI + HUD |
| Not sure | Other (automatic) |

4. Start a route. Done.

---

## If it does not work

| What you see | What to do |
| --- | --- |
| No CarPlay Advanced Settings in the menu | The car must be coded for apps (A4A). |
| `no matching MAC found` | Check you pasted the whole command of step 4. |
| `Permission denied` | Type the password `ts&SK412` again. Check Caps Lock and the keyboard language. |
| `Function not implemented`, no stick in `ls /mnt` | Run step 5.1 (`on -f …`) first. |
| The SSH client does not find the car | Turn Wi-Fi off and plug the ENET cable in again. |
| No tick (update) | Press again with CarPlay connected. Check the stick is FAT32. |

Still stuck? Use **Copy logs to USB** in the menu and post the logs in an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues).

---

## Uninstall (back to stock)

With the installer: press **[삭제 (순정으로)]**. By hand:

1. Log in as in steps C 2–4.
2. Run one line at a time (`CPA_own_v2.6` = your installed version):

   ```
   on -f /net/hu-omap /bin/sh
   cd /fs/sda1/opt/cpa-own/CPA_own_v2.6
   sh carplay-advanced.sh uninstall
   ```

3. Type `y` and press Enter. Switch the car off and on: it is stock again.

**Back to an earlier version:** put that version's folder on the stick and press **Install update from USB** as in A.
