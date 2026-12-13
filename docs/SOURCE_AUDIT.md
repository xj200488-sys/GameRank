# GameRank 数据源审计

审计日期：2026-12-13  
范围：美国区 iPhone App Store Games — Top Free / Top Paid  
自动采集预算：免费

## 数据方案

| 数据需求 | 方式 | 自动化 | 说明 |
|---|---|---|---|
| 当前每日排名 | Apple 官方 RSS，US storefront，Games genre 6014 | GitHub Actions 每日运行 | 自动采集主数据源 |
| 历史缺失日期 | 人工核验单日公开页面或提交者提供的历史清单，再录入 JSON | 仅人工 | 不运行第三方批量爬虫 |
| 已有历史快照 | 保留原始 provenance | 不重新导入 | 不把 PastCharts 记录改标为 Apple 或人工单页来源 |

## Apple 官方 RSS

- Top Free: https://itunes.apple.com/us/rss/topfreeapplications/limit=10/genre=6014/json
- Top Paid: https://itunes.apple.com/us/rss/toppaidapplications/limit=10/genre=6014/json

接口提供当前榜单，不提供任意历史日期参数。采集器每榜要求恰好 10 条，校验 App ID、名称、链接、重复 ID，并记录 endpoint、抓取时间、feed 更新时间、entry_count 和 SHA-256。写入采用原子方式。旧快照保留原始记录数量和来源；网页只显示前 10 名。

## 当前七天历史覆盖（2026-12-07 至 2026-12-13）

两榜在七个自然日均有至少 10 条记录，但来源并不相同：
- 12月7日至10日：Top Free 为 AppWinners 单日页面人工转录；Top Paid 为项目提交者提供的当日排名清单，provenance 保存 AppWinners archive 入口链接，但没有日期专属深链接。该付费榜来源可追溯性有限，不能描述为苹果官方历史数据。
- 12月11日：Top Free 来自 PastCharts daily archive；Top Paid 来自 PastCharts monthly archive。
- 12月12日：两榜均来自 PastCharts monthly archive。
- 12月13日：两榜均来自 Apple 官方 RSS。

PastCharts 历史记录保留其原始来源类型、endpoint 和 SHA-256。此前自动月度归档回填已从日常工作流移除；现行自动采集只访问 Apple RSS。

## 人工历史记录政策

历史记录仅可少量人工查看和录入。每条记录应保存：
- provider 和 source_type；
- 原始页面 URL 或明确标注为提交者提供的清单；
- 代表的榜单日期；
- 人工录入时间；
- 榜单类型、条目数及 SHA-256（可计算时）。

不要把归档入口写成日期专属页面；如果来源页面不能独立验证具体日期，应在报告中说明。不得虚构 URL、App ID、名次或日期。没有可靠数据时保持缺失。

## 验收检查

1. 每条日常自动记录都应指向 Apple RSS。
2. 手工录入应保留真实来源和人工录入时间，区分用户提供清单与单日网页转录。
3. 每个榜单至少有 10 个唯一 App ID 和唯一排名。
4. 连续七天只有在两个榜单每天都有至少 10 条记录时才算完成。
5. 任何来源无法独立核验的部分必须披露，不得统一标为 Apple 官方数据。
