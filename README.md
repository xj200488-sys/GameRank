# GameRank

卡通简约风格的 App Store 游戏排行榜页面。

## 自动更新
GitHub Actions 每天北京时间 21:00 自动采集 Apple 中国区 App Store 游戏免费榜和付费榜，并保存最近 30 天快照。也可以在仓库的 **Actions** 页面手动运行 **Update GameRank daily**。

## 启用 GitHub Pages
在仓库 **Settings → Pages** 中，将 **Build and deployment** 设置为 **Deploy from a branch**，分支选择 **main**，目录选择 **/(root)**，保存即可。

网站地址：
https://xj200488-sys.github.io/GameRank/

数据来源：Apple RSS Marketing Tools API。首次采集成功后开始形成历史记录。
