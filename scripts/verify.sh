#!/usr/bin/env bash
# Local verification: tests + Docker stack.
# Run from the repo root with the venv active:  bash scripts/verify.sh
set -uo pipefail
cd "$(dirname "$0")/.."

fail=0
check() {  # check "description" expected actual
  if [ "$2" = "$3" ]; then echo "OK    $1"; else echo "FAIL  $1 (expected: $2, got: $3)"; fail=1; fi
}

URL=http://localhost:8003/api/salud
post()      { curl -s -X POST "$URL" -H "Content-Type: application/json" -d "$1"; }
post_code() { curl -s -o /dev/null -w "%{http_code}" -X POST "$URL" -H "Content-Type: application/json" -d "$1"; }
count()     { grep -o '"distance_km"' | wc -l | tr -d ' '; }
wait_for()  { for _ in $(seq 1 30); do curl -fs -o /dev/null "$1" && return 0; sleep 1; done; return 1; }

echo "==> pytest"
python -m pytest -q || fail=1

echo "==> docker compose up"
docker compose up -d --build || { echo "FAIL  docker compose up"; exit 1; }
trap 'docker compose down' EXIT

wait_for http://localhost:8003/docs || { echo "FAIL  API did not start"; docker compose logs --tail=30; exit 1; }
wait_for http://localhost:8501      || { echo "FAIL  UI did not start";  docker compose logs --tail=30; exit 1; }

echo "==> API checks"
valid='{"lat": -34.92, "long": -57.95, "radius_km": 2, "top_n": 3}'
check "valid payload -> 200"       200 "$(post_code "$valid")"
check "valid payload -> 3 results" 3   "$(post "$valid" | count)"

ocean='{"lat": -36.0, "long": -50.0, "radius_km": 1, "top_n": 5}'
check "ocean -> 200"        200 "$(post_code "$ocean")"
check "ocean -> no results" 0   "$(post "$ocean" | count)"

for p in \
  '{"lat": 999, "long": -57.95}' \
  '{"lat": -34.92, "long": -57.95, "radius_km": -1}' \
  '{"lat": -34.92, "long": -57.95, "radius_km": 0}' \
  '{"lat": -34.92, "long": -57.95, "top_n": -1}' \
  '{"lat": -34.92, "long": -57.95, "radius_km": 100000, "top_n": 100000}'; do
  check "invalid payload $p -> 422" 422 "$(post_code "$p")"
done

echo "==> exposure checks"
bind="$(docker compose port api 8003)"
check "API bound to 127.0.0.1" "127.0.0.1" "${bind%%:*}"
check "UI reachable -> 200" 200 "$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8501)"

if [ "$fail" = 0 ]; then echo "ALL CHECKS PASSED"; else echo "SOME CHECKS FAILED"; fi
exit "$fail"