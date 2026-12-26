#!/usr/bin/env bash
# ============================================================================
#  无人机巡检平台 · Linux 服务器一键部署脚本（基础设施容器）
#
#  在一台全新的 Ubuntu / Debian 服务器上执行：
#      sudo bash deploy.sh              # 安装 Docker + 起全部基础设施
#      sudo bash deploy.sh --no-docker  # 跳过 Docker 安装（已装好的机器）
#      sudo bash deploy.sh --profile stream   # 额外启动 SRS 推流服务
#
#  脚本做的事：
#    1. 检查系统 / 端口占用 / 磁盘
#    2. 安装 docker-ce + compose 插件（可选）
#    3. 建 .env（不存在时从 .env.example 生成，并提示你改 SERVER_IP 和密码）
#    4. 建数据目录、拉镜像、起容器、等健康检查
#    5. 打印所有对外端口和自检命令
#
#  幂等：可以重复执行，已运行的服务不会被破坏。
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

INSTALL_DOCKER=1
PROFILE_ARGS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --no-docker) INSTALL_DOCKER=0; shift ;;
    --profile)   PROFILE_ARGS+=(--profile "$2"); shift 2 ;;
    -h|--help)
      sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "未知参数：$1（用 --help 看用法）" >&2; exit 2 ;;
  esac
done

# ---------------------------------------------------------------- 输出小工具
c_reset='\033[0m'; c_red='\033[31m'; c_grn='\033[32m'; c_yel='\033[33m'; c_cyn='\033[36m'
info() { echo -e "${c_cyn}[INFO]${c_reset} $*"; }
ok()   { echo -e "${c_grn}[ OK ]${c_reset} $*"; }
warn() { echo -e "${c_yel}[WARN]${c_reset} $*"; }
die()  { echo -e "${c_red}[FAIL]${c_reset} $*" >&2; exit 1; }

[[ "$(id -u)" -eq 0 ]] || die "请用 root 执行：sudo bash deploy.sh"

# ============================================================ 1. 系统预检
info "检查系统环境 ..."

if [[ -r /etc/os-release ]]; then
  . /etc/os-release
  info "系统：${PRETTY_NAME:-unknown}  架构：$(uname -m)"
  case "${ID:-}" in
    ubuntu|debian) : ;;
    *) warn "非 Ubuntu/Debian，Docker 安装步骤可能需要手动调整（脚本会跳过自动安装）"; INSTALL_DOCKER=0 ;;
  esac
else
  warn "读不到 /etc/os-release，跳过系统识别"
fi

case "$(uname -m)" in
  x86_64|aarch64|arm64) : ;;
  *) warn "架构 $(uname -m) 上部分镜像可能没有对应版本" ;;
esac

# 内存：整套基础设施建议 ≥ 2GB
mem_mb=$(awk '/MemTotal/{printf "%d", $2/1024}' /proc/meminfo 2>/dev/null || echo 0)
if [[ "$mem_mb" -gt 0 && "$mem_mb" -lt 1800 ]]; then
  warn "内存只有 ${mem_mb}MB，MySQL 可能启动失败；建议加到 2GB 以上"
else
  ok "内存 ${mem_mb}MB"
fi

# 磁盘：镜像 + 数据建议预留 20GB
avail_gb=$(df -Pk /var/lib 2>/dev/null | awk 'NR==2{printf "%d", $4/1024/1024}')
if [[ -n "${avail_gb:-}" && "$avail_gb" -lt 15 ]]; then
  warn "/var/lib 可用空间仅 ${avail_gb}GB，镜像+数据建议 ≥ 20GB"
else
  ok "磁盘可用 ${avail_gb:-?}GB"
fi

# ============================================================ 2. 安装 Docker
if ! command -v docker >/dev/null 2>&1; then
  if [[ "$INSTALL_DOCKER" -eq 1 ]]; then
    info "未检测到 docker，开始安装 docker-ce ..."
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq
    apt-get install -y -qq ca-certificates curl gnupg >/dev/null
    install -m 0755 -d /etc/apt/keyrings
    if [[ ! -f /etc/apt/keyrings/docker.asc ]]; then
      curl -fsSL https://download.docker.com/linux/"${ID}"/gpg -o /etc/apt/keyrings/docker.asc \
        || die "下载 Docker GPG key 失败，检查服务器能否访问 download.docker.com"
      chmod a+r /etc/apt/keyrings/docker.asc
    fi
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/${ID} ${VERSION_CODENAME} stable" \
      > /etc/apt/sources.list.d/docker.list
    apt-get update -qq
    apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin >/dev/null
    ok "Docker 安装完成：$(docker --version)"
  else
    die "未安装 docker，且指定了 --no-docker。请先手动安装 docker-ce 与 docker compose 插件"
  fi
else
  ok "已安装 $(docker --version)"
fi

if ! docker compose version >/dev/null 2>&1; then
  die "缺少 docker compose 插件（v2）。Ubuntu 请安装 docker-compose-plugin，不要用老的 docker-compose v1"
fi
ok "$(docker compose version | head -1)"

systemctl enable --now docker >/dev/null 2>&1 || true

