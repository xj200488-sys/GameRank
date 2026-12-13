# GameRank 数据源与口径（美国区 Apple App Store）

## 榜单范围
- 平台：Apple App Store，iPhone / iOS。
- 地区：美国（US storefront）。
- 分类：Games，Apple genre ID 6014。
- 榜单：Top Free（免费榜）、Top Paid（付费榜）。
- 展示范围：每个榜单 Top 10。

## 官方自动数据源
- 免费榜 RSS：https://itunes.apple.com/us/rss/topfreeapplications/limit=10/genre=6014/json
- 付费榜 RSS：https://itunes.apple.com/us/rss/toppaidapplications/limit=10/genre=6014/json
- 图标元数据：Apple iTunes Lookup API（按 US App Store ID 查询 artwork）。

自动采集脚本：`scripts/collect.py`。图标补齐：`scripts/enrich_artwork.py`。采集器校验每榜恰好 10 条记录，并保存来源 URL、抓取时间、RSS 更新时间、条目数和 SHA-256。

## 历史数据来源
- 2026-12-07 至 2026-12-10：免费榜为 AppWinners 单日页面人工转录；付费榜为项目提交者提供的排名清单，记录了 AppWinners archive 入口，但缺少日期专属深链接。
- 2026-12-11 至 2026-12-12：保留的 PastCharts 历史日档案/月度 CSV 记录。
- 2026-12-13：Apple 官方 RSS 当前快照。

不同来源在 JSON provenance 中保留各自 source_type。PastCharts 记录不是 Apple RSS；提交者提供的清单也不应描述为苹果官方数据。Apple RSS 不支持任意历史日期查询。

## 自动更新
GitHub Actions 工作流 `.github/workflows/gamerank-daily.yml` 每日 15:30 UTC 运行，也可手动触发。它只自动读取 Apple RSS，运行测试、采集、补图并提交 JSON。历史缺口不自动补抓第三方档案。

## 口径限制
榜单名次表示公开商店榜单位置，不代表下载量、收入、活跃用户或市场份额。游戏类型标签是项目内部规则归类，不是 Apple 官方 taxonomy。缺失日期或未进入 Top 10 的游戏不插值、不补成第 11 名。
