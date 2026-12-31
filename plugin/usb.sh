#!/bin/ksh
# CarPlay Advanced Settings (plugin CarPlayMenu), v1.4: the menu's "Copy logs to USB" and "Install update from USB", without SSH.
#   usb.sh copy   [who]   the logs to the USB stick's top folder, as cpa_<MMDD>_<HHMM>_<kind>.log by each log's start (v1.9;
#                         v1.8.04: its last write), one already there not again, a longer copy of it in its place; no folder made
#   usb.sh reboot [who]   v1.5.02: restarts the head unit (the menu's "Restart head unit"), after any other run (2 minutes at most)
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
# File names and the update log's time are the car's clock (TZ from /dev/shmem/carplaymenu-tz, written by hud.h; else Korean time).
unset LD_PRELOAD
PATH=/bin:/usr/bin:/sbin:/usr/sbin:/proc/boot:$PATH
export PATH
TZF=/dev/shmem/carplaymenu-tz
if [ -f $TZF ]; then
  read -r TZ < $TZF   # a file without a final newline makes read return 1 though TZ is set
  [ -n "$TZ" ] && export TZ
fi
# v1.9.09 (the owner, 2026-12-12: "Korean time, fixed, with a comment"): without carplaymenu-tz (hud.h writes it from the MOST
# cluster's clock, which a G series with the Ethernet KOMBI never sends) the names were UTC: a G32's log of 09:29 was cpa_1212_0029.
# Now Korean time then. An F series keeps its car's clock; a G series abroad gets Korean time in its file names (accepted).
[ -n "$TZ" ] || { TZ=KST-9; export TZ; }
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
# v1.5.02: the logs kept on the disk (boot.sh keeps .1 .. .4 of each): usb.sh's lines and the installer's output go there too
KEEP=/var/opt/hmi/data/rw/carplaymenu/logs
[ -d /var/opt/hmi/data/rw/carplaymenu ] || KEEP=/fs/sda1/opt/hmi/data/ID5/carplaymenu/logs
[ -d $KEEP ] || mkdir -p $KEEP 2>/dev/null
log() { echo "usb.sh ($WHO): $*" >> $LOG; echo "usb.sh ($WHO): $*" >> $KEEP/carplaymenu-usb.log 2>/dev/null; }
result() { echo "$*" > $RES; log "$*"; }
# v2.1 (the owner, 2026-12-18): the progress for the cluster's and the HUD's street line (hud.h usbStep): "R <text>" while it runs
# (hud.h adds the seconds), "D <text>" when done; short English capitals (the cluster shows about 17 whole)
SHOW=/dev/shmem/carplaymenu-usb.show
# v3.0: a second line, this run's number: the same words after another press are shown again (hud.h usbStep)
show() { { echo "$*
$$" > $SHOW; } 2>/dev/null; }
# a run over at once (nothing found): its "R" line for a second first, so a press is seen even when the words stay the same
show_fail() { sleep 1; show "$*"; }
show_end() {  # at the exit: a progress line still running becomes "<what> FAIL" after a failed result, else "<what> END"
  case "$(cat $SHOW 2>/dev/null)" in
    R*) case "$(cat $RES 2>/dev/null)" in fail*) show "D $1 FAIL" ;; *) show "D $1 END" ;; esac ;;
  esac
}

