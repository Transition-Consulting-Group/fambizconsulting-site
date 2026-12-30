#!/bin/bash
# Run every minute by a cPanel cron job. Publishes new commits on GitHub's `godaddy` branch to the live site.
# Does nothing when there is nothing new. Only moves forward: to undo a change, push a revert (never force-push).
# Log (only updates and errors): ~/tcg-publish.log
main() {
  umask 022
  export PATH="/usr/local/cpanel/3rdparty/bin:/usr/local/bin:/usr/bin:/bin:$PATH" GIT_TERMINAL_PROMPT=0
  local web="${1:-$HOME/public_html}" log="$HOME/tcg-publish.log" mark="$HOME/.tcg-published-commit" out new
  cd "$(dirname "${BASH_SOURCE[0]}")/.." || return 1
  exec 9> "$HOME/.tcg-publish.lock"; flock -n 9 || return 0     # the last run is still going
  say() { echo "$(date '+%F %T') $*" >> "$log"; tail -n 300 "$log" > "$log.tmp" && mv -f "$log.tmp" "$log"; }
  [ "$(git symbolic-ref --short -q HEAD)" = godaddy ] || { say "ERROR: the godaddy branch isn't checked out"; return 1; }
  out=$(timeout 50 git fetch -q origin godaddy 2>&1) || { say "ERROR fetching: $out"; return 1; }
  new=$(git rev-parse FETCH_HEAD)
  [ "$new" = "$(cat "$mark" 2>/dev/null)" ] && return 0
  out=$(git merge -q --ff-only FETCH_HEAD 2>&1) || { say "ERROR updating: $out"; return 1; }
  out=$(bash _godaddy/deploy.sh "$web" 2>&1) || { say "ERROR publishing ${new:0:7}: $out"; return 1; }
  echo "$new" > "$mark"
  echo "$new" > "$web/version.txt"; chmod 644 "$web/version.txt"     # https://fambizconsulting.com/version.txt shows what is live
  say "Published ${new:0:7}: $out"
}
main "$@"; exit $?
