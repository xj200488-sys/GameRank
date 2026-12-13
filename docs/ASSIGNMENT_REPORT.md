# GameRank 项目说明文档

更新日期：2026-12-13

## 一、项目简介

GameRank 是一个追踪美国区 Apple App Store iPhone 游戏榜单的动态网页。项目包含两个榜单：

- 免费榜（Top Free）
- 付费榜（Top Paid）

每个榜单展示 Top 10，支持榜单切换、历史日期选择、游戏详情查看、前一日排名变化和七日趋势观察。界面按使用场景分为「排行榜」「排名变化」「七日趋势」三个视图。

项目网页：https://xj200488-sys.github.io/GameRank/

数据口径：榜单名次是 App Store 公开榜单位置，不代表下载量、收入、活跃用户或市场份额。「新进榜」仅表示新进入本项目观察的 Top 10，不代表该游戏此前完全没有上榜。

## 二、数据来源与取数方式

### 2.1 日常自动数据：Apple 官方 RSS

项目的日常自动采集使用 Apple 公开 RSS：

| 榜单 | 数据接口 |
|---|---|
| 美国区免费榜 | https://itunes.apple.com/us/rss/topfreeapplications/limit=10/genre=6014/json |
| 美国区付费榜 | https://itunes.apple.com/us/rss/toppaidapplications/limit=10/genre=6014/json |

数据范围为美国（US storefront）、iPhone/iOS、Games 分类，Apple 分类 ID 为 6014。

**取数流程：**

1. GitHub Actions 定时启动 Python 采集脚本 `scripts/collect.py`。
2. 脚本分别请求 Apple 免费榜和付费榜 RSS，每个榜单获取前 10 条。
3. 对 App ID、游戏名称、App Store 链接和重复记录进行校验。
4. 保存接口来源、采集时间、RSS 更新时间、记录数量及 SHA-256 摘要。
5. 将结果写入 `data/latest-us.json` 和 `data/history-us.json`，提交到 GitHub 仓库。
6. GitHub Pages 从仓库读取 JSON 数据并展示网页。

游戏封面通过 `scripts/enrich_artwork.py` 使用 Apple 公开 iTunes Lookup API 补齐。

### 2.2 历史数据来源

Apple RSS 只提供当前榜单，不能直接查询任意过去日期。因此，为满足连续七天观察的项目要求，历史记录使用了其他可追溯来源，并在数据中保留各自来源标记：

| 日期 | 免费榜来源 | 付费榜来源 |
|---|---|---|
| 2026-12-07 | AppWinners 单日页面人工转录 | 项目提交者提供的当日排名清单 |
| 2026-12-08 | AppWinners 单日页面人工转录 | 项目提交者提供的当日排名清单 |
| 2026-12-09 | AppWinners 单日页面人工转录 | 项目提交者提供的当日排名清单 |
| 2026-12-10 | AppWinners 单日页面人工转录 | 项目提交者提供的当日排名清单 |
| 2026-12-11 | PastCharts 历史日档案 | PastCharts 月度 CSV 历史档案 |
| 2026-12-12 | PastCharts 月度 CSV 历史档案 | PastCharts 月度 CSV 历史档案 |
| 2026-12-13 | Apple 官方美国区 RSS | Apple 官方美国区 RSS |

**历史数据的真实性说明：**

- 2026-12-07 至 2026-12-10 的免费榜由公开单日页面人工整理；对应付费榜来自项目提交者提供的排名清单。付费榜记录保留了 AppWinners 归档入口，但没有日期专属深链接，因此其外部可追溯性有限。
- 2026-12-11 至 2026-12-12 的数据来自 PastCharts 历史档案，不是 Apple RSS 数据。
- 2026-12-13 的数据来自 Apple 官方 RSS。
- 不同来源没有统一伪装成 Apple 官方数据。历史记录保留原始来源类型；没有可靠记录的日期不应推算或补造。

### 2.3 数据文件位置

- 最新快照：`data/latest-us.json`
- 历史快照：`data/history-us.json`
- 采集脚本：`scripts/collect.py`
- 封面补齐脚本：`scripts/enrich_artwork.py`
- 来源审计：`docs/SOURCE_AUDIT.md`
- 数据口径说明：`docs/data-sources.md`

