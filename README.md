# GameRank 4.2

GameRank 是一个面向 Apple 中国区 App Store Games 分类的游戏榜单与趋势观察平台。

## 数据功能

- 免费榜、付费榜分别采集 Apple 中国区 Games 分类 RSS，最多 100 款。
- 按真实采集日期浏览历史快照；缺失日期保持缺失，不补零、不插值、不伪造。
- 使用稳定的 App Store 游戏 ID 对比相邻两个成功采集日。
- Apple 官方快照保留数据来源、采集时间、Apple feed 更新时间、条目数和榜单 SHA-256 校验值；可核验的历史第三方回填单独标注来源类型和档案 URL。
- 保留最近 90 个真实采集日期；同一天重复运行更新当天快照，不制造额外日期。
- 采集器在免费榜和付费榜都成功并通过校验后才发布快照；每日工作流同时检查最近七天 AppWinners 档案，第三方数据不会覆盖已有 Apple 快照。

## 数据口径与来源

**主数据源：Apple App Store 官方公开 RSS。**

- 中国区免费榜（Games / genre 6014）：https://itunes.apple.com/cn/rss/topfreeapplications/limit=100/genre=6014/json
- 中国区付费榜（Games / genre 6014）：https://itunes.apple.com/cn/rss/toppaidapplications/limit=100/genre=6014/json

排名按 RSS 返回顺序从 1 开始。榜单代表 Apple 在采集时点公开的榜单顺序，不是下载量或收入数据。Apple 榜单可能在一天内多次变化，因此 GameRank 的每日快照是固定采集时点的观测值，不代表全天最高/最终排名。

每个快照的 provenance.free 与 provenance.paid 保存来源名称与请求 endpoint、storefront、平台、分类、榜单类型和 genre ID、采集时间与 Apple feed 更新时间、实际返回条目数，以及规范化榜单内容 SHA-256。

第三方历史页面仅在日期、国家、iPhone 平台、Games 分类和榜单类型均匹配，且两份榜单通过校验后才作为 `third_party_archive` 导入。参见 docs/data-sources.md。

## 历史数据完整性

data/history.json 只保存已实际采集的快照。七日趋势必须有七个真实日期的可用快照；如果中间缺日，界面和分析应明确显示实际覆盖日期，不得把周度变化摘要当作逐日数据。

仓库现存旧快照没有独立保存来源校验字段，因此保留原始记录，不追溯伪造哈希或采集元数据。自 4.2 版本起新增的快照将带完整来源信息。

## 自动更新

GitHub Actions 工作流位于 .github/workflows/daily-gamerank.yml。

- 每日北京时间 21:00 自动运行（UTC 13:00）。
- 支持在 GitHub Actions 页面手动运行。
- 运行前执行单元测试；采集后校验榜单范围、来源、哈希、日期唯一性和历史顺序。
- 仅在数据文件变化时提交更新。

## 本地测试

```bash
python -m unittest discover -s tests -v
python scripts/collect.py
```

## GitHub Pages

Settings → Pages → Deploy from a branch → main → /(root)。

网站：https://xj200488-sys.github.io/GameRank/
