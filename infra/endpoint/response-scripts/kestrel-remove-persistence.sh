#!/bin/bash
# Removes one persistence item an incident confirmed, from a live response session.
# DI-5.5.3, under infra/endpoint/response.yaml and CMP Section 7.
#
# Live response runs it as: run kestrel-remove-persistence.sh -parameters "<kind> <name> <incident>"
# where kind is unit, cron, or key. It removes exactly the named item and nothing else,
# and prints what it removed, which the session's command log keeps.
set -euo pipefail

kind="${1:?kind is unit, cron, or key}"
name="${2:?name of the item to remove}"
incident="${3:?incident key, such as SEC-1234}"

[[ "$incident" =~ ^SEC-[0-9]+$ ]] || { echo "Not an incident key: $incident" >&2; exit 2; }

case "$kind" in
  unit)
    [[ "$name" =~ ^[A-Za-z0-9@._-]+\.(service|timer|path|socket)$ ]] || { echo "Not a unit name: $name" >&2; exit 2; }
    path="$(systemctl show -p FragmentPath --value "$name")"
    [ -n "$path" ] || { echo "No unit named $name" >&2; exit 1; }
    systemctl disable --now "$name"
    echo "removed unit $name from $path"
    rm -f -- "$path"
    systemctl daemon-reload
    ;;
  cron)
    # The name is the file under /etc/cron.d or a user's crontab, as user:NAME.
    if [[ "$name" == user:* ]]; then
      user="${name#user:}"
      [[ "$user" =~ ^[a-z_][a-z0-9_-]*$ ]] || { echo "Not a user name: $user" >&2; exit 2; }
      crontab -l -u "$user"
      crontab -r -u "$user"
    else
      [[ "$name" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "Not a cron file name: $name" >&2; exit 2; }
      cat -- "/etc/cron.d/$name"
      rm -f -- "/etc/cron.d/$name"
    fi
    echo "removed cron $name"
    ;;
  key)
    # The name is user:FINGERPRINT, the SHA256 fingerprint ssh-keygen prints.
    user="${name%%:*}"
    fingerprint="${name#*:}"
    home="$(getent passwd "$user" | cut -d: -f6)"
    keys="$home/.ssh/authorized_keys"
    [ -f "$keys" ] || { echo "No authorized_keys for $user" >&2; exit 1; }
    kept="$(mktemp)"
    found=0
    while IFS= read -r line; do
      if [ -n "$line" ] && [ "$(ssh-keygen -lf - <<<"$line" 2>/dev/null | awk '{print $2}')" = "$fingerprint" ]; then
        echo "removed key $line"
        found=1
      else
        printf '%s\n' "$line" >> "$kept"
      fi
    done < "$keys"
    [ "$found" = 1 ] || { rm -f "$kept"; echo "No key $fingerprint for $user" >&2; exit 1; }
    cat "$kept" > "$keys"
    rm -f "$kept"
    ;;
  *)
    echo "kind is unit, cron, or key" >&2
    exit 2
    ;;
esac
echo "KESTREL-REMOVED $kind $name for $incident"
