-- ============================================================================
--  MySQL 初始化脚本（仅在该容器「第一次创建数据目录」时执行一次）
--  官方 mysql 镜像的 entrypoint 会对本目录下的 .sql / .sh 做环境变量替换，
--  所以 ${MYSQL_ROOT_PASSWORD} 会取 .env 里的值，这里不用写死明文。
--  文件名 01- 保证先执行；后续可以继续加 02-xxx.sql
-- ============================================================================

-- 允许开发机（Windows）用 root 远程连入（本机现状也是 root 直连）。
-- 保留 mysql_native_password 以兼容老驱动；compose 里已把默认插件设成它。
ALTER USER 'root'@'%' IDENTIFIED WITH mysql_native_password BY '${MYSQL_ROOT_PASSWORD}';
GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' WITH GRANT OPTION;

-- 历史遗留：开发机上还有一个空的 cloud 库，建出来避免后续脚本找不到
CREATE DATABASE IF NOT EXISTS `cloud`
  DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

FLUSH PRIVILEGES;
