# 无人机巡检平台 · Docker 基础设施（Linux 服务器）

把 `E:\drone inspection` 的**依赖组件**用 Docker 部署到一台 Linux 服务器；Java / Django / Vue 应用继续在 Windows 开发机上原生运行。

**完整步骤看 `部署指导书.md`。** 这里只放最短路径。

---

## 部署到 Linux 服务器

```bash
# 服务器上（目录假定 /opt/drone-inspection）
cd /opt/drone-inspection
sudo bash deploy.sh                    # 首次：装 Docker、生成 .env 后退出
vi .env                                # 改 SERVER_IP + 三个密码
sudo bash deploy.sh                    # 再跑：拉镜像、起容器、等健康检查
bash scripts/healthcheck.sh            # 逐项体检
sudo bash scripts/firewall.sh <开发机IP>  # 只给开发机放行 3306/5432/6379 等
```

## 开发机侧

```powershell
cd "E:\drone inspection\deploy-linux"
.\scripts\patch-to-remote.ps1 -ServerIp 192.168.1.50 -DryRun   # 预览改动
.\scripts\patch-to-remote.ps1 -ServerIp 192.168.1.50           # 应用（自动备份）
.\scripts\test-remote.ps1 -ServerIp 192.168.1.50 -MysqlPassword 'x' -PgPassword 'y'
cd "E:\drone inspection"; .\start-all.ps1 -Stop; .\start-all.ps1
```

> PowerShell 脚本是**纯 ASCII**，这是刻意的：本机 PowerShell 5.1 用 GBK 解析无 BOM 的 UTF-8 `.ps1`，含中文会直接语法报错。

## 有存量数据时

```powershell
.\scripts\dump-local.ps1                                   # Windows 导出
scp .\migration\*.sql root@192.168.1.50:/opt/drone-inspection/migration/
```
```bash
bash scripts/restore-on-server.sh                          # 服务器导入
```

## 回滚

```powershell
.\scripts\patch-to-remote.ps1 -Revert     # 配置还原
```
```bash
docker compose down                       # 停容器（数据保留）
```

---

## 文件说明

| 文件 | 作用 |
|---|---|
| `docker-compose.yml` | mysql / postgis / redis / emqx / minio / minio-init / srs |
| `.env.example` | 配置模板 |
| `deploy.sh` | 一键部署（幂等） |
| `srs.conf` | SRS 推流配置（`--profile stream` 才启动） |
| `mysql-init/01-init.sql` | 建库 + 开 root 远程账号 |
| `minio-init/create-buckets.sh` | 建 `cloud` 桶 |
| `scripts/healthcheck.sh` | 服务器侧深度自检 |
| `scripts/firewall.sh` | 防火墙（只放行开发机 IP） |
| `scripts/dump-local.ps1` | Windows 导出数据 |
| `scripts/restore-on-server.sh` | 服务器导入数据 |
| `scripts/patch-to-remote.ps1` | Windows 自动改配置 |
| `scripts/test-remote.ps1` | Windows 连通性验证 |

## 三个必须先确认的前提

1. `SERVER_IP` 必须是**开发机 + Pilot2 + 机场都能访问**的地址。
2. 公网服务器上 **3306/5432/6379 不要对公网开放**；这套平台目前还是明文弱口令。
3. 机场/飞机连不上服务器 `1883` 的话，MQTT 相关功能全废 —— 优先选同局域网的服务器，或用反向隧道。
