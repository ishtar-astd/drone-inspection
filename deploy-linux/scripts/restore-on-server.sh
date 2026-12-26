#!/usr/bin/env bash
# ============================================================================
#  Step 2 of the data migration - run this ON THE LINUX SERVER
#
#  Imports the dumps produced by scripts/dump-local.ps1 into the containers.
#
#  Usage:
#      bash scripts/restore-on-server.sh                 # import everything found
#      bash scripts/restore-on-server.sh --mysql-only
#      bash scripts/restore-on-server.sh --pg-only
#      bash scripts/restore-on-server.sh --file migration/cloud_sample-20250101-120000.sql
#
#  Safe to re-run: the MySQL dump uses DROP TABLE IF EXISTS, the PG dump uses
#  --clean --if-exists, so the target is rebuilt from the dump each time.
# ============================================================================
set -euo pipefail
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

c_reset='\033[0m'; c_red='\033[31m'; c_grn='\033[32m'; c_yel='\033[33m'; c_cyn='\033[36m'
info() { echo -e "${c_cyn}[INFO]${c_reset} $*"; }
ok()   { echo -e "${c_grn}[ OK ]${c_reset} $*"; }
warn() { echo -e "${c_yel}[WARN]${c_reset} $*"; }
die()  { echo -e "${c_red}[FAIL]${c_reset} $*" >&2; exit 1; }

DO_MYSQL=1; DO_PG=1; EXPLICIT_FILE=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --mysql-only) DO_PG=0; shift ;;
    --pg-only)    DO_MYSQL=0; shift ;;
    --file)       EXPLICIT_FILE="$2"; shift 2 ;;
    -h|--help)    sed -n '2,18p' "$0"; exit 0 ;;
    *) die "unknown option: $1" ;;
  esac
done

[[ -f .env ]] || die ".env not found - run deploy.sh first"
set -a; . ./.env; set +a

MIG_DIR="${MIG_DIR:-migration}"
[[ -d "$MIG_DIR" ]] || die "dump directory not found: $MIG_DIR (scp the .sql files there first)"

for c in drone-mysql drone-postgis; do
  docker inspect -f '{{.State.Running}}' "$c" >/dev/null 2>&1 \
    || die "container $c is not running - start the stack first (docker compose up -d)"
done

# ---------------------------------------------------------------- MySQL
if [[ "$DO_MYSQL" -eq 1 ]]; then
  echo
  info "=== MySQL import into ${MYSQL_DATABASE} ==="
  if [[ -n "$EXPLICIT_FILE" ]]; then
    mysql_files=( "$EXPLICIT_FILE" )
  else
    mapfile -t mysql_files < <(ls -1t "$MIG_DIR"/cloud_sample*.sql 2>/dev/null || true)
  fi

  if [[ ${#mysql_files[@]} -eq 0 ]]; then
    warn "no cloud_sample*.sql found in $MIG_DIR - skipping MySQL"
  else
    for f in "${mysql_files[@]}"; do
      [[ -f "$f" ]] || die "file not found: $f"
      info "importing $(basename "$f") ..."
      # The dump is taken with --databases, so it creates and selects the DB itself.
      docker exec -i drone-mysql mysql -uroot -p"$MYSQL_ROOT_PASSWORD" \
        --default-character-set=utf8mb4 < "$f" \
        || die "mysql import failed for $f"
      tables=$(docker exec drone-mysql mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -N -B \
               -e "select count(*) from information_schema.tables where table_schema='${MYSQL_DATABASE}';" 2>/dev/null)
      ok "imported $(basename "$f") - ${MYSQL_DATABASE} now has ${tables} tables"
    done

    # The dump may have overwritten root@'%' with the dev box credentials.
    info "re-asserting the remote root account with the server password ..."
    docker exec drone-mysql mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "
      ALTER USER 'root'@'%' IDENTIFIED WITH mysql_native_password BY '${MYSQL_ROOT_PASSWORD}';
      GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' WITH GRANT OPTION;
      FLUSH PRIVILEGES;" >/dev/null
    ok "root@'%' re-created (the dump would otherwise restore the old dev-box password)"
  fi
fi

# ---------------------------------------------------------------- PostgreSQL
if [[ "$DO_PG" -eq 1 ]]; then
  echo
  info "=== PostgreSQL import into ${PG_DB} ==="
  if [[ -n "$EXPLICIT_FILE" ]]; then
    pg_files=( "$EXPLICIT_FILE" )
  else
    mapfile -t pg_files < <(ls -1t "$MIG_DIR"/Cloud*.sql 2>/dev/null || true)
  fi

  if [[ ${#pg_files[@]} -eq 0 ]]; then
    warn "no Cloud*.sql found in $MIG_DIR - skipping PostgreSQL"
  else
    for f in "${pg_files[@]}"; do
      [[ -f "$f" ]] || die "file not found: $f"
      info "importing $(basename "$f") ..."
      # ON_ERROR_STOP=1 stops at the first real error instead of half-importing.
      docker exec -i drone-postgis psql -U "$PG_USER" -d "$PG_DB" \
        -v ON_ERROR_STOP=1 --quiet < "$f" \
        || die "psql import failed for $f"
      ok "imported $(basename "$f")"
    done

    info "verifying PostGIS extension and business tables ..."
    docker exec drone-postgis psql -U "$PG_USER" -d "$PG_DB" -tAc \
      "select 'postgis=' || postgis_version();"
    docker exec drone-postgis psql -U "$PG_USER" -d "$PG_DB" -c \
      "select table_name from information_schema.tables where table_schema='public' order by 1;"
  fi
fi

echo
ok "migration import finished."
echo "  Next: run  bash scripts/healthcheck.sh  and then start the apps on the Windows box."
