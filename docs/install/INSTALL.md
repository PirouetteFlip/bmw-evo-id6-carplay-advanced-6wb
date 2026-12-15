# 설치 방법 (Install)

**English is [below](#english).**

릴리즈의 zip 하나(예: `CPA_own_v1.8.zip`)를 받아 풉니다. 풀면 `CPA_own_v1.8` 폴더가 나오고, 그 안에 설치 스크립트 `carplay-advanced.sh`와 설치 파일 폴더 `plugin/`이 있습니다. 아래에서 `v1.8`은 받은 버전으로 바꿔 읽으십시오.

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
cd CPA_own_v1.8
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

1. 푼 `CPA_own_v1.8` 폴더를 USB 메모리 맨 위에 복사하고, USB를 차에 꽂습니다.
2. 휴대폰 또는 Windows PC를 ENET 케이블(이더넷 어댑터)로 차에 연결하고 `root@169.254.199.99`에 SSH로 접속합니다.
   - 휴대폰: SSH 앱으로 접속합니다.
   - Windows 10·11: PowerShell에서 아래처럼 접속합니다. 헤드유닛 SSH가 오래된 방식(ssh-rsa, hmac-sha1)만 써서 옵션이 필요합니다.

     ```
     ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa -o MACs=+hmac-sha1 root@169.254.199.99
     ```

   - "no matching MAC found"가 나오면 위 명령의 `-o MACs=+hmac-sha1`이 빠지지 않았는지 확인하십시오.
   - 접속이 안 되면 SSH 앱이나 PC가 `ssh-rsa`를 허용하는지, 헤드유닛 SSH가 열려 있는지 확인하십시오.
3. 지금 SSH가 헤드유닛의 어느 쪽(노드)에 들어와 있는지 확인합니다. 설치는 **hu-omap**에서 해야 합니다.

   ```sh
   uname -n
   ```

   - `hu-omap`이 나오면 그대로 다음 단계로 갑니다.
   - `hu-jacinto`가 나오면(SSH가 hu-jacinto로 연결되는 차) 먼저 hu-omap으로 들어간 뒤, 다시 확인해서 `hu-omap`이 나오면 다음 단계로 갑니다. 이 상태에서는 `/fs/sda1`이 없어 `mkdir`이 "Function not implemented"로 실패하고, `ls /mnt`에 USB가 안 보입니다.

     ```sh
     on -f /net/hu-omap /bin/sh
     uname -n
     ```

     `on -f` 뒤에 `No controlling tty`, `won't have full job control` 두 줄이 나오고 프롬프트가 `#`로 바뀌면 정상입니다(hu-omap에 들어간 것). 설치가 끝날 때까지 이 창에서 계속하십시오. 창을 닫거나 `exit`하면 hu-jacinto로 돌아갑니다.

   아래의 모든 경로(`/mnt/...`, `/fs/sda1/...`, `--payload`)는 hu-omap 기준입니다.
4. USB가 잡힌 경로를 확인합니다. 차마다 이름이 다를 수 있습니다.

   ```sh
   ls /mnt
   ```

   `umass`로 시작하는 폴더가 USB입니다. 아래 명령의 `/mnt/umass01200t12`를 그 이름으로 바꾸십시오.
5. 헤드유닛 안으로 복사하고 설치합니다. 한 줄씩 실행합니다.

   ```sh
   mkdir -p /fs/sda1/opt/cpa-own
   cp -r /mnt/umass01200t12/CPA_own_v1.8 /fs/sda1/opt/cpa-own/
   cd /fs/sda1/opt/cpa-own/CPA_own_v1.8
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.8/plugin --kind id6 --mode hud --dry-run
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.8/plugin --kind id6 --mode hud
   ```

   `--dry-run`이 붙은 줄은 점검만 합니다. 문제가 없다고 나오면 마지막 줄을 실행합니다.
6. 아이폰을 다시 연결합니다.

## 방법 3: USB만으로 (v1.5가 설치된 뒤의 업데이트)

v1.5부터는 메뉴만으로 업데이트합니다. **SSH도 컴퓨터도 휴대폰 앱도 필요 없습니다.** HUD 전용 설치에서만 됩니다. (v1.4에도 같은 버튼이 있었지만 실제 차에서 동작하지 않았습니다. v1.4에서 올라올 때는 방법 1이나 2로 한 번 설치하십시오.)

1. USB 메모리는 **FAT32**로 포맷된 것을 씁니다 (NTFS에서는 설치는 되지만 로그 복사가 안 됐습니다). 푼 `CPA_own_v…` 폴더를 USB 맨 위에 복사합니다 (zip을 풀어 생긴 같은 이름 이중 폴더 그대로여도 됩니다). 버전이 여러 개 있으면 가장 높은 버전을 설치합니다.
2. CarPlay를 연결한 채로 USB를 차에 꽂고 Media/Radio → CarPlay Advanced Settings → **Install update from USB**를 누릅니다.
3. 1–2분 뒤 체크 표시가 5초 켜지면 성공입니다. USB에 `cpa_…_update.log`(설치 기록)가 생깁니다.
4. 같은 화면의 **Restart head unit**을 눌러 헤드유닛을 다시 시작합니다 (CarPlay가 연결되어 있어야 합니다).

로그는 같은 화면의 **Copy logs to USB**로 USB 맨 위에 복사됩니다. 이전 시동 4번 분량의 로그도 함께 들어갑니다.

## 설치 확인

CarPlay로 길 안내를 한 번 시작한 뒤, SSH에서:

```sh
grep -e "personal build" /var/iap/rghook.log
```

`personal build v1.0`처럼 받은 버전이 찍힌 줄이 나오면 됩니다.

## 삭제 (순정 상태로)

삭제 명령은 `sh carplay-advanced.sh uninstall` 하나입니다. 이전 버전으로 돌리는 것이 아니라 **완전히 지웁니다**. 메뉴 플러그인과 설정 폴더를 치우고, 부팅 스크립트에 넣은 한 줄을 지우고, mm-ipod·Connectivity·carplay.ini 등에 걸어 둔 링크를 풉니다. 순정 시스템 파일은 덮어쓰지 않았으므로, 재시작하면 설치 전 순정 상태로 돌아갑니다.

- **방법 1로 설치했으면**: 컴퓨터에서 설치했던 폴더로 가서 실행합니다. 할 일을 보여 주고 **Proceed?** 하고 물으면 `y`를 누릅니다.

  ```bash
  sh carplay-advanced.sh uninstall
  ```

- **방법 2나 3으로 설치했으면**: 설치할 때처럼 SSH로 접속해 hu-omap으로 들어간 뒤(프롬프트 `#`), 헤드유닛 안의 설치 폴더에서 실행합니다. `--payload`, `--kind`, `--mode`는 필요 없습니다. 폴더 이름은 설치한 버전에 맞게 바꾸십시오(예: `CPA_own_v1.9`).

  ```sh
  cd /fs/sda1/opt/cpa-own/CPA_own_v1.8
  sh carplay-advanced.sh uninstall
  ```

  방법 3(USB 업데이트)도 마지막으로 설치한 버전의 폴더를 이 자리에 남겨 둡니다. 어떤 폴더가 있는지는 `ls /fs/sda1/opt/cpa-own`으로 봅니다. 폴더가 없으면 방법 2의 1–5단계처럼 USB에서 버전 폴더를 복사해, 그 폴더에서 같은 명령을 실행합니다.
- 끝에 `Done: CarPlay Advanced Settings is uninstalled`가 나오면 성공입니다. 이미 지워진 상태면 `Already uninstalled. No changes.`가 나옵니다.
- 그다음 **헤드유닛을 다시 시작**해야 메뉴와 길 안내가 완전히 빠집니다. 시동을 껐다 켜거나, 명령 끝에 `--restart-hmi`를 붙입니다(`sh carplay-advanced.sh uninstall --restart-hmi`).
- 메뉴 설정(`/var/opt/hmi/data/rw/carplaymenu`)을 지우지 않고 남겨 두려면 `--keep-config`를 붙입니다.
- 삭제한 뒤에도 두 폴더가 남습니다. 아무것도 실행하지 않으니 그대로 두어도 됩니다.
  - `/var/opt/carplay-advanced-backups`: 설치·삭제 때의 백업(치운 플러그인, 순정 원본 사본 `originals` 포함)
  - `/fs/sda1/opt/cpa-own`: USB에서 복사해 둔 설치 폴더

  깨끗이 지우려면 재시작 후 순정 상태로 잘 동작하는 것을 확인한 다음, hu-omap에서 실행합니다. 백업 폴더를 지우면 되돌릴 수 없습니다(다시 설치하는 데는 문제없습니다).

  ```sh
  rm -rf /fs/sda1/opt/cpa-own
  rm -rf /var/opt/carplay-advanced-backups
  ```

## 이전 버전으로 돌리기

원본 1.5.0이나 이전 버전을 같은 방법으로 다시 설치합니다. 설치하는 동안 이전 파일은 헤드유닛의 `/var/opt/carplay-advanced-backups`에 백업되고, 설치가 실패하면 자동으로 되돌려집니다. v1.5부터는 마지막 설치의 백업 하나만 남깁니다.

설치 스크립트의 자세한 설명은 [원본 README](../upstream/README-1.5.0.md)의 Prerequisites와 Install 절에 있습니다.

---

<a id="english"></a>

## English

Download one release zip (for example `CPA_own_v1.8.zip`) and unzip it. The `CPA_own_v1.8` folder holds the installer `carplay-advanced.sh` and the payload folder `plugin/`. Read `v1.8` below as the version you downloaded.

### Before you start

- **SSH must be enabled on the head unit** (root over ENET, `169.254.199.99`). On most cars it is off by default.
- CarPlay activated and working.
- An **ENET cable** (OBD to Ethernet), ignition on.
- Do this parked, never while driving.

The installer backs up every file before it replaces it. This build installs as **iDrive 6, turn-by-turn only (HUD mode)**; directions work from the next CarPlay connection, without a restart.

### Way 1: from a computer (Mac or Linux)

Connect the computer to the car with the ENET cable. macOS picks a `169.254.x.x` address by itself; on Linux set the wired connection's IPv4 method to "Link-Local Only".

```bash
cd CPA_own_v1.8
sh carplay-advanced.sh install --hud --dry-run    # every check and the plan, nothing changed
sh carplay-advanced.sh install --hud              # install
```

The installer logs in over SSH, checks the head unit, shows what it will do and asks **Proceed?**. Replaced files are also copied to `BACKUP/` on the computer. `status`, `uninstall` and `restart` are run the same way.

### Way 2: USB stick and SSH (an SSH app on a phone, or Windows)

1. Copy the unzipped `CPA_own_v1.8` folder to the top of a USB stick and plug it into the car.
2. Connect the phone or a Windows PC to the car with the ENET cable (through an Ethernet adapter) and open an SSH session to `root@169.254.199.99`.
   - Phone: an SSH app.
   - Windows 10 / 11: PowerShell's built-in SSH. The head unit offers only the old `ssh-rsa` host key and old MACs (`hmac-sha1`), so allow them:

     ```
     ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa -o MACs=+hmac-sha1 root@169.254.199.99
     ```

   - "no matching MAC found": check that `-o MACs=+hmac-sha1` is in the command.
   - No connection: check that the app or PC allows `ssh-rsa` and that the head unit's SSH is open.
3. Check which side (node) of the head unit the SSH session is on. The install must run on **hu-omap**:

   ```sh
   uname -n
   ```

   - `hu-omap`: go on to the next step.
   - `hu-jacinto` (cars whose SSH lands on hu-jacinto): enter hu-omap first, check again, and go on once it says `hu-omap`. On hu-jacinto there is no `/fs/sda1` (`mkdir` fails with "Function not implemented") and `ls /mnt` shows no stick.

     ```sh
     on -f /net/hu-omap /bin/sh
     uname -n
     ```

     After `on -f`, the two lines `No controlling tty` and `won't have full job control` and a `#` prompt are normal (you are on hu-omap). Stay in this shell until the install is done: closing it or `exit` goes back to hu-jacinto.

   Every path below (`/mnt/...`, `/fs/sda1/...`, `--payload`) is as hu-omap sees it.
4. Find where the stick is mounted (`ls /mnt`, a folder starting with `umass`) and use that name instead of `/mnt/umass01200t12` below.
5. Copy the folder onto the head unit and install, one line at a time:

   ```sh
   mkdir -p /fs/sda1/opt/cpa-own
   cp -r /mnt/umass01200t12/CPA_own_v1.8 /fs/sda1/opt/cpa-own/
   cd /fs/sda1/opt/cpa-own/CPA_own_v1.8
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.8/plugin --kind id6 --mode hud --dry-run
   sh carplay-advanced.sh install --payload /fs/sda1/opt/cpa-own/CPA_own_v1.8/plugin --kind id6 --mode hud
   ```

   The `--dry-run` line only checks. Run the last line when it reports no problem.
6. Reconnect the iPhone.

### Way 3: the USB stick alone (updates once v1.5 is installed)

From v1.5 updates need only the car's menu: **no SSH, no computer, no phone app** (HUD-only installs). v1.4 had the same row but it did not work in the car: coming from v1.4, install once with way 1 or 2. Use a stick formatted **FAT32** (an NTFS stick installed but took no logs). Copy the unzipped `CPA_own_v...` folder to the top of it (the nested folder of the zip is fine; with several, the highest version is installed), plug it in with CarPlay connected, press Media/Radio -> CarPlay Advanced Settings -> Install update from USB, wait for the tick (5 s), then press **Restart head unit** on the same page (CarPlay connected). The installer's output is on the stick as `cpa_..._update.log`. **Copy logs to USB** copies the logs to the stick, the four previous starts' too.

### Check

Start CarPlay directions once, then over SSH:

```sh
grep -e "personal build" /var/iap/rghook.log
```

A line with `personal build` and your version means it is running.

### Uninstall (back to stock)

One command removes it all: `sh carplay-advanced.sh uninstall`. It does not go back to an earlier version: it takes the menu plugin and its settings folder away, removes the boot script's one line and undoes the links over mm-ipod, Connectivity, carplay.ini and the rest. The system's own files were never overwritten, so after a restart the head unit is as it was before the first install.

- **Installed with way 1**: run it on the computer in the folder you installed from, and answer `y` to **Proceed?**.
- **Installed with way 2 or 3**: log in over SSH as for the install, go to hu-omap (a `#` prompt) and run it in the folder on the head unit; no `--payload`, `--kind` or `--mode`. Use your version's folder name (`CPA_own_v1.9`, ...):

  ```sh
  cd /fs/sda1/opt/cpa-own/CPA_own_v1.8
  sh carplay-advanced.sh uninstall
  ```

  Way 3 (the USB update) also leaves the last installed version's folder there: `ls /fs/sda1/opt/cpa-own` shows it. No folder: copy a release folder from USB as in way 2, steps 1–5, and run it there.
- `Done: CarPlay Advanced Settings is uninstalled` means it worked; `Already uninstalled. No changes.` that there was nothing to remove.
- **Restart the head unit** afterwards for the menu and the directions to be gone: switch the car off and on, or add `--restart-hmi` (`sh carplay-advanced.sh uninstall --restart-hmi`).
- `--keep-config` leaves the menu's settings folder (`/var/opt/hmi/data/rw/carplaymenu`) in place.
- Two folders stay, inactive: `/var/opt/carplay-advanced-backups` (the backups, with the removed plugin and the stock originals in `originals`) and `/fs/sda1/opt/cpa-own` (the folder copied from USB). To clear them too, once the car works as stock after the restart, run on hu-omap (the backups cannot be had back; installing again still works):

  ```sh
  rm -rf /fs/sda1/opt/cpa-own
  rm -rf /var/opt/carplay-advanced-backups
  ```

### Going back to an earlier version

Install upstream 1.5.0 or an earlier release the same way. Each install backs up the previous files in `/var/opt/carplay-advanced-backups` on the head unit and puts them back if it fails; from v1.5 only the last install's backup is kept.

The installer itself is described in the [upstream README](../upstream/README-1.5.0.md), sections Prerequisites and Install.
