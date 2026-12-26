#!/bin/sh
# ============================================================================
#  MinIO 建桶脚本（由 minio-init 容器执行一次，跑完容器退出，属正常现象）
#  桶名必须和 application.yml 里的 oss.bucket 一致，否则 8004 上传航线会报错
# ============================================================================
set -eu

echo "[minio-init] 连接 http://minio:9000 ..."
mc alias set drone http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null

# 建桶（已存在不报错）
mc mb --ignore-existing "drone/${MINIO_BUCKET:?MINIO_BUCKET 未设置}"

# 开发环境放开匿名下载，便于浏览器直接看媒体文件；
# 生产环境建议删掉这一行，改用预签名 URL。
mc anonymous set download "drone/${MINIO_BUCKET}" || true

# 自动清理 7 天前未完成的分片上传，避免磁盘被僵尸分片吃满
mc ilm rule add --expire-incomplete-upload 7d "drone/${MINIO_BUCKET}" 2>/dev/null || true

echo "[minio-init] 当前桶列表："
mc ls drone
echo "[minio-init] 完成。"
