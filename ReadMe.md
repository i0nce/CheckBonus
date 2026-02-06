# CheckBonus

福彩双色球拍照识别与自动查询中奖工具。

## 1. 目标

构建一个可运行的 MVP 系统，满足以下核心需求：
1. 用户在手机端拍摄双色球票面，通过飞书发送图片。
2. 系统自动识别票面并入票夹。
3. 系统在开奖后自动查询对应期号结果并比对中奖情况。
4. 系统自动推送查询结果到飞书。

## 2. 用户场景与边界

### 2.1 目标用户场景
1. 购票后立即拍照。
2. 通过飞书群机器人发送图片。
3. 无需手动查询，等待开奖后接收通知。

### 2.2 范围内（MVP）
1. 仅支持福彩双色球。
2. 单图单票识别。
3. 自动轮询开奖并比对中奖。
4. 飞书通知（群消息或私聊消息）。

### 2.3 暂不包含
1. 安卓原生 App（优先飞书入口降低成本）。
2. 微信通知（后续可增量接入）。
3. 多彩票玩法。

## 3. 总体架构

```text
[手机拍照]
    |
    v
[飞书群机器人事件回调]
    |
    v
[Ingest API] --> [OCR Adapter] --> [Parse + Validate]
    |                                 |
    |                                 v
    +----------------------------> [PostgreSQL: tickets]
                                      |
                                      v
                               [Scheduler/Cron]
                                      |
                                      v
                           [Draw Fetcher + Checker]
                                      |
                                      v
                               [Feishu Notifier]
```

## 4. 技术选型

1. 后端框架：FastAPI（Python 3.11+）。
2. 数据库：PostgreSQL（开发阶段可先 SQLite，本仓库示例使用 SQLite 快速启动）。
3. ORM：SQLAlchemy。
4. 定时任务：APScheduler。
5. HTTP 客户端：httpx。
6. 运行方式：Docker Compose（后续文档提供）或本地 `uvicorn`。

## 5. 模块设计

1. `app/api`：HTTP 路由与回调入口。
2. `app/services`：业务服务。
3. `app/repositories`：数据库读写。
4. `app/models`：数据模型。
5. `app/schemas`：请求响应结构。
6. `app/jobs`：定时查询任务。
7. `app/integrations`：飞书、OCR、开奖数据源适配器。

## 6. 核心业务流程

### 6.1 入票流程
1. 飞书机器人接收图片事件。
2. 下载图片并生成 `image_hash`。
3. 调用 OCR（当前先支持 mock/规则解析，后续接入云 OCR）。
4. 解析出票据字段：期号、红球、蓝球、注数、金额、票号、购买时间。
5. 数据校验。
6. 落库为 `WAIT_DRAW` 状态。
7. 返回飞书确认消息。

### 6.2 自动查询流程
1. 定时任务每 10 分钟扫描 `WAIT_DRAW` 票据。
2. 拉取对应期号开奖数据（当前预留适配器，支持 mock 数据）。
3. 比对号码命中情况，输出奖级与中奖金额（示例规则引擎）。
4. 更新票据状态为 `CHECKED`。
5. 推送飞书消息。

## 7. 数据模型（MVP）

### 7.1 `tickets`
1. `id`：主键。
2. `issue`：期号。
3. `red_balls`：红球（逗号分隔，6 个）。
4. `blue_ball`：蓝球（1 个）。
5. `bet_count`：注数。
6. `amount`：金额。
7. `ticket_no`：票号（可空）。
8. `purchase_time`：购买时间（可空）。
9. `source_image_url`：图片地址或标识。
10. `image_hash`：图片哈希，去重。
11. `status`：`WAIT_DRAW/CHECKED/FAILED`。
12. `check_result`：中奖结果 JSON。
13. `created_at/updated_at`。

### 7.2 `draw_results`
1. `id`：主键。
2. `issue`：期号（唯一）。
3. `red_balls`：开奖号码红球。
4. `blue_ball`：开奖号码蓝球。
5. `draw_time`：开奖时间。
6. `raw_payload`：原始数据 JSON。

