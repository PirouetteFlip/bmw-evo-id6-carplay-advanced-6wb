---
name: upstream-merge
description: Bring a new ghackt nbtevo-carplay-advanced release (1.5.2, 1.5.3, ...) into CPA_own. Use when ghackt publishes a new "NBTEVO-Carplay-Advanced V1.5.x - Update File Only" release or the user asks to merge or compare upstream changes.
---

# Merging an upstream (ghackt) release into CPA_own

CPA_own is upstream plus our changes (mostly `src/hud.h`, `src/hudart.h`, `src/hudshapes.h`, `src/rghook.c`, `src/cpm.cpp`,
`src/texts.py`, `plugin/CarPlayMenu.xml`, `plugin/usb.sh`, `build.sh`). The upstream version we are on is `VERSION=` in
`carplay-advanced.sh`. Merge upstream's own change (old upstream -> new upstream), never "upstream's tree over ours".

## 1. Get both upstream trees

Releases: https://github.com/ghackt/Carplay-advanced-installer/releases. Each has one asset `nbtevo-carplay-advanced-<ver>.zip`
under a tag `UpdateNN` (1.5.1 = Update42, 1.5.2 = Update43, 1.5.3 = Update48, 1.5.4 = Update49). The asset link from the release
page (or `.../releases/expanded_assets/UpdateNN`) is `.../releases/download/UpdateNN/nbtevo-carplay-advanced-<ver>.zip`.

```bash
mkdir -p out/upstream && cd out/upstream
for v in 1.5.1:Update42 1.5.4:Update49; do ver=${v%%:*}; tag=${v##*:}
  curl -fsSL -o $ver.zip https://github.com/ghackt/Carplay-advanced-installer/releases/download/$tag/nbtevo-carplay-advanced-$ver.zip
  mkdir -p $ver && unzip -q -o $ver.zip -d $ver; done
ls */nbtevo-carplay-advanced
```

`out/` is gitignored: the zips are never committed. Read the new versions' sections in their `CHANGELOG.md` first and sort each item:
**take** (fixes that apply to every car), **adapt** (features that touch what we changed), **leave out** (superseded by ours; say why).

## 2. Apply upstream's own change

```bash
O=out/upstream/1.5.1/nbtevo-carplay-advanced N=out/upstream/1.5.4/nbtevo-carplay-advanced
diff -ruN $O $N -x plugin -x '*.so' > out/upstream/1.5.1-1.5.4.diff        # upstream's change only (source, tests, docs)
patch -p3 --dry-run < out/upstream/1.5.1-1.5.4.diff | grep -i -e fail -e reject   # where it meets our changes
```

(`-p3` strips `out/upstream/1.5.1/nbtevo-carplay-advanced/`; check the paths in the diff header.) Apply the clean hunks, then merge
the failed ones by hand in our files, keeping our behaviour. Do not copy upstream's `plugin/*.so`: rebuild with `./build.sh`.

Known meeting points:
- **Menu ids.** Ours: Copy logs to USB 151/152 (component 154), Install update from USB 155/156 (component 158), texts 34/35,
  `build.sh` `keep_rows` 151/155. Upstream 1.5.4 used 151-158 and texts 34/35 for "Show the next turn" and "Large lane arrows".
  Give upstream's new rows free ids (`python3 .claude/skills/hmi-menu/check_menu.py` prints the first free one) and change its tests'
  ids with them. We removed the "HUD effects" submenu (v1.3: "Debug logs" holds the two debug logs); put upstream's HUD rows where they
  fit and keep the menu short.
- **Pictures and lanes.** On a 6WB ours are `hudart.h` + lane boxes (`laneBoxes`, `drawBoxes`); upstream's `hudshapes.h` changes reach
  only the old pictures (6WA, MINI, `hud_art` 0). Keep them for those cars; do not let them change the 6WB look.
- **Camera warning hold** (ours, hud.h): upstream's changes to who may draw when (`navSeen`, `coverStep`) must keep our "warning first
  on the HUD, the cluster goes on".
- **Transmission type** (1.5.2, `hud_tx`): takes effect only on refusals with code 41; our F33 takes 0. Take it as it is.

## 3. Finish

1. `carplay-advanced.sh` `VERSION=` to the new upstream version.
2. `NOTICE`: copy any new `Required Notice:` lines from upstream's NOTICE.
3. `./build.sh`, the tests of the touched files (CLAUDE.md table), then the full suite.
4. README (Korean and English): "원본 반영 버전" table (version, date, "vX.Y부터", what it brings in plain words), "비교 기준: ghackt
   1.5.x", the comparison table if something visible changed. CHANGELOG.md / .en.md: what came from upstream, credited to ghackt.
5. A version via `python3 tools/release.py X.Y` (`--upstream out/upstream/<new>/nbtevo-carplay-advanced` adds the per-file diffs).
6. Tell the user in Korean what came in, what was left out and why, and what to check in the car.
