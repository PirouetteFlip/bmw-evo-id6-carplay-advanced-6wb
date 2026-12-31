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

The maker's test car: BMW F33 LCI, iDrive 6, 6WB cluster + windscreen HUD, Korea, Naver Map. Other cars are fixed from what their owners report.

## v3.0 (2026-12-31)

A tidier menu, the gear on the HUD, and fixes for 6WA cars. This release is published before it has been tried in the maker's car. Please report anything odd in the [issues](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues). If it gives you trouble, v2.9 is fine to keep.

- **The gear can be shown on the HUD. (beta)** P R N D and the gear number to the right of the stock speed (R in orange); after a change of the driving mode, one letter (S, S+, C, E) for 5 s. Off at first. While it shows, the compass and the lanes make room for it. It is on the 6WA HUD too (not yet checked in a 6WA car).
- **S and M can be chosen too.** For these the head unit asks the car through its diagnosis channel (read only). Another program that reads car values the same way, such as a boost gauge, may then not show them. S and M are confirmed on one car only (F33 LCI, 8-speed automatic).
- **"Arrival time", "Gear on the HUD" and "HUD night colour" (6WA) are in Setup under "Display".**
- **The HUD night colour of a 6WA can be chosen.** White at first, as BMW draws it, or orange.
- **On 6WA and 6WB the HUD and the cluster can be switched off separately** on the car type's page. ([issue #24](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/24))
- **"Extended bitmap" is now "Bitmap".** The separate small bitmap is gone from the menu; a HUD that does not take the large picture still gets the small one by itself.
- **Clipped arrows on the 6WA HUD are fixed.** ([issue #25](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/25), [#27](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/27))
- **The 6WA HUD's colour picture is sent in a new way so that it changes faster,** and it keeps out of the way of the speed-camera picture during a warning. ([issue #18](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/18))
- **No pictures stay on the HUD or cluster after CarPlay disconnects.**
- **The guidance is drawn again when the cluster comes back after disappearing.**
- **The distance beside the arrow no longer moves around.**
- **CarPlay Home opens sooner.**
- **USB update waits for the stick and does not install half-copied files.**
- **Street names in a script the car cannot show (such as Cyrillic) give English texts; mile guidance shows miles.**

Not checked in a 6WA car: the gear, the night colour, the clipped-arrow fix, the faster picture, the warning handling, the separate HUD / cluster switches. Idea for the gear: Wide View by 서울ll뭐햅 (used with permission; no code taken). The 6WA picture transfer follows results shared by sgh430. Thank you.

---

### Notice: no more MINI and G series support

After v3.0 there will be no more development or support for MINI and G series cars.

- **MINI:** the **[MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer) by 서울ll뭐햅** is much better; please use it.
- **G series:** there are better builds for these cars; please use one of them. I have no repository to recommend yet and will announce it once I have.

## v2.9 (2026-12-26)

The controller's touchpad works in CarPlay, CarPlay Home opens more surely, and Setup is easier to read. The guidance screens are v2.7's.

- **The touchpad moves around in CarPlay.** On a car with iDrive 6, swipe on the controller to move and tap to select. It is off at first: switch it on in Setup > **Touchpad** and restart the head unit. ([issue #16](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/16))
- **The touchpad's sensitivity has three levels.** Selecting by a tap can be switched off by itself.
- **CarPlay Home no longer stops at the map now and then.** A map that is slow to come is waited for.
- **CarPlay Home pressed again quickly no longer stays on its "Opening ..." page.**
- **The map's bright frame no longer stays on CarPlay's home screen.** Once it is open the cursor moves one step to the left.
- **The arrow without a route points to the north now.** The tape below still shows where the car is heading. To have the arrow show the car's heading as before, choose "The car's heading" in Setup > **Compass (off navi)**.
- **The song title: Off / Title only / Title - artist.** At first it is Title - artist, as before. If you had switched it off, it stays off. ([issue #20](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/20))
- **The car types are called "BMW 6WA" and "BMW 6WB" now.** The two 6WB rows are one, and a HUD is found by itself. The car type you chose stays.
- **Setup shows only the rows for the chosen car type.** If a row is missing, check the car type first.
- **Setup's rows have a new order.** The car type, the HUD and the touchpad come first; what shows on the screens is under "Display".
- **The arrival time's row moved into the page of the HUD picture.** It shows only with a bitmap chosen.

## v2.7 (2026-12-25)

The colour picture on cars with a 6WA cluster and a HUD is no longer garbled. On a 6WB the screens are v2.6's.

- **The colour bitmap on the HUD of cars with a 6WA cluster no longer shows as stripes. (beta)** If you have v2.6 on a 6WA car, please update.
- **The 6WA's "Original arrows" are larger.** On the HUD the arrow is about twice as large, with the lanes in a row of their own under it. If the colour bitmap does not look right, choose them in Setup > **6WA cluster + HUD**.
- **With "Original arrows" the lanes keep changing during a speed-camera warning.** (6WA + HUD)
- A 6WA without a HUD is as before.
- **MINI: the HUD's distance bar could stay after the turn. Fixed.**
- **sgh430 worked this out and checked it in an F30 (6WA + HUD) and shared it. Thank you.** ([issue #18](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/18))
- The maker's own car has a 6WB, so this version has not been seen in a 6WA car by the maker. If something does not look right, please open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues) with a photo.

## v2.6 (2026-12-24)

Cars with a 6WA cluster and a HUD get the colour picture too. On a 6WB the screens are v2.5's.

- **A full-colour picture on the HUD of cars with a 6WA cluster. (beta)** The turn, its distance and a distance bar, the turn after it or the time and distance left, and the lanes in one picture. Without a route: a compass and the drive's time.
- **It shows with the car type "BMW 6WA cluster" in the menu.** It is on from the start.
- **It has not been checked in a real car yet.** If it does not look right, choose **Original arrows** in Setup > **6WA cluster + HUD**: they are back within 5 s. If you drive a car with a 6WA cluster and a HUD, please tell how it looks in an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues).
- **Without a HUD, or with it switched off**, the original arrows show by themselves.
- **Setup has a folder for each kind of car.** "HUD guidance picture" is now **6WB cluster + HUD**, and **6WA cluster + HUD** is new below it. Your settings stay as they are.
- The picture format used on the 6WA follows what 서울ll뭐햅 found in a MINI and published. Thank you.

## v2.5 (2026-12-24)

A small bug-fix release on top of v2.4: no new screens or menu rows. The large changes are in v2.4 right below.

- **This plugin steps aside when the head unit keeps failing to start.** After three failed starts in a row it shows no directions and the car starts as stock. "Restart head unit" in the menu ends that. Until now cars with only the directions installed did not have this. (After the method in st1ng's build)
- **The HUD's distance bar no longer goes missing in the built-in speed-camera warning.**
- **A distance such as "325m" no longer shows as the street name.** Some navigation apps send one when the road has no name. (From the notes of 서울ll뭐햅)
- **The lower part of "yd" is no longer cut off.**
- **The first install is easier.** 서울ll뭐햅 made a [Windows installer](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/blob/main/docs/install/INSTALL.md#b-first-install-with-the-installer) for it: buttons instead of commands. Thank you.
- **For a MINI**, his [MINI Custom App Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer) is recommended.
- The README matches the current version again.

## v2.4 (2026-12-24)

The HUD's guidance picture is larger, with the distance and a bar in it. A row that opens CarPlay's home screen is new.

- **Choose the HUD's guidance picture out of three.** Setup > **HUD guidance picture**
  - **(beta) Extended bitmap** (the default): a large picture over all the room the HUD has. The distance and a distance bar are next to the arrow.
  - **Standard bitmap**: the picture up to v2.3.
  - **Polygon**: the cluster's pictures.
- **If it does not look right, choose "Standard bitmap".** A car that does not take the large picture goes to the standard one by itself. A car with the colour picture switched off in v2.3 stays on the polygons.
- **HUDs with a larger picture cell (F10 and others) use the whole cell.** ([issue #13](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/13))
- **The arrow turns green 150 m before the turn.** The same in the standard bitmap.
- **A "CarPlay Home" row in the media list.** It opens CarPlay's home screen. **Store it as a favourite on one of the BMW's number buttons: one press then opens it, which is very convenient.** "CarPlay directions in HUD" has to be on.
- **Long street names no longer lose their first letters.** ([issue #16](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/16))
- **Where the ♬ before a song title showed as a wrong character, it is now ».** Cars that show Hangul keep the ♬.
- The gear in the menu row is smaller, like the built-in icons beside it.

## v2.3 (2026-12-21)

The HUD's full-colour guidance picture is on by default again.

- **The HUD picture no longer overlaps the HUD's own texts.** On some cars (mostly 2012–2014 F10, F06, F01) the HUD's picture cell is larger, and the HUD's own distance came over the arrow. Now the HUD is asked its cell size; in a larger cell the picture is scaled to fit, the distance is drawn in the picture under the arrow, and the HUD's own distance is emptied. ([issue #13](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues/13))
- **Dragonhaptic found and fixed this in an F10 LCI and shared it. Thank you.**
- **So the HUD picture is on by default again.** "(beta)" is gone from the menu. It is on after the update.
- **If it does not look right in your car**, switch off Setup > **HUD bitmap guidance**. The HUD goes back to the cluster's pictures.
- Cars whose picture cell is 184 x 89 (F33 LCI and others) look as before. A cell smaller than that uses the cluster's pictures by itself.

## v2.2 (2026-12-21)

Fixes for things found while using v2.1.

- **The menu row has a gear picture.** It is easier to find "CarPlay Advanced Settings" in the Media/Radio list. (issue #12) One more install file: `CarPlayMenu_ALL_Images.zip`
- **The distance to the next turn is shown as the iPhone sends it.** If the iPhone says "990 m", you see "990 m".
- **The old distance no longer stays when the turn changes.** The new turn's distance is shown first.
- **The distance keeps counting without GPS.** In a car park or tunnel it is counted from the car's speed. Reverse is not counted.
- **The HUD's far screen updates more often.** Every 0.5 s instead of every 5 s.
- **Driving time and distance count from when the head unit started.** They no longer go back to zero at the engine's idle stop.
- **Without a route, the arrow of the HUD colour picture (beta) points where the car is going.** It used to point north.
- **After "Copy logs to USB" only `COPY OK` is shown.** While copying you see the progress, like `COPY 5/14`.

## v2.1 (2026-12-19)

A small update that fixes v2.0's bugs.

**Without a route, the cluster shows an arrow of the way the car goes** (6WB; the polygon HUD the same)
- North stays up and the arrow points the way the car is heading. It was a compass card before.
- Why:
  1. North, east, south and west are already on the heading tape below.
  2. A compass points north, which made it harder to see which way the car is going.
  3. An arrow of the heading on a north-up picture, as on a north-up map, shows at a glance where the car is pointing.

**The HUD is polygons again by default (v1.9's look)**
- v2.0's full-colour HUD picture moved to **Setup > (beta) HUD bitmap guidance**, off at first. The HUD's cells differ from car to car and can overlap the built-in displays, so it stays a beta.
- If you used the full-colour picture in v2.0, switch this row on again after the update.
- The full-colour picture's accent (the arrow at the turn, the lanes to take, exit numbers) is **green** instead of sky blue.

**USB tasks show their progress**
- Copy logs to USB, Install update from USB and Restart head unit show their progress in English on the street line of the cluster and the HUD (e.g. COPY 5/14 12s, INSTALL 3/6 20s, INSTALL OK). The seconds count up, so you can see it has not stopped.
- The version already installed is not installed again (SAME VERSION); a higher or lower version installs as before.

**Fixed**
- TMAP: it sends "turn soon" even when the next turn is far, so the at-the-turn look showed kilometres ahead. Over 600 m it now counts as far.

**Thanks**
- **서울ll메이디치**: reported the TMAP problem.

<details><summary>Details</summary>

- Switch file: the full-colour picture is on only with `hud_bitmap_beta`. v2.0's `hud_bitmap_off` is no longer read.
- `plugin/usb.sh` writes its progress to `/dev/shmem/carplaymenu-usb.show`; the HUD side shows it on the street line. The installed version is kept in the `installed` file.

</details>

## v2.0 (2026-12-15)

The public build after v1.9, with everything of the test builds v1.9.01-v1.9.18.

![v2.0's directions on the cluster (left) and the HUD (right)](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/raw/main/docs/design/v2.0-cluster-hud.jpg)

**The HUD shows a full-colour picture, as the built-in navigation does** (6WB cluster + HUD)
- The turn arrow, the time and distance left (near the turn: the turn after it) and the lanes in one picture; the arrow turns sky blue right at the turn.
- When a route starts: the time and distance left; at the destination: the trip's time and distance.
- Without a route: an arrow pointing north, the drive's time and distance, a heading tape.
- On from the start; Setup > HUD bitmap guidance turns it off for the old look.

![The HUD's screens](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/raw/main/docs/design/v2.0-hud-screens.png)

**A cleaner heading tape.** The cluster and the HUD turn in whole 22.5-degree steps, at the same moment, so driving a little off north no longer leaves the tape off-centre.

**Fixed**
- During section control, the built-in warning and CarPlay's directions took turns
- A motorway junction's lanes stayed long after it

**More cars**
- **G series (Ethernet cluster)**: 대구ll오사방's work, made and tested on his G30: steadier and quicker lanes, no frozen arrow when the cluster rejects a route, and Naver Map's lanes no longer missing. Pick **BMW G series** as the car type.
- **6WA cluster**: with the car type **BMW 6WA cluster**, the time left, the departure line and the screen without a route (not tried on a 6WA yet).
- **MINI**: fixes from 서울ll뭐햅's (shinjy0720) MINI build, with his permission. For a MINI his build, [MINI-Custom-App-Installer](https://github.com/shinjy0720/MINI-Custom-App-Installer), is recommended.
- The car type "Automatic" is called **Other (automatic)** now; the setting stays as it was.

**Menu**
- In **Korean** when the head unit is set to Korean, with a description for each row; a Simplified Chinese menu too.
- An update installed from USB restarts the head unit by itself.

**Thank you**
- **대구ll오사방**: built and tested the G series support on his G30, many times over.
- **서울ll뭐햅** (shinjy0720): allowed his MINI build's fixes in.
- **울산ll푸른산**: showed how to draw in the HUD's lane cell.
- The cafe members who sent logs and photos (4딸라, the G30 and G32 owners), and the GitHub issue authors who sent the Chinese words.
- st1ng, ghackt, bugfinderx, NBT-AAD (nanaisu), JayJay3071 and Mapbox, whose work all this stands on.

<details><summary>Details</summary>

- New in this build (after v1.9.18): the 16-step tape and the cluster's choice (`hudbg.h bgHdg16` -> `cmpPick`), the tape's look (`bgTape`: N E S W, long bars 3 x 20 / short 3 x 12 px, 1 px a degree, +-140 degrees, a letter the edge cuts left out; colours `cLong`, `cShort`, N 255,25,25), pictures made smaller (`cvShrink`: in each row a pixel within 8 of the one before in each of RGBA merged into it, edge alpha in 8 levels), the right column (divider 91..93, two lines left-aligned at x 102, the near stage and the exit number centred on x 139, the big arrow at x 29, `bgNoTenths`), the arrival picture's key (`bgArrKey`: it went twice), "arrived" by language (`hud.h langSeen` / `langArrived`, `hud_lang`), the menu's zh-CN / zh files (`texts.py ZH`), the installer's one-off st1ng clean-up out.
- G series: 대구ll오사방's G30 port (from v1.9.03) merged three-way (`rghook.c`, `kombi.h`, `rgkombi.cpp`, `rgview.h`). FR-01 only for the Type40 idx3 0x26 rejection (`frIntercept`), every other rejection v1.9.09's `rejected()`. IC-01, IC-02 and HW-01 for TMAP alone, LP-08 and FR-01 for every G car. `build.sh` builds with `-DG30_CC`: a `g30_cc_profile` file gives the values (checked, else the defaults), none: `rgview.h cc_default`. Naver's lanes: a lane reference changed within 1 s before a maneuver change under the same maneuver is the new maneuver's (`kl.pre_*`, not TMAP). His 7 tests are in (`tests/test_cc_live.py` and others).
- Each test build's details: v1.9.01-v1.9.18 below.
- The owner's Tests folder: Test: picture swap (without emptying the cell / without waiting for it / as now), Test: sample screens (the README's screens for photos, 2 minutes).

</details>

## v1.9.18 (2026-12-14, test build)

- **The HUD picture's text bigger and bolder.** The labels (DRIVE TIME, ARRIVAL, THEN, ...), too small and thin to read on the real HUD, are gone; the numbers are bigger, in the bolder Inter Display ExtraBold.
  - Far from the turn: **time left / distance left** on the right in two lines (digits 14 -> 21 px), left-aligned, centred on the divider.
  - Near the turn: the next arrow (30 -> 36 px) over the next distance, whose digits are the stock distance's height (16 px), so it does not read as the distance to the turn ahead.
  - The divider in the middle is thicker and brighter (1 -> 3 px).
- **Setup: "HUD: arrival time instead of time left".** The default is the time left.
- **No time left before the street name** (cluster and HUD). Setup's "Time left before street name" row is gone (the new option takes its place).
- **The departure screen changed.** The street line no longer shows "0:12 · 3.2km 남음" and the destination in turn: it shows the destination. The HUD picture shows **the start icon | time left, distance left** until the GPS is found; with the GPS already there, **the turn | time left, distance left** for 10 s.
- **A new arrival screen.** At the destination the HUD picture shows **the arrival icon | the trip's time and distance** (since the guidance started) for 30 s. A guidance cancelled on the way shows none; a new guidance during it shows at once. The cluster keeps its flag and "목적지 도착" for 5 s.
- **Without a route, a new HUD layout.** On the left **an arrow pointing to the north**, on the right the drive time over the drive distance (no tenths from 10 km), and the **compass tape** where the lanes go. The tape now has 16 points like the cluster's, N E S W large between the ticks, and the blue pointer and the divider on one line.
- **HUD bitmap guidance on by default.** The "HUD night colours" folder is gone; the night colours are orange and sky blue.
- **No more overlap with a camera warning.** A warning that begins during the 1-2 s a picture takes to go in keeps it from showing; it is drawn again after the warning. During a warning ours is only hidden, not emptied.
- **The Tests folder is gone.** The tests in the car are done.

<details><summary>Details</summary>

- Glyphs and pieces: `tools/art/bm16.py` -> `src/hudbm16.h`. Digits 28 / 22 / 36 / 11 px, units 13 / 11 px (the numbers' colour), each digit its own advance (tabular before). The label pieces (`kWord`) are gone. Compass letters 23 / 17 px as pieces put by their centre, the pointer 13 x 8. The next arrow and the small roundabouts at 36 px (`kArrowPx {60, 36}`). The north mark (`kNeedle`): a navigation arrow (tip (0,-27), back corners (+-17,22), notch (0,13)), the tip rounded 2 px and the back corners 3 px, 32 directions. Data 73,858 -> 90,651 bytes.
- Screens (`src/hudbg.h`): `bgTwoLines` (two 28 px lines, baselines 27 / 55, the block centred on x 141 / 139 without a route), `bgRouteCv(g, stage, dep)`: departing (`bgDeparting`: the start marker, index 0xfffd, or `kDepartMs` from `g_departAt`) the time and distance left whatever the stage, arriving (index 0xfffe) the trip's time and distance, a roundabout's exit number 36 px centred. The time left by `minutesShown` (minutes rounded down), the arrival time (`bgEta`) with `hud_eta`. Without a route `bgOffCv`: the north mark at (46, 30), the two lines at x 139, the divider 91..93, `bgTape`: every 22.5 degrees, 1.4 px a degree, letters centred on row 77, ticks 3 x 16, the pointer on row 59. Two palettes, day and night (`cLine` 165, `cUnit` = the numbers' colour, `cNorth` red).
- The trip: `bgTripTick` (starts at a route's first tick or a new `route_load_ms`; after a cancel the same `route_load_ms` goes on), `bgArriveStart` (the flag's first tick), `kBgArriveMs` 30 s, drawn first by `bgOffRoute` without a route. `drawClear` (the cluster's flag over) does not hide the HUD's picture during the arrival screen. A cancel (cleared without the flag) calls `bgTripEnd`.
- Camera overlap (the 2026-12-14 20:57 drive, 235 s): after its C05 `bgSend` checks `bgBusy()` (held, or the BMW navigation drawing within 5 s): not shown, `g_bgDirty`. `bgHide` only hides (the next picture empties its cell before it goes in).
- Street line: `timeFront`, `departTime`, `departText`, `kDepartSwapMs` out; `routeFirst` and the departure's 10 s use `g.dest`. `g_optTime` out, `g_optEta` new (`hud_eta`, present = the arrival time).
- Menu: row 230 / 231 is now "HUD: arrival time instead of time left" (`hud_eta`, texts 59 / 79); 470 / 471 `hud_bitmap_off` (present = off, on by default; `hud_bitmap` not read). The night colours' folder (480-513, texts 109-117) and `hud_night_col` out. `build.sh` no longer makes the Tests menus (`CarPlayMenu-tests.xml`, `-hud-tests.xml`); the test channel's words (`bmtest`, ...) stay.
- Tests: none new; test_hud_v1803 / v1906 / v1916_bitmap / test_menu_car_type changed for the new behaviour.

</details>

## v1.9.17 (2026-12-14, test build)

- **HUD bitmap guidance fixed.** In v1.9.16 the bitmap never showed, and with it on, CarPlay's sound could break up and the head unit's screen could go to "no signal". The pictures now go the way the test button sends them (the channel for large data).
  - Safeguard: a picture that is refused is not sent again at once but after 10 s; after 3 refusals in a row the bitmap is off for that connection and the HUD gets the usual pictures again.
- **Section control: the BMW warning and CarPlay's guidance no longer take turns.** A long warning (1 km or more left, a section control) stays a warning until the car has gone 300 m without a new bar value (100 m before). Found in a 6WA owner's log; the 6WB is the same.
- **Lanes passed no longer stay.** Lanes that went away in the middle of a long step (a junction on a motorway) were held till the step's end; now only lanes that go within 300 m of the turn are held.

<details><summary>Details</summary>

- The bitmap's cause: the guidance bitmap (`hudbg.h` `bgCall`) sent C05 with the drawing's type 0 (the control channel, about 200 bytes a call); the HUD refused each 6-15 KB picture with `0c 02` and each further part with `0c 01`, and the same picture went again each tick: about 20,000 refusals a minute filled the control channel. The test button (`bmPic`) sends type 1. C05 now goes as type 1 in one call, judged by C05's own answers (`g_c05Ack`/`g_c05Err`; before, any answer of the HUD counted). After a refusal 10 s (`kBgRetryMs`), 3 in a row (`kBgGiveUp`) turn it off for the connection (`g_bgGaveUp`; mm-ipod starts anew with the next). Log "v1.9.17 bitmap guidance: the picture was not taken (… refused 0c 02 …)". No guidance bitmap while a bitmap test runs (the same message buffer).
- Section control: `barGps`'s end by the distance since the bar's last value is 300 m (`kBarGoneLongCm`) when `g_barLast` ≥ 1000 m, else 100 m as before. The bar's 0 and turning off the road end it as before.
- Lane hold (1.5.5, upstream issue #49): `lanes_shown` no longer holds lanes that went away farther than `LANE_HOLD_NEAR` (300 m) from the maneuver (log "ended (far from the maneuver, …)"). Switch `lanes_no_hold` as before.

</details>

## v1.9.16 (2026-12-14, test build)

- **HUD bitmap guidance (new, switched on in the menu).** With Setup > **HUD bitmap guidance** the HUD shows the guidance as one full-colour picture (184 x 89). The cluster stays as it is.
  - Left (main screen): the turn's arrow, **sky blue just before the turn** (about 90 m).
  - Right (side screen): far from the turn the **arrival time (ARRIVAL) and the distance to go (DISTANCE)**; near it (about 600 m) **the turn after it (THEN)**; at a roundabout **the exit number (EXIT)**.
  - Bottom: the lanes as the app sends them: **recommended sky blue, can be taken white, not grey**, with a lane's other ways (straight + right ...). 7 and 8 lanes are drawn smaller so all fit.
  - Without a route: **DRIVE TIME and DISTANCE** of the drive and a **compass tape**. The HUD's distance text is empty then (the cluster keeps the driving time).
  - Night colours in Setup > **HUD night colours**: day colours dimmed / the stock look (orange and white) / **orange and sky blue (default)**; a change shows within 5 s.
  - During a speed camera warning or the BMW navigation's guidance the picture is hidden and drawn again after it.
- **Cluster lanes: a lane that can be taken is bright too.** With a recommended lane, the lanes that can be taken were dark; they are now as bright as the recommended one. Naver Map sends no "can be taken", so it looks the same there; it shows with apps that send three states (such as TMAP).
- Test button (the owner's Tests): only **Test: bitmap HUD (1 min)** is left: four ways to swap pictures (B1..B4, two different pictures in turn) and how far the distance's unit (m, km) comes into the picture cell (U). The cluster bitmap and headlights tests are done and gone.

<details><summary>Details</summary>

- On with the switch file `hud_bitmap` (present = on, off by default) and the car type 6WB + HUD (copies to the HUD). Then our picture cells (31/32) and lane cells (35/36) on the HUD are hidden, and `call()`'s copies and the lane-cell and compass loops send nothing of them to the HUD. Off: 44/45 and frame 38 hidden, polygons again.
- The picture: C05 (0x81) on cell 44/45 (frame 38, 0x26), put together on the head unit (`src/hudbg.h`) from the pieces of `tools/art/bm16.py` -> `src/hudbm16.h`: the turn pictures (the cluster's 158 px drawings made smaller to 60 and 30 px, smooth edges), 22 roundabouts, the 35 lane cells at 26 / 25 / 22 rows, Inter Display (OFL) digits, words, units and compass letters, the tape's pointer. Colours are put on at run time (day and three at night).
- Places: main screen x 31..90, rows 0..59 (x 0..30, rows 0..29 left empty for the distance's unit, v1.9.15 R1), a line at x 95, the side screen centred on x 141, the lanes in rows 63..88 (25 x 26 up to 6 lanes, 24 x 25 for 7, 21 x 22 for 8).
- Stages from `maneuver_state` (0x5201 field 2, which rghook already wrote): 0 / 1 far, 2 near, 3 now. Naver's logs: 2 from about 600 m (601..613), 3 from about 80..90 m. An app that never sent 2 or 3: 600 m / 90 m.
- Sending: only when what it shows changed (far: the arrival minute or the distance alone at most every 5 s), at most one a second without a route. RemoveAll on the hidden cell, its C05 (answered), frame 38 shown, the old cell hidden, 20E, the new one shown (no waiting: the B3 way).
- Frame 38 is shown again (its texts 41..43 emptied) with the next picture after a c07 to the HUD and after the HUD came back (guess: they may hide it).
- The drive's distance: the GPS speed summed (`g_odoCm`) from the ignition, kept over a CarPlay reconnection in `/dev/shmem/carplaymenu-odo`.
- The arrival time: the iPhone's eta (UTC) plus the car's time zone from its clock (`g_carTzMin`; none yet: Korean time).
- Menu: Setup rows "HUD bitmap guidance" (action 470, model 471, texts 107 / 108) and "> HUD night colours" (480 -> state 481, radio buttons 490..492 / models 493..495, texts 109..117), file `hud_night_col` 1..3 (none: 3); both menus (build.sh keep_states 481).
- Cluster lanes (`lcCluster`): the way to take of a lane with status 1 or 2 in colour 4. The HUD's polygon lanes (bitmap off): with a recommended lane, the lanes that can be taken bright too.
- Tests: `tests/test_hud_v1916_bitmap.py` (renamed from v1915): B1..B4 and U, the switch, each stage's picture (colours checked by pixel), the three night colours, no copies to the HUD, the screen without a route and the empty distance text, hidden during a warning, the cluster's lane brightness.

</details>

## v1.9.15 (2026-12-14, test build)

- **The directions come back when the HUD is switched off and on by its button.** Until now the arrow, lanes and distance stayed empty after the HUD came back until the next direction (found in v1.9.14's headlights test). Now everything is drawn again about 1.5 s after the HUD comes back. The signal was found from one off/on, so the headlights test (N6) checks it again.
- Bitmap tests fixed: the HUD's cells 44/45 show only while **frame 38** is shown, and v1.9.14's tests never showed it, so none of its bitmaps was seen. The HUD and headlights tests now show frame 38 first.
- Cluster test: cell 24's picture (the band at the top of the middle screen) stayed after it was hidden and covered the other cells' rulers; 24 is now last and every cell is emptied after its step.

<details><summary>Details</summary>

- The HUD's shown signal: 82/00 C01 status (to the HMI), first byte bit 0x40. In the 2026-12-14 13:00 log 3c 78 when it went off and 7c 78 when it came back, at no other time in any log. 0 -> 1 draws everything again 1.5 s later (`redrawSoon` and the texts again; `hudShownSeen`, `hudBackStep`). Not during a warning (drawn again after it).
- The headlights test's N6 logs whether it saw this signal.
- HUD and headlights bitmap tests: frame 38's texts 41-43 emptied and frame 38 shown at the start (hidden at the end).
- Cluster rulers in the order 44 39 33 29 35 48 24, RemoveAll on each cell after it.
- v1.9.14's zip logged "personal build v1.9.13": the version line was set after the build (the test code was v1.9.14's). Built again this time.
- Tests: tests/test_hud_v1915_bitmap.py (renamed from v1914; frame 38, the cluster's order, the HUD coming back).

</details>

## v1.9.14 (2026-12-14, test build)

- The Tests folder tidied: the three tests done (separators, type 0 vs 4, Force transmission type 4) out; one row a thing to film.
  - **Test: bitmap HUD (3 min)**: rulers in the HUD's cell 44 (the cell's size, the HUD's frame, larger), other cells (lane cell 35, 33, 29), which layer is on top and alpha, the **improved guidance** (colour arrow, lanes in choice 3) and the **improved compass** against the polygons of now, three ways to swap, the frame rate, 5 s at the end to see that nothing stays.
  - **Test: bitmap cluster (2 min)**: cells 33, 29, 35, 48, 50, and large rulers on seven cells (the size answered, 221 x 158, 412 x 329).
  - **Test: headlights (2 min)**: polygon and bitmap lanes side by side; the lights on and off and the HUD off and on by its button, as the street line asks. The bitmap turns to night colours with the night signal.
- Driving as v1.9.13.

<details><summary>Details</summary>

- Pieces: `tools/art/bm14.py` -> `src/hudbm14.h` (two arrows by day and night, four lane ways x three states by day and night, the compass card and tape for 8 headings, digits, the layer and alpha pictures, five lanes for cell 35). The head unit puts them together (`bmPut`) and codes them again (`cvCode`, `bmRuler`), byte for byte as the generator (tested).
- The layout in 44 is a guess (arrow x 24..95, lanes rows 72..88) until the rulers show it.
- Words `bmtest`, `bmtestk`, `bmtestn` (new row 460, model 461, text 105, description 106). Rows 221, 226, 216 out (the words txtest and septest stay on the test channel).
- The ruler's modulo by constants only (`rulMod50` / `rulMod10`): the compiler had turned a subtraction loop into a division helper call.
- Tests: tests/test_hud_v1914_bitmap.py (tests/test_hud_v1912_bitmap.py out).

</details>

## v1.9.13 (2026-12-14, test build)

- **Test: bitmap** split into two buttons, so one terminal is filmed at a time:
  - **Test: bitmap HUD (4 min)**: the HUD alone (cells, types, colours, arrows, swaps, together, sizes).
  - **Test: bitmap cluster (1 min)**: the cluster's cells alone.
- The rest as v1.9.12.

<details><summary>Details</summary>

- Words `bmtest` (HUD) and `bmtestk` (cluster, g_bmMode 1). The end clears and sums up the terminal tested only; the cluster's test sends no c07.
- Menu row 450 (model 451, text 103, description 104); row 440 the HUD alone (texts 69 and 102 changed).

</details>

## v1.9.12 (2026-12-14, test build)

- **Test: bitmap (5 min)** (the owner's Tests folder): pictures (C05, the 6WB's format 0x81) on the HUD's and the cluster's cells: which cells take them (31/32, 24/25, 44/45, 39/40, 19/20), how much has to be switched on for frame 38's cells to show, the time with types 0, 1 and 4, how many colours show, flashes when two cells swap, the size limit. The cluster: the cells only. The step's name in the street line, the results in the log. Parked, no route; film the HUD and the cluster.
- Driving as v1.9.11.

<details><summary>Details</summary>

- hud.h `bmThread` (word `bmtest`): a thread of its own, each call waited for. A route stops it and clears. At the end every cell cleared and hidden, frame 38 off, c07 "00 26 00 17 02" to the HUD, frame 23 on.
- Pictures: `tools/art/bm_test.py` -> `src/hudbmtest.h` (small, colour bands, arrow in the polygons' colours, in colour, left, smooth, half transparent). The coding follows clusterhud (st1ng, MIT; NOTICE).
- Long calls (up to one 56 KB block) go through `sendHuge`; every other call as before.
- Tests: tests/test_hud_v1912_bitmap.py.

</details>

## v1.9.11 (2026-12-13, test build)

- **MINI**: v1.9.10's drawing on a MINI's HUD goes by the car type "MINI" alone (as shinjy0720's MINI build): also when the picture buffer gives no size; only one that answers a size other than 120 x 72 keeps the old drawing. "MINI + HUD" as before.
- The rest as v1.9.10.

## v1.9.10 (2026-12-13, test build)

**In short: v1.9.09 with a MINI's HUD (a MINI with one display for the arrows) drawn as shinjy0720's MINI build draws it.**

- **MINI**: only with the menu's car type "MINI" and a picture buffer that answers 120 x 72 (the MINI HUD):
  - The turn pictures are this build's HUD pictures at its own pixels, in the middle of the picture cell.
  - The lanes go into the lane cells under it (9 / 10, 184 x 17), so the arrow keeps its size; the cell's top row stays empty (all 17 rows showed the tips faint in his car).
  - The distance bar (0x16) from 500 m.
  - Another client's text over our street or distance: the whole picture again once it has been quiet 4 s. The cluster's late copy of the answer to one of our texts is not taken for another client's.
  - Without a route: the compass (picture cell) and its tape (lane cells), the area, road and drive time (Setup > Display's two rows). The time left and the departure line stay 6WB / 6WA only.
  - "MINI + HUD" (a digital cluster and a HUD) and a MINI with another picture size: as before. Not tried on a MINI (his car-tested changes, with permission, written for this build's code).
  - No rounding of the distance numbers (the head unit's own navigation screen does not round; the HUD alone would look odd).
- The rest as v1.9.09 (the st1ng leftovers' clean-up included).

## v1.9.09 (2026-12-13, test build)

**In short: every menu row has a description, the menu is in Korean on a head unit set to Korean, and an install from USB restarts the head unit when it is done.**

- **Descriptions**: the focused row's description shows on the right (as in st1ng's 2.0 menu); separators and a header ("Display").
- **Korean menu**: a head unit set to Korean shows the menu and its descriptions in Korean only (ko-KR.txt, ko.txt); every other language keeps the English. The Korean text files work as in shinjy0720's MINI build, used in a car.
- **One debug log row**: "Debug log" in Setup turns both earlier rows (CarPlay debug log, HUD debug log) on and off; a car with only one of them on gets both. **On from the first install**; turned off in the menu, it stays off over later updates.
- **Restart after an install from USB**: a good "Install update from USB" restarts the head unit at once; a failed one does not (the log on the stick can be read and the car keeps its version).
- **Another plugin's leftovers (once)**: a car that had st1ng's 2.0 beta and came back no longer carries its switches (hud_video, hud_map_mode, ...), and its clusterhud folder goes. This goes out again in a later version.
- **G series (Ethernet cluster)**:
  - A route graph or distance update the KOMBI rejects clears it at once and goes again 10 s later; after 3 rejections in a row it stays cleared and off (it used to stop without a clear, the arrow staying until a reboot: a cafe G32, cause unknown). Not tried in a car.
  - The logs copied to USB are named in Korean time (cars without the MOST cluster's clock; UTC before).
- **MINI**: overlapping points of a polygon are cleaned before it goes (the MINI's cluster draws no such polygon), and a wrongly learnt picture pair is kept out. MINI car types only; shinjy0720's car-tested MINI changes, with permission. Not tried on a MINI.
- **Tests (owner's car only)**: "Test: type 0 vs 4" (one scene drawn 10 times with transmission type 0 and 10 times with 4, the times in the log), "Force transmission type 4" (type 4 until switched off, after Restart head unit).

## v1.9.06 (2026-12-11, test build)

**In short: v1.9.05's scrolling is out again. The departure line shows "time and distance left" and the destination in turn, and the minutes left no longer go 0:00, 0:01, 0:00 before the arrival. The car type menu's Automatic is now "Other (automatic)", last in the list, and on a 6WB cluster it works exactly as the BMW 6WB row.**

- **No scrolling**: the cell's width can only be guessed, so lines that would have fitted scrolled (commas and colons counted wide), and the HUD, which copies the cluster's text, got only the cluster's part of a line its wider cell would have shown whole. The cells cut a long line again, as up to v1.9.04. A song's title shows 5 s again.
- **Departure line**: "0:12 · 3.1km 남음" and the destination, 2.5 s each for 10 s (they used to be one line the cell cut, the destination mostly lost). Then the route's line when a turn is there; with no turn yet (an underground start) "0:12 · 3.1km 남음" stays, its numbers kept up to date.
- **Minutes left near the arrival**: once down, they do not go up by one; they go up only by more than one minute (a new route).
- **Car type menu**: "Automatic" is now "Other (automatic)", last in the list. A new install still has this row ticked, and an existing setting stays. With it, a cluster found to be a 6WB works exactly as with "BMW 6WB cluster" (lane cells, distance bar, time left, departure line, the screen without a route, the compass). 6WA, MINI and other cars as before.
- **Setup**: v1.9.05's two rows (Quick redraw on a new turn, Scroll long street names) are out. They did nothing when pressed (their handlers were missing). The quick redraw stays on; the switch file `hud_fast_off` still stops it.
- **Tests (the owner's car only)**: Test: separators (30 s): five separators after the time left, 3 s each, twice.

<details><summary>Details</summary>

- `hud.h`: the `setText` wrapper, `scrollStep`, `Scroll`, `scrW`, the `hud_scroll_off` read and `kSongMaxMs` removed. `napFor` only looks every 0.1 s.
- `minutesShown(g)`: per route (`loadMs`) the last minute shown; `m > last && m <= last + 1` gives the last one. Used by `timeFront` and `departTime`.
- `departText`: `departTime` and the destination in turn every `kDepartSwapMs` (2500) within `kDepartMs`, screen 1 after it; the destination alone at 0:00 or without a remaining distance, screen 1 alone without a destination.
- `g_auto6wb`: set when `use6wb` runs with the menu's Automatic (`auto`), cleared by `use6wa`; part of `fixedHandles()`. The switch file `hud_auto_learn` (any content) keeps Other learning as before (a 6WB whose cells differ).
- Menu: text 27 "Other (automatic)", radio 124 last (both menus). `OPT_FAST`, `OPT_SCROLL`, ids 250-257 and texts 64 / 65 removed (not used again). A `static_assert` in `appOnInit`: one handler for every option row.
- Tests 221 "Test: separators (30 s)" (text 57, word `septest`): the street cell "0:10" + " · " / "·" / " " / " | " / "|" + a made-up 8-character street, the number 1-5 in the distance cell. v1.8.02's `v1802test` is out.
- Tests: `tests/test_hud_v1906.py` (instead of v1905); the older harnesses run with `g_autoLearn` on.

</details>

## v1.9.05 (2026-12-11, test build)

**In one line: a new turn, distance or street is drawn at once; a street name or song title too long for the cluster's street cell scrolls; the ticks of Install update from USB and Copy logs to USB stay.**

- **Drawn at once**: while our guidance shows, the guidance file is looked at every 0.1 s and anything new (maneuver, lanes, distance, unit, street) is drawn at once (it waited for a look every 0.5 s: 0.25 s late on average). Nothing more is sent, only sooner. As in the MINI build (v1.6.47) of 서울ll뭐햅. Setup > Quick redraw on a new turn turns it off. Not for the G series (Ethernet cluster).
- **Long texts scroll (6WB)**: a line wider than the street cell (the cluster's about 10 Hangul characters, measured 2026-12-09) stays 2 s, moves one character every 0.5 s, stays 1.5 s at its end, then starts again. A short head such as "0:14 · " or "가나동 · " stays where it is. The HUD gets the same line. A long song title stays until it has scrolled through once (20 s at most). Setup > Scroll long street names turns it off. Not on a 6WA (its cell not measured).
- **Ticks**: Install update from USB and Copy logs to USB keep their tick on success (off at the next press, on again when it succeeds; gone with a restart). The copy ticks 1 s after the copy. Restart head unit: 5 s as before.
- Setup has two more rows (on by default): Quick redraw on a new turn, Scroll long street names.

**To check**
1. Arrow and distance follow a new turn at once; no flicker or blank on the cluster or the HUD
2. A scrolling street name is never cut (no half character at the cell's end); the time left stays in front
3. A long song title goes once it has scrolled through
4. The tick stays after a copy or an install, goes off at the next press
5. Nothing odd during or after a speed camera warning

## v1.9.04 (2026-12-11, test build)

**In short: with the menu's car type BMW 6WA, the time left, the departure line, and without a route the dong and road, the driving time and the compass show too (for 6WA owners to try). Automatic and the other car types do not change.**

- **The time left while guiding**: "0:14 · street" in the street line.
- **The departure line**: "0:12 · 3.2km 남음 · destination" and the start marker when a route starts.
- **Without a route**: "dong · road" in the street line, the driving time since the ignition in the distance cell, a turning compass card in the picture. Drawn anew for the 6WA's 100 x 100 picture box; a car with another box gets it fitted, as the old arrows. GPS lost: grey, no pointer. No tape (a 6WA has no lane cell).
- **The song's title without a route**: with that screen off, a new song's title for 5 s.
- Setup's four options (time left, street name and drive time, compass, song title) apply on a 6WA too.
- Corrected: the song's title while guiding and the destination flag always showed on every car type (the earlier notes said 6WB only).

**To check on a 6WA (not seen on one yet)**
1. "0:14 · street" in the street line, and how much is cut
2. Without a route at the ignition: the dong and road and the driving time on the cluster (does it take our panel without the BMW navigation's guidance), ":" in the distance cell
3. The compass card in the picture at its size and place, its colours (N red, letters white, ticks grey), turning with the car
4. A speed camera warning not covered
5. The log (Copy logs to USB): "BMW position (52/00 27b" and "compass: heading" lines - the BMW navigation's position and GPS on a 6WA

## v1.9.03 (2026-12-11, test build)

**In short: with the G series row chosen, the values 대구ll오사방 tested on a G30 and his transition check are the defaults, and a case that left the cluster empty for a long time is fixed. Cars without the G series row (MOST cars included) do not change.**

**What changes (G series row only)**
- **Lanes on a new road come sooner**: the same-value counts before lanes and arrows change are **7 / 4** (were 13 / 9; 0.84 s / 0.48 s at 120 ms, the G30's values).
- **The last or next lane row flashing at a junction**: after a maneuver change the old guidance stays up to 0.6 s until the new maneuver's distance comes **after** the change ("B3-B3"). A new maneuver without its own data no longer keeps the old lane row.
- **No proof after 0.6 s: what came is sent as it is, the cluster is not cleared.** The author's version cleared it; in his log of 2026-12-10 a reroute's new first turn had the old one's distance (18 m), never counted as proof, and the cluster stayed **empty for about 50 s** (14:38:33-14:39:23). The worst case is now v1.9.01's (a lane row of the last or next junction for a moment).
- The proof: a distance and its text from the message **after** the change on, not "a value other than the old one". Naver changes the maneuver number first and sends its distance in the next message, so a distance in the changing message may be the old one's.
- Trace limits (with debug_log): D1 12000 lines, D2 2000, transitions 256.
- The fallback to one arrow a lane when the cluster refuses composite lanes stays **on**: a G30 accepts them (no effect there); another G car that refuses them goes on instead of stopping (the author asked for off).
- The values are in the code, no profile file (`g30_cc_profile` reading is not built).

**To check (in the G30)**
1. No lane row of the last or next junction flashing (symptom 1)
2. Lanes not late on a new road (symptom 2)
3. The cluster not empty right after a reroute (as 2026-12-10 14:38)
4. The log (debug_log on, Copy logs): how often "B3-B3: v1.9.03 no proof ... sent as it came" shows, and whether a wrong lane row showed then. Often means the proof needs another look.
5. The first line "kombi: v1.9.03 G series: G30CC1 profile=0 lane=7 man=4 ... b3=1 fallback=1" (profile=0: the code's values, no file)

## v1.9.02 (2026-12-10, test build)

- **The HUD's compass tape during a speed camera warning**: without a route, a warning left the HUD's tape at the heading it had when the warning began. Now it follows the heading during the warning, drawn again in place in the lane cell shown, as the route's lanes are (no cell swap or visibility call, v1.7.14's way). The HUD's compass card still yields to the camera picture.

## v1.9.01 (2026-12-10, test build)

- **A menu row for G series (Ethernet cluster) cars**: Setup > Car and HUD type has **BMW G series (Ethernet cluster)** (off by default). It carries the changes 대구ll오사방 made for a G30. Not chosen, everything works as in v1.9.

<details>
<summary>Details</summary>

- Chosen, it makes the switch file `kombi_g`, applied after a restart. What changes (on the Ethernet cluster's path only):
  - Two arrows in a lane (straight + left etc.). If the cluster refuses, the log says "composite lanes rejected" and one arrow per lane is sent until the next restart.
  - A maneuver without lanes clears the template's lane reference.
  - Lanes and arrows change only after the same value for longer (13 / 9 times, 120 ms apart), so they do not flicker.
  - The position (Type 17) and the guidance state (Type 33) are sent to the cluster to match.
  - The lane row is kept through short gaps and cleared 250 m on or at the next maneuver. The 800 m limit is gone.
- Left out: the switch right after a turn (B3-B3), the distance rounding change.
- Thanks: 대구ll오사방 (the G30 changes and their test notes).

</details>

## v1.9 (2026-12-10)

**In short: without a route the cluster and the HUD show the district and road you are on, the driving time and a compass. While guiding, the time left goes before the street name, a new route gets a departure line, and a new song its title. All four can be switched in Setup.** (Only with the menu's car type BMW 6WB or 6WB + HUD.)

**Without a route**
- The street line shows **"district · road"** where you are, from the position the built-in navigation sends when either changes. With CarPlay connected and no position yet, the built-in navigation is asked for it.
- The distance cell shows the **driving time** ("0:05"). Switching the engine off and on with the head unit still on starts it again from 0:00.
- A turning **compass card** in the picture cell and a **heading tape** in the lane cell, 16 points from the built-in GPS's heading, held below 5 km/h. When the GPS is lost they turn grey at the last heading. The N is white at night.
- A route switches to the guidance screen; at its end this screen comes back.

**While guiding**
- The **time left** goes before the street name: "0:12 · street". Minutes rounded down (as Naver Map shows them).
- **Departure line**: a route loaded in this connection shows "0:12 · 3.2km 남음 · destination" in the street line for 10 s; before a GPS fix with the start picture, until the first turn.
- **Song title**: a new song shows "♬ title - artist" in the street line for 5 s (parts in brackets left out), without a route too. Not for the song already playing when CarPlay connects, nor the same song again.
- **Stopping a route** clears the screens after 1 s (was 8 s). The destination flag near the destination stays 5 s.

**Four Setup options** (all on from the start; a change applies within 5 s)
- Time left before street name, Street name and drive time (off navi), Compass (off navi), Song title on change. The street and the compass switch apart.
- Upstream's "Show the next turn" and "Shorten long street names" are out.

**Speed-camera warnings**
- The warning's end is measured by the built-in GPS: 100 m past the last distance bar, or turning off the road, gives the HUD back at once, without a route too (before, turning off right before a camera could leave the HUD empty for long).
- A route ending during a warning keeps the HUD yielding.
- Without a route the screen is drawn once after a warning (the compass blinked).

**Also**
- **The HUD after the engine start**: the built-in navigation's start-up (about 40 s after the boot) wiped our street, time and compass; they are drawn again 1.5 s later (within 2 min of the boot, not during a warning).
- **The HUD's shifted distance text** is put right before the first text after CarPlay connects too.
- **The cluster's compass**: the tape in the HUD's look (N E S W letters and bars), the card filling the picture cell. The N is white at night (it was red among orange ticks, hard to see).
- **USB log copy**: the file names carry each log's start (the menu's log: the engine start; a CarPlay log: its connection). A log still being written keeps its name however often it is copied, the longer copy taking the place of the older one, and a file already on the stick is not copied again.
- **An orange N at night when it was dark from the start**: the head unit tells day or night once about 30 s after the boot, then only on a change; CarPlay's side often missed that and took it for day until the next change. It now takes the value the menu (listening from the boot) saw.
- **findings**: [HUD texts](findings/hud-texts.md) now has what each text cell takes, how much shows (the width rule), symbols, and when the built-in navigation writes the text cells.

## v1.8.06 (2026-12-10, test build)

- **USB log copy**: a log still being written was not copied again when it had grown (09:41). The sizes came from `wc`, apparently empty on the head unit (guess); `ls` gives them now.
- **The driving time with the engine off**: not seen at 09:41 (why is not known: that log was not copied). As a try it is written to the street line every 3 s in the first 30 s after the engine is switched off (nothing else drawn).

## v1.8.05 (2026-12-10, test build)

- **An orange N at night when it was dark from the start**: the head unit tells day or night once about 30 s after the boot, then only on a change. At the engine start CarPlay connects briefly and then again, and only the brief first connection got it: the real one took it for day (switching the headlights off and on put it right). The value the menu (listening from the boot) saw is now taken over through `/dev/shmem/carplaymenu-night`.
- **With the engine off**: once the cluster has wiped its cells (1.5 s, 5 s), "주행 시간 0:25" alone on the street line, while guiding too; nothing else drawn, no song titles. Starting the engine again draws everything again and counts from 0:00.
- **USB log names**: each log's start (its first "the car's clock" line: the menu's log the engine start, a CarPlay log its connection). The same log copied again keeps its name, a longer copy replacing the shorter ("replaced"). Logs without that line: their last write, as in v1.8.04.
- The owner-only Tests folder is out.

## v1.8.04 (2026-12-09, test build)

- **The HUD gone after the engine start**: in the head unit's first 2 min the BMW navigation sets up the HUD (38–45 s after the boot) and wiped our street, time and compass. Now everything of ours (the panel, the texts, the compass and tape, or the route's picture) is drawn again 1.5 s after its last call. Only in the first 2 min after the boot, not during a speed camera warning, at most 5 times (other HUD messages such as voice control, ice or seatbelt are left alone).
- **N at night**: the cluster's compass card and tape show the N white (colour 6) at night too. The HUD's was white already.
- **Setup options**: "Street name and drive time (off navi)" and "Compass (off navi)" work apart. The compass alone shows the compass and tape with the text cells empty.
- **USB log copy**: the file names carry each log's last write time (`cpa_MMDD_HHMM_kind.log`). A file of the same name and size already on the stick is not copied again; the same name with another size gets `_2`, `_3`. The result says how many were "already there".

<details>
<summary>Details</summary>

- The BMW navigation's start-up (every boot log of 2026-12-08/09): answers to 0x200, 0x22B and 0x226 on 82/00 until about 36 s, then texts 1a/1c/1b on 82/02 (about 39 s) and 0x29/0x2b/0x2a (about 40 s), with no call of ours then. hud.h's onData takes these answers not meant for us (0x210 only when no text of ours went out for 2 s) and sets a redraw 1.5 s later; the worker's bootFixStep calls redrawSoon and forgets the texts sent. Log: "v1.8.04 the BMW navigation's start-up wrote on the terminals: everything of ours drawn again (n)".
- What the BMW navigation draws in the picture cells is not in the log (our MOST client sees only the answers), so everything is drawn again, not the texts only.
- N at night: cmpDraw uses colour 6 at night on the cluster's cells too. By day 8 on both, as before.
- Options: the position screen is drawn with either option on. With "Street name and drive time" off the street and driving time texts are empty (the song title still shows).
- usb.sh: the name from `ls -ld`'s month, day and time, in the time zone of `/dev/shmem/carplaymenu-tz` (written by hud.h) as before. Without `ls`, or a time it cannot read, the old names (the copy's time and the kind). A route's lone 0 right after loading is still cleared after 1 s.
- The test menu stays v1.8.02's (Test: v1.8.02).

</details>

## v1.8.03 (2026-12-09, test build)

- **Time left**: minutes rounded down now (as Naver Map shows them: 59 s left is 0:00).
- **Departure screen**: only for a route loaded in this connection (not when CarPlay connects again mid-route). The street line shows "0:12 · 3.2km 남음 · destination" for 10 s from the route's start. With a turn already there (GPS fix) the turn's picture and distance come at once; before the GPS the start marker with the distance cell empty, until the first turn. With the time left at 0:00 or no remaining distance yet: the destination alone.
- **Stopping a route**: when a route ends while guiding, the arrow is cleared after 1 s (was 8 s). The destination flag near the destination stays.
- **A route ending during a speed camera warning**: the HUD keeps yielding, only the cluster is cleared; the HUD is drawn once with the screen of then when the warning is over (before, our screen covered the HUD mid-warning).
- **After a warning without a route**: one redraw only (the compass blinked); after that the texts only.
- **Song title**: when the song changes, "♬ title - artist" in the street line for 5 s, without the parts in brackets. Not for the song already playing when CarPlay connects, nor the same song again. After the departure screen if it is on; on the cluster only during a speed camera warning.
- **Compass**: the cluster's tape in the HUD's look (N E S W letters and bars), the cluster's card grown to fill its cell top to bottom. The HUD's unchanged.
- **Ignition**: switching the engine off and on with the head unit still on starts the driving time of the screen without a route again from 0:00.
- **Setup menu**: "Show the next turn" and "Shorten long street names" taken out (and what they did). Four new options, all on from the start: Time left before street name, Street name and drive time (off navi), Compass (off navi), Song title on change. A change applies within 5 s.

<details>
<summary>Details</summary>

- Departure: rghook writes a new `route_load_ms` into the route file each time it sees route state 3 (Loading); hud.h starts the departure screen only when that value changed while the route is on. Naver sends 3 0 3 0 3 1 when it loads a route and no 3 while guiding, rerouting included (2026-12-08/09 logs).
- Departure text: the time left (rounded down, left out at 0:00) + " · " + the remaining distance (5201 field 8 + field 9's unit, no space) + " 남음 · " + the destination (field 4). Always with the time, whatever the time left option says.
- 1 s clear: route state 1, 5 or 6 followed by 0 clears 1 s later, unless another state comes meanwhile. A 0 after a 3 keeps 8 s as before.
- Camera warning: with the BMW navigation's GPS (c17) the route's end no longer ends the hold (the GPS rules, the bar's 0 and the rest stay). Cars without c17: as before.
- After a warning without a route: the whole screen once at the warning's end; at "BMW texts quiet" and 5 s later only the texts (street, driving time, unit), no pictures. No HUD panel off and on (v0.9's panel fix) either: the redraw sent its c07.
- Song: rghook reads iAP2 0x5001 parameter 0 (MediaItem), its 1 (title) and 12 (artist). Only changed fields come, so the last ones are kept; a change of (title, artist) of a song with a title is counted. hud.h takes it with rg_song() in the same mm-ipod (no file; none in the HMI). A warning's end drops a song still showing. Without a route and with the position screen off, the panel shows the song's line alone for 5 s.
- Ignition: the cluster's e0/00 fkt 543 op c, second byte 00 off, 01 on (seen in the car 2026-12-09). An "on" after an "off" sets the driving time's start to then.
- Compass: `src/hudcompass.h` made again by `tools/art/compass_px.py`. Cluster card radius 69.6 px (0.44 of the cell), letters 20 px, the pointer's tip at y 0, the ring's end at y 157. Cluster tape: N E S W 23 px (N in colour 8), 45 degrees a bar in colour 2 at y 7-33, 22.5 degrees in colour 3 at y 12-28, 5 px wide, no pointer. Both HUD cells the same pieces as before. Pieces per heading: cluster card at most 21, tape at most 9 (was 14), at most 74 corners a piece.
- Option files (present = off, in the menu's folder): `hud_time_off`, `hud_offnavi_off`, `hud_compass_off`, `hud_song_off`, read by hud.h at its start and every 5 s. Menu ids 230-245, texts 59-62. Old `hud_next` and `hud_street_fit` files are ignored (`hud_street_max` and `hud_street_ruler` stay).
- The Tests menu is v1.8.02's (Test: v1.8.02).

</details>

## v1.8.02 (2026-12-09, test build)

- **Time left**: while CarPlay guides, the street line starts with the time left to the destination, "0:14 · street". Minutes are always rounded up (59 s left: 0:01). A long street is cut at the end.
- **The route's first screen**: when a route has started but no turn has come yet (an underground start), the start marker with "0:14 남음 · destination" and the remaining distance in the distance and unit cells. If a turn is already there at the route's start, this screen shows for 5 s first.
- **Without a route**: besides "dong · road" in the street line, the time since the head unit started ("0:12") in the distance cell, a turning compass card in the picture cell and a heading tape in the lane cells. 16 headings; no change below 5 km/h; with the GPS lost all goes grey and stays. Without a position yet only the street line is empty.
- **The speed camera warning's end**: measured by the BMW navigation's GPS. 100 m past the bar's last value, or a turn off the road (heading 60 degrees or more away, another road name, no new bar value), and the HUD is ours again at once, with or without a route (before, a turn just before a camera left the HUD empty until the car was parked).
- **The HUD's text shift**: the fix signal goes to the HUD before the first text of every connection (tests too).
- **Asking for the position**: with no route and no position, the BMW navigation is asked 3 s after the connection, then every 30 s.
- **Logs**: the BMW navigation's GPS (position, speed, heading) one line a second, the range when it changes, NowPlaying (5001) whole.
- **Test menu**: one row, **Test: v1.8.02 (3 min)**: ":" and its fall-backs, a note in front of a song, the compass sent with bridges. Test: street texts is out.

<details>
<summary>Details</summary>

- Time left = the iPhone's arrival time (0x5201 field 5, seconds since 1970, UTC) minus the head unit's clock (UTC). rghook writes `eta` and `distance_remaining_units` into the route file; the first screen's destination is field 4, the remaining distance fields 8 and 9. Only with the menu's 6WB (addrOn).
- Text shift: setText sends c07 (00 26 00 17 02) to the HUD before a connection's (an mm-ipod process's) first street, distance or unit text. v1.7.14's fix at a route's first picture and v1.8.01's at the position's first showing stay.
- GPS: 52/00 fkt c17 op c (about once a second): [8] 04 fixed / 02 not, [12-13] speed in cm/s, [14-15] heading (360 - v * 360 / 65536). The metres are the speeds summed between c17s (a gap over 3 s not counted). Log lines `v1.8.02 gps …` (at most 40000 a connection, apart from the 30000 other MOST lines). The range e0/00 fkt 504 when it changes.
- The warning's end (barGps): the metres, heading and road name (27b's road, not its dong) at the bar's last value; over after 100 m more, or with the heading 60 degrees or more away for 2 s, 15 m or more gone and another road name (none counts). From the 2026-12-08/09 logs (7 real warnings, 38 steps): 3-67 m and at most 34 degrees between two values, the road kept while the dong changed, a new road name mostly within a second of a turn. With c17, CarPlay's distance (150 m) and the 60 s wait after a new maneuver are not used (a car without c17 keeps them). The 100 m after the bar's 0 by c17 too.
- Compass: `src/hudcompass.h` (made by `tools/art/compass_px.py`: each cell drawn as a bitmap at its terminal's pixels, then polygons; letters Inter Display Bold, SIL OFL 1.1). Cluster picture 158 x 158 (x 31-188), cluster lane cell 283 x 40 (pointer, two-letter names), HUD picture 72 x 72 (x 24-95), HUD lane cell 184 x 17 (y 73-89, no pointer, N E S W only). Colours: letters 4, N 8 (the HUD at night 6), N E S W and 45 degree ticks 2, 22.5 degree ticks 3, GPS lost 3. 3 degrees past a sector's edge. The driving code sends each piece alone (about 80 calls a change), into the picture buffer and lane cell not shown, then swapped in; during a speed camera warning the cluster's only, both again after it.
- Asking (posAskStep): Get 52/00 27b, at most 40 times a connection; not by the listening menu.
- NowPlaying: iAP2 0x5001 messages not 18 bytes long, whole (up to 1200 bytes, 100 a line, 2000 a connection).
- Test: v1.8.02 (test channel word `v1802test`; the number in the picture's top left, the compass steps at the street line's start): 1-3 ":" (0:14, 13:05, 1:05 in the street and distance cells), 4-8 0'14, 0h14, 0.14, 0-14, 14분, 9 the driving time's fall-back (0h12 + m), 10 the notes on one line (♪♫♬♩▶►▷•), 11-19 each in front of " 가나다라 · 마바사" (15: 🎵 as a UTF-16 pair), 20 none, 21 the compass, pieces alone (NE), 22-23 joined by bridges (NE, SE), 24 joined, GPS lost, 25-26 all 16 headings alone / joined (the times in the log).

</details>

## v1.8.01 (2026-12-09, test build)

- **District and road without a route**: with no CarPlay guidance (driving without a destination) the street line of the cluster and the HUD shows where the car is, "district · road", from the position the BMW navigation sends whenever the road or the district changes. Without a road the district alone; an empty position shows nothing. The arrow, lane and bar cells stay empty. A route's guidance takes over and its end comes back to it. The HUD yields to speed camera warnings as before. Only with the menu's 6WB car types.
- **Logs**: with the debug log on, every iAP2 message to and from the iPhone is logged for the whole connection (at most 10 MB a connection; the first 3 of each id with their first 64 bytes). The BMW navigation's position (27b) gets readable lines of its own, so long drives no longer lose them.
- **Tests menu**: the Tests folder is back with one row, **Test: street texts (2 min)**: parked, no route, the cluster and the HUD filmed.

<details>
<summary>Details</summary>

- The position: the BMW navigation's 52/00 fkt 27b (status, op c): 02 (UTF-8) + "city \n district \n dong \n road" + 00; three fields without a road; 02 00 when empty (all 46 in the 2026-12-08 logs). It also comes while driving without a route (2026-12-08 09:20 log).
- The HUD-only menu's listener (from the boot) writes the position it gets to /dev/shmem/carplaymenu-pos; mm-ipod's drawing reads it until it gets one of its own, so a position from before CarPlay connected shows at once.
- The first showing does v1.7.14's HUD text shift fix (c07, then the three texts again).
- iAP2 lines: `time iap2 in/out id len length[: first 64 bytes]`. Before, only the first 400 of a connection (2026-12-08: full about 72 s after connecting).
- The BMW lines ("other") stop at 30000 a boot (2026-12-08: 17607 in 17.5 min); the position lines have their own cap of 3000.
- Test: street texts (number = picture's top left, tens as bars, units as squares; made-up names only): 1-8 the distance cell with 650, ABC, a road number, Hangul of 3, 4, 6, 8, 10 characters; 9-12 the unit cell with km and Hangul of 1-3; 13-20 the street line with Hangul of 4-32 characters, 30 Latin letters, a realistic long name; 21-28 separators (U+00B7, U+318D, |, /, -, two spaces, U+2219, U+2022); 29-37 layouts (district · road in the street line, the district in the distance or the unit cell or split over both, from the city, from the district, the district alone, from the district or the city without a road); 38 the look as driven (the number taken away after 1 s); 39 a Get of 52/00 27b (the answer in the log). Test channel word `streettest`.

</details>

## v1.8 (2026-12-08)

**In short: the lanes are drawn where the built-in navigation draws its own, in the cluster's and the HUD's lane cells. The arrows fill the picture, and at the end of a route "목적지 도착" (destination reached) shows for a moment before the screen is cleared. Speed-camera warnings no longer go early, and the HUD's distance text no longer sits too far right.** (Everything from the test builds v1.7.01-v1.7.14. Changes apply with the menu's car type BMW 6WB or 6WB + HUD.)

**Lanes**
- **In the built-in lane cells**: the cluster's lane row under the picture (283 x 40) and the HUD's lane cell right under the picture (184 x 17), where the built-in navigation shows its lanes. Before, they were drawn under the arrow inside the picture.
- The lane row is centred on the arrow.
- **Cluster lane arrows**: bigger heads (23 px, slight turns 17 px), even steps on the curves, sharp tips (the tips were cut blunt before). Only the way to go is bright; with a recommended lane, only its way.
- **HUD lane arrows**: one way per lane (straight, left, right, U-turn) for the small cell.
- The lanes are drawn in the hidden cell and then swapped in: the cluster's lanes no longer dim.
- **Credit and thanks**: how to draw in the HUD's lane cell (coordinates continuing below the picture cell, y 73-89, not the cell's own) was shown by **울산ll푸른산** (Naver cafe "BMW 코딩 배움터"). It is what put CarPlay's lanes in the built-in lane place. Thank you.

**Arrows**
- The whole picture: 158 x 158 on the cluster, 72 x 72 on the HUD (105 and 48 before), drawn again at those pixels.
- The cluster's arrow is centred in the picture (6 px too far right before, from upstream's box).

**Speed-camera warnings**
- **Warnings no longer go early.** When the turn changed during a warning, the warning could go and the directions come back before the camera. Now during a warning the HUD's lane cells are not shown or hidden; the lanes are drawn again in the cell shown. The warning stays until it is over, and the HUD's lanes still change during it.

**HUD distance text**
- After the ignition the HUD's distance and unit sat too far right, against the arrow. Fixed at every route's start.

**At the end of a route**
- Within 200 m of the destination: the arrival picture and **"목적지 도착"** for 5 s, then the screen is cleared; elsewhere it is cleared after 8 s (the picture, street, distance, unit, distance bar and lane cells).
- Before, the last picture stayed when the route ended together with a speed-camera warning.

**Docs**
- A photo of v1.8 in the car (cluster and HUD) at the top of the README, and every README picture made again in the v1.8 look; the Korean README shows Korean pictures, the English one English pictures.
- What was found in this car is collected in [findings](findings/README.md#english): cell numbers by frame, colour numbers (moved from `docs/design`), the HUD lane cell's coordinates, drawing rules, speed-camera warnings, HUD texts, the distance bar, Naver Map's iAP2, the head unit.

<details>
<summary>Details</summary>

- Lane cells: cells 35/36 (0x23/0x24) on the cluster 82/00 and the HUD 82/02. The HUD's cell uses the coordinates continuing below the picture (120 x 72), y 73-89, not its own. Lane cell x = picture x + 31 (cluster), + 32 (HUD). Show 35 and then hide 36, or the cluster's 35 dims. Findings: [docs/hud-lane-band.md](docs/hud-lane-band.md#english).
- Cluster lane pictures: the cluster leaves the top 2-3 rows of a slanted edge at y 0 unfilled, so the top 3 rows are drawn again as staircases (horizontal and vertical edges only). Curves: a pixel is on when its centre is in the ring.
- On a 6WB the switches `hud_box_1` and `hud_box_2` are not read.
- HUD lanes during a camera warning: the cell shown is emptied and drawn again (no 204, no 20e). Lanes appearing come after the warning, lanes going are only emptied. With 8 lanes the cell is empty about 0.07 s and filled in about 0.3 s.
- Distance text: at a route's first picture, c07 (`00 26 00 17 02`) to the HUD and the street, unit and distance written again; not while the HUD yields to a warning.
- End of a route: when the route state goes to 0, `distance_remaining` decides. Naver Map goes from 1 to 0 without the arrived state (2).
- The owner's Tests folder is gone.

</details>

## v1.7.14 (2026-12-08, test build)

- **HUD distance text shift fixed**: after the ignition the HUD's distance and unit sat too far right; now at every route's start (its first picture) a c07 goes to the HUD and the three texts are written again, which puts them back (two tests in the car on 2026-12-08).
- **Lanes on the HUD during a speed camera warning**: the HUD's lane cells are no longer shown or hidden during a warning; the lanes are drawn again in place in the cell shown. Lanes that first appear during a warning come after it; lanes that go are only emptied. The cluster is unchanged. Both times we showed and hid the HUD's lane cells during a warning, the camera warning went early.
- **Tests menu**: Test: camera warning is taken out (its test done); with no test left, the Tests folder goes too.

<details>
<summary>Details</summary>

- Text shift: with the texts shifted, c07 takes the distance and unit away, and writing the texts again as always puts them in place. UTF-16 was not needed, and once right they stayed right through every redraw. Only with the menu's 6WB, and not while the HUD yields to a warning.
- In place during a warning: the cell is empty about 0.07 s and the arrows come in about 0.3 s (8 lanes, test video 2026-12-08). Drawing over without emptying overlays the old arrows, so it is not used.
- The real warning's picture (the camera symbol, the bar, our arrow hidden) is drawn by calls whose answers we never see, so a made-up warning did not reproduce it.

</details>

## v1.7.13 (2026-12-08, test build)

- **Tests menu**: Test: HUD text shift is replaced by **Test: camera warning (3 min)**, to run right after the ignition with no route, the HUD filmed. It puts up a warning the way the built-in navigation does, then sends one call of ours at a time: what takes the warning away, how lanes can be drawn during a warning, and why the HUD is sometimes blank after one. Driving is as in v1.7.12.

<details>
<summary>Details</summary>

- The built-in navigation's HUD warning is only texts 1a 1c 1b, the bar 35 (metres, ending 00), c07 twice and the texts again (logs 2026-12-07/08: no drawing, no visibility call). The texts' contents are not in the answers: made up here ("Camera", "221", "m").
- Steps (the number in the picture's top left: tens as bars, units as squares): 1-4 text shift (drawn, UTF-16 texts alone, c07, texts as always), 5 nothing (control), 6 the shown lane cell emptied, 7 lanes into the hidden cell, 8 the hidden cell shown, 9 the shown cell hidden, 10 20e, 11 the whole lane drawing, 12 a polygon in the picture, 13 the picture buffers swapped, 14 the distance text, 15 0x25 hidden, 16 lanes + c07, 17 lanes + c07 + the bar, 18 lanes between the bar and c07, 19 in place in 35, 20 in place in 36, 21 lanes appearing, 22 drawn over without emptying, 23 no warning: three ways compared, 24 the bar 200 -> 0 then waited, 25 our redraw, 26 the panel fix, 27 0x17 shown, 28 c07 + the texts.
- Test channel word `camtest` (hud.h `kScCam`, kind 5); `shifttest` stays on the test channel.

</details>

## v1.7.12 (2026-12-08, test build)

- **Tests menu**: the three rows (Test: quick, Test: HUD texts, Test: cluster lanes) are replaced by one, **Test: HUD text shift (45 s)**, to run right after the ignition with no route while the HUD's texts sit too far right, the HUD filmed. Driving is as in v1.7.11 (the HUD going blank is not changed in this version).

<details>
<summary>Details</summary>

- Steps (each step's number as squares in the picture's top left): 1 made-up guidance drawn over what is there (no clearing: is it shifted?), 2 the HUD's lane cells (0x23 / 0x24) alone emptied and hidden, 3 the guidance with its lanes again, 4 c07 alone to the HUD, 5 the three texts (street, unit, distance) in UTF-16 in the BMW navigation's order, 6 panel 23 hidden and shown, 7 a route's start drawn again (shifted again?), 8 panel 23, 9 UTF-16, 10 c07 (the other order, in case 7 shifts it again).
- Test channel word `shifttest` (hud.h `kScShift`, kind 4); `staletest`, `abtest`, `lanegallery` still run from the test channel.

</details>

## v1.7.11 (2026-12-08, test build)

- The destination picture's 5 s at a route's end: the street line says "목적지 도착" ("arrived at the destination") instead of the last street. Otherwise as v1.7.10.

## v1.7.10 (2026-12-07, test build)

- The cluster's lane arrows (car type 6WB / 6WB + HUD) drawn again: heads 23 px (were 21; the slight turns' 17, were 15), the long stems a row shorter, the side ways of left+straight+right and left+right 1 px shorter (all 35 within 38 px), the curves by pixel centres (even steps on the U-turn), and every part touching the cell's top line gets its top 3 rows again as a level-and-upright staircase in its colour (the tip lost 2-3 rows there; the fix proven by the 2026-12-07 test). Turn pictures and the HUD's lanes unchanged.
- The route's end: Naver goes from route state 1 to 0 (no 2). Within 200 m of the destination (its last distance_remaining) the destination picture shows for 5 s, then both terminals are cleared; elsewhere they are cleared 8 s after the guidance's last tick, as before. A route ending as a camera warning ended left the last picture standing (`redrawSoon` had cleared `g_shown`): the end now goes by `g_onScreen`.
- Tests (the owner's car only): Test: lane probe out (done); Test: quick (3 s; a stop while guiding: the state the 2026-12-07 tests left, then the guidance drawn again), Test: HUD texts (1.5 min; the HUD distance too far right: a baseline, a route's start, after the test state, then five candidates; the HUD blank after a camera warning: six steps; the step's number as squares), Test: cluster lanes (15 s; the 35 lane pictures, 7 a page).

## v1.7.09 (2026-12-07, test build)

- The cluster's lanes dim no more on the first drawing after the lanes were hidden: while lane cell 36 is shown, 35 under it is dimmed (2026-12-07 video), and the first drawing left 36 as it was. `laneCellDraw` now hides the other cell every time.
- Tests (the owner's car only): one row, Test: lane probe (2 min), for every open question at once on both terminals: rulers past the cells' known sizes, combs on every edge (from 4 lines outside to 3 inside), the lane arrows' tips drawn again as level-and-upright staircases (`tools/probe_art.py` -> `src/probeart.h`) beside the drawings as they are, the steps around cell 36 one change at a time, the drive's drawing (first drawing, updates, frame 23, the lanes hidden), and negative coordinates last. Test: lane row, picture mask and lane cell are out (done).
- Fill rule (2026-12-07): blocks of 2 px columns or rows fill like a solid block: the terminal fills a polygon's edge pixels and drops only polygons of no area.

## v1.7.08 (2026-12-07, test build)

- With the menu's car type 6WB / 6WB + HUD: the arrow centred in its picture cell (the cluster's box 31..189, centre 110; before 116, kept from upstream's default box, 6 px right of the cell's centre; the video's centre between the two dials: x 111 or so) and the lane row centred in its lane cell, which sits centred under the picture cell (2026-12-07 rulers): the lanes stand under the arrow. v1.7.06 / 07 drew them 31 px (cluster) / 32 px (HUD) left of it. `hud_box_1` / `hud_box_2` are not read in that mode; the installer removes them on a 6WB.
- Tests (the owner's car only): Test: lane row (45 s) in place of Test: cluster layers: cell 36's dim layer over the cluster's lane row (hidden, frame 23 shown again, emptied, shown, 2 s a step, then 10 s of nothing), then on both terminals the cells' edges and centres, the fill rule, the arrow and 3 / 5 / 8 lanes at their new places. Test: lane cell (30 s) and Test: picture mask (1 min) shortened.
- Notes (2026-12-07 videos): the lane row's dim layer lifted only when cell 36 was hidden; cells 33 / 34 shown cover the picture's sides (a trapezoid); polygons of no area are never drawn (the 2026-12-04 "comb" was the width ladder misread).

## v1.7.07 (2026-12-07, test build)

- The cluster's lane row: with a recommended lane its way alone bright (4), every other lane dark (3), lanes that go included; without one as before (the ways to take bright). v1.7.06 drew the recommended lane in colour 5 (orange by day, red at night), against the owner's rule of 2026-12-06.

## v1.7.06 (2026-12-06, test build)

- With the menu's car type 6WB or 6WB + HUD: the lanes leave the picture for each terminal's lane cell and the arrow takes the whole box (cluster 158, HUD 72; before 105 / 48), drawn at those pixels. Cluster: the lane row (283 x 40), the lane pictures and colours as before, 40 rows high (long stems 3 px shorter), a lane every 40 px (8 lanes: 35), centred on the arrow. HUD: the lane cell (184 x 17 at y 73..89), one way a lane (straight, left, right, U-turn; slight turns as turns), a lane every 22 px, centred on the arrow; a lane that goes shows its highlighted way, one that does not its telling way (U-turn, a turn, its side of the row for both, straight); bright with a recommended lane that lane alone, else lanes that go with that way alone (none so: every lane that goes). Drawn into the hidden cell (35 / 36) and swapped in; cleared and hidden when the lanes go. The HUD's lane cell is drawn through camera warnings too. Other car types unchanged.

## v1.7.05 (2026-12-06, test build)

- **Test: lane cell (1 min)** (v1.7.04's Test: lane alignment with two more scenes), the cluster and the HUD at once: the rulers and the arrow with five lanes as before; then (15 s) thickness, the same pattern in the picture cell and the lane cell: lines of no width packed row by row (drawn: a full block, not drawn: nothing, whatever the camera), a real block, the same packed column by column, widths 0-3 standing and lying, blocks 1 px apart; then the drive's updating, eight swaps 2 s apart: arrow (straight / right) and lanes (five / three) drawn into the hidden buffers (32 / 36, then 31 / 35) and both swapped. At the end the four cells emptied and hidden.

## v1.7.04 (2026-12-06, test build)

- **Test: lane alignment (30 s)** in place of Test: HUD lane cell (done: the HUD's lane cell 35 draws at y 74..89, docs/hud-lane-band.md), the folder's last row: where does the lane cell lie across against the picture cell 31, on the cluster and the HUD at once? Scene 1 (15 s): rulers, a white bar and red ticks at x 0 50 100 150 200 (each longer than the one before) along 31's bottom with a long white tick at its centre (cluster 116, HUD 60), and along 35's top with white ticks at its ends; scene 2 (15 s): the straight arrow in 31 and five lanes (3 4 5 4 3) in 35 centred on the same x, on the HUD two stairs to count the lane cell's first and last row. Then both cells emptied and hidden. White (6) and red (5) only.
- docs/hud-lane-band.md: the 2026-12-06 test (the HUD's lane cell can be drawn in).

## v1.7.03 (2026-12-06, test build)

- **Test: cluster layers (3 min)** (replaces Test: cluster lane row) and the new **Test: picture mask (2.5 min)**: which cell dims the top of the cluster's lane row (v0.9-v1.4's lanes there faded; v1.7.02's white block did not, without a route and through a camera warning) and which blackens the picture's sides (some v1.1 colour tests)? Colour blocks (3 4 5 6) and a square moving 6 px a step stay in the lane row; part 1 (8 s a step) the picture cells 31 / 32 hidden, alone, filled white, with a turn (cluster layers) or filled white alone and both (picture mask); part 2 (3 s a step) one cell at a time shown with its frame: frame 23's cells, frame 38 alone and its cells, frame 47 alone and its cells, cells 56-60 with all three frames; in picture mask 31 stays filled white. The cluster only; at the end everything hidden.
- The tests' names say how long they take: Test: HUD lane cell (1.5 min).

## v1.7.02 (2026-12-06, test build)

- v1.7.01 plus **Test: cluster lane row** (the owner's Tests folder, its own row): the cluster's lane row (82/00 cell 35, 283 x 40) gets a white block (x 0..130, y 0..40) and 1 px lines every 2 px (long every 10 px) for 20 s, to measure how high its top fades (v0.9-v1.4's lanes there faded); the cluster only, then emptied and hidden.

## v1.7.01 (2026-12-06, test build)

- v1.7 plus the owner's **Tests > Test: HUD lane cell**; guidance as in v1.7.
- A user who got lanes into the HUD's lane guidance cell (35 / 36) drew at y 74..89 with both cells and the panel 23 shown; v0.9-v1.5 drew at the cell's own y 0..17 (answered, never seen).
- The test, on the HUD only, parked without a route, about 90 s, filmed: (1) blocks at y 74..89 (35 white left, 36 red right, both shown, the panel, the bar half), (2) 35 alone, (3) arrows in 36 and SwitchVisibility, (4) y 0..16, (5) the rows (a red triangle: at row y the red reaches x = y), (6) the columns x 0..250, (7) colours 0..15, (8) the fade (a white block, 2 px lines), (9) five of our HUD lane arrows at 15 px, (10) (1) for 30 s, (11) both hidden only, 3 s; then emptied and hidden.

## v1.7 (2026-12-05)

**In one line: the public release after v1.5. The turn arrows and lanes are redrawn at the cluster's and the HUD's own pixels, and the distance to the next turn shows on the distance bar from 500 m. The arrows no longer vanish after the built-in navigation rebuilds the cluster, and the USB buttons no longer stop responding.** (v1.6 and the test builds v1.6.02–v1.6.10 were not published; all of them are in here.)

**Directions**
- **Pictures drawn per screen.** One drawing scaled in the car left uneven arrow heads, dents at bends and stray dots on the HUD. Now each screen gets pictures drawn at its own pixels; sizes and places as in v1.5.
- **Lane arrows** reshaped for the small cells: one head size, blunt tips, square back corners, a 1 px gap where arrows overlap; one stroke width, told apart by colour only.
- The HUD's roundabout exit numbers are sharper.
- A new street name alone rewrites only the street name. **(from bugfinderx's release)**

**Distance bar (new)**
- From **500 m** before the next turn, CarPlay's distance shows on the distance bar the built-in navigation uses for speed cameras: on the cluster right of the picture, on the HUD next to the speed (in the km/h place while it shows).
- Full at 500 m, shrinking smoothly, gone at 0 m or at the end of the route.
- **During a speed-camera warning** the HUD bar is the navigation's camera bar and the cluster keeps CarPlay's distance; after the warning the HUD comes back to CarPlay's.
- Only with the menu's car type BMW 6WB or 6WB + HUD.

**Fixed**
- **Arrows and lanes gone** after the built-in navigation rebuilt the cluster's screen (night switch and so on). With car type 6WB the fixed cells measured in this car are used, and while the navigation rebuilds the screen nothing is drawn; then everything is drawn again.
- **USB buttons not responding** for 15 minutes after a stuck update: now 3 minutes; logs can be copied and the unit restarted even with a stuck update.
- Pressing a USB button while parked no longer blanks the HUD's directions for tens of seconds.

**Menu and USB**
- "Restart to apply" is gone; **"Restart head unit"** does both.
- The **version** shows at the bottom of the first page (e.g. "Version: CPA_own v1.7").
- **Log names** on the stick say what they are: rghook_now / rghook_prev1–4 (per CarPlay connection), menu / usb / update _now (this boot) / _boot0–4 (kept).
- After a good USB update the **copies of earlier versions** on the head unit are removed (about 2.4 MB each).

<details><summary>Details (settings and development)</summary>

**Pictures**
- `tools/art/turn_px.py` and `tools/art/lanes_px.py` draw the bitmaps per size, `tools/hud_art_px.py` turns them into `src/hudartpx.h` (polygons with corners on whole pixels). Used only where the arrow square is 105 / 48 px and the lane cells 43 / 21 px high (`hud.h mapFine`); 6–8 lanes and other sizes are scaled from `hudart.h` as before. Switch file `hud_px` 0: all as before.
- One AddPolygon serves both screens (slots per picture); a repeated polygon is not sent. At most 96 points a polygon (the car takes about 400 bytes a message); MOST message buffer 1280 bytes.
- Seen in the car: edge pixels and zero-area polygons are filled.

**Distance bar**
- Cell 0x35 (53). PotentiometerSetRange (fkt 229, range 0–500) once when the bar is shown, then PotentiometerSetValue (fkt 227, metres, ending byte 02) whenever it moved 5 m or more. The range stays until set again (0–255 with nothing set), the cluster and the HUD apart. A refused 229: values scaled to 0–255.
- The end of a camera warning redraws everything, the 229 included (the navigation sets its own range for each warning).
- Told apart from the navigation's: a bar answer ending in 02 or matching what we sent is ours. The navigation's c07 "00 26 00 17 02" also means it uses the HUD: we yield.

**Cells**
- Car type 6WB / 6WB + HUD: fixed cells (panel 23, street 26, distance 27, unit 28, pictures 31/32, bar 53); the navigation's cells are neither learnt nor kept, and the installer removes a kept `hud_handles` / `hud_handles_2`. Automatic and the other types learn them as upstream does.
- Rebuild seen (another client's fkt 203/200/22B answers): nothing drawn until 6 s quiet (at most 120 s).

**USB**
- /dev/shmem has no rename: the request file is written in place. The menu waits 3 minutes instead of 15 (copy 2), copy runs beside another run, an update during another run fails at once, reboot waits 2 minutes and restarts a stuck run, an unfinished update's log is kept.
- After a good update the other `CPA_own_v*` folders in /fs/sda1/opt/cpa-own are removed and logged (none after a failed one).

**Owner's menu**
- At install the owner key (cpa_owner.key) and the VIN are checked; only a car whose key matched gets the Tests folder (libcpdiag.so, only the key's SHA-256 in the code). The folder exists only when there is a test; v1.7 has none.

**Upstream**
- bugfinderx checked up to 1.6.4, parts taken: 1.5.9 street-only update and the picture log, 1.6.2 polygon clean-up (validPoly, self-crossing split), 1.6.0 without the Restart CarPlay watch, 1.6.3 0x5202 merge, the G-series KOMBI part. Not in: 1.5.9 ① ③, 1.6.3's answer wait, 1.5.7's lane hold change, 1.6.1 LANE_HOLD_BACK, bugfinderx's ECU reset 5 s after appreset, 1.6.4's lane set kept with its own turn (Naver Map changes the lanes before the maneuver: the next turn's lanes could go) and the rest of 1.6.4 (G-series KOMBI).

</details>

## v1.6.10 (2026-12-05, test build)

- The same code as v1.6.09. A USB update runs the installed version's usb.sh, so v1.6.09's removal of earlier copies runs first with this update: the usb log should list "earlier copy removed".
- The log's first line: bugfinderx checked up to 1.6.4, parts of 1.6.3 in.

## v1.6.09 (2026-12-05, test build)

- **Lane arrows:** square back corners on the heads (the cluster: all 35 cells; the HUD: the four 45-degree ones, its heads were never cut).
- **Earlier copies removed:** after a good USB install only the installed version's copy stays in /fs/sda1/opt/cpa-own (each copy about 2.4 MB, nothing removed them); a failed install removes nothing; usb.sh logs each one.
- **Tests > Test: bar range removed** (done: 229 sets the range, all good in the car 2026-12-05); no test left, so no Tests folder.

## v1.6.08 (2026-12-04, test build)

- **Distance bar range once:** 229 (range 0..500) is sent once when the bar is shown, which includes after every speed camera warning (its end redraws everything), instead of before every value (v1.6.07). Test: bar range showed on the HUD that the range stays until it is set again.
- Tests > Test: bar range kept (the cluster not checked yet).

## v1.6.07 (2026-12-04, test build)

- **Distance bar (driving):** before every value, PotentiometerSetRange (fkt 229, never sent by anyone before) with the range 0..500. Once a 229 is answered the bar gets metres; before that, and if every form is refused, the value is scaled to 0..255 (500 m = 255). A refused form makes the next value try the next one (three forms), all logged.
- **Removed:** v1.6.06's 0 and 500 ending 00 on showing (no effect in the car).
- **Tests > Test: bar range** (about 28 s) replaces Test: bar scale (done: the bar is 0..255 with nothing set). The guidance panel (0x17) is shown first, then one step every 4 s.

## v1.6.06 (2026-12-04, test build)

**In one line: a provisional fix for the distance bar staying full down to about 300 m at first, and a test button to find out what sets the bar's scale.**

- **Distance bar, provisional (not yet confirmed).** When the bar is shown anew it is hidden and shown, gets 0 and 500 the way the navigation's camera sends them (ending 00), then the distance. The bar seemed to take its first value as full (a camera from 200 m showed 200 full); this aims at a 500 m scale. Not during a camera warning.
- **Tests > Test: bar scale (new, about 55 s).** Values in a fixed order (a step every 4 s, 14 steps) to find out what sets the scale. Parked, CarPlay on, no route; film the cluster and the HUD.

<details><summary>Details</summary>

- Car log 2026-12-04: the first bars after the start (411 m, 494 m) stayed full to about 300 m; the bar after a camera warning (from 492 m) went down from 494 at once. We sent the same in both; the difference was the navigation's camera values (ending 00) in between.
- Steps: 500(00)->250(02), 200(00)->100(02), 300(00)->150(02), 0 and 200(00)->100(02), hidden, shown with 200(00)->100(02), the HUD alone 400(00) then both 100(02), hidden. Each logged as "barscale step".
- The answers to our 0 and 500 (ending 00) match what we sent and are not taken for a camera warning.
- Menu ids: the Tests folder 211-219, texts 54-56 (as in v1.6).

</details>

## v1.6.05 (2026-12-04, test build)

**In one line: the distance to the next maneuver is shown on the distance bar from 500 m, polygons are no longer sent twice, and the Tests folder is gone (its tests done).**

- **Distance bar.** From 500 m before the next maneuver, CarPlay's distance on the bar the BMW navigation uses for speed cameras: right of the picture in the cluster, next to the speed on the HUD (in the km/h place while it shows). It moves smoothly (every 5 m) and goes at 0 m, beyond 500 m and at the route's end.
- **With speed cameras.** During a warning the HUD's bar is the navigation's camera bar and the cluster's goes on with CarPlay's distance; afterwards the HUD shows CarPlay's distance again.
- **Fewer calls per picture.** The per-screen pictures no longer send the last polygon again to the screen with fewer pieces; the same pixels.
- **Tests folder removed.** Test: pixel pattern (thin lines and one-pixel shapes are filled; about 96 corners a polygon at most) and Test: distance bar (the bar shows) did their job. The folder comes back with the next test.

<details><summary>Details</summary>

- Only with the menu's car type BMW 6WB or 6WB + HUD (cell 53, measured in this car). 500 m is a full bar; fkt 227 [00 35][metres, 4 bytes][02].
- Telling ours from the navigation's: the HUD sends every answer to the navigation too, so a bar answer ending in 02, or with the bytes of a call of ours, is ours (the navigation's camera ends in 00). The navigation's panel switch c07 "00 26 00 17 02" (each camera warning's start, also seen in its own guidance) is taken as the navigation using the HUD, and ours yields. The ends for a camera left aside (150 m driven, 60 s after a new maneuver, 300 s) stay, and our bar answers do not count there.
- With the fixed 6WB handles the bar cell is no longer hidden at every drawing (the distance alone shows and hides it).
- The Tests menu (actions 216/221, texts 54-57) is out; `tools/tests_menu.py` stays for the next time. The test channel's pxtest and bartest stay.

</details>

## v1.6.04 (2026-12-04, test build)

**In one line: the per-screen pixel pictures (v1.6) are the default again, and the pixel test has two large circles more. (v1.6.03 was not installed; this one follows it.)**

- **The per-screen pixel pictures are the default again.** v1.6.02 turned them off on a wrong cause; the v1.6 pictures drawn at the cluster's and the HUD's own pixels are used again (switch file `hud_px` 0: scaled as before).
- **Test: pixel pattern has two more scenes (11, 55 s):** 10 a circle of 120 corners, 11 one of 240. The pictures keep a polygon to 96 corners; if larger ones draw, fewer split polygons are needed.

<details><summary>Details</summary>

- The MOST message buffer grew from 512 to 1280 bytes (512 held about 118 corners); the pictures (96 at most) are not affected.

</details>

## v1.6.03 (2026-12-04, test build)

**In one line: the real reason the arrows and lanes went missing since v1.6 (wrongly kept handles) is fixed, the Tests buttons now work, and a distance bar test is added.**

- **Why the arrows and lanes went missing.** At the night switch the BMW navigation rebuilt the cluster layout with new handles, and v1.6.01 learnt and kept them. Every start after that drew into a 0 x 0 picture. The "too many polygon points" of v1.6.02 was not the cause. Now, with a 6WB car type, only the fixed handles measured cell by cell in this car are used (panel 23, street 26, distance 27, unit 28, pictures 31/32, bar 53); the navigation's handles are neither learnt nor kept, and the installer removes a kept map.
- **Tests buttons did nothing.** /dev/shmem on the head unit takes no rename, and the request was passed on by a rename, so v1.6.02's pixel test never drew. It is written in place now.
- **Tests > Test: distance bar (new).** Can CarPlay's distance use the bar the navigation shows during a speed camera warning (cell 53)? On the cluster and the HUD the bar is shown, set from 500 m to 0 m in 50 m steps a second, twice (ending byte 00, then 02), and hidden again: 24 s. Press it parked, with CarPlay connected and no route.
- **Log names on the USB stick** all end in .log and say what they are: rghook_now / rghook_prev1-4 (per CarPlay session), menu, usb and update as _now (this boot, in RAM) and _boot0-4 (kept on the disk: 0 this boot, 1-4 the boots before).

<details><summary>Details</summary>

- The fixed handles apply only with the menu's car type BMW 6WB or 6WB + HUD; Automatic and the other types learn the handles from the navigation's set-up as upstream does. Log: "fixed handles (v1.6.03)", "the navigation's set-up seen, not followed".
- The wait while the navigation deletes and rebuilds its layout (v1.6) stays; the picture is then drawn again on the fixed handles.
- Install (carplay-advanced.sh install, also from USB): with hud_car starting with 6wb, hud_handles and hud_handles_2 are removed.
- Distance bar test: fkt 227 [0035][value, 4 bytes][00 or 02], visibility 204; calls and answers in the HUD debug log. Test channel command "bartest".
- Menu ids: action 221, models 222/223, row 224, text 57.

</details>

## v1.6.02 (2026-12-04, test build)

**In short: v1.6's new pictures did not show in the car, so the scaled drawing is the default again; the pixel test now runs in scenes.**

- v1.6's per-screen pixel pictures were answered by the cluster and the HUD but not shown (polygons of up to 94 corners, some of no area). The default is the scaled drawing again; the switch file `hud_px` 1 tries the pixel pictures.
- Tests > Test: pixel pattern did nothing in v1.6 (with the HUD-only menu mm-ipod draws, and the request stayed in the menu). It now goes through the test channel and shows 9 scenes, 5 s each: 1 edge pixels (lines, abutting blocks, width ladder), 2-6 circles of 20 / 30 / 40 / 60 / 80 corners, 7 a 20- and an 80-corner circle together, 8 a polygon of no area with a 20-corner circle, 9 v1.6's pixel straight arrow and lanes. The small squares top left count the scene.

## v1.6 (2026-12-03)

**In short: the turn arrows and lane arrows are drawn anew for the cluster and for the HUD, each at its own pixels. The HUD no longer freezes after the BMW navigation rebuilds the cluster's picture, the USB rows no longer stop answering, and "Restart to apply" is merged into "Restart head unit".**

- **Pictures drawn per screen.** One drawing used to be scaled in the car to the cluster's and the HUD's size, and the rounding left a straight arrow's head lopsided, notches at bends and, on the HUD, the gaps between arrows as dots. Now the cluster (arrow 105 px, lane cell 43 px) and the HUD (arrow 48 px, lane cell 21 px) each get pictures drawn for exactly that size. Sizes and places are v1.5's.
  - Turn arrows: the same shapes (the navigation app's look), stems and edges on whole pixels, heads mirror images of themselves. The roundabout exit numbers on the HUD are legible.
  - Lane arrows: reshaped for their small cells: one head size everywhere (21 px on the cluster, 10 px on the HUD), blunt tips, a 1 px gap where arrows meet. The HUD's stems are 4 px.
  - 6 to 8 lanes, and cars whose picture box has another size, are scaled as before (switch file `hud_px` 0: everything as before).
- **USB rows that did not answer.** A stuck update kept every USB row busy for 15 minutes. The menu now waits 3 minutes, and no longer ignores presses for 5 s after a run. "Restart head unit" pressed during another run follows it. With an update stuck, "Copy logs to USB" still copies the logs, and "Restart head unit" restarts once the stuck run has written nothing for 2 minutes (an install that is still writing is never interrupted). The stuck update's log is kept before the restart.

- While the BMW navigation deletes and re-creates its cluster instances we wait, then draw the whole picture again.
- Lane arrows: one stroke for all, told apart by colour only.
- A street change alone rewrites only the street.
- Pressing a USB row (copy logs, update, restart) while parked no longer blanks the HUD for tens of seconds: usb.sh, started from mm-ipod, inherited librghook through LD_PRELOAD, and its start removed the route guidance file (rghook.c init → rg_clear); it is now started without LD_PRELOAD, and hud.h keeps the picture through a missing file for up to 8 s.
- The main page's last row shows the installed version ("Version: CPA_own v1.6"), so an update can be checked in the menu.
- "Restart to apply" is gone: "Restart head unit" also leaves safe mode. The restart itself is v1.5.02's (with CarPlay, appreset); no other way is added (bugfinderx 1.6.3's appreset followed by an ECU reset 5 s later was reported to reset the head unit's settings).
- An owner check: the installer checks the owner's key file (cpa_owner.key) against this car's VIN and keeps it. Only a car whose key matched gets the "Tests" folder in its menu (for now one row, "Test: pixel pattern": how the screens fill a polygon's edge pixels, to be read off a photo). Other cars do not see it.

<details><summary>Details</summary>

- From bugfinderx 1.6.3, in part: 1.5.9 street-only update (2) and picture log (4), 1.6.2 polygon clean-up (validPoly, self-crossing split), 1.6.0 Restart CarPlay watcher removed (the USB request watcher stays), 1.6.3 0x5202 merge (an update without its type keeps the rest), the G-series KOMBI parts. Left out: 1.5.9 (1)(3), 1.6.3's per-answer wait, 1.5.7's lane-hold change, 1.6.1's LANE_HOLD_BACK 250 (1.5.5's hold stays). 1.5.8's st1ng 1.5.0 features: v1.6.02.
- Rebuild detection: another client's fkt 203 / 200 / 22B answers pause our drawing until 6 s quiet (120 s at most), then the cover state is reset and the whole picture drawn.
- TZ file newline fix in the log.
- Per-screen pictures: `tools/art/turn_px.py` and `tools/art/lanes_px.py` draw the bitmaps of each size, `tools/hud_art_px.py` turns them into `src/hudartpx.h` (polygons with corners on whole pixels, the outline's pixels included). `hud.h mapFine` sends them only to a terminal whose arrow square is 105 / 48 px and whose lane cells are 43 / 21 px high (without cleanMapped); everything else scales `hudart.h`'s drawing as before. So that one AddPolygon call serves both terminals, each picture has the same number of slots in every set (the shorter repeats a polygon). `tests/test_hud_v16_px.py` draws the polygons sent to the car back and compares them with the bitmaps, pixel by pixel. Whether the car fills the edge pixels is what "Test: pixel pattern" is for (not confirmed yet).
- USB: the menu's wait 15 min -> 3 min (copy 2 min), the next press taken during the 5 s tick, a queued restart (g_rebootQueued). usb.sh: copy runs beside another run (no lock), an update beside another run fails at once, reboot waits 2 minutes and restarts if the other run's logs did not grow in that time, and keeps an unfinished update's log.
- The owner's menu: `tools/tests_menu.py` makes `CarPlayMenu-tests.xml` / `CarPlayMenu-hud-tests.xml`; the installer puts one in place of `CarPlayMenu.xml` only where the key matched. The row works only with owner.key on the unit.
- New libcpdiag.so (src/cpdiag.c): the owner check only (only the SHA-256 of the key's secret is in the code; the one question sent to the car is the VIN; VIN unreadable: allowed on the key and logged). The installer keeps the key as owner.key. No coding read or write and no reboot tests (FEM coding needs a signature).

</details>

## v1.5 (2026-12-01)

**In one line: no phone and no laptop: updates, log copies and head unit restarts from the car's menu with a USB stick. The lanes are drawn right under the arrow, up to 8.**

**Directions**
- Some proportions and positions of the turn arrows were adjusted for readability.
- **The lanes are centred under the arrow.** On the cluster they sat 5–6 px to the left.
- **Up to 8 lanes, all drawn** (no "..."; smaller the more there are).
- **The notch in the lane arrows is gone** (a thin groove on the outside of each bend).
- **The cluster's bottom lane row (v1.4) is gone.** It drifted from the arrow's lanes with every version, and in the car the lanes under the arrow read better. If you need it, open an [issue](https://github.com/PirouetteFlip/bmw-evo-id6-carplay-advanced-6wb/issues) and bringing it back will be considered.
- With Naver Map the lanes no longer vanish after a second: they stay until the turn. **(from ghackt's release)**

**Menu**
- First page: CarPlay directions in HUD, > Setup, Copy logs to USB, Install update from USB, Restart head unit
- Folder buttons start with `>`; Car and HUD type and Debug logs moved into Setup.
- Setup -> *Show the next turn* (off by default): the next turn on the street line. **(from ghackt's release)**
- Setup -> *Shorten long street names* (off by default): long street names fitted to the field. **(from ghackt's release)**
- Restart CarPlay (an upstream row) is left out: in this car CarPlay only ended and did not connect again.
- **Restart head unit** (new): restarts the head unit from the menu, while CarPlay is connected.

**USB and logs**
- Copy logs to USB and Install update from USB fixed for the car.
- Logs kept across restarts: the four previous starts, and the HUD log of five CarPlay sessions.
- Log file names in the car's clock time.
- Only the last install backup is kept; older ones are removed by themselves.

**Other**
- A crash of CarPlay on long Hangul street names fixed. **(from ghackt's release)**
- MINI + HUD and other cars' fixes. **(from ghackt's release)**

**Installing:** v1.4's update row does not work, so coming from v1.4 install over SSH. From v1.5 on, updates install from the menu.

<details><summary>Details (settings and development)</summary>

**Pictures and lanes**
- `tools/hud_art_fit.py` fits `src/hudart.h` (`python3 tools/hud_art.py src/hudart.h && python3 tools/hud_art_fit.py src/hudart.h`): basic arrows 1.3x from 1.5 px down, the straight stem cut to a 10 px foot, keep / highway lane change 1.12x, exits 1.1x. Lane arrows (`tools/art/lanes3.py`) with round joints.
- `hud.h mapFine`: the lanes centred on the arrow's box (`b.x0 + b.x1`) and kept inside the plane. `kMaxBoxes` 8 (no dots). Cell sizes as v1.3 (the arrow 2/3 of the box height; lane cells 44 px for 1–5, 36, 31, 27 for 6–8; the HUD 22/20/17/15).
- The cluster's lane row (Lane_Guiding 0x23/0x24, `drawLaneRow`, `drawLaneArt`, `laneCall`, `laneSized`, separators, "...", `hud_lane_row`, `hud_lane_h`, menu 175/176) removed; a left-over `hud_lane_row` file is deleted by the menu.
- `hud_next`: the file alone gives ← → ↖ ↗ ↑ U (KS X 1001, in the cluster's font), `unicode` the bent arrows, `ascii` `< > ^ U`.

**Menu**
- New page Setup (state 159, button 161/162): Car and HUD type > (120), Debug logs > (80), Show the next turn (167/168, `hud_next`), Shorten long street names (171/172, `hud_street_fit`: 24 half-width characters unless `hud_street_max`).
- Restart head unit: action 196 / model 197 / text 45 (checkbox 199). Folder buttons texts 46–52 / models 200–206. Restart CarPlay (144/145/146/179, text 32), the lane row (175–178, text 40) and the test builds' Tests folder (180–195, 201, texts 41–44, 47) removed, their ids left unused.
- Car and HUD type: MINI + HUD (163/164, `hud_car` `mini_hud`); upstream 1.5.3's 147/148 and 1.5.4's 151–158 moved, they clashed with ours.

**USB rows and restart**
- `/dev/shmem` takes no folders: the lock is a file (noclobber). No `touch` on hu-omap: `: >`. usb.sh run by mm-ipod inherited LD_PRELOAD and failed mid-update: `unset LD_PRELOAD` first. A dead installer lock is removed. Versions with leading zeros (`v1.5.08`) compare.
- `rghook.c rg_usb_due` takes `USB1 <ms> reboot` too. `usb.sh reboot`: waits up to 2 min for another usb.sh run, then `OnOffDSICommander appreset` (`/opt/core/bin`, `/opt/car/bin`, else `on -f hu-jacinto`), `libcpreboot.so` if the unit still runs 20 s later. Car-verified 2026-12-01.
- Without a CarPlay session the HMI cannot start usb.sh (pid -1): the log says it needs a CarPlay connection.
- Restart CarPlay (`cprestart.h`) ended mm-ipod as meant, but wireless CarPlay did not connect again (no session for 1 min 40 s, connected at the next start). `cprestart.h` stays in the tree, unused.

**Logs**
- Kept logs in `/var/opt/hmi/data/rw/carplaymenu/logs/` (at boot `/fs/sda1/opt/hmi/data/ID5/carplaymenu/logs/`): `cpm.cpp logLine` (8 MB a start), `boot.sh`, `usb.sh`. `boot.sh` turns them into `.1`–`.4` at a boot (not at a relink while the HMI runs). `rghook.log` turns into `.1`–`.4` per CarPlay session (20 MB a session, at most half the free space). `usb.sh copy` takes them all (`kept_` names).
- The car's clock (`hud.h carClock`): the head unit runs on UTC; the cluster's time (e0/xx fkt 515) gives the offset, written to `/dev/shmem/carplaymenu-tz` (`CAR-9`) for usb.sh's file names.

**Installer**
- A turn-by-turn install carries `logs/` into the new settings folder and, once committed, keeps no copy in the backup.
- After a successful install or uninstall the earlier runs' backups (`/var/opt/carplay-advanced-backups/<time>-...`) are removed, this one kept; `originals/` never. The removed names and the free space are printed.

**Found in the car** (test builds v1.5.01–v1.5.03, menu Tests)
- Up to 8 lanes undivided read well enough.
- The colour numbers: [findings/colours.md](findings/colours.md); day and night differ, the driving mode changes nothing.
- The HUD's own lane cells (82/02, 35 and 36) take polygons but draw none, and the built-in navigation never draws them over MOST either (to the HUD during guidance: texts, the distance bar, C07 only): the cluster seems to draw that band itself.

**Upstream ghackt 1.5.2–1.5.6** (upstream's own record: ghackt CHANGELOG)
- 1.5.6: exit names on Ethernet KOMBIs (G series, Supra; `kombi.h` `fitExitRoad`). No effect on F series
- 1.5.5 (ghackt issue #49, Naver Map): the last lanes held until the turn (`rghook.c` `lanes_shown`); switch `lanes_no_hold` for the old way
- 1.5.4: librghook's debug line overran mm-ipod's stack beyond 600 bytes (long Hangul). The next turn (`hud_next`), street fitting (`hud_street_max`, `hud_street_ruler`). Large lane arrows (`hud_lanes_large`) not taken
- 1.5.3: MINI + HUD, transmission type 4 tried once on a silent cluster, the install flushed through `libcpprobe.so` (`CPM_SYNC`)
- 1.5.2: code 41 refusals switch to transmission type 4 (`hud_tx`, `--hud-tx`). A 6WB (taking 0) is unchanged
- Installer 1.5.6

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
- Source at the tag v0.3 (main history starts at v0.4)

</details>

## v0.2 (no release file)

- (not installed) only the texts held during the warning

## v0.1 (no release file)

- (not installed) first draft
