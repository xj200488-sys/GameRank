# GameRank — 微信小游戏双榜观察站

GameRank 第一阶段聚焦中国大陆微信小游戏两个公开榜单：

- **畅销榜 Top 10**
- **畅玩榜 Top 10**

项目预算为零：不购买会员、不购买 API 调用次数、不接入付费数据服务。

## 当前状态

- [x] 微信小游戏双榜产品范围已确定。
- [x] 新版首页已切换为畅销榜 / 畅玩榜双榜结构。
- [x] 每榜 Top 10 展示与日期选择交互已搭建。
- [x] 无数据时明确显示“暂无已验证数据”，不使用虚构名次。
- [x] 定义每日快照与来源溯源的数据结构。
- [x] 更新静态检查、前端契约测试和浏览器冒烟测试。
- [ ] 获得免费数据源自动采集、保存和公开展示的明确授权。
- [ ] 接入获授权的数据源并验证连续每日采集。
- [ ] 在真实数据通过验证后启用定时任务并部署新版。

**注意：当前尚未启用真实数据采集。** 免费页面可查看，不代表允许自动抓取、长期存档或公开再发布。MomoRank 是优先确认的候选来源，但授权尚未确认；不会调用付费 API、绕过 Pro 限制或使用未经许可的逆向接口。

## 数据来源审计

见 [docs/WECHAT_DATA_SOURCE_AUDIT.md](docs/WECHAT_DATA_SOURCE_AUDIT.md)，其中记录候选来源的免费可见性、自动采集与再发布授权、历史覆盖及实施边界。

## 数据结构

目标目录为 `data/wechat/`：

- `latest.json`：最近一次成功采集的快照。
- `daily/YYYY-MM-DD.json`：每个日期的独立历史快照。

两个榜单分别存放在 `charts.bestseller` 和 `charts.most_played`，每个最多 10 条。详细契约见 [data/wechat/README.md](data/wechat/README.md)。

每条真实数据应保留来源名称、来源链接、采集时间和榜单日期。缺失日期不插值、不回填今日排名、不伪造升降。

## 验证

```bash
python -m unittest discover -s tests -v
python scripts/quality_test.py
python -m pip install playwright
python -m playwright install chromium
python scripts/browser_test.py
```

## 网站

https://xj200488-sys.github.io/GameRank/

新版目前在独立分支开发，尚未覆盖线上 `main`。在授权数据源和每日自动采集通过验证之前，不会将空页面伪装成真实榜单。