# ============================================================ 3. 准备 .env
if [[ ! -f .env ]]; then
  [[ -f .env.example ]] || die "缺少 .env.example，请确认整个 deploy-linux 目录都上传了"
  cp .env.example .env
  warn "已从 .env.example 生成 .env —— 请立刻修改 SERVER_IP 和所有密码，然后重跑本脚本"
  echo
  echo "    建议改这几项："
  echo "      SERVER_IP              这台服务器的 IP（开发机 / Pilot2 / 机场都要能访问）"
  echo "      MYSQL_ROOT_PASSWORD    别再沿用开发机的弱口令"
  echo "      PG_PASSWORD"
  echo "      MINIO_ROOT_PASSWORD"
  echo
  echo "    改完执行：  vi .env  &&  sudo bash deploy.sh"
  exit 0
fi

set -a; . ./.env; set +a

# 参数校验：SERVER_IP 必须真实可写，MinIO 签名 URL 依赖它
[[ -n "${SERVER_IP:-}" ]] || die ".env 里 SERVER_IP 为空"
if [[ "${SERVER_IP}" == "127.0.0.1" ]]; then
  warn "SERVER_IP 还是模板里的示例值 127.0.0.1，确认这就是本机地址？"
fi
for v in EMQX_ADMIN_PASSWORD MYSQL_ROOT_PASSWORD PG_PASSWORD MINIO_ROOT_PASSWORD MYSQL_DATABASE PG_DB MINIO_BUCKET; do
  [[ -n "${!v:-}" ]] || die ".env 里 ${v} 为空"
done
ok "配置加载完成，SERVER_IP=${SERVER_IP}"

# ============================================================ 4. 端口占用检查
info "检查端口占用 ..."
port_busy=0
for p in "${MYSQL_PORT:-3306}" "${PG_PORT:-5432}" "${REDIS_PORT:-6379}" \
         "${EMQX_MQTT_PORT:-1883}" "${EMQX_WS_PORT:-8083}" "${EMQX_DASHBOARD_PORT:-18083}" \
         "${MINIO_API_PORT:-9000}" "${MINIO_CONSOLE_PORT:-9001}"; do
  if ss -lntp 2>/dev/null | awk '{print $4}' | grep -qE "[:.]${p}\$"; then
    warn "端口 ${p} 已被占用，要么停掉占用进程，要么在 .env 里改端口"
    port_busy=1
  fi
done
[[ "$port_busy" -eq 0 ]] && ok "端口全部空闲" || warn "存在端口冲突，继续执行但容器可能起不来"

# ============================================================ 5. 目录与权限
info "创建数据目录 ..."
mkdir -p data/mysql data/postgis data/redis data/emqx/data data/emqx/log data/minio

# PostgreSQL 官方镜像要求数据目录属主为 uid 999，否则启动即失败
chown -R 999:999 data/postgis
# Redis 官方镜像以 redis 用户（uid 999）写入；EMQX 以 emqx 用户（uid 1000）写入
chown -R 999:999 data/redis 2>/dev/null || true
chown -R 1000:1000 data/emqx 2>/dev/null || true
ok "数据目录就绪（./data/*）"

# ============================================================ 6. 启动
info "拉取镜像并启动容器（首次约 3~10 分钟，取决于网速）..."
docker compose "${PROFILE_ARGS[@]}" pull --quiet || warn "部分镜像拉取失败，稍后看具体报错"
docker compose "${PROFILE_ARGS[@]}" up -d

# ============================================================ 7. 等健康检查
info "等待服务就绪 ..."
deadline=$((SECONDS + 300))
while [[ $SECONDS -lt $deadline ]]; do
  unhealthy=$(docker compose ps --format '{{.Name}} {{.Health}}' 2>/dev/null \
              | awk '$2!="healthy" && $2!="" {print $1}' | grep -v minio-init || true)
  [[ -z "$unhealthy" ]] && break
  sleep 5
done

echo
docker compose "${PROFILE_ARGS[@]}" ps

# ============================================================ 8. 汇总
echo
ok "部署完成。对外服务一览："
cat <<EOF

  MySQL        ${SERVER_IP}:${MYSQL_PORT:-3306}    库 ${MYSQL_DATABASE} / 用户 root
  PostgreSQL   ${SERVER_IP}:${PG_PORT:-5432}    库 ${PG_DB} / 用户 ${PG_USER}   (含 PostGIS)
  Redis        ${SERVER_IP}:${REDIS_PORT:-6379}    无密码
  EMQX MQTT    ${SERVER_IP}:${EMQX_MQTT_PORT:-1883}
  EMQX WS      ${SERVER_IP}:${EMQX_WS_PORT:-8083}    (DRC 用，路径 /mqtt)
  EMQX 控制台  http://${SERVER_IP}:${EMQX_DASHBOARD_PORT:-18083}
  MinIO API    http://${SERVER_IP}:${MINIO_API_PORT:-9000}    bucket=${MINIO_BUCKET}
  MinIO 控制台 http://${SERVER_IP}:${MINIO_CONSOLE_PORT:-9001}

下一步：
  1) 开防火墙（只放行开发机 IP）：
       sudo bash scripts/firewall.sh <开发机IP>
  2) 回到 Windows 开发机执行：
       powershell -ExecutionPolicy Bypass -File scripts\\patch-to-remote.ps1 -ServerIp ${SERVER_IP}
  3) 如果有存量数据，先按指导书第 6 节导出再导入。

自检：
  bash scripts/healthcheck.sh
EOF
