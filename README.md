# GameRank 6.0 — Steam + Roblox

GameRank 已升级为双平台游戏热度观察站，聚焦 Steam PC 游戏与 Roblox 热门体验。两类榜单分别展示，不混算跨平台市场份额。

## 平台与指标

### Steam
- 数据源：Steam 官方 Web API ISteamChartsService/GetMostPlayedGames。
- 展示 Steam 官方 Most Played 排名；当前在线人数只在数据源明确返回时记录，不使用估算值。
- 游戏名称、开发者、封面和商店链接由 Steam Store 公共应用详情补充。
- Steam 当前榜单不提供任意日期的官方回溯接口；GameRank 从首次成功采集起建立自己的逐日历史。

### Roblox
- 数据源：DevStack 公共 Roblox 榜单 API /api/lists/top-playing-now。
- 指标：当前正在游玩人数（concurrent players），不是日活、访问量或收入。
- 这是第三方数据服务，不是 Roblox 官方认证榜单；页面和数据文件保留服务商署名与来源信息。接口可用性、字段和排序口径可能变化。

## 历史与自动更新
- data/latest-steam.json / data/history-steam.json：Steam 最新快照与历史。
- data/latest-roblox.json / data/history-roblox.json：Roblox 最新快照与历史。
- 每日 UTC 13:00（北京时间 21:00）由 GitHub Actions 自动采集，也支持手动触发。
- 每个平台保留最近 90 个真实采集日期；同一天重跑会替换当天快照。
- 每份榜单记录来源、接口、采集时间、条目数和 SHA-256。
- 历史不补零、不插值、不伪造；满七个真实日期后才具备七日历史覆盖。

## 指标边界
Steam 与 Roblox 的玩家统计定义和平台范围不同，不可直接相加或解释为全球玩家市场份额。榜位变化只表示榜单位置变化，不等同于新增玩家、下载量、收入或用户留存。

## 本地测试
```bash
python -m unittest discover -s tests -v
python scripts/collect_platforms.py
```

网站：https://xj200488-sys.github.io/GameRank/
