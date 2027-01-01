#!/usr/bin/env bash
# Runs the image as the documentation asks, and checks its limits: check_image.sh <image>
set -euo pipefail

image=$1
name=pileus-check-$$
trap 'docker rm --force --volumes "$name" >/dev/null 2>&1 || true' EXIT

fail() {
  echo "FAILED: $1" >&2
  docker logs "$name" 2>&1 | tail -20 >&2 || true
  exit 1
}

# Measured inside: what Docker reports depends on how it stores images.
size=$(docker run --rm --entrypoint du --user root "$image" -sxB1000000 / 2>/dev/null | cut -f1)
echo "image: $size MB"
((size < 250)) || fail "the image must stay under 250 MB"

docker run --detach --name "$name" --read-only --cap-drop ALL --security-opt no-new-privileges \
  --env PILEUS_URL=https://auth.example.com \
  --env PILEUS_SECRET_KEY=check-image-check-image-check-image \
  --env PILEUS_SMTP_URL=smtps://pileus%40example.com@mail.example.com \
  --env PILEUS_SMTP_PASSWORD=unused \
  "$image" >/dev/null

health() { docker inspect --format '{{.State.Health.Status}}' "$name"; }
for _ in $(seq 60); do [ "$(health)" = healthy ] && break; sleep 0.5; done
[ "$(health)" = healthy ] || fail "the container is not healthy"

[ "$(docker exec "$name" id -u)" != 0 ] || fail "the container runs as root"
docker run --rm --entrypoint test "$image" -w /opt/pileus && fail "the code can be written"

docker exec "$name" python -c "
import re, urllib.request as http
request = http.Request('http://127.0.0.1:8000/nowhere', headers={'Host': 'auth.example.com', 'Accept-Language': 'fr', 'Cookie': 'many=' + 'x' * 16000})
try:
    http.urlopen(request)
except http.HTTPError as error:
    page = error.read().decode()
assert 'Cette page n’existe pas' in page
http.urlopen('http://127.0.0.1:8000' + re.search('/static/pileus[^\"]+', page)[0])
" || fail "the pages are not translated or have no style"

# Large enough for SQLite to need temporary files.
docker exec "$name" python -c "
import sqlite3
db = sqlite3.connect('/data/large.sqlite3')
db.execute('CREATE TABLE t (a TEXT)')
db.executemany('INSERT INTO t VALUES (?)', ((str(i) * 30,) for i in range(100_000)))
db.execute('CREATE INDEX i ON t (a)')
" || fail "a large table cannot be indexed"

memory=$(($(docker exec "$name" sh -c "awk '/^anon /{print \$2}' /sys/fs/cgroup/memory.stat") / 1000000))
echo "memory at rest: $memory MB"
((memory < 120)) || fail "the memory at rest must stay under 120 MB"

docker restart "$name" >/dev/null
for _ in $(seq 60); do [ "$(health)" = healthy ] && break; sleep 0.5; done
[ "$(health)" = healthy ] || fail "the container is not healthy after a restart"
docker exec "$name" test ! -e /data/backups || fail "a new database was copied for nothing"

docker exec "$name" sh -c 'rm -f /data/pileus.sqlite3-*; echo junk > /data/pileus.sqlite3'
docker exec "$name" pileus healthcheck && fail "the container is healthy without its database"
[[ $(docker logs "$name" 2>&1) == *"database is unavailable"* ]] || fail "the cause is not logged"
echo "OK"
