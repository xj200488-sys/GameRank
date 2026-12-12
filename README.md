# GameRank 5.0

GameRank 是一个面向 Apple App Store iPhone Games 分类的双市场游戏排行榜与趋势观察平台，覆盖中国区（CN）和美国区（US）。

## 数据功能

- 中国区、美国区分别展示免费榜与付费榜，各最多 100 款。
- 两个市场均使用 Apple 官方公开 RSS，Games 分类 genre ID 6014。
- 按真实采集日期浏览历史快照；缺失日期保持缺失，不补零、不插值、不伪造。
- 使用稳定的 App Store ID 对比相邻两个成功采集日。
- 每份榜单快照保留来源、storefront、iPhone 平台、Games 分类、采集时间、Apple feed 更新时间、条目数和 SHA-256。
- 每日采集两地四份榜单；四份榜单全部通过校验后才写入两个市场的归档文件。
- 每个市场独立保留最近 90 个真实采集日期。

## 数据口径与来源

**主数据源：Apple App Store 官方公开 RSS。**

| 市场 | 免费榜 | 付费榜 |
|---|---|---|
| 中国区 | https://itunes.apple.com/cn/rss/topfreeapplications/limit=100/genre=6014/json | https://itunes.apple.com/cn/rss/toppaidapplications/limit=100/genre=6014/json |
| 美国区 | https://itunes.apple.com/us/rss/topfreeapplications/limit=100/genre=6014/json | https://itunes.apple.com/us/rss/toppaidapplications/limit=100/genre=6014/json |

排名按 RSS 返回顺序从 1 开始。榜单代表 Apple 在采集时点公开的榜单顺序，不是下载量或收入数据。Apple 榜单可能在一天内多次变化，因此 GameRank 的每日快照是固定采集时点的观测值，不代表全天最高/最终排名。

## 数据文件

- 中国区：`data/latest.json`、`data/history.json`
- 美国区：`data/latest-us.json`、`data/history-us.json`

两个市场分开归档，避免同一日期的不同 storefront 相互覆盖。每个快照的 `provenance.free` 与 `provenance.paid` 保存请求 endpoint、storefront、平台、设备、分类、榜单类型、genre ID、采集时间、feed 更新时间、返回条目数和规范化榜单 SHA-256。

第三方历史页面只用于日期与榜位交叉核验。未经提供方明确许可，不会自动抓取并批量再发布第三方完整 Top 100。

## 历史数据完整性

历史文件只保存实际采集的日期。七日趋势必须有七个真实日期的可用快照；中间缺日时，界面和分析应明确显示实际覆盖天数，不得把周度变化摘要当作逐日数据。

旧版中国区快照保留原样，不追溯伪造来源元数据或哈希。美国区从双市场采集器首次成功运行后开始建立独立历史；不会把第三方页面中的排名伪装成 Apple 官方采集。

## 自动更新

GitHub Actions 工作流位于 `.github/workflows/daily-gamerank.yml`。

- 每日北京时间 21:00 自动运行（UTC 13:00）。
- 支持在 GitHub Actions 页面手动运行。
- 运行前执行单元测试；采集后分别校验 CN/US 的榜单条数、来源、storefront、设备、分类、哈希和日期唯一性。
- 只有中国和美国四份榜单全部采集并通过校验后才发布快照。
- 仅在数据文件变化时提交更新。

## 本地测试

```bash
python -m unittest discover -s tests -v
python scripts/collect.py
```

## GitHub Pages

Settings → Pages → Deploy from a branch → main → /(root)。

网站：https://xj200488-sys.github.io/GameRank/
