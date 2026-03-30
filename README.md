# shorturl

一个基于 `Nginx + Flask + MariaDB + Redis` 的短链接项目，适合作为容器化部署、反向代理、缓存、数据库备份、监控接入等 DevOps 学习实验项目。

## 项目目标

- 提供一个可运行的短链接服务
- 用最小业务功能承载运维实践
- 便于继续扩展监控、日志、备份恢复、CI/CD、安全加固

## 当前架构

- `web`：`Nginx`，负责反向代理和对外暴露 `8080`
- `app`：`Flask + Gunicorn`，负责短链接 API 和跳转逻辑
- `db`：`MariaDB`，存储短链接和访问记录
- `redis`：`Redis`，缓存短链接映射

## 当前功能

- 创建短链接
- 访问短链接并跳转
- 统计短链接访问次数
- 分页列出全部短链接
- 健康检查接口
- Prometheus 指标接口
- 数据库备份脚本

## 目录结构

```text
shorturl/
├── app/
│   ├── app.py
│   ├── config.py
│   ├── db.py
│   ├── gunicorn.conf.py
│   ├── metrics.py
│   ├── requirements.txt
│   └── wsgi.py
├── nginx/
│   └── nginx.conf
├── script/
│   ├── backup_db.sh
│   └── backup_db_clean.sh
├── database_backup/
├── log/
└── docker-compose.yml
```

## 启动方式

在项目根目录执行：

```bash
docker compose up -d --build
```

查看服务：

```bash
docker compose ps
```

停止服务：

```bash
docker compose down
```

## 访问地址

- 应用入口：`http://localhost:8080`
- 健康检查：`http://localhost:8080/health`
- 指标接口：`http://localhost:8080/metrics`

## API 示例

创建短链接：

```bash
curl -X POST "http://localhost:8080/api/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

返回示例：

```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8080/abc123",
  "original_url": "https://example.com"
}
```

查看统计：

```bash
curl "http://localhost:8080/api/stats/abc123"
```

分页查看全部短链接：

```bash
curl "http://localhost:8080/api/urls?page=1&size=20"
```

## 数据说明

项目当前使用两张表：

- `urls`：存储短码、原始链接、创建时间、过期时间
- `visits`：存储访问记录、IP、User-Agent、Referer、访问时间

## 备份脚本

数据库备份脚本位于：

- `script/backup_db.sh`
- `script/backup_db_clean.sh`

当前已经有备份和清理的基础能力，但脚本仍需要继续优化，例如：

- 避免硬编码密码
- 修复变量引用问题
- 去掉对 `sudo` 的依赖
- 增加恢复脚本

## 当前适合作为 DevOps 练习的方向

- 增加 `.env` 配置管理
- 补充 `Makefile` 常用操作入口
- 增加 `.gitignore`
- 增加 `Prometheus + Grafana`
- 增加日志采集方案
- 增加 `healthcheck`
- 增加备份恢复演练
- 增加 CI/CD
- 增加镜像安全扫描

## 注意事项

- 当前配置中存在明文账号密码，仅适合本地学习环境
- 当前 `README`、脚本、Compose 配置仍处于学习型项目阶段，建议逐步演进，不要一次性堆太多功能
