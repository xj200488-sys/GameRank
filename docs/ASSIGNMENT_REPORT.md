# GameRank 项目说明文档

更新日期：2026-12-13

## 一、项目简介

GameRank 是一个美国区 Apple App Store iPhone 游戏榜单观察网页，包含免费榜（Top Free）和付费榜（Top Paid），每个榜单展示前 10 名。用户可以切换榜单和日期，查看游戏当前排名、较前一日的名次变化，以及最近七天的排名趋势。

在线地址：https://xj200488-sys.github.io/GameRank/

## 二、数据来源与取数方式

### 1. 日常数据来源

日常自动采集优先使用 Apple 公开 RSS 接口，数据范围为美国区（US）、iPhone/iOS、Games 分类（分类 ID：6014）。

- 免费榜：https://itunes.apple.com/us/rss/topfreeapplications/limit=10/genre=6014/json
- 付费榜：https://itunes.apple.com/us/rss/toppaidapplications/limit=10/genre=6014/json

### 2. 数据获取流程

项目使用 Python 脚本 `scripts/collect.py` 请求上述接口，分别获取两个榜单的前 10 条记录，并检查游戏名称、App ID、链接及重复数据。采集结果保存为 JSON 快照，同时记录数据来源和采集时间。

游戏封面通过 `scripts/enrich_artwork.py` 调用 Apple 公开 iTunes Lookup API 获取。网页读取仓库中的 JSON 文件展示数据，不需要在用户浏览器中实时请求榜单接口。

### 3. 历史数据来源说明

Apple RSS 主要提供当前榜单，不能直接查询任意过去日期。因此，项目的七天历史数据由不同公开或已提供的记录整理而成，并保留来源标记：

| 日期 | 免费榜 | 付费榜 |
|---|---|---|
| 2026-12-07 至 12-10 | AppWinners 单日页面人工整理 | 项目提交者提供的当日排名清单 |
| 2026-12-11 | PastCharts 历史日档案 | PastCharts 月度 CSV |
| 2026-12-12 | PastCharts 月度 CSV | PastCharts 月度 CSV |
| 2026-12-13 | Apple 官方美国区 RSS | Apple 官方美国区 RSS |

历史数据并非全部来自 Apple 官方接口，网页数据中保留了各日期对应的来源信息。尤其是 12 月 7 日至 10 日的部分付费榜记录，外部可追溯性有限，因此不将其标注为 Apple 官方数据。

主要数据文件：
- 最新数据：`data/latest-us.json`
- 历史数据：`data/history-us.json`

## 三、数据日期范围

当前数据覆盖 **2026 年 12 月 7 日至 12 月 13 日**，连续 7 个自然日。免费榜和付费榜每天均有记录（每榜 10–20 条），网页统一展示每榜 Top 10。

榜单名次表示采集时的公开排名，不代表下载量、营收、活跃用户数或市场份额。

## 四、后续更新方法

项目通过 GitHub Actions 工作流 `.github/workflows/gamerank-daily.yml` 自动更新：

1. 工作流计划每天 15:30 UTC 运行，也可以在 GitHub 仓库的 **Actions** 页面手动触发。
2. Python 脚本自动请求 Apple 美国区免费榜和付费榜 RSS。
3. 校验数据并更新 JSON 快照，随后提交到 GitHub 仓库。
4. GitHub Pages 自动发布更新后的网页。

自动采集当前榜单不需要付费 API Key。由于 Apple RSS 不提供任意日期的历史数据，自动任务不会凭空补造过去日期的排名；如需补录历史数据，必须先找到可核验的历史来源，并注明来源。

## 五、使用的 AI 工具

- **ChatGPT（GPT-6）**：辅助进行需求分析、数据源方案比较、代码编写与修改、页面交互和视觉设计、测试用例设计、错误排查及说明文档整理。

项目同时使用 GitHub 进行代码管理，GitHub Actions 执行定时采集和自动化测试，GitHub Pages 发布网页；Python 用于数据采集和校验，Playwright/Chromium 用于浏览器功能与响应式测试。这些属于开发工具和工程环境，并非 AI 工具。

## 六、尚未完成的部分

目前核心功能已完成，演示录屏也已完成。后续仍可继续扩展更长时间的历史数据，并增加可核验的历史数据来源；由于 Apple RSS 主要提供当前榜单，过去日期的数据仍需依赖公开历史档案，暂时无法完全自动补齐。

## 七、项目入口

- 在线网页：https://xj200488-sys.github.io/GameRank/
- GitHub 仓库：https://github.com/xj200488-sys/GameRank
- 数据来源审计：`docs/SOURCE_AUDIT.md`
- 演示脚本：`docs/DEMO_SCRIPT.md`

---

本文档根据当前仓库的数据文件、采集脚本和自动化工作流整理。最新一轮 GitHub Actions 质量测试及 Pages 部署均已通过。