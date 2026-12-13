# GameRank 作业说明文档

## 1. 项目介绍
GameRank 展示美国 Apple App Store iPhone Games 分类的免费榜（Top Free）和付费榜（Top Paid），每个榜单每天采集并展示 TOP10，共 10 条。

## 2. 数据来源与获取方式

### 主数据源：苹果官方 RSS
- 美国免费榜：https://itunes.apple.com/us/rss/topfreeapplications/limit=20/genre=6014/json
- 美国付费榜：https://itunes.apple.com/us/rss/toppaidapplications/limit=20/genre=6014/json

Games 分类 ID 为 6014。采集脚本 `scripts/collect.py` 请求 Apple 官方公开 RSS，每个榜单仅请求 10 条，校验游戏 ID、名称、App Store 链接、重复项和榜单数量，并记录来源 URL、抓取时间、RSS 更新时间和 SHA-256。

### 缺失历史数据：人工少量录入
Apple RSS 只返回当前榜单，不支持按任意历史日期查询。因此，对于缺失日期，采用人工查看单个公开历史页面、复制所需 TOP10、录入 `data/history-us.json` 的方式补齐。项目不编写爬虫批量抓取第三方网站，也不自动下载第三方历史档案。

人工录入的数据会标记 `source_type: manual_single_page_entry`，保存原始页面链接、榜单日期和录入时间。找不到可靠来源的日期继续标记为缺失，不伪造数据。具体格式见 `docs/MANUAL_HISTORY_GUIDE.md`。

## 3. 数据日期范围与真实性
所有日期按真实榜单页面日期记录。当前覆盖情况以 `data/history-us.json` 为准。只有当连续七个自然日的免费榜和付费榜每天均有至少 10 条有效记录，才可认定满足连续七天要求。不同来源不会混淆，旧记录保留原始来源标签。

## 4. 页面功能
- 免费榜 / 付费榜切换。
- 选择有真实数据的日期。
- 展示排名、游戏名称、开发者、图标和 App Store 链接。
- 与前一个自然日快照比较 Top 10 名次变化；缺少前一日时显示不可比较。新进榜表示新进入已采集的 Top 10，不代表首次进入 App Store 完整榜单。
- 展示数据日期、更新时间、来源和最近七日覆盖情况。
- 支持搜索、排序、变化筛选和 CSV 导出。

## 5. 后续更新方式
GitHub Actions 工作流 `.github/workflows/gamerank-daily.yml` 每天 15:30 UTC 自动执行，也可手动运行。工作流先运行测试，再从 Apple 官方 RSS 获取美国区 Games 免费榜和付费榜，将每个榜单 10 条的 JSON 快照提交回仓库，GitHub Pages 读取静态 JSON 更新网页。该流程不需要付费 API Key。

历史缺口由人工按单页核验方式补录，不进入自动化爬虫流程。

## 6. AI 工具与人工工作
AI 辅助用于需求拆解、数据源审计、代码建议、测试设计、文档整理和问题排查。提交者应理解并能够解释数据接口、采集脚本、GitHub Actions、JSON 历史快照、前端读取和名次比较逻辑。请根据本人实际参与情况，准确补充哪些代码由本人修改、测试和验收，不要将 AI 辅助内容描述为完全独立手写。

## 7. 限制与验收
- Apple RSS 不提供历史日期回溯，历史补录需要人工核验。
- 不使用第三方批量爬虫；每条人工记录保留原始页面链接。
- 连续七天覆盖率必须根据实际 JSON 数据计算，不能以“计划补齐”代替完成。
- GitHub Pages 在线部署状态以实际访问为准。
- 一分钟以内演示录屏需由提交者本人录制。
- Apple RSS 榜位不代表下载量、营收或活跃用户。
