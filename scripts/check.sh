#!/usr/bin/env bash
set -euo pipefail
pages=$(mktemp)
trap 'rm -f "$pages"' EXIT
gh api --paginate 'repos/Fenix46/kstuff-ng-14.xx/releases?per_page=100' |
  jq -s 'map(map({id, tag_name, published_at, prerelease, draft}))' > "$pages"
python3 -B scripts/update.py < "$pages"
