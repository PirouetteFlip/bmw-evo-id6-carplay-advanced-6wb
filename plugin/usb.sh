#!/bin/ksh
# CarPlay Advanced Settings (plugin CarPlayMenu), v1.4: the menu's "Copy logs to USB" and "Install update from USB", without SSH.
#   usb.sh copy   [who]   the logs to the USB stick's top folder, as cpa_<MMDD>_<HHMM>_<name> (no folder made on the stick)
#   usb.sh update [who]   the newest CPA_own_v<version> folder at the stick's top (or the same name inside it, as a zip unpacks), with
#                         plugin/, VERSION.txt and carplay-advanced.sh in it: copied to /fs/sda1/opt/cpa-own and installed like the
#                         manual install (install --mode hud --yes; the installer keeps its backup and rolls back on an error). Only
#                         the HUD-only install: the full plugin's install checks the HMI by hash, which needs a computer.
# Started by the menu plugin (in the HMI) or, asked through /dev/shmem/carplaymenu-usbreq, by librghook inside mm-ipod (who: hmi or
# mm-ipod). One run at a time. The result for the menu: /dev/shmem/carplaymenu-usb.result ("run ...", then "ok ..." or "fail ...");
# every step in /dev/shmem/carplaymenu-usb.log, the installer's output in /dev/shmem/carplaymenu-update.log (also copied to the stick).
# Runs from a copy in /dev/shmem, so an update can replace the plugin folder under it.
# v1.5 (found in the car, 2026-11-30): QNX's /dev/shmem takes no folders (mkdir: "Function not implemented"), so the lock is a file;
# hu-omap has no touch; started by mm-ipod the script inherited its LD_PRELOAD (librghook), and once the update moved that library
# away every command failed ("Could not preload library") and the installer's rollback with them: LD_PRELOAD is dropped first.
# File names and the update log's time are the car's clock (TZ from /dev/shmem/carplaymenu-tz, written by hud.h; else UTC).
unset LD_PRELOAD
PATH=/bin:/usr/bin:/sbin:/usr/sbin:/proc/boot:$PATH
export PATH
TZF=/dev/shmem/carplaymenu-tz
if [ -f $TZF ]; then
  read -r TZ < $TZF   # a file without a final newline makes read return 1 though TZ is set
  [ -n "$TZ" ] && export TZ
fi
SELF=/dev/shmem/carplaymenu-usb.sh
case "$0" in
  "$SELF") ;;
  *) K=/bin/ksh; [ -x $K ] || K=/bin/sh
     cp "$0" "$SELF" 2>/dev/null && exec $K "$SELF" "$@" ;;
esac
ACT=$1
WHO=${2:-?}
RES=/dev/shmem/carplaymenu-usb.result
LOG=/dev/shmem/carplaymenu-usb.log
ULOG=/dev/shmem/carplaymenu-update.log
LOCK=/dev/shmem/carplaymenu-usb.lock
DEST=/fs/sda1/opt/cpa-own
PLUGIN=/var/opt/hmi/data/rw/Plugins/CarPlayMenu
log() { echo "usb.sh ($WHO): $*" >> $LOG; }
result() { echo "$*" > $RES; log "$*"; }

# one at a time: the lock is a file holding the running script's pid, made only if it is not there (noclobber); v1.4's lock was a
# folder, which /dev/shmem cannot hold. If the shell or /dev/shmem cannot do that, the run goes on without the lock (the menu and
# librghook already start one at a time), and says so.
take_lock() { ( set -C; echo $$ > $LOCK ) 2>/dev/null; }
if ! take_lock; then
  op=$(cat $LOCK 2>/dev/null)
  if [ -n "$op" ] && [ "$op" != "$$" ] && kill -0 "$op" 2>/dev/null; then
    log "$ACT: another run ($op) is going on"
    exit 0
  fi
  rm -rf $LOCK
  take_lock || log "$ACT: no lock ($LOCK cannot be made): going on without it"
fi
trap 'rm -f $LOCK' 0
result "run $ACT"

usb_dirs() {  # the mounted sticks: /mnt/umass... (one folder per partition)
  for d in /mnt/umass*; do
    [ -d "$d" ] && echo "$d"
  done
}
stamp() {
  s=$(date +%m%d_%H%M 2>/dev/null)
  [ -n "$s" ] && echo "$s" || echo "x$$"
}

