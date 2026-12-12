# GameRank 数据来源与历史回填规则

## 1. 统一数据口径

GameRank 当前覆盖 Apple App Store 的 iPhone Games 分类（genre ID 6014），两个 storefront：

| 市场 | Storefront | 免费榜 | 付费榜 |
|---|---|---|---|
| 中国区 | cn | [Apple RSS](https://itunes.apple.com/cn/rss/topfreeapplications/limit=100/genre=6014/json) | [Apple RSS](https://itunes.apple.com/cn/rss/toppaidapplications/limit=100/genre=6014/json) |
| 美国区 | us | [Apple RSS](https://itunes.apple.com/us/rss/topfreeapplications/limit=100/genre=6014/json) | [Apple RSS](https://itunes.apple.com/us/rss/toppaidapplications/limit=100/genre=6014/json) |

采集器将 RSS 返回顺序作为排名（第一个条目为第 1 名），保留 App Store ID、名称、开发者、App Store 链接、图标和分类。Apple RSS 不提供任意历史日期查询参数；它只能证明请求时点的当前榜单。因此，过去未被保存的某一天，不能通过重新请求当前 RSS 还原。

## 2. 每日归档

GitHub Actions 每日北京时间 21:00 请求 CN 与 US 两个市场的免费榜和付费榜。四份 feed 均成功并通过校验后，才写入归档。两个市场分别存储：

- CN：`data/latest.json`、`data/history.json`
- US：`data/latest-us.json`、`data/history-us.json`

每份榜单单独记录来源 URL、storefront、iPhone 设备、Games 分类、免费/付费类型、GameRank 抓取时间及 Apple feed 更新时间、返回条目数、规范化榜单数据 SHA-256。SHA-256 用于发现归档文件内容是否发生变化，不代表 Apple 对数据作了数字签名。Git commit 历史也可用于追溯归档变更。

历史保留最近 90 个实际采集日期。每日同一日期重复执行会替换该日期快照，不会虚增日期数。任何缺失日都保持缺失。若任一市场任一榜单采集失败，本轮不会发布两个市场的新快照，避免出现不完整的跨市场采集日。

## 3. 第三方历史核验来源

### Ludens Ranking

- [中国区 App Store 免费榜](https://ranking.ludens.com.tw/zh-Hans/cn/ios/free)
- [中国区 App Store 付费榜](https://ranking.ludens.com.tw/zh-Hans/cn/ios/paid)
- [美国区 App Store 免费榜](https://ranking.ludens.com.tw/en/us/ios/free)
- [美国区 App Store 付费榜](https://ranking.ludens.com.tw/en/us/ios/paid)
- [Ludens 数据口径说明](https://ranking.ludens.com.tw/en/about)

Ludens 说明其覆盖中国、美国等 19 个市场，每个市场记录游戏 Top Grossing、Top Free、Top Paid Top 100，每日采集一次，历史记录从 2026-09-07 开始。中国区只提供 App Store。部分日期可能缺少快照或不足 100 条；若页面显示前一次榜单，必须以页面标注的实际快照日期为准。

Ludens 页面说明游戏名称、描述、图标与商标归各自权利人所有，但目前未找到明确授权 GameRank 批量复制并公开再发布完整历史 Top 100 的许可。因此在取得书面许可前，只用于人工交叉核验，不自动抓取或导入其整份榜单。

## 4. 其他来源与使用边界

- [AppWinners 中国区免费榜历史档案](https://appwinners.eu/charts/ios/cn/free/games/archive) 和 [付费榜历史档案](https://appwinners.eu/charts/ios/cn/paid/games/archive)：有逐日历史记录，但其使用条款限制过量自动请求及批量数据集再发布；未获许可前不自动抓取或复制。
- [PastCharts 数据下载说明](https://pastcharts.com/data/)：提供 CSV/JSON 历史下载，但公开的按国家批量文件清单尚未确认包含中国区完整 Games 免费/付费历史。
- [GameQuant 美国区开放数据](https://gamequant.github.io/)：曾发布 CC BY 4.0 美国区每日 Top 25 游戏分类数据集，可作为美国区部分日期的辅助交叉核验；该数据仅覆盖公布的日期和 Top 25，不足以替代完整 Top 100。引用时必须保留署名和许可链接。

第三方数据回填前必须逐条核实：日期、国家 storefront、iOS 平台、iPhone 设备、Games 分类、免费/付费类型、完整条目数、稳定 App ID，以及允许公开再发布的许可。只公开 Top 10/25、周度摘要或单款历史走势的来源，不足以恢复 Top 100 的逐日快照。

## 5. 历史回填政策

- 只导入可直接核验且许可允许再发布的逐日榜单记录。
- 第三方回填必须保留原始来源 URL、来源采样时间、导入时间、来源标识，并标注 `source_type: third_party_archive`，不能伪装成 Apple RSS 实时抓取。
- 不得将跨国家、跨平台、畅销榜、非 Games 分类或周度摘要拼接成每日免费榜/付费榜。
- 无法核实的日期留空；折线图不得插值，连续上升分析不得跨越缺失日期。
- 中国区与美国区的历史分别计算，不能将两个 storefront 混成同一条排名序列。

## 6. 当前历史覆盖声明

截至 2026-12-13，双市场采集器已成功完成首轮：

- 中国区：最新快照 2026-12-13，免费榜 100 条、付费榜 100 条；历史文件有 2026-12-12 和 2026-12-13 两个真实日期。12 月 12 日为旧版快照，未追溯补造元数据。
- 美国区：最新快照 2026-12-13，免费榜 100 条、付费榜 99 条；Apple RSS 当次只返回 99 条付费榜记录，因此按原样保存，不补造第 100 条。历史文件目前只有一个真实日期。

后续每天继续归档，不能声称当前已补齐过去七天。只有对应市场的历史文件中实际存在且通过质量检查的七个不同日期，才可用于七日折线和七日趋势指标。