## 8. 接口设计（MVP）

1. `GET /health`：健康检查。
2. `POST /api/v1/feishu/events`：飞书事件回调。
3. `POST /api/v1/tickets`：手动创建票据（便于调试）。
4. `GET /api/v1/tickets`：票据列表。
5. `POST /api/v1/jobs/check-now`：手动触发一次查询任务。

## 9. 配置项

1. `APP_ENV`：运行环境。
2. `DATABASE_URL`：数据库连接。
3. `FEISHU_WEBHOOK_URL`：飞书通知 webhook。
4. `FEISHU_APP_ID`：飞书应用 ID（用于下载图片）。
5. `FEISHU_APP_SECRET`：飞书应用密钥（用于下载图片）。
6. `FEISHU_DOWNLOAD_ENABLED`：是否启用图片下载。
7. `FEISHU_VERIFICATION_TOKEN`：飞书回调 token 校验（可选）。
8. `DRAW_SOURCE_MODE`：`mock|remote`。
9. `DRAW_SOURCE_URL_TEMPLATE`：远程开奖接口 URL 模板，支持 `{issue}` 占位符。
10. `DRAW_SOURCE_TIMEOUT_SECONDS`：开奖接口超时秒数。
11. `DRAW_SOURCE_RETRY_TIMES`：开奖接口重试次数。
12. `DRAW_CACHE_TTL_SECONDS`：开奖数据缓存 TTL（秒）。
13. `OCR_MODE`：`mock|remote`。

## 10. 风险与控制

1. OCR 误识别：低置信度转人工确认（MVP 先标记 `FAILED`）。
2. 数据源不稳定：开奖拉取失败重试，并记录日志。
3. 重复票据：基于 `image_hash + issue + red_balls + blue_ball` 去重。
4. 合规说明：系统仅为辅助查询，不替代官方兑奖依据。

## 11. 里程碑

1. M1：框架搭建与基础接口联通。
2. M2：票据入库与定时任务跑通。
3. M3：开奖比对与飞书通知跑通。
4. M4：文档与部署脚本完善。

## 12. 下一步开发顺序

1. 先搭建 FastAPI 项目框架与数据库模型。
2. 实现飞书事件入票逻辑（先 mock OCR）。
3. 实现开奖抓取适配器（先 mock，后可切 remote）。
4. 实现中奖规则引擎与通知。
5. 补齐开发文档和部署文档。

## 13. 当前实现状态

已完成：
1. FastAPI 项目框架与分层目录。
2. `tickets`、`draw_results` 模型与数据库初始化。
3. 飞书事件入口（兼容简化与真实图片消息结构）。
4. 票据入库、去重、双色球字段校验。
5. 定时任务与手动触发开奖查询。
6. 中奖规则引擎与飞书通知适配器（Webhook）。
7. 飞书图片下载适配器（`image_key` -> 图片字节，含 token 缓存）。
8. 开奖源 `remote` 模式、重试策略与内存缓存。
9. 自动化测试用例（API 流程、开奖适配、中奖规则）。

说明：
1. 当前 OCR 与开奖源为 mock 适配器，便于先跑通主链路。
2. 生产落地时需替换为真实 OCR 与官方开奖数据源。

## 14. 文档入口

1. 快速启动：`docs/quickstart.md`
2. 接口说明：`docs/api.md`
3. 飞书接入：`docs/feishu.md`
4. 开发说明：`docs/dev.md`

## 15. 一键部署

使用脚本：`scripts/deploy.sh`（环境部署）和 `scripts/service.sh`（服务控制）

1. 环境部署：`./scripts/deploy.sh prepare`
2. 环境检查：`./scripts/deploy.sh check`
3. 启动服务：`./scripts/service.sh start`
4. 查看状态：`./scripts/service.sh status`
5. 重启服务：`./scripts/service.sh restart`
6. 停止服务：`./scripts/service.sh stop`
