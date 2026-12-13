# GameRank 作业说明文档

## 1. 项目介绍
GameRank 展示美国 Apple App Store iPhone Games 分类的免费榜（Top Free）和付费榜（Top Paid），每个榜单最多采集 20 名。

## 2. 数据来源与获取方式
使用 Apple App Store 公开 RSS：
- 美国免费榜：https://itunes.apple.com/us/rss/topfreeapplications/limit=20/genre=6014/json
- 美国付费榜：https://itunes.apple.com/us/rss/toppaidapplications/limit=20/genre=6014/json
Games 分类 ID 为 6014。scripts/collect.py 请求 JSON，校验游戏 ID、名称、App Store 链接、重复项和榜单数量，并保存来源 URL、抓取时间、RSS 更新时间和 SHA-256 摘要。

## 3. 数据日期范围与真实性
数据保存在 data/history-us.json。截至 2026-12-13，免费榜和付费榜各有 29 个归档日期；最近七个自然日（2026-12-07 至 2026-12-13）只有 2026-12-11 和 2026-12-13 两天有记录，连续七天要求尚未达标。Apple RSS 不提供任意历史日期查询。缺失日期不会通过复制当前榜单、插值或猜测补齐。每日成功采集后，历史覆盖会逐日增长。

## 4. 页面功能
- 免费榜 / 付费榜切换。
- 选择有真实数据的日期。
- 展示排名、游戏名称、开发者、图标和 App Store 链接。
- 与前一个自然日快照比较名次变化；缺少前一日时显示不可比较。
- 展示数据日期、更新时间、来源和最近七日覆盖情况。
- 支持搜索、排序、变化筛选和 CSV 导出。

## 5. 后续更新方式
GitHub Actions 工作流 .github/workflows/gamerank-daily.yml 每天 15:30 UTC 自动执行，也可手动运行。采集成功后，工作流将 JSON 快照提交回仓库，GitHub Pages 读取静态 JSON 更新网页。该流程不需要付费 API Key。

## 6. AI 工具与人工工作
AI 辅助用于需求拆解、数据源审计、代码建议、测试设计、文档整理和问题排查。提交者应理解并能够解释数据接口、采集脚本、GitHub Actions、JSON 历史快照、前端读取和名次比较逻辑。请根据本人实际参与情况，准确补充哪些代码由本人修改、测试和验收，不要将 AI 辅助内容描述为完全独立手写。

## 7. 尚未完成及限制
- 连续七天真实历史覆盖尚未达标；最近七天为 2/7。
- GitHub Pages 在线部署状态需以仓库设置及实际访问为准。
- 一分钟以内演示录屏需由提交者本人录制。
- Apple RSS 榜位不代表下载量、营收或活跃用户。