## 三、数据日期范围

当前项目历史数据覆盖 **2026-12-07 至 2026-12-13**，共连续 7 个自然日。

免费榜、付费榜每天均至少保存 10 条记录，网页按每榜 Top 10 展示。需要注意，这七天的数据并非全部来自同一来源：前六天使用人工整理或 PastCharts 历史档案，最后一天使用 Apple 官方 RSS。网页和数据文件保留来源信息，以便区分。

## 四、后续更新方法

### 4.1 自动更新

仓库通过 GitHub Actions 工作流 `.github/workflows/gamerank-daily.yml` 自动运行：

- 计划每天 15:30 UTC 运行；GitHub 定时任务可能有延迟。
- 支持在 GitHub 仓库的 Actions 页面手动触发。
- 工作流请求 Apple 官方美国区免费榜和付费榜 RSS。
- 采集并校验数据，补齐游戏封面信息。
- 更新 JSON 快照并提交到仓库。
- GitHub Pages 根据仓库更新发布网页。

日常自动采集不需要付费 API Key。自动流程只负责采集当前榜单，不会自动生成过去日期的历史数据。

### 4.2 历史数据补录

如果未来确实需要补录历史日期，应先找到能够核验该日期榜单的来源，再按仓库的数据格式录入，并保留来源链接、来源类型、榜单日期和录入时间。不能把当前榜单复制成历史榜单，也不能将第三方档案标记为 Apple 官方数据。

## 五、使用的 AI 工具与开发工具

### AI 工具

- **ChatGPT（GPT-6）**：用于项目需求拆解、数据源方案比较、代码实现辅助、前端交互与视觉优化、测试用例设计、错误排查，以及项目说明文档整理。

### 开发、自动化与部署工具

以下属于开发或工程工具，不是 AI 工具：

- **GitHub**：代码仓库和版本管理。
- **GitHub Actions**：定时执行数据采集、自动化测试和提交。
- **GitHub Pages**：托管并发布静态网页。
- **Python**：编写数据采集、数据校验和自动化测试脚本。
- **Playwright / Chromium**：模拟浏览器操作，检查页面交互与不同屏幕尺寸下的显示情况。
- **Apple RSS / iTunes Lookup API**：提供榜单与游戏封面相关数据。

## 六、尚未完成的部分与当前限制

### 6.1 尚未完成

1. **真实功能演示录屏尚未完成。** 已准备好不超过一分钟的中文演示脚本，但脚本不等于实际录屏文件；仍需录制网页操作并检查最终视频时长。
2. **320px 窄屏显示问题待修复。** 最新质量测试发现日期选择条在 320px 视口下造成页面横向滚动，需进一步调整布局并重新运行浏览器测试。
3. **质量测试尚未全部通过。** 最新质量工作流运行（Run ID：49116539576）失败，失败点为上述 320px 窄屏横向溢出。对应 Pages 部署工作流（Run ID：49116538536）已完成成功，但部署成功不等于质量测试通过。

### 6.2 项目本身的数据限制

- Apple RSS 不提供任意日期的历史回溯能力。
- 早期历史付费榜部分来自项目提交者提供的排名清单，外部来源可追溯性有限。
- PastCharts 历史数据与 Apple 官方 RSS 是不同来源，不能混为一谈。
- 榜单名次只反映采集时观察到的 Top 10 排名，不代表真实下载量、收入或用户规模。
- GitHub Actions 定时运行可能延迟；如果采集失败，网页不会凭空生成新的真实排名。

## 七、项目交付入口

- 在线网页：https://xj200488-sys.github.io/GameRank/
- 项目仓库：https://github.com/xj200488-sys/GameRank
- 数据源审计：`docs/SOURCE_AUDIT.md`
- 数据说明：`docs/data-sources.md`
- 演示录屏脚本：`docs/DEMO_SCRIPT.md`

---

**说明：** 本文档按当前仓库数据与最近一次自动化工作流状态编写。后续修复窄屏问题、重新测试或完成录屏后，应同步更新「尚未完成的部分」及测试状态，避免提交过时信息。
