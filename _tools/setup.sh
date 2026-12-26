#!/usr/bin/env bash
# One-time setup in a fresh Claude workspace, so the scripts in _tools/ can run.
# Assumes the repo is cloned at /home/claude/fambizconsulting-site.
set -e
mkdir -p /home/claude/out /home/claude/fonts /home/claude/tools

# axe-core, for accessibility checks (scripts/axe_all.py)
cd /home/claude/tools
[ -f package.json ] || echo '{}' > package.json
npm install --silent axe-core

# The site's fonts, so screenshots and text measurements match the real site
cd /home/claude/fonts
for pkg in fraunces inter; do
  if [ ! -d "fontsource-$pkg-5.3.0" ]; then
    npm pack --silent "@fontsource/$pkg@5.3.0" >/dev/null
    mkdir -p "fontsource-$pkg-5.3.0"
    tar -xzf "fontsource-$pkg-5.3.0.tgz" -C "fontsource-$pkg-5.3.0"
  fi
done

python3 -c "import playwright" 2>/dev/null || pip install --break-system-packages -q playwright
echo "Setup done. Outputs from test scripts go to /home/claude/out/."