# one at a time: the lock is a file holding the running script's pid, made only if it is not there (noclobber); v1.4's lock was a
# folder, which /dev/shmem cannot hold. If the shell or /dev/shmem cannot do that, the run goes on without the lock (the menu and
# librghook already start one at a time), and says so.
# v1.5.02: "reboot" waits for another run up to 2 minutes (never a reboot in the middle of an install), then gives up without one.
# v1.6 (car, 2026-12-03: an update stuck at "installing" held the lock, and neither "Copy logs to USB" nor "Restart head unit" did
# anything): "copy" only reads, so it goes on beside another run, without the lock; "reboot" still waits 2 minutes, and if the other
# run wrote nothing to its logs in that time it is taken as stuck: the unfinished update log is kept and the unit restarted. A run
# that is still writing is never interrupted.
logsize() { cat $ULOG $LOG 2>/dev/null | wc -c 2>/dev/null | tr -d ' '; }
take_lock() { ( set -C; echo $$ > $LOCK ) 2>/dev/null; }
other_run() {  # the pid of another live run holding the lock, else nothing (a dead run's lock removed)
  op=$(cat $LOCK 2>/dev/null)
  if [ -n "$op" ] && [ "$op" != "$$" ] && kill -0 "$op" 2>/dev/null; then
    echo "$op"
  else
    rm -rf $LOCK
  fi
}
locked= stuck= beside=
take_lock && locked=1
if [ -z "$locked" ]; then
  op=$(other_run)
  if [ -n "$op" ] && [ "$ACT" = reboot ]; then
    log "reboot: another run ($op) is going on: waiting for it (2 minutes at most)"
    echo "run reboot (waiting for $op)" > $RES  # the menu sees it was taken (else it starts usb.sh itself after 3 s)
    show "R REBOOT WAIT"
    size0=$(logsize)
    w=0
    while [ -n "$op" ] && [ $w -lt ${USB_WAIT_S:-120} ]; do  # USB_WAIT_S: tests only
      sleep 2
      w=$((w + 2))
      if take_lock; then locked=1; op=; break; fi
      op=$(other_run)
    done
    if [ -n "$op" ]; then
      size1=$(logsize)
      if [ -n "$size0" ] && [ "$size0" = "$size1" ]; then
        log "reboot: another run ($op) wrote nothing in that time: taken as stuck, restarting the head unit anyway"
        stuck=1
      else
        echo "fail another run ($op) still going on after 2 minutes: no reboot" > $RES
        show "D REBOOT BUSY"
        log "reboot: another run ($op) still going on after 2 minutes: no reboot"
        exit 0
      fi
    fi
  elif [ -n "$op" ] && [ "$ACT" = copy ]; then
    log "copy: another run ($op) is going on: the logs are copied beside it"
    beside=1
  elif [ -n "$op" ]; then
    log "$ACT: another run ($op) is going on"
    echo "fail another run ($op) is going on" > $RES
    [ "$ACT" = update ] && show "D INSTALL BUSY"
    exit 0
  fi
  [ -n "$locked" ] || [ -n "$stuck$beside" ] || take_lock || log "$ACT: no lock ($LOCK cannot be made): going on without it"
fi
# v2.1: a run that ends without its done line (a shell error) still ends the street line's progress
case "$ACT" in copy) SHOWN=COPY ;; update) SHOWN=INSTALL ;; *) SHOWN=REBOOT ;; esac
if [ -n "$stuck$beside" ]; then trap 'show_end $SHOWN' 0; else trap 'rm -f $LOCK; show_end $SHOWN' 0; fi
result "run $ACT"

usb_dirs() {  # the mounted sticks: /mnt/umass... (one folder per partition)
  for d in /mnt/umass*; do
    [ -d "$d" ] && echo "$d"
  done
}
# v3.0 (a car: the install pressed again and again, always "no files": the head unit had not taken the stick yet): waits until a
# stick is there, USB_STICK_S at most, and says so on the street line; 1 when none came
wait_stick() {
  [ -n "$(usb_dirs)" ] && return 0
  log "$ACT: no USB stick (/mnt/umass*) yet: waiting ${USB_STICK_S:-20} s at most; /dev: $(echo /dev/umass*) /mnt: $(echo /mnt/*)"
  w=0
  while [ $w -lt ${USB_STICK_S:-20} ]; do
    show "R WAIT USB"
    sleep 1
    w=$((w + 1))
    if [ -n "$(usb_dirs)" ]; then
      sleep 1  # its other partitions
      log "$ACT: a stick after $w s: $(echo $(usb_dirs))"
      return 0
    fi
  done
  log "$ACT: no stick in $w s; /dev: $(echo /dev/umass*) /mnt: $(echo /mnt/*)"
  return 1
}
stamp() {
  s=$(date +%m%d_%H%M 2>/dev/null)
  [ -n "$s" ] && echo "$s" || echo "x$$"
}

