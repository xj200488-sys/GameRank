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

## 4. 第三方历史来源与使用边界

AppWinners 提供中国区 iPhone Games 免费榜和付费榜的逐日档案页，可用于人工核对日期和榜单口径：[免费榜档案](https://appwinners.eu/charts/ios/cn/free/games/archive)、[付费榜档案](https://appwinners.eu/charts/ios/cn/paid/games/archive)、[采集方法](https://appwinners.eu/methodology)。其 FAQ 说明每日约 06:00 UTC 采样；但其使用条款明确禁止对站点/数据主机进行过量自动请求，并禁止转售为批量数据集。因此，在取得提供方明确许可前，GameRank 不会自动抓取并公开复制其整份 Top 100 档案。仅有网页可见并不等于获得批量再发布许可。

PastCharts 提供免密钥的公开 CSV/JSON 历史下载，但其当前公开的按国家批量文件清单不包含中国 storefront；因此不能将其他国家数据代替中国区数据。[数据下载说明](https://pastcharts.com/data/)。Appdex 提供可自由使用并要求署名的每日榜单文件，但目前公开数据不是可核验的中国区 Games 免费榜/付费榜七日逐日完整归档。[Appdex 数据说明](https://tools.appdex.co/app-store-data)。

在获得书面授权或找到许可明确、口径完全匹配的来源前，第三方数据只用于交叉核验和来源研究，不进入 GameRank 主历史文件。

## 5. 历史回填政策

- 只导入可直接核验且许可允许再发布的逐日榜单记录。
- 第三方回填必须保留原始来源 URL、来源采样时间、导入时间和来源标识，并标注 `source_type: third_party_archive`，不能伪装成 Apple RSS 实时抓取。
- 不得将跨国家、跨平台、畅销榜、非 Games 分类或周度摘要拼接成 GameRank 的每日免费榜/付费榜。
- 无法核实的日期留空；折线图不得插值，连续上升分析不得跨越缺失日期。

## 6. 当前历史覆盖声明

截至 2026-12-13，仓库保存了 2026-12-12 和 2026-12-13 两个真实采集日期。12 月 12 日是升级前的旧快照，保留原样；旧文件没有逐榜单哈希和独立抓取元数据，不会追溯伪造这些字段。12 月 13 日起的新快照由 Apple 中国区 Games RSS 采集并保存完整来源元数据。由于尚未取得第三方批量再发布许可，12 月 7–11 日虽能在 AppWinners 页面核对到档案日期，但不会把其整份 Top 100 复制进公开仓库。

即使第三方网站显示“最近 30 天”或“本周变化”，也不能据此声称 GameRank 已拥有七个完整的每日 Top 100 快照。只有 data/history.json 中实际存在且通过质量检查的七个不同日期，才可用于七日折线和七日趋势指标。
