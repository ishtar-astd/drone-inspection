#!/usr/bin/env bash
# ============================================================================
#  服务器侧自检：容器状态 + 每个服务真实可用性（不是只看端口通不通）
#  用法： bash scripts/healthcheck.sh
# ============================================================================
set -uo pipefail
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

c_reset='\033[0m'; c_red='\033[31m'; c_grn='\033[32m'; c_yel='\033[33m'; c_cyn='\033[36m'
pass=0; fail=0
ok()   { echo -e "  ${c_grn}PASS${c_reset}  $*"; pass=$((pass+1)); }
bad()  { echo -e "  ${c_red}FAIL${c_reset}  $*"; fail=$((fail+1)); }
skip() { echo -e "  ${c_yel}SKIP${c_reset}  $*"; }

if [[ -f .env ]]; then set -a; . ./.env; set +a; else
  echo "找不到 .env，请在 deploy-linux 目录下执行" >&2; exit 2
fi

echo -e "${c_cyn}== 1. 容器状态 ==${c_reset}"
docker compose ps

echo
echo -e "${c_cyn}== 2. 服务可用性 ==${c_reset}"

# ---- MySQL：真的执行一条 SQL，而不是只 ping 端口
if docker exec drone-mysql mysql -uroot -p"${MYSQL_ROOT_PASSWORD}" -N -B \
     -e "select concat('tables=', count(*)) from information_schema.tables where table_schema='${MYSQL_DATABASE}';" 2>/dev/null \
     | grep -q 'tables='; then
  cnt=$(docker exec drone-mysql mysql -uroot -p"${MYSQL_ROOT_PASSWORD}" -N -B \
        -e "select count(*) from information_schema.tables where table_schema='${MYSQL_DATABASE}';" 2>/dev/null)
  ok "MySQL 8.0 可查询，库 ${MYSQL_DATABASE} 有 ${cnt} 张表"
  # 远程账号是否存在
  if docker exec drone-mysql mysql -uroot -p"${MYSQL_ROOT_PASSWORD}" -N -B \
       -e "select 1 from mysql.user where user='root' and host='%';" 2>/dev/null | grep -q 1; then
    ok "root@'%' 远程账号已存在（开发机可以连过来）"
  else
    bad "缺少 root@'%'，开发机连不上。执行：docker exec -it drone-mysql mysql -uroot -p -e \"CREATE USER 'root'@'%' IDENTIFIED BY '<密码>'; GRANT ALL ON *.* TO 'root'@'%';\""
  fi
else
  bad "MySQL 查询失败，看日志：docker logs drone-mysql --tail 50"
fi

# ---- PostGIS：确认扩展真的装了
pgout=$(docker exec drone-postgis psql -U "${PG_USER}" -d "${PG_DB}" -tAc \
        "select postgis_version();" 2>/dev/null)
if [[ -n "$pgout" ]]; then
  ok "PostgreSQL + PostGIS 正常，postgis_version=${pgout}"
else
  bad "PostGIS 不可用。检查：docker exec -it drone-postgis psql -U ${PG_USER} -d ${PG_DB} -c 'CREATE EXTENSION postgis;'"
fi

# ---- Redis
if [[ "$(docker exec drone-redis redis-cli ping 2>/dev/null)" == "PONG" ]]; then
  ok "Redis 正常（PONG）"
else
  bad "Redis 无响应：docker logs drone-redis --tail 30"
fi

# ---- EMQX：查 Dashboard API 的节点状态
if curl -fsS -u "${EMQX_ADMIN_USERNAME}:${EMQX_ADMIN_PASSWORD}" \
     "http://127.0.0.1:${EMQX_DASHBOARD_PORT:-18083}/api/v4/brokers" 2>/dev/null | grep -q running; then
  ok "EMQX broker 运行中，Dashboard 认证通过"
else
  # 4.4 的接口在小版本间有差异，退化成节点数检查
  if curl -fsS -u "${EMQX_ADMIN_USERNAME}:${EMQX_ADMIN_PASSWORD}" \
       "http://127.0.0.1:${EMQX_DASHBOARD_PORT:-18083}/api/v4/nodes" 2>/dev/null | grep -q running; then
    ok "EMQX 节点运行中"
  else
    bad "EMQX 检查失败：docker logs drone-emqx --tail 50；控制台 http://<IP>:${EMQX_DASHBOARD_PORT:-18083}"
  fi
fi

# ---- MinIO：健康端点 + 桶是否存在
if curl -fsS "http://127.0.0.1:${MINIO_API_PORT:-9000}/minio/health/live" >/dev/null 2>&1; then
  ok "MinIO 存活"
  if docker exec drone-minio sh -c \
       "mc alias set h http://127.0.0.1:9000 \$MINIO_ROOT_USER \$MINIO_ROOT_PASSWORD >/dev/null 2>&1 && mc ls h/${MINIO_BUCKET} >/dev/null 2>&1"; then
    ok "bucket ${MINIO_BUCKET} 存在"
  else
    bad "bucket ${MINIO_BUCKET} 不存在。执行：docker compose run --rm minio-init"
  fi
else
  bad "MinIO 健康检查失败：docker logs drone-minio --tail 50"
fi

# ---- (可选) SRS
if docker ps --format '{{.Names}}' | grep -q drone-srs; then
  if curl -fsS "http://127.0.0.1:${SRS_HTTP_PORT:-1985}/api/v1/versions" >/dev/null 2>&1; then
    ok "SRS 推流服务正常"
  else
    bad "SRS 无响应：docker logs drone-srs --tail 30"
  fi
else
  skip "SRS 未启动（需要时用 docker compose --profile stream up -d）"
fi

echo
echo -e "${c_cyn}== 3. 资源占用 ==${c_reset}"
docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' 2>/dev/null || true
echo
df -h . | sed 's/^/  /'

echo
if [[ "$fail" -eq 0 ]]; then
  echo -e "${c_grn}全部通过（${pass} 项）${c_reset}"
else
  echo -e "${c_red}${fail} 项失败 / ${pass} 项通过${c_reset}"
fi
exit "$(( fail > 0 ? 1 : 0 ))"
