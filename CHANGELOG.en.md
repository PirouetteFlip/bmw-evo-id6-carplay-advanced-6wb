# Changelog

Korean: [CHANGELOG.md](CHANGELOG.md)

## Read this first

This is one owner's build of ghackt's **CarPlay Advanced**, which shows the iPhone's CarPlay directions (Naver Map, Apple Maps, ...) on a BMW's **instrument cluster and windscreen HUD**. Each version starts with what you will notice while driving. Switch files and developer notes are folded under **"Details"** below it.

Words used here:

| Word | Meaning |
| --- | --- |
| Cluster | The digital instrument cluster behind the wheel. This build is made for BMW's **6WB** cluster (the F-series digital cluster) |
| HUD | The small picture on the windscreen (head-up display) |
| Built-in navigation | The car's own BMW navigation. It keeps running behind CarPlay and shows **speed-camera warnings** |
| Turn picture | The arrow of a direction such as "right turn in 300 m" |
| Lanes | The row of small arrows that shows which lanes to take |
| Switch file | A settings file on the head unit, made or removed over SSH. Most people never need one |
| Log | A record file for finding problems |

Base: ghackt / st1ng **nbtevo-carplay-advanced 1.5.0**, with up to **1.5.6** in since v1.5 (README: [upstream versions](README.md#english)). Upstream's earlier history: [docs/upstream/CHANGELOG-1.5.0.md](docs/upstream/CHANGELOG-1.5.0.md).

Tested on one car: BMW F33 LCI, iDrive 6, 6WB cluster + windscreen HUD, Korea, Naver Map. Nothing else has been tried.

## v1.5.03 (in progress) — test build

What changed after the v1.5.02 car test (2026-12-01).

- **Restart CarPlay is out of the menu.** In the car it only ended CarPlay: no new connection came (wireless CarPlay, none until the next start). **Restart head unit** is the way to restart.
- **More logs are kept.** The menu's log up to 8 MB a boot (512 KB filled in 5 minutes with the HUD debug log on), and the **four** boots before. The HUD log (rghook.log) keeps **five** CarPlay sessions (wireless CarPlay may connect twice at a start, which pushed the drive before out). *Copy logs to USB* copies them all.
- **An update from USB carries the logs into the new settings folder only**: the backup each install leaves keeps no copy of them (backups are never removed, and the bigger logs would pile up).
- **Only the last install backup is kept.** After an install (or uninstall) succeeds, the earlier runs' backups (about 3.4 MB each) are removed. This run's backup (what a failed install rolls back from) and the system originals (`originals`, needed to uninstall) stay.
- **Restart head unit needs a CarPlay connection.** Pressed without one, it does not restart and the log says why.

<details><summary>Details</summary>

- Menu: action 144 / model 179 / text 32 and `onRestartCarPlay` removed (the ids stay unused); `cprestart.h` stays in the tree, unused.
- `cpm.cpp kKeptMax` 8 MB; `boot.sh` turns the kept logs into `.1`..`.4` at a boot; `rghook.c` turns `rghook.log` into `.1`..`.4` per session (20 MB a session, at most half the free space, as before); `usb.sh copy` takes them all. About 400 MB are free on /var.

</details>

## v1.5.02 (2026-12-01) — test build

For the car test (not on GitHub); the tests go before the release.

- **Bigger arrows.** Straight, left, right, U-turn, slight and sharp turns are 1.3 times larger and centred, drawn from 1.5 px below the top so the tip is not cut; only the straight arrow's stem is shortened. Keep lane and lane changes as large as they fit (1.12), exits 1.1. Roundabouts, the destination pin and the ferry stay as they were.
- **Lanes centred under the arrow** (on the cluster they sat 5–6 px to the left).
- **Up to 8 lanes, all drawn** under the arrow (no "..."; smaller the more there are). The cluster's lane row (*Lanes in cluster lane row*) keeps 6 and "...": it has no room for more.
- **The notch in the lane arrows is gone** (a thin groove on the outside of each bend).
- **U-turn lanes:** in a U-turn + left lane, the U-turn to take changes colour only, no bolder drawing.
- **The next turn's arrow** (Setup → *Show the next turn*) is **← → ↖ ↗ ↑ U** by default; the bent arrows (↰ ↱ ↶), which the cluster showed as '?', only with `unicode` in the switch file `hud_next`.
- **Menu:** the first page's order is *CarPlay directions in HUD*, **> Setup**, *Copy logs to USB*, *Install update from USB*, *Restart CarPlay*, the new **Restart head unit**, **> Tests**. Buttons that open a page start with `>`.
- **Restart head unit** restarts the head unit from the menu. An install from USB that is still running is waited for (2 minutes at most); after that, no restart. Most reliable with CarPlay connected.
- **Logs kept across restarts:** the menu's, the USB buttons' and the install's logs are also written to the head unit's storage, with the two restarts before. *Copy logs to USB* copies them too (`kept_` in the name).
- **Tests folder:** **Show 6-8 lanes** (during a route, 6, 7 and 8 lanes for 10 s each) instead of *Arrow characters*; **HUD lane band colours** (colours 0–31 side by side in the HUD's lane band) instead of *HUD lane band*. *Colors + clear* stays.

<details><summary>Details</summary>

- Pictures: `tools/hud_art_fit.py` fits `src/hudart.h` (`python3 tools/hud_art.py src/hudart.h && python3 tools/hud_art_fit.py src/hudart.h`); lane arrows in `tools/art/lanes3.py` (a round joint at every seam).
- `hud.h`: `mapFine` centres the lanes on the arrow's box (`b.x0 + b.x1`), kept on the plane; `kMaxBoxes` 8, `laneBoxes(..., max)`: the picture 8, the lane row (`drawLaneArt`) 6. `hud_next`: the file alone = basic, `unicode` the bent arrows, `ascii` `< > ^ U`.
- Menu: action 196 / model 197 / text 45 *Restart head unit* (checkbox 199); folder buttons texts 46–52 / models 200–206; 196 in `build.sh`'s HUD-only menu too.
- `rghook.c rg_usb_due` takes `USB1 <ms> reboot` (still 10 s). `usb.sh reboot`: waits for the lock up to 2 minutes, `OnOffDSICommander appreset` (`/opt/core/bin`, `/opt/car/bin`, else `on -f hu-jacinto`), `libcpreboot.so` if the unit still runs 20 s later.
- Kept logs: `/var/opt/hmi/data/rw/carplaymenu/logs/` (at boot `/fs/sda1/opt/hmi/data/ID5/carplaymenu/logs/`), appended by `cpm.cpp logLine` (the menu's hud.h lines too; 512 KB a boot), `boot.sh` and `usb.sh`; `boot.sh` turns them into `.1` / `.2` at a boot (not at the installer's relink while the HMI runs); a turn-by-turn install carries `logs/` into the new settings folder.
- Tests: `lanes678`, `lanebandcolors` (82/02 cells 0x23 / 0x24: C04, RemoveAll, rectangles in colours 0–31, SetVisibility 1); the `arrows` command is gone.

</details>

## v1.5.01 (2026-12-01) — test build (not on GitHub)

For the car test; the tests go before v1.5 is released.

- Menu **Tests** (test builds only): Arrow characters (30 s on the street line), Colors + clear (10 s, then cleared), HUD lane band (test lanes in the HUD's own lane band, cells 35/36, 15 s)
- The arrow left after Restart CarPlay: the watcher gets mm-ipod's library path; the path is logged when the library is not found
- The picture sized as v1.3 (the arrow 2/3 of the height, fewer lanes drawn larger)
- Menu: Setup above Restart CarPlay, a square in front of Restart CarPlay
- Log file names in the car's clock (the newline fix)
- `hud_next` basic for the next turn's arrows
- USB install: versions like v1.5.08 / v1.5.09 compared right

## v1.5 (2026-12-01)

**In one line: the lanes are back under the arrow, the menu has a Setup page, and the USB buttons (copy logs, update) now work in the car.**

- **The lanes are back under the arrow.** v1.4 drew the cluster's lanes in its bottom row; now they are under the big arrow again, on the cluster and the HUD. No lines between the lanes; the recommended lane in red, at most 6 lanes and the "…" stay. The lanes' places are those of 6 lanes, so 2–5 lanes keep the same size.
- **v1.4's way is a choice.** Setup → *Lanes in cluster lane row* puts the cluster's lanes in its bottom row in boxes, as v1.4 did (arrows 24 high by default). The HUD has no lines between the lanes either way.
- **The menu:** the first page keeps what is used often (CarPlay directions in HUD, Restart CarPlay, Copy logs to USB, Install update from USB, **Setup >**). *Car and HUD type*, *Debug logs* and the new settings are in **Setup**.
- **The next turn** (Setup → *Show the next turn*, off by default): the street line shows the turn after the next one, like "↱ 2.0km Seohanam IC". Not during a speed camera warning.
- **Long street names shortened** (Setup → *Shorten long street names*, off by default): brackets, trailing names, then the end go first, to fit the field.
- **The USB buttons fixed:** v1.4's *Copy logs to USB* and *Install update from USB* did not work in the car (details below). Now the logs and the updates need only the buttons. If an update stops halfway and leaves the installer's "in progress" mark behind, the button clears it (when no install is really running) and installs again.
- **Log file names in the car's clock time** (they were in UTC: 9 hours early in Korea).
- **ghackt 1.5.2–1.5.6 merged:** with apps that send a junction's lanes once (Naver Map) the lanes went after a second; they now stay until the turn. A long Hangul street name or instruction could crash CarPlay (exactly what Naver Map sends); MINI + HUD; the install's files flushed for sure; the transmission type switched when a cluster refuses. Upstream's "Large lane arrows" is left out: it overlaps this build's lanes.

**Installing:** v1.4's update button is broken, so install this one **over SSH**. From v1.5 on, the button can update.

<details><summary>Details (settings and development)</summary>

**Lanes (v1.5)**
- `hud_lane_row` defaults to 0 (in the picture under the arrow, cluster and HUD). Setup → Lanes in cluster lane row makes and removes the file (present = 1; a file holding "0" left by v1.4 counts as off and is removed)
- The separators (colour 2) only in the cluster's lane row, never in a picture (cluster or HUD)
- `hud_lane_h` 26 -> 24 by default (lane row only, 16–32)
- In the picture: the cluster's lane cell 36 (221 / 6), arrow 121; the HUD's cell 20, arrow 51. Sizes and redrawing the lane arrows: to be decided after seeing them in the car

**Menu (v1.5)**
- New page Setup (state 159, button 161/162, text 36): Car and HUD type > (120), Debug logs > (80), Show the next turn (167/168, `hud_next`), Shorten long street names (171/172, `hud_street_fit`), Lanes in cluster lane row (175/176, `hud_lane_row`)
- Menu: Restart CarPlay renamed **Restart CarPlay (Setup)** (Setup's rows take effect with it)
- MINI + HUD in Car and HUD type (163/164, `hud_car` `mini_hud`): upstream 1.5.3's 147/148 are our CarPlay debug log, upstream 1.5.4's 151–158 our USB buttons, so they moved
- The HUD-only menu (`build.sh`): first page 8, 144, 151, 155, 161 + Setup, Car and HUD type, Debug logs
- `hud_street_fit`: 24 half-width characters when `hud_street_max` has no number (the 6WB field is not measured: `hud_street_ruler`, then the count into `hud_street_max`)
- The next turn is not put in front during a speed camera warning (`held()`)

**USB buttons (found in the car, 2026-11-30)**
- `/dev/shmem` takes no folders (mkdir: Function not implemented), so the lock always failed ("fail cannot lock"). The lock is a file now (noclobber; if that cannot be made the run goes on and logs it)
- hu-omap has no `touch`, so the stick never counted as writable. Now `: >`
- Started by mm-ipod, usb.sh inherited its LD_PRELOAD (librghook); once the update moved that library away, every command and the installer's rollback failed with "Could not preload library" (the plugin folder gone, the installer's lock left). Now `unset LD_PRELOAD` first, and the installer runs without it
- Before an update, `/var/opt/carplay-advanced.lock` whose pid is not running is removed (a live one: "fail another install")

**The car's clock (hud.h `carClock`)**
- The head unit's clock runs in UTC. The time the cluster sends (e0/xx fkt 515, "00 00 05 hh mm ss ...") gives the offset in quarter hours, written to `/dev/shmem/carplaymenu-tz` as a POSIX TZ (e.g. `CAR-9`) for usb.sh's `date`. Logged: "v1.5: the car's clock ... is UTC+9:00"

**The `clear` test command**
- Each cell is also hidden (SetVisibility 0) after its RemoveAll; without a list, only the two picture buffers and the cells map2 drew (no longer 1..63 and never the frame). In the car `clear` after `colors` left the colours up (cause not proven)

**ghackt 1.5.2–1.5.6** (upstream's changelog has the full story)
- 1.5.6: exit names fitted on Ethernet KOMBI cars (G series, Supra; `kombi.h` `fitExitRoad`). No effect on F-series cars
- 1.5.5 (ghackt issue #49, Naver Map): the last lanes held up to the same maneuver (`rghook.c` `lanes_shown`); ended by another maneuver, a reroute, driving more than 50 m away, arrival. Switch `lanes_no_hold`: as before
- 1.5.4: librghook's debug line past 600 bytes was written onto mm-ipod's stack (long Hangul); the next turn (`hud_next`, the next maneuver published by librghook), street fitting (`hud_street_max`, `hud_street_ruler`). Not taken: `hud_lanes_large`
- 1.5.3: MINI + HUD, transmission type 4 tried once on a silent terminal, the install flushed through `libcpprobe.so` (`CPM_SYNC`, even without a sync command)
- 1.5.2: refusal code 41 switches to transmission type 4 (`hud_tx`, `--hud-tx`); a 6WB that takes 0 is never switched
- Installer 1.5.4

**Tests**
- New: tests/test_hud_issue41.py, test_hud_issue44.py, test_hud_issue45.py (upstream's, adapted to our menu and log format), test_v15_car_clock.py
- Changed: test_hud_v14.py (no separators in the picture, the defaults), test_menu_car_type.py (Setup), test_usb.py (file lock, a PATH without touch, LD_PRELOAD, the installer's lock, the car's time)

</details>

## v1.4 (2026-11-30)

**In short: the lanes are split into boxes and easier to read, a recommended lane shows in red, and logs and updates work from a USB stick.**

- **Lanes in boxes.** Each lane has its own box with a line between them, so it is easy to count which lane is which. On roads with 7 or more lanes the run of identical lanes in the middle becomes one "..." box, so at most 6 boxes show.
- **Cluster:** the lanes are in the cluster's bottom row again, moved down below the faded part of its background. The turn arrow above them is bigger.
- **HUD:** the lanes show in small boxes under the arrow.
- **Lane colours:** a lane the navigation recommends is **red**, a lane you may take is orange (night) / white (day), a lane you should not take is dark. The navigation rarely marks a recommended lane, so red is rare.
- **Roundabouts:** when Naver Map sends "go straight at the roundabout" as a plain straight maneuver, the roundabout picture is shown now.
- **Two USB rows** (Media/Radio -> CarPlay Advanced Settings, first page):
  - **Copy logs to USB**: copies the record files to the plugged-in stick. No laptop or SSH needed.
  - **Install update from USB**: from the next version, put the unzipped folder on a stick and press this row; restart the head unit afterwards.
  - The tick lights for 5 s on success.

![v1.4 lanes (cluster picture, cluster bottom row, HUD)](docs/design/v1.4-lanes.png)

**Installing:** from v1.3, install over SSH as before (the USB rows come with v1.4).

<details><summary>Details (settings and development)</summary>

**Lanes in boxes**
- One box per lane with vertical separators (colour 2). At most 6 boxes; from 7 lanes the inside of the longest run of like lanes (the same drawing and state) is one "..." box (its dots in the highest state left out), else lanes 3 to n-3
- Cluster: back in its lane row (cells 35/36; `hud_lane_row` default 0 -> 1). Boxes 40 wide and 28 high under the background's last line (y 12-39 of the row), the arrows on the box floor, `hud_lane_h` high (default 26, 16-32). The cluster's turn arrow fills its picture box
- HUD: under the arrow, boxes 20 x 20 (a sixth of its width), arrows 19; the turn arrow 51 (72 - 20 - 1) whatever the lanes
- `hud_lane_row` 0: the cluster like the HUD (boxes 36, arrow 121)

**Lane colours by the iPhone's state**
- Recommended (2) red 5, goes (1) 4, does not (0) 3; the way not taken in a two-way lane 3; separators 2

**Roundabouts**
- A straight maneuver (0, 3, 5) whose description names a roundabout ("회전교차로") is drawn as a roundabout, the exit from the text: 직진 straight, 우회전 right, 좌회전 left, 유턴 the roundabout U-turn, "N시 방향" that clock direction

**Menu: two USB rows** (first page, under Restart CarPlay, both menus)
- Copy logs to USB: the logs to the stick's top folder as `cpa_MMDD_HHMM_<name>`
- Install update from USB: the highest `CPA_own_v...` folder at the stick's top (or nested in the same name), with `plugin/`, `VERSION.txt` and `carplay-advanced.sh`, copied to `/fs/sda1/opt/cpa-own` and installed with `install --mode hud --yes`; the installer's output on the stick as `cpa_..._update.log`. HUD-only installs only
- `plugin/usb.sh`, run by mm-ipod (librghook) during a CarPlay session, else by the menu in the HMI; the tick on for 5 s after a success
- The installer's file lists have `usb.sh`

**Tests**
- tests/test_hud_v14.py (boxes, colours, dots, heights, the roundabout text), tests/test_usb.py (request, menus, usb.sh)

</details>

## v1.3 (2026-11-30)

**In short: the new arrow pictures now show on other people's 6WB cars without any setup.**

- Before, a switch file was needed to get the new pictures. Now any 6WB cluster gets them after the install. 6WA and MINI clusters keep the old pictures.
- In left-hand traffic (Japan, the UK, ...) U-turns and roundabouts are drawn mirrored.
- A cluster that does not take the new pictures falls back to the old ones by itself (never an empty screen).
- On cars without a HUD, and on 6WA / MINI clusters, CarPlay pauses during a speed-camera warning (untried on a 6WA).
- The menu "HUD effects" is now called **"Debug logs"**, which is what it holds.
- ghackt's 1.5.1 changes are in.

<details><summary>Details (settings and development)</summary>

**The new pictures by default on other 6WB cars too**
- The cluster's box by itself: without hud_box_1, the largest square of the plane the cluster answered (else 221 x 158), centred ((31,0)-(189,158) on 221 x 158). A hud_box_1 past the plane is kept inside it. The old pictures are still moved only by a real hud_box_1
- hud_box_2 "full" gets the new pictures too (the HUD copies at the cluster's coordinates)
- Left-hand traffic: the U-turns (4, 18, 26), the on-ramp (9) and the roundabouts mirrored; a roundabout's exit number is not mirrored, only moved; lanes keep their order, each lane's drawing mirrored. The off-ramp (8) by its angle (a left off-ramp in right-hand traffic is now on the left too)
- A cluster or HUD refusing more than 3 new-picture calls, more than it took: the old pictures for that session
- A lane kind with no drawing: that lane a plain grey straight one (before, no lanes at all)
- One log line: "v1.3: new pictures" or "v1.3: old pictures: <why>", and the box with how it was chosen
- The log keeps to half the free space ("rghook: v1.3: log limited to ... KB"); with room enough, as before
- New switch hud_art 0: the old pictures (for comparing)

**Menu**
- HUD effects renamed Debug logs (it holds CarPlay debug log and HUD debug log)

**The camera warning on a car without HUD copies**
- A car drawing on one terminal only (a 6WA, a MINI, a 6WB without its HUD) holds the whole CarPlay drawing during the warning and draws it again after it (as up to v1.0). A 6WB with its HUD holds only the HUD copies, as before
- Untried on a 6WA: only where its navigation answers the distance bar (227) (the MINI F54 has none). Log: "v1.3: no HUD copies here: the whole CarPlay drawing waits ..."

**Removed switches** (a file left is ignored, with a log line)
- hud_fill, hud_blink: effects removed from the menu, which kept the new pictures off; hud_colour, their colour, is not used
- hud_convex: the new pictures have concave shapes, so it kept them off

**ghackt 1.5.1**
- Outline width default 6 -> 3, the old lane strip's arrows at most 26 -> 30 wide; on a 6WB the new pictures have no outlines, so only the old pictures change
- Installer version 1.5.1

**Docs**
- README: the upstream versions table, clusters without the new pictures (6WA, MINI, a 6WB drawn the 6WA way, more than 8 lanes) and the command to check, the removed switches

</details>

## v1.2 (2026-11-29)

**In short: the lanes are drawn right under the arrow, so they show on both the cluster and the HUD.**

- The cluster's bottom lane row fades into its background at the top, and the HUD's lane row never shows at all, so the lanes moved into the arrow's picture (arrow on top, lanes below).
- **Restart CarPlay** is back in the menu (restarts CarPlay after a setting change).

![v1.2 the cluster and HUD by lane count](docs/design/v1.2-lanes-in-picture.png)

<details><summary>Details (settings and development)</summary>

**Lane guidance inside the picture**
- On the cluster and the HUD the lanes are drawn inside the turn picture box (cells 31/32), under the arrow. The cluster's lane row (cells 35/36) fades into the background gradient at its top, and the HUD's lane row never shows
- The arrow keeps its size and place with or without lanes (2/3 of the box height: 105 on the cluster, 48 on the HUD). Switch hud_art_big 1: the whole box when there are no lanes
- The lanes at the bottom of the cell, across its whole width. One lane is 44 on the cluster and 22 on the HUD up to 5 lanes, smaller from 6 (8 lanes: 27 and 15)
- Switch hud_lane_row 1: the cluster's lanes in its lane row as before (the HUD's stay in its picture). The v1.1 pictures either way (v1.1 fell back to the v1.0 pictures with 0)
- The new pictures need a 6WB cluster and right-hand traffic (no outline condition any more)

**Menu**
- Restart CarPlay back in the HUD-only menu (under Car and HUD type)

**Test commands** (/dev/shmem/carplaymenu-hudcmd; a line "@2" before them: the HUD)
- clear: empties every cell that answered a size (cells 1..63 if map1 was not run): to remove test drawings
- clear 35 36: those cells only (decimal): to find which cells the stock navigation uses

**Switches**
- Removed: hud_lane_swap, hud_lane_box_1, hud_lane_box_2, hud_outline (filled only for good), hud_log_all (always detailed), hud_log_after, hud_log_lines (hud_log_mb does it)
- Switch removed, behaviour kept: hud_panel_fix (the HUD panel hidden and shown again after a warning), hud_hide_marker (the stock position marker hidden)
- hud_lane_row default 1 -> 0; new hud_art_big

</details>

## v1.1 (2026-11-29)

**In short: during a speed-camera warning the cluster keeps showing CarPlay, and the arrows and lanes are redrawn in Naver Map's style.**

- During a camera warning the cluster keeps the CarPlay arrow, distance and street; only the HUD gives way to the warning.
- After a warning CarPlay's directions come back sooner and more reliably.
- The 54 turn pictures and 35 lane arrows are redrawn after Naver Map's proportions (left old, right new).

![turn pictures compared](docs/design/compare-turn-by-turn-v1.0-v1.1.png)

![lane arrows compared](docs/design/compare-lanes-v1.0-v1.1.png)

- The menu now only turns the logs on and off.

<details><summary>Details (settings and development)</summary>

**Speed camera warning**
- During the warning only the HUD yields to the stock navigation; the cluster keeps updating the CarPlay picture, distance and street (on the cluster the camera distance may alternate with ours)
- Coming back after the bar reaches 0: drawn when the stock nav's texts have been quiet for 3 s or the car has gone 100 m by CarPlay's distance, whichever comes first (still at most 20 s). Distance rule: switch hud_tail_move (m, 0 = off)
- Safety net: 5 s after coming back, the whole picture and the texts are drawn once more and the HUD panel is shown again. Switch hud_bar_again (s, 0 = off)

**Pictures** (redrawn after Naver Map's arrow proportions; left group v1.0, right group v1.1)
- 54 turn pictures: one shaft width and head size, rounded corners, roundabouts with the exit number inside the ring

- 35 lane arrows: the way to take bold and white, the others grey; combined arrows (U-turn + left etc.) as one drawing

- The pictures are kept in 1/16 units and mapped to the cluster's 158 px box pixel by pixel (before: rounded to 100 units, off by up to 1.6 px). The new pictures are used on a 6WB with hud_box_1 and the lane row, right-hand traffic, effects (fill / blink) and outlines off; otherwise the old ones
- Full drafts: [turn pictures 0..53](docs/design/turn-by-turn-v1.1-draft.png), [35 lane arrows](docs/design/lanes-v1.1-draft.png)
- What the plugin code actually sends (drawn in the test harness on a computer): [full sheet](docs/design/v1.1-output.png)

**Log**
- Two earlier logs kept: /var/iap/rghook.log.1 and rghook.log.2
- Detailed lines carry every byte sent and received (cut at 64 bytes before)
- At most 20 MB per session (switch hud_log_mb, 1..200); past that one "log full" line and nothing more

**Menu**
- HUD effects: only CarPlay debug log (debug_log) and HUD debug log. Fill, blink, effect colour and Restart CarPlay left the HUD-only menu

**Test commands** (one per line in /dev/shmem/carplaymenu-hudcmd; a line "@2" before them: the HUD)
- map1: asks cells 0x01..0x3f for their size; the answers go to the log
- map2: every cell that answered gets a frame and a square whose place tells the cell
- colors: fill colours 0..31, 8 a row, 4 rows

</details>

## v1.0 (2026-11-28)

**In short: less mixing of the built-in navigation's text and CarPlay's directions after a camera warning.**

- After a warning the build waits until the built-in navigation stops writing, then redraws CarPlay's directions at once.
- A warning that disappears halfway now ends after about 150 m (before, CarPlay stayed paused for a minute or two).
- The arrows are filled without outlines.

<details><summary>Details (settings and development)</summary>

- No immediate redraw after the bar reaches 0: waits until the nav text has been quiet for 3 s, draws once, then restores the panel 0.8 s later (max 20 s. v0.9 redrew right after 0 and got mixed with the nav's 10 m countdown)
- Fixed nav text detection ("last BMW text -1" in the v0.9 log): during a warning, all text replies are treated as the nav's
- Warning cancelled without the bar reaching 0: if CarPlay distance shows 150 m travelled with no bar reply, the warning ends (kept while standing still). Switch hud_bar_move (m, 0 = off). v0.9 stayed frozen for 60-110 s in this case
- Fill only, no outline (arrows and lane row). Switch hud_outline 1 = outline as before
- The nav's car-position marker (cell 37, 0x25) is hidden when our picture is shown. Switch hud_hide_marker 0 = don't hide
- Non-82 logging limited to the 52, e0 and ab blocks (hud_log_other 2 = all, 0 = off)
- Test switch hud_lane_swap 1: draws lanes alternately into cells 35/36 (0x23/0x24) and shows them with a page swap (20E) (HUD lane test, default 0)

</details>

## v0.9 (2026-11-28)

**In short: during a camera warning the street line also stays with the warning ("30 km/h", ...), and a first try at the HUD staying empty after a warning.**

- The lanes go to the cluster's bottom lane row instead of under the arrow, and the arrow is bigger.
- More detailed logs for finding problems.

<details><summary>Details (settings and development)</summary>

- The street-name field is also left alone during a warning: the stock nav's "30 km/h speeding warning" stays (text started just before the warning is blocked too)
- HUD panel restore after a warning: 0.8 s after the redraw that follows the nav text going quiet, on the HUD (82/02) switch hud_panel_fix 1 (default) hides then shows the panel, 2 imitates the nav's c07, 0 does nothing
- Detailed log always (hud_log_all 0 = camera sections only), default line count 100000
- For investigation: the full address book (registry table) at start, plus function messages other than 82 (up to 30000 lines; hud_log_other 0 = off)
- When CarPlay reconnects, the previous log is kept as /var/iap/rghook.log.1 (rghook.c)
- Lanes are drawn in the 6WB lane row (cell 35, 0x23) instead of under the arrow. The arrow is not shrunk and stays large. Lanes spread across the whole row width (each lane max 34 wide, 36 high: same layout as the F35 6WB patch, based on the measured 283 x 40). The cell size is queried from the cluster/HUD (C04) and the drawing fits inside it. Switch hud_lane_row 0 = old behaviour; hud_lane_box_1 / hud_lane_box_2 "x0 y0 x1 y1" set the position directly (cluster / HUD)

</details>

## v0.8 (2026-11-27)

**In short: a fix attempt for the HUD looking empty after a camera warning: CarPlay is drawn once more when the built-in navigation goes quiet.**

<details><summary>Details (settings and development)</summary>

- Fix for the HUD going blank after the bar reaches 0 (v0.7 log: the redraw right after 0 did not show on the HUD, and the stock nav kept writing HUD text for 4-6 s after 0)
- Redraw right after 0 is kept (cluster)
- When the stock nav's HUD text writes go quiet for 3 s, everything is drawn once more (switch hud_bar_quiet, 1-30 s); even if it keeps writing, it is drawn at most 20 s after 0 (switch hud_bar_quiet_max, 5-120 s)
- Log: "BMW texts quiet ... ms after the bar's 0 ... drawn once more" line
- c07 (show panel) not added yet: to be tested next if the HUD is still blank

</details>

## v0.7 (2026-11-27)

**In short: nothing visible changed; more logging for finding problems.**

<details><summary>Details (settings and development)</summary>

- Same behaviour as v0.6; logging only (to find why the arrow stayed invisible for a while after 0 m)
- Every line starts with a timestamp (seconds.milliseconds since head-unit start)
- For every call sent, which display it went to (out 82/00 cluster; the out 82/02 HUD copy is logged too)
- For every reply, which display it came from (82/00, 82/02)
- One line whenever the visible picture page (31 or 32) changes ("picture shown on ... now", and who requested it)
- Detailed lines only from the start of a camera warning until 120 s after it ends (switch hud_log_after, 10-600 s); the first 300 lines after start-up stay as before
- The 3000-line limit for detailed lines can be changed with switch hud_log_lines (1000-100000)
- The warning start line includes the first bar value (m)

</details>

## v0.6 (2026-11-27)

**In short: a new direction (a right turn, say) during a camera warning no longer covers the warning at once.**

- While the same camera's warning goes on it stays up; the new direction is drawn when the warning is really over.

<details><summary>Details (settings and development)</summary>

- Camera warning takes priority (commute log: bar 225, 200 at a camera right after a right turn -> right turn -> a new CarPlay maneuver released the hold and the arrow covered the camera picture -> the same camera's bar continued 150..0)
- A new CarPlay maneuver during a warning no longer releases the hold at once. It waits up to 60 s for bar signals: if the bar continues, it is treated as the same camera and kept; if no bar comes within 60 s, the new maneuver is drawn then
- Wait time switch hud_bar_turn (5-600 s)
- Log: added "new CarPlay maneuver ... waiting" and "bar went on ... ms after a new CarPlay maneuver" lines

</details>

## v0.5 (2026-11-27)

**In short: a camera warning no longer disappears under the CarPlay arrow while the car waits at a light.**

- A warning ends only past the camera (distance 0), with a new direction, or at the route's end.

<details><summary>Details (settings and development)</summary>

- Only the hold logic changed from v0.4 (drive-home log: 4 of 11 warnings were released by "no bar signal for 10 s". While stopped there is no bar signal, and the stock nav draws the camera picture only once at the start, so once CarPlay's picture covers it, it does not come back)
- The hold no longer times out: it is released when the bar reaches 0, a new CarPlay maneuver arrives, or the route ends
- Safety timeout default 300 s (switch hud_bar_hold, 3-1800 s)
- Added "the route is over" as an end reason in the log; start line is "personal build v0.5"

</details>

## v0.4 (2026-11-27)

**In short: during a camera warning a change of road (a left turn, say) shows the new direction at once, and the reason a warning ended is logged.**

<details><summary>Details (settings and development)</summary>

- v0.3 plus the three changes below
- The log now records why a warning ended (bar reached 0 / new CarPlay maneuver / no bar signal within the hold time), the last bar value, the number of bar signals, the longest gap between signals, and the total warning time
- If the CarPlay maneuver number or type changes during a warning (e.g. the route changes after a left turn), the hold is released at once and the new maneuver is drawn (a change in lane info alone is not treated as a new maneuver)
- The hold time (default 10 s) can be changed with the switch file hud_bar_hold (3-60 s, applied on the next CarPlay connection)
- Every time the HUD starts, a "personal build v0.4" line is written to /var/iap/rghook.log (independent of the debug-log setting in the source; first checked in the car with this version)

</details>

## v0.3 (2026-11-27)

**In short: the first release. During a speed-camera warning CarPlay's directions pause, and are drawn again when it is over.**

Upstream let the warning and CarPlay overwrite each other on the HUD, so the distance flipped between the two.

<details><summary>Details (settings and development)</summary>

- During a speed camera warning, CarPlay's distance texts and picture are not written (based on the stock nav's distance bar); when it is over, everything is drawn again
- Debug log 600 -> 3000 lines; a "personal build v0.3" line when the debug log is on
- Source on the branch release-v0.3 (main history starts at v0.4)

</details>

## v0.2 (no release file)

- (not installed) only the texts held during the warning

## v0.1 (no release file)

- (not installed) first draft
