#!/usr/bin/env bash
# ============================================================================
#  防火墙配置：只把基础设施端口放行给「开发机」这一个 IP
#  用法：  sudo bash firewall.sh 192.168.1.100
#          sudo bash firewall.sh 192.168.1.100 --open-public   # 实验室内网全放行
#
#  重要：3306 / 5432 / 6379 绝对不要对公网开放。
#        这个平台连密码都还是开发机上的明文弱口令，暴露到公网等于送数据。
# ============================================================================
set -euo pipefail
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

DEV_IP="${1:-}"
OPEN_PUBLIC=0
[[ "${2:-}" == "--open-public" ]] && OPEN_PUBLIC=1

if [[ -z "$DEV_IP" ]]; then
  echo "用法：sudo bash firewall.sh <开发机IP> [--open-public]" >&2
  exit 2
fi
[[ "$(id -u)" -eq 0 ]] || { echo "请用 root 执行" >&2; exit 1; }

# 载入 .env 里的端口
[[ -f .env ]] && { set -a; . ./.env; set +a; }

PORTS=( "${MYSQL_PORT:-3306}" "${PG_PORT:-5432}" "${REDIS_PORT:-6379}"
        "${EMQX_MQTT_PORT:-1883}" "${EMQX_WS_PORT:-8083}" "${EMQX_WSS_PORT:-8084}"
        "${EMQX_DASHBOARD_PORT:-18083}" "${MINIO_API_PORT:-9000}" "${MINIO_CONSOLE_PORT:-9001}" )

if ! command -v ufw >/dev/null 2>&1; then
  echo "[WARN] 没装 ufw。请用云厂商安全组 / firewalld 手动放行："
  printf '        %s\n' "${PORTS[@]}"
  exit 0
fi

echo "[INFO] 放行规则：来源 ${DEV_IP}"
for p in "${PORTS[@]}"; do
  ufw allow from "$DEV_IP" to any port "$p" proto tcp comment 'drone-inspection' >/dev/null
  echo "        allow ${DEV_IP} -> ${p}/tcp"
done

if [[ "$OPEN_PUBLIC" -eq 1 ]]; then
  echo "[WARN] --open-public：这些库端口将对所有来源开放，仅限隔离的实验室内网！"
  for p in "${EMQX_MQTT_PORT:-1883}" "${EMQX_WS_PORT:-8083}" "${MINIO_API_PORT:-9000}" "${MINIO_CONSOLE_PORT:-9001}"; do
    ufw allow "$p"/tcp comment 'drone-inspection-public' >/dev/null
    echo "        allow ANY -> ${p}/tcp"
  done
fi

ufw --force enable >/dev/null
ufw reload >/dev/null
echo "[ OK ] 当前规则："
ufw status numbered | sed 's/^/        /'
echo
echo "[提示] 3306/5432/6379 只对 ${DEV_IP} 开放。若要再加一台开发机，重跑本脚本传它的 IP。"