# v1.6.03: each copy's name says what it is and ends in .log (one file sent alone is still clear): rghook_now (this CarPlay session),
# rghook_prev1..4 (the sessions before), menu_now / usb_now / update_now (this boot, in RAM), menu_boot0..4 / usb_boot0..4 /
# update_boot0..4 (kept on the disk: 0 this boot, 1..4 the boots before). The same content may be in a _now and a _boot0 file.
log_name() {
  n=${1##*/}
  case "$1" in
    "$KEEP"/*) w=boot ;;
    /var/iap/*) w=prev ;;
    *) w=now ;;
  esac
  case "$n" in
    rghook*) k=rghook ;;
    carplaymenu-usb*) k=usb ;;
    carplaymenu-update*) k=update ;;
    *) k=menu ;;
  esac
  case "$n" in
    *.log.[1-4]) i=${n##*.} ;;
    *) i= ;;
  esac
  if [ "$k" = rghook ]; then
    if [ -n "$i" ]; then echo "rghook_prev$i.log"; else echo "rghook_now.log"; fi
  elif [ "$w" = boot ]; then
    echo "${k}_boot${i:-0}.log"
  else
    echo "${k}_now.log"
  fi
}
# v1.8.04 (the owner, 2026-12-09: every copy made the same old logs again under a new name): a log is named by the time it was last
# written (ls -l, the car's clock), cpa_<MMDD>_<HHMM>_<kind>.log (rghook, menu, usb, update), and one already on the stick with that
# name and size is not copied again; another log with the same name and another size gets _2, _3 ... Without ls's time (an old
# file shows its year, or no ls) the name is as before: the copy's time and log_name. v1.9: the time is the log's start where it has
# one (start_clock): the same log copied again keeps its name, the longer copy taking the place of the shorter.
log_kind() {
  case "${1##*/}" in
    rghook*) echo rghook ;;
    carplaymenu-usb*) echo usb ;;
    carplaymenu-update*) echo update ;;
    *) echo menu ;;
  esac
}
file_stamp() {  # MMDD_HHMM of the file's last write, else nothing
  set -- $(ls -ld "$1" 2>/dev/null)
  [ $# -ge 8 ] || return 0
  d=$7
  t=$8
  case $t in [0-9]:[0-5][0-9]) t=0$t ;; [0-2][0-9]:[0-5][0-9]) ;; *) return 0 ;; esac
  case $6 in
    Jan) m=01 ;; Feb) m=02 ;; Mar) m=03 ;; Apr) m=04 ;; May) m=05 ;; Jun) m=06 ;;
    Jul) m=07 ;; Aug) m=08 ;; Sep) m=09 ;; Oct) m=10 ;; Nov) m=11 ;; Dec) m=12 ;;
    *) return 0 ;;
  esac
  case $d in [1-9]) d=0$d ;; [0-3][0-9]) ;; *) return 0 ;; esac
  echo "${m}${d}_${t%%:*}${t#*:}"
}
# v1.9: the size from ls (seen working on hu-omap: file_stamp), wc only where ls gives none (wc not seen working there: 2026-12-10
# 09:41 the growing logs of a running boot were not copied again, as if both sizes were empty)
fsize() {
  set -f
  set -- $(ls -ld "$1" 2>/dev/null)
  set +f
  case $5 in [0-9]*) echo "$5"; return 0 ;; esac
  wc -c < "$1" 2>/dev/null | tr -d ' '
}
# v1.9 (the owner, 2026-12-10: a log still being written got a new name at every copy): a log is named by its start, the car's
# clock its first "the car's clock HH:MM:SS" line holds (hud.h, at the menu's start about 14 s after the boot, at a CarPlay
# session's start), so every copy of it has the same name; HH:MM:SS, else nothing
start_clock() {
  set -f  # the words as they are (no file names made of them)
  set -- $(grep "the car's clock" "$1" 2>/dev/null)
  set +f
  while [ $# -gt 1 ]; do
    if [ "$1" = clock ]; then
      case $2 in [0-2][0-9]:[0-5][0-9]:[0-5][0-9]) echo "$2"; return 0 ;; esac
    fi
    shift
  done
}
copy_logs() {
  ts=$(stamp)
  n=0
  same=0
  grown=0
  wait_stick
  show "R COPY"
  # v1.5.02: and the kept ones (this boot's and the four before); rghook.log: five CarPlay sessions (names: log_name)
  LOGS="/var/iap/rghook.log /var/iap/rghook.log.1 /var/iap/rghook.log.2 /var/iap/rghook.log.3 /var/iap/rghook.log.4 \
        /dev/shmem/carplaymenu.log $ULOG $LOG \
        $KEEP/carplaymenu.log $KEEP/carplaymenu.log.1 $KEEP/carplaymenu.log.2 $KEEP/carplaymenu.log.3 $KEEP/carplaymenu.log.4 \
        $KEEP/carplaymenu-usb.log $KEEP/carplaymenu-usb.log.1 $KEEP/carplaymenu-usb.log.2 \
        $KEEP/carplaymenu-usb.log.3 $KEEP/carplaymenu-usb.log.4 \
        $KEEP/carplaymenu-update.log $KEEP/carplaymenu-update.log.1 $KEEP/carplaymenu-update.log.2 \
        $KEEP/carplaymenu-update.log.3 $KEEP/carplaymenu-update.log.4"
  all=0  # v2.1: the logs there are, for "COPY 5/14"
  for f in $LOGS; do
    [ -f "$f" ] && all=$((all + 1))
  done
  for u in $(usb_dirs); do
    if ! (: > "$u/.cpa_test") 2>/dev/null; then  # v1.5: no touch on hu-omap
      log "copy: $u cannot be written"
      continue
    fi
    rm -f "$u/.cpa_test"
    k=0
    for f in /var/iap/rghook.log /var/iap/rghook.log.1 /var/iap/rghook.log.2 /var/iap/rghook.log.3 /var/iap/rghook.log.4 \
             /dev/shmem/carplaymenu.log $ULOG $LOG \
             $KEEP/carplaymenu.log $KEEP/carplaymenu.log.1 $KEEP/carplaymenu.log.2 $KEEP/carplaymenu.log.3 $KEEP/carplaymenu.log.4 \
             $KEEP/carplaymenu-usb.log $KEEP/carplaymenu-usb.log.1 $KEEP/carplaymenu-usb.log.2 \
             $KEEP/carplaymenu-usb.log.3 $KEEP/carplaymenu-usb.log.4 \
             $KEEP/carplaymenu-update.log $KEEP/carplaymenu-update.log.1 $KEEP/carplaymenu-update.log.2 \
             $KEEP/carplaymenu-update.log.3 $KEEP/carplaymenu-update.log.4; do
      [ -f "$f" ] || continue
      k=$((k + 1))
      show "R COPY $k/$all"
      ft=$(file_stamp "$f")
      if [ -n "$ft" ]; then
        # v1.9: the date of the last write, the time of the start (start_clock) where the log has one
        sc=$(start_clock "$f")
        [ -n "$sc" ] && { h=${sc%%:*}; r=${sc#*:}; ft="${ft%_*}_$h${r%%:*}"; }
        base="cpa_${ft}_$(log_kind "$f")"
        sz=$(fsize "$f")
        b="$base.log"
        i=1
        dup=
        while [ -f "$u/$b" ]; do
          if [ -n "$sc" ]; then  # v1.9: the same log (the same start to the second): the longer copy stays
            if [ "$(start_clock "$u/$b")" = "$sc" ]; then
              o=$(fsize "$u/$b")
              if [ "${sz:-0}" -gt "${o:-0}" ]; then dup=grown; else dup=1; fi
              break
            fi
          elif [ "$(fsize "$u/$b")" = "$sz" ]; then
            dup=1
            break
          fi
          i=$((i + 1))
          b="${base}_$i.log"
        done
        if [ "$dup" = 1 ]; then
          same=$((same + 1))
          continue
        fi
        [ "$dup" = grown ] && grown=$((grown + 1))
      else
        b="cpa_${ts}_$(log_name "$f")"
      fi
      if cp "$f" "$u/$b" 2>/dev/null; then
        n=$((n + 1))
      else
        log "copy: $f -> $u failed"
      fi
    done
    g=
    [ "$grown" -gt 0 ] && g=" ($grown longer than the copy there, replaced)"
    [ "$n" -gt 0 ] && { show "D COPY OK"; result "ok $n files to $u$g, $same already there"; return 0; }
    [ "$same" -gt 0 ] && { show "D COPY OK"; result "ok 0 files to $u, all $same already there"; return 0; }
  done
  if [ -n "$(usb_dirs)" ]; then
    show_fail "D COPY FAIL WRITE"
    result "fail no log copied (the stick cannot be written?)"
  else
    show_fail "D COPY FAIL NO USB"
    result "fail no USB stick (/mnt/umass*)"
  fi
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

same_lib() {  # the menu library in use is the one in $1's plugin folder (one of them missing: taken as the same, as before)
  a=$1/plugin/libCarPlayMenu-hud.so b=$PLUGIN/libCarPlayMenu.so
  [ -f "$a" ] && [ -f "$b" ] || return 0
  diff "$a" "$b" > /dev/null 2>&1
}
# v3.0: the folder $1 against its plugin/files.sum (tools/release.py: "<CRC> <bytes> <file>" of every file, as cksum writes them): a copy
# to the stick cut short leaves a file short or empty, and only a library's first bytes were looked at before. Without cksum the sizes
# alone. A folder without the list (made before v3.0) is taken as it is. The first wrong file in $bad
check_files() {
  bad=
  if [ ! -f "$1/plugin/files.sum" ]; then
    grep -q 'files.sum' "$1/VERSION.txt" 2>/dev/null || return 0
    bad=plugin/files.sum
    return 1
  fi
  ck=
  command -v cksum > /dev/null 2>&1 && ck=1
  nf=0
  while read -r crc size f; do
    [ -n "$f" ] || continue
    nf=$((nf + 1))
    if [ ! -f "$1/$f" ] || [ "$(fsize "$1/$f")" != "$size" ]; then
      bad="$f ($(fsize "$1/$f" 2>/dev/null) bytes, not $size)"
      return 1
    fi
    if [ -n "$ck" ]; then
      got=$(cksum < "$1/$f" 2>/dev/null)
      got=${got%% *}
      [ "$got" = "$crc" ] || { bad="$f (its contents)"; return 1; }
    fi
  done < "$1/plugin/files.sum"
  [ $nf -gt 0 ] || { bad=plugin/files.sum; return 1; }
  log "update: $nf files checked (size${ck:+ and CRC})"
  return 0
}

update() {
  show "R INSTALL"
  [ -f $PLUGIN/hud_only ] || { show "D INSTALL FAIL"; result "fail not a HUD-only install: the full plugin is installed from a computer"; return 1; }
  wait_stick || { show_fail "D INSTALL NO USB"; result "fail no USB stick (/mnt/umass*)"; return 1; }
  show "R INSTALL"
  best= bestk=-1
  for u in $(usb_dirs); do
    for d in "$u"/CPA_own_v* "$u"/CPA_own_v*/CPA_own_v*; do
      [ -d "$d/plugin" ] && [ -f "$d/VERSION.txt" ] && [ -f "$d/carplay-advanced.sh" ] || continue
      k=$(vkey "${d##*/}")
      log "update: found $d ($k)"
      if [ "$k" -gt "$bestk" ]; then best=$d; bestk=$k; fi
    done
  done
  [ -n "$best" ] || { log "update: on the stick: $(for u in $(usb_dirs); do echo "$u"/CPA*; done)"; show_fail "D INSTALL NO FILES"; result "fail no CPA_own_v... folder with plugin/, VERSION.txt and carplay-advanced.sh on the stick"; return 1; }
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
  # v2.1: the version installed now is not installed again; a higher or a lower one is. v3.0: only while the menu
  # library in use is that folder's too (another version installed from a computer meanwhile left the name behind)
  if [ "$(cat $DEST/installed 2>/dev/null)" = "$name" ] && same_lib "$best"; then
    show_fail "D SAME VERSION"
    result "ok $name is installed already: nothing installed"
    return 0
  fi
  mkdir -p $DEST || { result "fail cannot make $DEST"; return 1; }
  rm -rf "$DEST/$name"
  cp -r "$best" "$DEST/" || { result "fail cannot copy $best to $DEST"; return 1; }
  if ! check_files "$DEST/$name"; then  # v3.0: the copy on the disk, so what the stick gave and the way here both
    rm -rf "$DEST/$name"
    show_fail "D INSTALL BAD FILE"
    result "fail $name is not whole on the stick: $bad: nothing installed; copy the folder to the stick again"
    return 1
  fi
  log "update: installing $name"
  rm -f $ULOG.kept
  echo "=== $(date 2>/dev/null) $name from $best ($WHO)" > $ULOG
  ( unset LD_PRELOAD; cd "$DEST/$name" && sh carplay-advanced.sh install --payload "$DEST/$name/plugin" --kind id6 --mode hud --yes ) \
    >> $ULOG 2>&1 < /dev/null &
  ip=$!
  while kill -0 $ip 2>/dev/null; do  # v2.1: "INSTALL 3/6": the installer's steps seen in its output so far
    k=0 i=0
    for m in 'Backups first' 'Backups written' 'Plugin files staged' 'wrapper (mm-ipod + librghook) staged' \
             'Links for the switched-on options' 'SUCCESS'; do
      i=$((i + 1))
      grep -q "$m" $ULOG 2>/dev/null && k=$i
    done
    show "R INSTALL $k/6"
    sleep 1
  done
  wait $ip
  rc=$?
  [ -d $KEEP ] || mkdir -p $KEEP 2>/dev/null  # the install may have made the settings folder anew
  [ -s $ULOG ] && cat $ULOG >> $KEEP/carplaymenu-update.log 2>/dev/null  # never an empty file (the phone app's backup copy)
  echo 1 > $ULOG.kept 2>/dev/null  # v1.6: this run's log is in the kept one (reboot_unit keeps an unfinished run's)
  ts=$(stamp)
  u=${best%%/CPA_own_v*}
  cp $ULOG "$u/cpa_${ts}_update.log" 2>/dev/null
  if [ $rc -eq 0 ] && grep -q 'SUCCESS' $ULOG; then
    echo "$name" > $DEST/installed 2>/dev/null  # v2.1: the version installed now
    # v1.6.09: the copies of earlier versions go (each about 2.4 MB, nothing removed them); only after a good install, only folders
    # named CPA_own_v* in $DEST, never the one just installed
    gone=0
    for o in $DEST/CPA_own_v*; do
      if [ -d "$o" ] && [ "$o" != "$DEST/$name" ]; then
        if rm -rf "$o"; then
          gone=$((gone + 1))
          log "update: earlier copy removed: ${o##*/}"
        else
          log "update: earlier copy not removed: ${o##*/}"
        fi
      fi
    done
    log "update: $gone earlier copies removed from $DEST"
    # v1.9.09 (the owner, 2026-12-13): the head unit restarts by itself, at once, after a good install: the installer has ended and
    # the logs are copied (reboot_unit syncs first). After a failed one it does not, so the log on the stick can be read and the
    # unit keeps the version it had. USB_NO_REBOOT: tests only.
    show "D INSTALL OK"
    result "ok $name installed: restarting the head unit"
    REBOOT_TXT="INSTALL OK"  # v2.1: "INSTALL OK 2s" counting until the head unit goes down
    SHOWN=REBOOT
    if [ -z "$USB_NO_REBOOT" ]; then
      log "update: restarting the head unit now"
      reboot_unit
    fi
    return 0
  fi
  show "D INSTALL FAIL"
  result "fail $name not installed (exit $rc): see cpa_${ts}_update.log on the stick"
  return 1
}

# v1.5.02: the menu's "Restart head unit", as the installer's restart_unit: OnOffDSICommander appreset (hu-omap's own, else hu-jacinto's
# through "on -f"), and if the unit still runs 20 s later, libcpreboot.so (sync + sysmgr_reboot). Asked through mm-ipod (root; the
# HMI's own sysmgr_reboot returned in 1.4.1); started by the HMI only without a CarPlay session, where it may fail (then logged).
ONOFF_BINS=${USB_ONOFF_BINS:-'/opt/core/bin/OnOffDSICommander /opt/car/bin/OnOffDSICommander'}  # USB_*: tests only
ONOFF_JACINTO=/net/hu-jacinto/opt/car/bin/OnOffDSICommander
REBOOT_WAIT=${USB_REBOOT_WAIT:-20}
reboot_unit() {
  lib=
  for f in $PLUGIN/libcpreboot.so /fs/sda1/opt/hmi/data/ID5/Plugins/CarPlayMenu/libcpreboot.so; do
    if [ -z "$lib" ] && [ -f "$f" ]; then lib=$f; fi
  done
  onoff= onoff_on=
  for f in $ONOFF_BINS; do
    if [ -z "$onoff" ] && [ -f "$f" ]; then onoff=$f; fi
  done
  if [ -z "$onoff" ] && [ -f $ONOFF_JACINTO ]; then onoff=/opt/car/bin/OnOffDSICommander; onoff_on=hu-jacinto; fi
  if [ -z "$onoff" ] && [ -z "$lib" ]; then
    result "fail neither OnOffDSICommander nor libcpreboot.so found: no reboot"
    return 1
  fi
  if [ -s $ULOG ] && [ ! -f $ULOG.kept ]; then  # v1.6: an update that never finished: what it wrote so far is kept
    { cat $ULOG; echo "=== unfinished: kept at the restart ($(date 2>/dev/null))"; } >> $KEEP/carplaymenu-update.log 2>/dev/null
    echo 1 > $ULOG.kept 2>/dev/null
    log "reboot: the unfinished update's log is kept"
  fi
  log "reboot: the logs are kept in $KEEP (boot.sh keeps them as .1 .. .4)"
  show "R ${REBOOT_TXT:-REBOOTING}"
  rm -f ${PLUGIN%/Plugins/*}/carplaymenu/boot_pending 2>/dev/null  # v2.5: a restart asked for is no failed boot (boot.sh)
  result "ok rebooting (${onoff_on:+on -f $onoff_on }${onoff:-$lib})"
  sync 2>/dev/null
  if [ -n "$onoff" ]; then
    rc=0
    if [ -n "$onoff_on" ]; then on -f $onoff_on $onoff appreset || rc=$?
    else $onoff appreset || rc=$?; fi
    log "reboot: $onoff appreset returned $rc"
    [ $rc -eq 0 ] && sleep $REBOOT_WAIT
    if [ -z "$lib" ]; then
      result "fail $onoff appreset did not restart the head unit, no libcpreboot.so"
      return 1
    fi
    log "reboot: still running: libcpreboot.so"
  fi
  sync 2>/dev/null
  LD_PRELOAD=$lib /bin/cat < /dev/null
  result "fail the reboot did not happen (libcpreboot.so returned)"
  return 1
}

case "$ACT" in
  copy) copy_logs ;;
  update) update ;;
  reboot) reboot_unit ;;
  *) result "fail unknown action '$ACT'" ;;
esac