copy_logs() {
  ts=$(stamp)
  n=0
  for u in $(usb_dirs); do
    if ! (: > "$u/.cpa_test") 2>/dev/null; then  # v1.5: no touch on hu-omap
      log "copy: $u cannot be written"
      continue
    fi
    rm -f "$u/.cpa_test"
    for f in /var/iap/rghook.log /var/iap/rghook.log.1 /var/iap/rghook.log.2 /dev/shmem/carplaymenu.log $ULOG $LOG; do
      [ -f "$f" ] || continue
      b=${f##*/}
      if cp "$f" "$u/cpa_${ts}_$b" 2>/dev/null; then
        n=$((n + 1))
      else
        log "copy: $f -> $u failed"
      fi
    done
    [ "$n" -gt 0 ] && { result "ok $n files to $u (cpa_${ts}_...)"; return 0; }
  done
  [ -n "$(usb_dirs)" ] && result "fail no log copied (the stick cannot be written?)" || result "fail no USB stick (/mnt/umass*)"
  return 1
}

vkey() {  # CPA_own_v1.4.2 -> 1004002 (the version's three numbers, for comparing)
  v=${1##*CPA_own_v}
  v=${v%%[!0-9.]*}
  a=${v%%.*}; r=${v#"$a"}; r=${r#.}
  b=${r%%.*}; r=${r#"$b"}; r=${r#.}
  c=${r%%.*}
  # v1.5.01: test builds are v1.5.01, v1.5.02, ...; ksh reads 08 / 09 as bad octal: the leading zeros go first
  while [ "${a#0}" != "$a" ]; do a=${a#0}; done
  while [ "${b#0}" != "$b" ]; do b=${b#0}; done
  while [ "${c#0}" != "$c" ]; do c=${c#0}; done
  echo $(( ${a:-0} * 1000000 + ${b:-0} * 1000 + ${c:-0} ))
}

update() {
  [ -f $PLUGIN/hud_only ] || { result "fail not a HUD-only install: the full plugin is installed from a computer"; return 1; }
  best= bestk=-1
  for u in $(usb_dirs); do
    for d in "$u"/CPA_own_v* "$u"/CPA_own_v*/CPA_own_v*; do
      [ -d "$d/plugin" ] && [ -f "$d/VERSION.txt" ] && [ -f "$d/carplay-advanced.sh" ] || continue
      k=$(vkey "${d##*/}")
      log "update: found $d ($k)"
      if [ "$k" -gt "$bestk" ]; then best=$d; bestk=$k; fi
    done
  done
  [ -n "$best" ] || { result "fail no CPA_own_v... folder with plugin/, VERSION.txt and carplay-advanced.sh on the stick"; return 1; }
  name=${best##*/}
  # v1.5: an installer lock left by a run that died (its pid gone) is removed, as by hand over SSH; a live run is left alone
  IL=/var/opt/carplay-advanced.lock
  if [ -d $IL ]; then
    ip=$(cat $IL/pid 2>/dev/null)
    if [ -n "$ip" ] && kill -0 "$ip" 2>/dev/null; then
      result "fail another install ($ip) is going on"
      return 1
    fi
    rm -rf $IL && log "update: the installer's stale lock removed (pid ${ip:-none}, not running)"
  fi
  mkdir -p $DEST || { result "fail cannot make $DEST"; return 1; }
  rm -rf "$DEST/$name"
  cp -r "$best" "$DEST/" || { result "fail cannot copy $best to $DEST"; return 1; }
  log "update: installing $name"
  echo "=== $(date 2>/dev/null) $name from $best ($WHO)" > $ULOG
  ( unset LD_PRELOAD; cd "$DEST/$name" && sh carplay-advanced.sh install --payload "$DEST/$name/plugin" --kind id6 --mode hud --yes ) >> $ULOG 2>&1
  rc=$?
  ts=$(stamp)
  u=${best%%/CPA_own_v*}
  cp $ULOG "$u/cpa_${ts}_update.log" 2>/dev/null
  if [ $rc -eq 0 ] && grep -q 'SUCCESS' $ULOG; then
    result "ok $name installed: restart the head unit"
    return 0
  fi
  result "fail $name not installed (exit $rc): see cpa_${ts}_update.log on the stick"
  return 1
}

case "$ACT" in
  copy) copy_logs ;;
  update) update ;;
  *) result "fail unknown action '$ACT'" ;;
esac
