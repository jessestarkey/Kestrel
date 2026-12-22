#!/bin/bash
# Records a host's volatile state for an incident, from a live response session.
# RS-2.3.1, under infra/response/collection.yaml and IRP Section 4.
#
# Live response runs it as: run kestrel-collect-volatile.sh -parameters "<incident>"
# It reads state and changes nothing on the host. It writes one file, prints the file's
# path and SHA-384, and the playbook then takes the file with getfile.
set -euo pipefail

incident="${1:?incident key, such as INC-2029-0001}"
[[ "$incident" =~ ^INC-[0-9]{4}-[0-9]{4}$ ]] || { echo "Not an incident key: $incident" >&2; exit 2; }

dir=/var/tmp/kestrel-evidence
mkdir -p -m 700 "$dir"
out="$dir/$incident-$(hostname -s)-volatile.txt"

{
  echo "== host $(hostname -f) incident $incident collected $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "== processes";        ps -eo pid,ppid,user,lstart,args --sort=pid
  echo "== sockets";          ss -tunap
  echo "== neighbors";        ip neigh show
  echo "== routes";           ip route show table all
  echo "== sessions";         who -a
  echo "== loaded modules";   lsmod
  echo "== running units";    systemctl list-units --type=service --state=running --no-pager
  echo "== timers";           systemctl list-timers --all --no-pager
  echo "== open deleted files"; find /proc/[0-9]*/fd -lname '*(deleted)' -printf '%p -> %l\n' 2>/dev/null || true
} > "$out" 2>&1

echo "$out $(sha384sum "$out" | cut -d' ' -f1)"
