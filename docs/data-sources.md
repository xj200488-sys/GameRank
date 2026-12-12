# GameRank 数据源与口径（Steam + Roblox）

## Steam：官方 Most Played 榜
- Endpoint: https://api.steampowered.com/ISteamChartsService/GetMostPlayedGames/v1/
- Provider: Steam Web API / ISteamChartsService。
- 接口提供 Steam Most Played 榜单和官方排名。Steam 官方另有单游戏当前玩家数接口。
- Steam 当前榜单不是任意历史日期查询服务。官方 `last_week_rank` 字段只用于周排名对照，不能视作玩家数历史。GameRank 从采集启动后逐日归档，不能声称已回填启动前历史。Steam Index 虽有单款 7d 玩家历史接口，但要求 API Key，且其条款限制批量再发布；在未取得明确许可前不把该数据接入公开榜单。
- Steam Store 公共 appdetails 接口用于补充名称、开发者、封面、类型和商店链接。元数据缺失时保留 App ID 标识，不伪造字段。

## Roblox：第三方公开排名 API
- Endpoint: https://devstack.works/api/lists/top-playing-now?limit=100
- Provider: DevStack public Roblox rankings API。
- Metric: 正在游玩人数（playing / concurrent players）。
- 七日历史：`GET /api/game/{universeId}/history?range=7d`，每款游戏返回小时级点；每点为 `[unixSeconds, playing, maxInBucket]`。GameRank 按约 1 请求/秒顺序查询，历史点只写入最新榜单文件，避免重复膨胀每日归档。
- DevStack 文档说明其数据来自 Roblox public endpoints 与自身快照，并提供榜单和历史趋势 API。GameRank 使用其公开榜单与逐款 7d history 接口，并保留 attribution；按其 fair-use 指引约每秒 1 次请求。
- 该接口不是 Roblox 官方稳定承诺的排行榜 API。接口、覆盖和排序可能变化；采集失败时不发布伪造榜单。
- Roblox Open Cloud Analytics 主要用于开发者查询自己体验的 DAU、收入、留存等聚合指标，不能直接用来获取全站任意体验的公共 Top 100。参考：https://create.roblox.com/docs/cloud

## 历史政策
- 数据文件分别为 data/latest-steam.json、data/history-steam.json、data/latest-roblox.json、data/history-roblox.json。
- 每日快照保存 UTC 采集时间、来源 endpoint、条目数和 SHA-256。
- 90 天滚动保留，日期唯一。不插值、不补齐缺失日期、不把榜位当下载量/收入。
- 两个平台指标口径不同，不直接计算跨平台总玩家数或市场份额。

## 官方/文档参考
- Steam Web API: https://partner.steamgames.com/doc/webapi_overview
- Steam current player endpoint: https://partner.steamgames.com/doc/webapi/ISteamUserStats
- Roblox Open Cloud: https://create.roblox.com/docs/cloud
- DevStack API: https://devstack.works/api-docs
