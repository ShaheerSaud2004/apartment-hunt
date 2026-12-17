#!/bin/zsh
# After Chrome saves ~/Downloads/apartment-hunt-raw*.json: merge, commit, push.
set -e
cd "$(dirname "$0")"
RAW=$(ls -t ~/Downloads/apartment-hunt-raw*.json 2>/dev/null | head -1)
[ -z "$RAW" ] && { echo "no raw file in ~/Downloads"; exit 1; }
N=$(/usr/bin/python3 -c "import json,sys;print(len(json.load(open(sys.argv[1]))))" "$RAW")
[ "$N" -lt 10 ] && { echo "only $N listings scraped — not publishing"; exit 1; }
/usr/bin/python3 update.py "$RAW"
rm -f ~/Downloads/apartment-hunt-raw*.json
git add listings.json
git -c user.name="ShaheerSaud2004" -c user.email="ShaheerSaud2004@users.noreply.github.com" commit -q -m "Daily update $(date +%F)" || echo "no changes"
git push -q origin main
echo "published https://shaheersaud2004.github.io/apartment-hunt/"
