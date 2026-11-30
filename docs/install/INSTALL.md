# 설치 방법 (Install)

**English is [below](#english).**

릴리즈의 zip 하나(예: `CPA_own_v1.0.zip`)를 받아 풉니다. 풀면 `CPA_own_v1.0` 폴더가 나오고, 그 안에 설치 스크립트 `carplay-advanced.sh`와 설치 파일 폴더 `plugin/`이 있습니다. 아래에서 `v1.0`은 받은 버전으로 바꿔 읽으십시오.

## 준비

- 헤드유닛의 **SSH가 켜져 있어야** 합니다 (ENET으로 root 접속, 주소 `169.254.199.99`). 대부분의 차는 기본으로 꺼져 있습니다.
- CarPlay가 활성화되어 정상 동작해야 합니다.
- **ENET 케이블**(OBD ↔ 이더넷)과 시동 ON(헤드유닛이 켜진 상태).
- 주차한 상태에서 하십시오. 운전 중에는 하지 마십시오.

설치 스크립트는 바꾸는 파일을 먼저 백업합니다. 이 수정판은 **iDrive 6, 길 안내 전용(HUD) 방식**으로 설치합니다. 길 안내는 재시작 없이 다음 CarPlay 연결부터 적용됩니다.

## 방법 1: 컴퓨터를 차에 연결해서 (Mac 또는 Linux)

ENET 케이블로 컴퓨터와 차를 연결합니다. macOS는 케이블에 `169.254.x.x` 주소를 알아서 잡습니다. Linux는 그 유선 연결의 IPv4 방식을 "Link-Local Only"로 둡니다.

푼 폴더 안에서 실행합니다.

```bash
cd CPA_own_v1.0
sh carplay-advanced.sh install --hud --dry-run    # 점검과 계획만 보여 주고 아무것도 바꾸지 않음
sh carplay-advanced.sh install --hud              # 설치
```

스크립트가 SSH로 접속해 헤드유닛을 확인하고, 할 일을 보여 준 뒤 **Proceed?** 하고 묻습니다. 바꾸는 파일은 컴퓨터의 `BACKUP/` 폴더에도 복사됩니다.

그 밖의 명령:

```bash
sh carplay-advanced.sh status       # 지금 설치된 것, 백업
sh carplay-advanced.sh uninstall    # 원래 상태로 되돌림
sh carplay-advanced.sh restart      # 헤드유닛 재시작
```

## 방법 2: USB와 SSH로 (휴대폰 SSH 앱 또는 Windows)

1. 푼 `CPA_own_v1.0` 폴더를 USB 메모리 맨 위에 복사하고, USB를 차에 꽂습니다.
2. 휴대폰 또는 Windows PC를 ENET 케이블(이더넷 어댑터)로 차에 연결하고 `root@169.254.199.99`에 SSH로 접속합니다.
   - 휴대폰: SSH 앱으로 접속합니다.
   - Windows 10·11: PowerShell에서 아래처럼 접속합니다. 헤드유닛 SSH가 오래된 방식(ssh-rsa)만 써서 옵션이 필요합니다.

     ```
     ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa root@169.254.199.99
     ```

   - 접속이 안 되면 SSH 앱이나 PC가 `ssh-rsa`를 허용하는지, 헤드유닛 SSH가 열려 있는지 확인하십시오.
3. USB가 잡힌 경로를 확인합니다. 차마다 이름이 다를 수 있습니다.

   ```sh
   ls /mnt
   ```

   `umass`로 시작하는 폴더가 USB입니다. 아래 명령의 `/mnt/umass01200t12`를 그 이름으로 바꾸십시오.
4. 헤드유닛 안으로 복사하고 설치합니다. 한 줄씩 실행합니다.

   ```sh
   mkdir -p /fs/sda1/opt/cpa-own
   cp -r /mnt/umass01200t12/CPA_own_v1.0 /fs/sda1/opt/cpa-own/
   cd /fs/sda1/opt/cpa-own/CPA_own_v1.0
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.0/plugin --kind id6 --mode hud --dry-run
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.0/plugin --kind id6 --mode hud
   ```

   `--dry-run`이 붙은 줄은 점검만 합니다. 문제가 없다고 나오면 마지막 줄을 실행합니다.
5. 아이폰을 다시 연결합니다.

## 방법 3: USB만으로 (v1.4가 설치된 뒤의 업데이트)

v1.4부터 메뉴에 **Install update from USB**가 있습니다. SSH도 컴퓨터도 필요 없습니다. HUD 전용 설치에서만 됩니다.

1. 푼 `CPA_own_v…` 폴더를 USB 맨 위에 복사합니다 (zip을 풀어 생긴 같은 이름 이중 폴더 그대로여도 됩니다). 버전이 여러 개 있으면 가장 높은 버전을 설치합니다.
2. USB를 차에 꽂고 Media/Radio → CarPlay Advanced Settings → **Install update from USB**를 누릅니다.
3. 1–2분 뒤 체크 표시가 5초 켜지면 성공입니다. USB에 `cpa_…_update.log`(설치 기록)가 생깁니다.
4. 헤드유닛을 재시작합니다.

로그는 같은 화면의 **Copy logs to USB**로 USB 맨 위에 복사됩니다.

## 설치 확인

CarPlay로 길 안내를 한 번 시작한 뒤, SSH에서:

```sh
grep -e "personal build" /var/iap/rghook.log
```

`personal build v1.0`처럼 받은 버전이 찍힌 줄이 나오면 됩니다.

## 되돌리기

- 방법 1로 설치했으면 `sh carplay-advanced.sh uninstall`.
- 또는 원본 1.5.0이나 이전 버전을 같은 방법으로 다시 설치합니다. 설치할 때마다 이전 파일은 헤드유닛의 `/var/opt/carplay-advanced-backups`에 백업됩니다.

설치 스크립트의 자세한 설명은 [원본 README](../upstream/README-1.5.0.md)의 Prerequisites와 Install 절에 있습니다.

---

<a id="english"></a>

## English

Download one release zip (for example `CPA_own_v1.0.zip`) and unzip it. The `CPA_own_v1.0` folder holds the installer `carplay-advanced.sh` and the payload folder `plugin/`. Read `v1.0` below as the version you downloaded.

### Before you start

- **SSH must be enabled on the head unit** (root over ENET, `169.254.199.99`). On most cars it is off by default.
- CarPlay activated and working.
- An **ENET cable** (OBD to Ethernet), ignition on.
- Do this parked, never while driving.

The installer backs up every file before it replaces it. This build installs as **iDrive 6, turn-by-turn only (HUD mode)**; directions work from the next CarPlay connection, without a restart.

### Way 1: from a computer (Mac or Linux)

Connect the computer to the car with the ENET cable. macOS picks a `169.254.x.x` address by itself; on Linux set the wired connection's IPv4 method to "Link-Local Only".

```bash
cd CPA_own_v1.0
sh carplay-advanced.sh install --hud --dry-run    # every check and the plan, nothing changed
sh carplay-advanced.sh install --hud              # install
```

The installer logs in over SSH, checks the head unit, shows what it will do and asks **Proceed?**. Replaced files are also copied to `BACKUP/` on the computer. `status`, `uninstall` and `restart` are run the same way.

### Way 2: USB stick and SSH (an SSH app on a phone, or Windows)

1. Copy the unzipped `CPA_own_v1.0` folder to the top of a USB stick and plug it into the car.
2. Connect the phone or a Windows PC to the car with the ENET cable (through an Ethernet adapter) and open an SSH session to `root@169.254.199.99`.
   - Phone: an SSH app.
   - Windows 10 / 11: PowerShell's built-in SSH. The head unit offers only the old `ssh-rsa` host key, so allow it:

     ```
     ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa root@169.254.199.99
     ```

   - No connection: check that the app or PC allows `ssh-rsa` and that the head unit's SSH is open.
3. Find where the stick is mounted (`ls /mnt`, a folder starting with `umass`) and use that name instead of `/mnt/umass01200t12` below.
4. Copy the folder onto the head unit and install, one line at a time:

   ```sh
   mkdir -p /fs/sda1/opt/cpa-own
   cp -r /mnt/umass01200t12/CPA_own_v1.0 /fs/sda1/opt/cpa-own/
   cd /fs/sda1/opt/cpa-own/CPA_own_v1.0
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.0/plugin --kind id6 --mode hud --dry-run
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.0/plugin --kind id6 --mode hud
   ```

   The `--dry-run` line only checks. Run the last line when it reports no problem.
5. Reconnect the iPhone.

### Way 3: the USB stick alone (updates once v1.4 is installed)

From v1.4 the menu has **Install update from USB** (HUD-only installs): copy the unzipped `CPA_own_v...` folder to the top of a stick (the nested folder of the zip is fine; with several, the highest version is installed), plug it in, press Media/Radio -> CarPlay Advanced Settings -> Install update from USB, wait for the tick (5 s), then restart the head unit. The installer's output is on the stick as `cpa_..._update.log`. **Copy logs to USB** on the same page copies the logs to the stick.

### Check

Start CarPlay directions once, then over SSH:

```sh
grep -e "personal build" /var/iap/rghook.log
```

A line with `personal build` and your version means it is running.

### Going back

Run `sh carplay-advanced.sh uninstall` (way 1), or install upstream 1.5.0 or an earlier release the same way. Each install keeps a backup in `/var/opt/carplay-advanced-backups` on the head unit.

The installer itself is described in the [upstream README](../upstream/README-1.5.0.md), sections Prerequisites and Install.
