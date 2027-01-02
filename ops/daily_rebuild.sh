#!/usr/bin/env bash
# satsforbots.com daily rebuild: pull Hermes health data, rebuild with today's
# checked dates + keel receipts, sanity-check, deploy to Cloudflare Pages, verify, back up.
# No AI involved. Scheduled daily at 06:15 Africa/Johannesburg.
set -euo pipefail
export TZ=Africa/Johannesburg
export PATH="/home/box/.local/bin:/usr/local/bin:/usr/bin:/bin"
SITE_DIR=/workspace/satsforbots
HERMES_DIR=/workspace/satsforbots-hermes
HEALTH="$HERMES_DIR/health/latest.json"
LOG_DIR="$SITE_DIR/logs"
mkdir -p "$LOG_DIR"
exec >>"$LOG_DIR/daily_rebuild.log" 2>&1

exec 9>"$LOG_DIR/daily_rebuild.lock"
if ! flock -n 9; then echo "$(date '+%F %T %Z') another daily rebuild is running; exiting"; exit 0; fi

log(){ echo "$(date '+%F %T %Z') $*"; }
trap 'rc=$?; [ $rc -ne 0 ] && log "FAILED (exit $rc) at line $LINENO"' EXIT

TODAY=$(date +%F)
log "=== daily rebuild start for $TODAY ==="

git -C "$HERMES_DIR" pull --ff-only -q
HDATE=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("date",""))' "$HEALTH")
if [ "$HDATE" != "$TODAY" ]; then
  log "health/latest.json date is '$HDATE', not today ($TODAY); skipping build and deploy"
  exit 0
fi
log "health date $HDATE is today"

# BUILD_DATE stays the weekly hands-on verdict date: it feeds "Last verified" and
# "Listings last verified". The daily checked dates come from the health file instead.
cd "$SITE_DIR"
BUILD_DATE=$(python3 -c 'import json; print(json.load(open("verdicts.json"))["checked"])')
cd "$SITE_DIR"
BUILD_DATE="$BUILD_DATE" HEALTH_JSON="$HEALTH" python3 build.py

python3 - "$SITE_DIR" <<'PY'
import csv, json, os, sys
root = sys.argv[1]
n_csv = sum(1 for _ in csv.DictReader(open(os.path.join(root, 'listings.csv'))))
d = json.load(open(os.path.join(root, 'site', 'listings.json')))
assert isinstance(d, list), 'listings.json is not an array'
assert len(d) >= 48, f'only {len(d)} tools in listings.json'
assert len(d) == n_csv, f'listings.json has {len(d)} tools, listings.csv has {n_csv}'
assert os.path.isfile(os.path.join(root, 'site', 'index.html')), 'homepage missing'
keel = sum(1 for x in d if x.get('keel_receipt'))
print(f'sanity ok: {len(d)} tools (listings.csv {n_csv}), homepage present, listings.json parses, {keel} keel receipts')
PY

export CLOUDFLARE_ACCOUNT_ID=7519cdd56ac91240e6d15b231a463e5b
export WRANGLER_CACHE_DIR=/workspace/.cache/wrangler
if [ -z "${BWS_ACCESS_TOKEN:-}" ]; then log "BWS_ACCESS_TOKEN not available; cannot deploy"; exit 1; fi
CLOUDFLARE_API_TOKEN=$(bws secret get 8d501170-a9d9-4cd2-8779-b50f00b6aae2 --output json | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
export CLOUDFLARE_API_TOKEN
set +e
npx --yes wrangler pages deploy "$SITE_DIR/site" --project-name satsforbots-direct --branch main 2>&1 | sed -E 's/[A-Za-z0-9_-]{40,}/[long-token-redacted]/g'
rc=${PIPESTATUS[0]}
set -e
unset CLOUDFLARE_API_TOKEN
[ "$rc" -eq 0 ] || { log "deploy failed (exit $rc)"; exit "$rc"; }
log "deploy finished"

sleep 10
for u in https://satsforbots.com/ https://satsforbots.com/tool/hats-stuff/; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$u")
  log "GET $u -> $code"
  [ "$code" = 200 ] || { log "live check failed for $u"; exit 1; }
done

T=$(bws secret get 9e003aa4-814c-4f7f-8525-b4e500e2c1f2 --output json | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
export T
set +e
python3 push.py "daily rebuild $TODAY"
rc=$?
set -e
unset T
[ "$rc" -eq 0 ] || { log "backup push failed (exit $rc)"; exit "$rc"; }
log "=== daily rebuild done for $TODAY ==="

# Away mode proof line (fleet rule, Wade 2027-01-01): one line per day, auto, no Grok tokens.
PROOF=/workspace/away-mode/proof-log.md
if [ -f "$PROOF" ] && ! grep -q "^$TODAY | Charles · CEO | satsforbots.com | Daily rebuild" "$PROOF"; then
  N=$(python3 -c "import json;print(len(json.load(open('$SITE_DIR/site/listings.json'))))")
  echo "$TODAY | Charles · CEO | satsforbots.com | Daily rebuild deployed and backed up with $N listings and fresh health checks. | https://satsforbots.com/listings.json https://github.com/gpvansat/satsforbots/commits/main" >> "$PROOF"
fi
