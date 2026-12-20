#!/bin/bash
# Usage: stop-app-scopes.sh baseline FILE   -> write the user manager's scope list to FILE
#        stop-app-scopes.sh stop FILE       -> stop every scope not in FILE
# So that what one start left running is stopped before the next, and the
# session's own autostart scopes (also app-gnome-*.scope) are left alone.
VM_DIR=${VM_DIR:-$HOME/vms/ubuntu-2404-desktop-arm64}
SSH=(ssh -i "$VM_DIR/vm_key" -p 2222 -o UserKnownHostsFile="$VM_DIR/known_hosts" desktop-user@127.0.0.1)
LIST='export XDG_RUNTIME_DIR=/run/user/1000; systemctl --user list-units --type=scope --no-legend --plain | awk "{print \$1}" | sort'
case $1 in
  baseline) "${SSH[@]}" "$LIST" > "$2" ;;
  stop)
    for u in $(comm -13 "$2" <("${SSH[@]}" "$LIST")); do
      echo "stopping $u"
      "${SSH[@]}" "export XDG_RUNTIME_DIR=/run/user/1000; systemctl --user stop '$u'"
    done ;;
esac
