# GameRank 数据来源与历史回填规则

## 1. 主数据源

GameRank 当前使用 Apple App Store 中国区 RSS Games 分类（genre ID 6014）：

| 榜单 | 官方公开 RSS |
|---|---|
| 免费榜 | https://itunes.apple.com/cn/rss/topfreeapplications/limit=100/genre=6014/json |
| 付费榜 | https://itunes.apple.com/cn/rss/toppaidapplications/limit=100/genre=6014/json |

采集器将 RSS 返回顺序作为排名（第一个条目为第 1 名），保留 App Store ID、名称、开发者、App Store 链接、图标和分类。RSS 不提供历史查询参数；它只能证明请求时点的当前榜单。因此，过去未被保存的某一天，不能通过重新请求当前 RSS 还原。

## 2. 每日归档

GitHub Actions 每日北京时间 21:00 请求免费榜和付费榜。两份榜单均通过校验后，才写入 data/latest.json 和 data/history.json。每份榜单单独记录完整来源 URL 和数据口径（中国区 / iOS / Games / 免费或付费）、GameRank 抓取时间及 Apple feed 的更新时间字段、返回条目数、规范化榜单数据 SHA-256。

SHA-256 用于发现归档文件内容是否发生变化，不代表 Apple 对数据作了数字签名。Git commit 历史也可用于追溯归档变更。

历史保留最近 90 个实际采集日期。每日同一日期重复执行会替换该日期快照，不会虚增日期数。任何缺失日都保持缺失。

## 3. 第三方交叉核验来源

以下第三方公开页面有助于人工核对日期和榜单口径，但其数据不自动覆盖 Apple RSS 主数据：

- [AppWinners 中国区 iOS Games 免费榜](https://appwinners.eu/charts/ios/cn/free/games)
- [AppWinners 中国区 iOS Games 付费榜](https://appwinners.eu/charts/ios/cn/paid/games)
- [AppWinners 免费榜历史日期目录](https://appwinners.eu/charts/ios/cn/free/games/archive)
- [AppWinners 付费榜历史日期目录](https://appwinners.eu/charts/ios/cn/paid/games/archive)
- [Storelift 中国区 Games 免费榜](https://storelift.net/charts/cn/games/free/)
- [Storelift 中国区 Games 付费榜](https://storelift.net/charts/cn/games/paid/)

使用第三方记录回填前，必须逐条核实：日期、国家 storefront、iOS 平台、Games 分类、免费/付费类型、完整榜单条目和稳定 App ID。若只公开 Top 10、周度变化摘要或历史排名摘要，则不足以恢复 Top 100 的逐日快照。

## 4. AppWinners 可核验逐日档案

AppWinners 提供中国区 iPhone Games 免费榜和付费榜的每日历史页，页面逐日列出榜位，并说明其每日约 06:00 UTC 从公开商店榜单采样。GameRank 的回填程序 `scripts/backfill_appwinners.py` 只读取明确标注日期的归档页，提取稳定 App Store ID 和榜单顺序，并分别保存免费榜、付费榜的来源 URL、观测日期、抓取时间、条目数及 SHA-256。归档来源标记为 `source_type: third_party_archive`，不伪装为 Apple RSS。

- [AppWinners 免费榜历史目录](https://appwinners.eu/charts/ios/cn/free/games/archive)
- [AppWinners 付费榜历史目录](https://appwinners.eu/charts/ios/cn/paid/games/archive)
- [采集方法说明](https://appwinners.eu/methodology)

如果某日已有 Apple 官方快照，回填程序不会覆盖它，只会附加第三方交叉核验信息。免费榜和付费榜必须同日都成功解析、且各自有 10–100 个唯一 App ID，才会导入该日期；任一榜单缺失则整日跳过。每日工作流会在官方采集后运行回填程序，补齐最近七个自然日中可核验的归档日。

## 5. 历史回填政策

- 只导入可直接核验的逐日榜单记录。
- 第三方回填必须保留原始来源 URL、来源采样时间、导入时间和来源标识，并标注 source_type: third_party_archive，不能伪装成 Apple RSS 实时抓取。
- 不得将跨国家、跨平台、畅销榜、非 Games 分类或周度摘要拼接成 GameRank 的每日免费榜/付费榜。
- 无法核实的日期留空；折线图不得插值，连续上升分析不得跨越缺失日期。

## 6. 当前历史覆盖声明

仓库在升级前只保存了 2026-12-12 一份历史快照。此记录保留原样；旧文件没有逐榜单哈希和独立抓取元数据，不会追溯伪造这些字段。新版本从下一次成功运行开始记录完整来源元数据。

即使第三方网站显示“最近 30 天”或“本周变化”，也不能据此声称 GameRank 已拥有七个完整的每日 Top 100 快照。只有 data/history.json 中实际存在且通过质量检查的七个不同日期，才可用于七日折线和七日趋势指标。
