#!/usr/bin/env bash
#
# Drone inspection platform - start / stop all services on macOS
#
#   ./start-all.sh          start the four services in the background
#   ./start-all.sh stop     stop them
#   ./start-all.sh status   show which ports are up
#
# Python interpreter override (conda env, venv, ...):
#   PYTHON=~/miniforge3/envs/dji/bin/python ./start-all.sh
#
# Services:
#   8004  new-cloud-back-new    DJI Cloud API sample    (Spring Boot 2.7)
#   6789  postgre-back-master   area / waypoint backend (Spring Boot 3.2 + PostGIS)
#   8005  DJI_yolo              detection + media       (Django + Daphne)
#   8086  pilot-cloud-master-v2 main frontend           (Vue 3 + Vite 5)
#
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$ROOT/logs"
PORTS="8004 6789 8005 8086"
PYTHON="${PYTHON:-python3}"

mkdir -p "$LOG_DIR"

port_open() {
    (exec 3<>"/dev/tcp/127.0.0.1/$1") >/dev/null 2>&1
}

owner_pids() {
    lsof -ti "tcp:$1" 2>/dev/null || true
}

stop_all() {
    for p in $PORTS; do
        pids="$(owner_pids "$p")"
        if [ -n "$pids" ]; then
            echo "  port $p: stopping $pids"
            kill $pids 2>/dev/null || true
        fi
    done
    sleep 1
    echo "stopped."
}

status_all() {
    for p in $PORTS; do
        if port_open "$p"; then echo "  $p: UP"; else echo "  $p: down"; fi
    done
}

start_one() {
    name="$1"
    dir="$2"
    cmd="$3"
    if [ ! -d "$dir" ]; then
        echo "  [skip] missing directory: $dir"
        return
    fi
    echo "  $name -> $dir"
    ( cd "$dir" && nohup bash -lc "$cmd" >"$LOG_DIR/$name.log" 2>&1 & echo $! >"$LOG_DIR/$name.pid" )
}

case "${1:-start}" in
    stop)   echo "=== stopping ==="; stop_all; exit 0 ;;
    status) echo "=== status ===";   status_all; exit 0 ;;
    start)  ;;
    *)      echo "usage: $0 [start|stop|status]"; exit 1 ;;
esac

echo "=== preflight ==="
if port_open 8086; then
    echo "  Port 8086 is already in use. Close the existing frontend and run this launcher again."
    exit 1
fi
command -v java >/dev/null 2>&1 || echo "  [warn] java not found       -> brew install openjdk@17"
command -v node >/dev/null 2>&1 || echo "  [warn] node not found       -> brew install node"
command -v mysql >/dev/null 2>&1 || echo "  [warn] mysql client missing -> brew install mysql"
command -v lsof >/dev/null 2>&1 || echo "  [warn] lsof missing (needed by 'stop')"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "  [warn] python not found: $PYTHON   -> set PYTHON=/path/to/python"
fi
for p in $PORTS; do
    if port_open "$p"; then echo "  [warn] port $p already in use - run '$0 stop' first"; fi
done

echo "=== launching ==="
start_one "8004-dji-cloud-api" "$ROOT/new-cloud-back-new"   "./mvnw -pl sample org.springframework.boot:spring-boot-maven-plugin:2.7.12:run"
start_one "6789-postgres"      "$ROOT/postgre-back-master"  "./mvnw spring-boot:run"
start_one "8005-django-yolo"   "$ROOT/DJI_yolo"             "$PYTHON manage.py runserver ${DJANGO_BIND:-127.0.0.1}:8005"
start_one "8086-frontend"      "$ROOT/pilot-cloud-master-v2" "npm run dev"

echo "=== waiting for ports (8004 needs 1-2 min on the first build) ==="
i=0
while [ "$i" -lt 60 ]; do
    up=0
    for p in $PORTS; do
        if port_open "$p"; then up=$((up + 1)); fi
    done
    if [ "$up" -eq 4 ]; then break; fi
    sleep 3
    i=$((i + 1))
done

status_all
echo ""
echo "Frontend : http://127.0.0.1:8086 (use your locally configured accounts)"
echo "health   : curl http://127.0.0.1:6789/uavRouter/getArea"
echo "           curl http://127.0.0.1:8005/api4/date-folders/"
echo "logs     : $LOG_DIR/*.log"
echo "stop     : $0 stop"
