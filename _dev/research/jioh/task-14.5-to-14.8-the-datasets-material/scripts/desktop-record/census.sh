#!/bin/bash
# The census of the mechanisms the installed desktop ships that start a run
# (spec decision 21): system and user timers with the service each starts,
# enabled user services, autostart entries, cron and anacron jobs; for each
# unit the values it sets. Run inside the guest as the desktop user:
#     bash census.sh > census.txt
export XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus
PROPS=Nice,CPUSchedulingPolicy,CPUSchedulingPriority,IOSchedulingClass,IOSchedulingPriority,CPUWeight,IOWeight,Slice,Type,ExecStart,ConditionACPower,FragmentPath,TriggeredBy

show() { # scope unit
  local sc=$1 u=$2
  systemctl $sc show "$u" -p "$PROPS" --no-pager | sed 's/^/    /'
}

echo "### system timers"
systemctl list-timers --all --no-legend --no-pager | awk '{print $(NF-1)}' | sort -u | while read -r t; do
  [ -z "$t" ] && continue
  svc=$(systemctl show "$t" -p Unit --value)
  echo "== $t -> $svc"
  systemctl show "$t" -p TimersCalendar -p TimersMonotonic -p RandomizedDelayUSec -p Persistent -p UnitFileState --no-pager | sed 's/^/    /'
  show "" "$svc"
done

echo; echo "### user timers"
systemctl --user list-timers --all --no-legend --no-pager | awk '{print $(NF-1)}' | sort -u | while read -r t; do
  [ -z "$t" ] && continue
  svc=$(systemctl --user show "$t" -p Unit --value)
  echo "== $t -> $svc"
  systemctl --user show "$t" -p TimersCalendar -p TimersMonotonic -p RandomizedDelayUSec -p Persistent --no-pager | sed 's/^/    /'
  show --user "$svc"
done

echo; echo "### user services, enabled or static, and their state"
systemctl --user list-unit-files --type=service --no-legend --no-pager | while read -r u state preset; do
  case $state in enabled|static|enabled-runtime|indirect) ;; *) continue ;; esac
  case $u in *@.service) continue ;; esac
  active=$(systemctl --user is-active "$u")
  echo "== $u ($state, $active)"
  show --user "$u"
done

echo; echo "### autostart entries (/etc/xdg/autostart, ~/.config/autostart)"
for f in /etc/xdg/autostart/*.desktop ~/.config/autostart/*.desktop; do
  [ -f "$f" ] || continue
  echo "== $f"
  grep -E '^(Exec|OnlyShowIn|NotShowIn|Hidden|X-GNOME-Autostart-enabled|X-GNOME-Autostart-Phase|X-GNOME-Autostart-Delay|AutostartCondition|X-GNOME-AutoRestart|X-systemd-skip)=' "$f" | sed 's/^/    /'
done

echo; echo "### cron"
for f in /etc/crontab /etc/cron.d/*; do [ -f "$f" ] && { echo "== $f"; grep -vE '^\s*(#|$)' "$f" | sed 's/^/    /'; }; done
for d in /etc/cron.hourly /etc/cron.daily /etc/cron.weekly /etc/cron.monthly; do echo "== $d: $(ls "$d" 2>/dev/null | tr '\n' ' ')"; done
echo "== user crontab: $(crontab -l 2>&1 | head -1)"
echo; echo "### anacron"
grep -vE '^\s*(#|$)' /etc/anacrontab | sed 's/^/    /'
