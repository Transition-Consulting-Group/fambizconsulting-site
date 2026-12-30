#!/bin/bash
# Run by cPanel (.cpanel.yml) on "Deploy HEAD Commit". Copies the public website files into the web folder.
# Removes only files that an earlier deploy put there and the site no longer has. Never touches tcg-config.php,
# cgi-bin, .well-known, or anything else GoDaddy keeps in that folder.
set -euo pipefail
DEST="${1:?web folder}"
LIST="$(dirname "$DEST")/.tcg-deployed-files"
[ -f index.html ] && [ -f forms/send.php ] && [ -f _godaddy/knowledge.php ] && [ -d "$DEST" ] || { echo "Not the GoDaddy version of the site, or no web folder"; exit 1; }
NEW="$LIST.new"
{ find . \( -path ./.git -o -path ./_tools -o -path ./_godaddy -o -path ./netlify \) -prune -o -type f \
    ! -path ./netlify.toml ! -path ./_redirects ! -path ./README.md ! -path ./.gitignore ! -path ./.cpanel.yml -print | sed 's|^\./||'
  echo syd/knowledge.php; echo 404.shtml; } | LC_ALL=C sort -u > "$NEW"
while IFS= read -r f; do
  src="$f"; [ "$f" = syd/knowledge.php ] && src=_godaddy/knowledge.php
  [ "$f" = 404.shtml ] && src=404.html   # GoDaddy shows 404.shtml, whatever .htaccess says
  mkdir -p "$DEST/$(dirname "$f")"
  cp -f "$src" "$DEST/$f"
  chmod 644 "$DEST/$f"
done < "$NEW"
if [ -f "$LIST" ]; then
  LC_ALL=C comm -23 "$LIST" "$NEW" | while IFS= read -r f; do rm -f "$DEST/$f"; done
fi
mv -f "$NEW" "$LIST"
echo "Deployed $(wc -l < "$LIST") files"
