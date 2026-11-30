# Changelog

Korean: [CHANGELOG.md](CHANGELOG.md)

Base: ghackt / st1ng **nbtevo-carplay-advanced 1.5.0**, with **1.5.1** in since v1.3 (README: [upstream versions](README.md#english)). Earlier history: [docs/upstream/CHANGELOG-1.5.0.md](docs/upstream/CHANGELOG-1.5.0.md).

Tested on: BMW F33 LCI, EVO iDrive 6, 6WB cluster + windscreen HUD, Korea, Naver Map.

## v1.4 (2026-11-30)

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

## v1.3 (2026-11-30)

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

## v1.2 (2026-11-29)

**Lane guidance inside the picture**
- On the cluster and the HUD the lanes are drawn inside the turn picture box (cells 31/32), under the arrow. The cluster's lane row (cells 35/36) fades into the background gradient at its top, and the HUD's lane row never shows
- The arrow keeps its size and place with or without lanes (2/3 of the box height: 105 on the cluster, 48 on the HUD). Switch hud_art_big 1: the whole box when there are no lanes
- The lanes at the bottom of the cell, across its whole width. One lane is 44 on the cluster and 22 on the HUD up to 5 lanes, smaller from 6 (8 lanes: 27 and 15)
- Switch hud_lane_row 1: the cluster's lanes in its lane row as before (the HUD's stay in its picture). The v1.1 pictures either way (v1.1 fell back to the v1.0 pictures with 0)
- The new pictures need a 6WB cluster and right-hand traffic (no outline condition any more)

  ![v1.2 cluster and HUD by number of lanes](docs/design/v1.2-lanes-in-picture.png)

**Menu**
- Restart CarPlay back in the HUD-only menu (under Car and HUD type)

**Test commands** (/dev/shmem/carplaymenu-hudcmd; a line "@2" before them: the HUD)
- clear: empties every cell that answered a size (cells 1..63 if map1 was not run): to remove test drawings
- clear 35 36: those cells only (decimal): to find which cells the stock navigation uses

**Switches**
- Removed: hud_lane_swap, hud_lane_box_1, hud_lane_box_2, hud_outline (filled only for good), hud_log_all (always detailed), hud_log_after, hud_log_lines (hud_log_mb does it)
- Switch removed, behaviour kept: hud_panel_fix (the HUD panel hidden and shown again after a warning), hud_hide_marker (the stock position marker hidden)
- hud_lane_row default 1 -> 0; new hud_art_big

## v1.1 (2026-11-29)

**Speed camera warning**
- During the warning only the HUD yields to the stock navigation; the cluster keeps updating the CarPlay picture, distance and street (on the cluster the camera distance may alternate with ours)
- Coming back after the bar reaches 0: drawn when the stock nav's texts have been quiet for 3 s or the car has gone 100 m by CarPlay's distance, whichever comes first (still at most 20 s). Distance rule: switch hud_tail_move (m, 0 = off)
- Safety net: 5 s after coming back, the whole picture and the texts are drawn once more and the HUD panel is shown again. Switch hud_bar_again (s, 0 = off)

**Pictures** (redrawn after Naver Map's arrow proportions; left group v1.0, right group v1.1)
- 54 turn pictures: one shaft width and head size, rounded corners, roundabouts with the exit number inside the ring

  ![turn pictures compared](docs/design/compare-turn-by-turn-v1.0-v1.1.png)

- 35 lane arrows: the way to take bold and white, the others grey; combined arrows (U-turn + left etc.) as one drawing

  ![lane arrows compared](docs/design/compare-lanes-v1.0-v1.1.png)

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

## v1.0 (2026-11-28)

- No immediate redraw after the bar reaches 0: waits until the nav text has been quiet for 3 s, draws once, then restores the panel 0.8 s later (max 20 s. v0.9 redrew right after 0 and got mixed with the nav's 10 m countdown)
- Fixed nav text detection ("last BMW text -1" in the v0.9 log): during a warning, all text replies are treated as the nav's
- Warning cancelled without the bar reaching 0: if CarPlay distance shows 150 m travelled with no bar reply, the warning ends (kept while standing still). Switch hud_bar_move (m, 0 = off). v0.9 stayed frozen for 60-110 s in this case
- Fill only, no outline (arrows and lane row). Switch hud_outline 1 = outline as before
- The nav's car-position marker (cell 37, 0x25) is hidden when our picture is shown. Switch hud_hide_marker 0 = don't hide
- Non-82 logging limited to the 52, e0 and ab blocks (hud_log_other 2 = all, 0 = off)
- Test switch hud_lane_swap 1: draws lanes alternately into cells 35/36 (0x23/0x24) and shows them with a page swap (20E) (HUD lane test, default 0)

## v0.9 (2026-11-28)

- The street-name field is also left alone during a warning: the stock nav's "30 km/h speeding warning" stays (text started just before the warning is blocked too)
- HUD panel restore after a warning: 0.8 s after the redraw that follows the nav text going quiet, on the HUD (82/02) switch hud_panel_fix 1 (default) hides then shows the panel, 2 imitates the nav's c07, 0 does nothing
- Detailed log always (hud_log_all 0 = camera sections only), default line count 100000
- For investigation: the full address book (registry table) at start, plus function messages other than 82 (up to 30000 lines; hud_log_other 0 = off)
- When CarPlay reconnects, the previous log is kept as /var/iap/rghook.log.1 (rghook.c)
- Lanes are drawn in the 6WB lane row (cell 35, 0x23) instead of under the arrow. The arrow is not shrunk and stays large. Lanes spread across the whole row width (each lane max 34 wide, 36 high: same layout as the F35 6WB patch, based on the measured 283 x 40). The cell size is queried from the cluster/HUD (C04) and the drawing fits inside it. Switch hud_lane_row 0 = old behaviour; hud_lane_box_1 / hud_lane_box_2 "x0 y0 x1 y1" set the position directly (cluster / HUD)

## v0.8 (2026-11-27)

- Fix for the HUD going blank after the bar reaches 0 (v0.7 log: the redraw right after 0 did not show on the HUD, and the stock nav kept writing HUD text for 4-6 s after 0)
- Redraw right after 0 is kept (cluster)
- When the stock nav's HUD text writes go quiet for 3 s, everything is drawn once more (switch hud_bar_quiet, 1-30 s); even if it keeps writing, it is drawn at most 20 s after 0 (switch hud_bar_quiet_max, 5-120 s)
- Log: "BMW texts quiet ... ms after the bar's 0 ... drawn once more" line
- c07 (show panel) not added yet: to be tested next if the HUD is still blank

## v0.7 (2026-11-27)

- Same behaviour as v0.6; logging only (to find why the arrow stayed invisible for a while after 0 m)
- Every line starts with a timestamp (seconds.milliseconds since head-unit start)
- For every call sent, which display it went to (out 82/00 cluster; the out 82/02 HUD copy is logged too)
- For every reply, which display it came from (82/00, 82/02)
- One line whenever the visible picture page (31 or 32) changes ("picture shown on ... now", and who requested it)
- Detailed lines only from the start of a camera warning until 120 s after it ends (switch hud_log_after, 10-600 s); the first 300 lines after start-up stay as before
- The 3000-line limit for detailed lines can be changed with switch hud_log_lines (1000-100000)
- The warning start line includes the first bar value (m)

## v0.6 (2026-11-27)

- Camera warning takes priority (commute log: bar 225, 200 at a camera right after a right turn -> right turn -> a new CarPlay maneuver released the hold and the arrow covered the camera picture -> the same camera's bar continued 150..0)
- A new CarPlay maneuver during a warning no longer releases the hold at once. It waits up to 60 s for bar signals: if the bar continues, it is treated as the same camera and kept; if no bar comes within 60 s, the new maneuver is drawn then
- Wait time switch hud_bar_turn (5-600 s)
- Log: added "new CarPlay maneuver ... waiting" and "bar went on ... ms after a new CarPlay maneuver" lines

## v0.5 (2026-11-27)

- Only the hold logic changed from v0.4 (drive-home log: 4 of 11 warnings were released by "no bar signal for 10 s". While stopped there is no bar signal, and the stock nav draws the camera picture only once at the start, so once CarPlay's picture covers it, it does not come back)
- The hold no longer times out: it is released when the bar reaches 0, a new CarPlay maneuver arrives, or the route ends
- Safety timeout default 300 s (switch hud_bar_hold, 3-1800 s)
- Added "the route is over" as an end reason in the log; start line is "personal build v0.5"

## v0.4 (2026-11-27)

- v0.3 plus the three changes below
- The log now records why a warning ended (bar reached 0 / new CarPlay maneuver / no bar signal within the hold time), the last bar value, the number of bar signals, the longest gap between signals, and the total warning time
- If the CarPlay maneuver number or type changes during a warning (e.g. the route changes after a left turn), the hold is released at once and the new maneuver is drawn (a change in lane info alone is not treated as a new maneuver)
- The hold time (default 10 s) can be changed with the switch file hud_bar_hold (3-60 s, applied on the next CarPlay connection)
- Every time the HUD starts, a "personal build v0.4" line is written to /var/iap/rghook.log (independent of the debug-log setting in the source; first checked in the car with this version)

## v0.3 (2026-11-27)

- During a speed camera warning, CarPlay's distance texts and picture are not written (based on the stock nav's distance bar); when it is over, everything is drawn again
- Debug log 600 -> 3000 lines; a "personal build v0.3" line when the debug log is on
- Source on the branch release-v0.3 (main history starts at v0.4)

## v0.2 (no release file)

- (not installed) only the texts held during the warning

## v0.1 (no release file)

- (not installed) first draft
