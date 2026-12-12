# GameRank 2.0

GameRank 是一个面向 Apple 中国区 App Store Games 分类的游戏榜单与趋势观察平台。

## 功能
- 免费榜、付费榜各采集最多 100 款游戏。
- 按真实采集日期浏览历史快照；当前不足 7 天时不会伪造历史。
- 与前一个真实采集日比较排名，识别上升、下降和新上榜游戏。
- 前三名领奖台、榜单搜索、游戏历史排名趋势。
- 数据实验室展示条目数、唯一 ID、历史对比状态和字段质量。
- Python 采集器包含重试、条目数量、重复 ID、名称和 App Store URL 校验，并使用原子写入保护上一次有效数据。
- GitHub Actions 每日北京时间 21:00 运行，并支持手动触发。

## 数据与排名口径
数据来自 Apple App Store 中国区 RSS Games 分类（genre id 6014）的免费榜和付费榜。排名按 RSS 返回顺序从 1 开始。排名变化使用稳定的 App Store 游戏 ID 对比相邻两个真实采集日；首次记录或缺少前一日快照时显示“待积累历史”，不会推测缺失日期。

## 历史数据
data/history.json 保存最近 30 个真实采集日期的快照。每日同一日期重复运行会更新当天快照，不会重复增加日期。连续七日趋势需要七个不同日期的成功采集记录。

## 自动更新
GitHub Actions 工作流位于 .github/workflows/daily-gamerank.yml。在仓库 Actions 页面可手动运行 Update GameRank daily。

## 本地测试
运行 python -m unittest discover -s tests -v，然后运行 python scripts/collect.py。

## GitHub Pages
Settings → Pages → Deploy from a branch → main → /(root)。

网站：https://xj200488-sys.github.io/GameRank/
